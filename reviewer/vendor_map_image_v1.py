"""Vendor MAP v1: classify only the independently witnessed nonresident records.

This is an opt-in Image reader; gate133.Image, scan, compare, and the PDB,
whole-window, ordinary and native-entry predicates remain the original code.
The only change is to exclude the EXACT witnessed nonresident signatures from
the MAP symbol/start maps. The original normal MAP rows retain their original
ordering, name collision semantics, owners, and starts. No PE, MAP, PDB or
compiler artifact is rewritten. Unknown negative metadata fails closed.
"""
from pathlib import Path
import collections as C
import json,re,struct,subprocess,uuid
import capstone as cs
from gate133 import Image as OriginalImage,check,sha

EVIDENCE_SHA="f4dd58480a40de07b44e9f21c287dbd446a3f612913b21f917059be53dd0d8e1"
MAP_RE=re.compile(r"^ (000[1234]):([0-9a-f]{8}) +(\S+) +([0-9a-f]{8}) +(.+)$",re.M)
PROCS_RE=re.compile(r"S_[GL]PROC32[^\n]*\x60(.+)\x60\n[^\n]+addr = 0001:(\d+), code size = (\d+)")
HANDLER="__ehhandler$??_EPackedEntry@@QAEPAXI@Z"
FUNCINFO="__ehfuncinfo$??_EPackedEntry@@QAEPAXI@Z"
DESTRUCTOR="??_EPackedEntry@@QAEPAXI@Z"
EXPECTED={"gfids-y":82,"gfids-x":32,"giats-y":1,"duplicate-eh-handler":1,"duplicate-eh-funcinfo":1}
def rows(src):
    return [(int(s,16),int(o,16),n,int(v,16),t)for s,o,n,v,t in MAP_RE.findall(src)]
def signature(sec,name,va,tail,base):
    return (sec,name,va-base,tail)
def read_evidence(path):
    raw=Path(path).read_bytes()
    check(sha(raw)==EVIDENCE_SHA,"wrong independently witnessed vendor MAP inventory")
    d=json.loads(raw)
    check(d["mode"]=="isolated non-scoring observation only","wrong evidence scope")
    allowed={};families={}
    for mode in "AB":
        z=d["layouts"][mode]
        check(z["formal_points"]==0 and z["original_gate_rejection"]=="map section disagreement"
              and z["classification_counts"]==EXPECTED and z["unique_vendor_coff_symbols"]==115
              and len(z["negative_controls_rejected"])==19,"wrong witnessed inventory")
        a=0x600000 if mode=="A" else 0x800000
        bag=C.Counter()
        types={}
        for q in z["classified_records"]:
            r=q["row"];k=signature(r["section"],r["name"],r["va"],r["tail"],a)
            check(q["score_eligibility"]=="none" and q["kind"] in EXPECTED,"wrong witness kind")
            bag[k]+=1
            if k in types: check(types[k]==q["kind"],"ambiguous witness kind")
            types[k]=q["kind"]
        check(sum(bag.values())==117,"wrong witnessed occurrence count")
        allowed[mode]=bag;families[mode]=types
    check(allowed["A"]==allowed["B"] and families["A"]==families["B"],"inconsistent witnessed vendor metadata")
    return allowed["A"],families["A"],d["vendor_library_sha256"]

class VendorMapImage(OriginalImage):
    def __init__(self,path,unit="reference",mode="R",evidence_path=Path("/accept/vendor-map-v1.json")):
        self.vendor_map_observation=None
        try:super().__init__(path,unit,mode);return
        except ValueError as e:
            # All original failures other than the one exact, pre-authorized
            # signed MAP-address observation still propagate unchanged.
            if str(e)!="map section disagreement" or mode not in "AB":raise
        self._identify_nonresident_metadata(Path(path),evidence_path)
    def _resident(self,va):
        return any(self.base+s.VirtualAddress<=va<self.base+s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData)
                   for s in self.pe.sections)
    def _original_pairing(self,raw,path):
        dump=subprocess.check_output(["/usr/bin/llvm-pdbutil","dump","-summary","-symbols",str(path/"group.pdb")],timeout=30).decode(errors="replace")
        rs=[raw[d.struct.PointerToRawData:d.struct.PointerToRawData+d.struct.SizeOfData]for d in self.pe.DIRECTORY_ENTRY_DEBUG if d.struct.Type==2]
        check(len(rs)==1 and rs[0][:4]==b"RSDS" and ("{"+str(uuid.UUID(bytes_le=rs[0][4:20])).upper()+"}") in dump
              and int(re.search(r"\bAge: (\d+)",dump)[1])==struct.unpack_from("<I",rs[0],20)[0],"PDB not paired")
        self.procs=C.defaultdict(list)
        for proc,off,size in PROCS_RE.findall(dump):
            self.procs[self.code_start+int(off)].append((proc,int(size)))
        check(len(self.procs)>0,"empty PDB")
        return dump
    def _live_exception(self,valid,dump):
        vals={}
        for name,section,flag in ((HANDLER,1,True),(FUNCINFO,2,False),(DESTRUCTOR,1,True)):
            found=[r for r in valid if r[2]==name]
            check(len(found)==1,"missing or ambiguous actual resident EH counterpart")
            s,o,n,va,t=found[0]
            check(s==section and self._resident(va) and t.split()[-1]=="battle.obj" and t.startswith("f ")==flag,
                  "wrong actual resident EH counterpart")
            vals[name]=(s,o,n,va,t)
        h,info,d=(vals[k]for k in (HANDLER,FUNCINFO,DESTRUCTOR))
        marks=list(re.finditer(r"S_LABEL32[^\n]*\x60"+re.escape(HANDLER)+r"\x60 \(addr = 0001:(\d+)\)",dump))
        check(len(marks)==1 and int(marks[0][1])==h[1],"actual EH handler PDB label")
        mods=re.findall(r"^\s*Mod \d+ [^\n]+",dump[:marks[0].start()],re.M)
        check(mods and "battle.obj" in mods[-1],"actual EH PDB owner")
        procs=re.findall(r"S_[GL]PROC32[^\n]*PackedEntry::[^\n]*vector deleting destructor[^\n]*\n[^\n]+addr = 0001:(\d+), code size = (\d+)",dump)
        check(len(procs)==1 and int(procs[0][0])==d[1] and int(procs[0][1])>0,"actual EH destructor PDB identity")
        dasm=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);dasm.detail=True
        binds=[]
        for ins in dasm.disasm(self.read(h[3],32),h[3]):
            if ins.mnemonic=="mov" and ins.imm_size==4 and len(ins.operands)==2:
                op=ins.operands[1]
                if op.type==cs.x86.X86_OP_IMM and op.imm==info[3] and ins.address+ins.imm_offset in self.reloc:
                    binds.append(ins.address+ins.imm_offset)
            if ins.mnemonic=="jmp":break
        check(len(binds)==1,"actual live EH metadata relocation")
        fi=self.read(info[3],36)
        check(struct.unpack_from("<I",fi)[0] in (0x19930520,0x19930521,0x19930522),"actual live FuncInfo signature")
        return dict(actual_handler=hex(h[3]),actual_funcinfo=hex(info[3]),actual_destructor=hex(d[3]),
                    actual_funcinfo_operand=hex(binds[0]),funcinfo_sha256=sha(fi))
    def _identify_nonresident_metadata(self,path,evidence_path):
        allowed,types,libs=read_evidence(evidence_path)
        raw=(path/"group.dll").read_bytes()
        # Original Image parsed the real PE, required architecture/base, unique
        # HIGHLOW locations, imports, code bounds and no entry before its MAP failure.
        check(bytes(self.pe.__data__)==raw,"changed linked PE during observation")
        check(self.pe.OPTIONAL_HEADER.AddressOfEntryPoint==0,"unexpected program entry")
        src=(path/"group.map").read_text();total=rows(src);valid=[];invalid=C.Counter()
        for s,o,n,va,t in total:
            rhs=self.base+self.pe.sections[s-1].VirtualAddress+o
            if rhs==va:valid.append((s,o,n,va,t));continue
            check(0x80000000<=o<=0xffffffff and rhs-(1<<32)==va and (rhs&0xffffffff)==va,
                  "unwitnessed signed MAP section disagreement")
            check(va in (self.base,self.base+4) and not self._resident(va),"unwitnessed nonresident location")
            k=signature(s,n,va,t,self.base)
            check(k in allowed,"unwitnessed vendor MAP record")
            invalid[k]+=1
            check(invalid[k]<=allowed[k],"extra occurrence of witnessed MAP record")
        check(invalid==allowed,"missing witnessed vendor MAP occurrence")
        dump=self._original_pairing(raw,path)
        actual_targets=set(self.procs)|set(self.imports)|{self.base+x.address for x in self.pe.DIRECTORY_ENTRY_EXPORT.symbols}
        check(all(self.base+k[2]not in actual_targets for k in invalid),"nonresident MAP metadata used as an actual function or import/export")
        eh=self._live_exception(valid,dump)
        # These are exactly the unchanged original valid-row handling rules
        # from gate133.Image.__init__, without introducing any additional names,
        # changing alias semantics, or filtering positive rows by prefix.
        self.symbols={};self.units={};self.starts=set()
        for s,o,n,va,t in valid:
            check(self.base+self.pe.sections[s-1].VirtualAddress+o==va,"map section disagreement")
            if n.startswith("$LN"):continue
            self.symbols.setdefault(n,va)
            if self.symbols[n]!=va:self.symbols[n]=None
            self.units[n]=t.split()[-1]
            if s==1 and t.startswith("f "):self.starts.add(va)
        check(all(self.base+k[2]not in self.starts for k in invalid),"nonresident MAP metadata became a function start")
        for n in (HANDLER,FUNCINFO,DESTRUCTOR):
            check(self.symbols[n] is not None and self._resident(self.symbols[n]) and self.units[n]=="battle.obj",
                  "actual live exception identity changed")
        self.vendor_map_observation=dict(version="vendor-map-v1",evidence_sha256=EVIDENCE_SHA,
             total_rows=len(total),unchanged_normal_rows=len(valid),non_scoring_records=sum(invalid.values()),
             classifications=dict(C.Counter({kind:sum(v for k,v in invalid.items()if types[k]==kind)for kind in EXPECTED})),
             vendor_library_sha256=libs,live_exception=eh)

