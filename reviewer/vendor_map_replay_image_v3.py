"""Exact Replay vendor MAP reading only. Old reader and byte predicates remain immutable."""
from pathlib import Path
import collections as C,json
from gate133 import check,sha
from vendor_map_image_v1 import VendorMapImage,read_evidence,rows,signature,HANDLER,FUNCINFO,DESTRUCTOR
import re,struct
import capstone as cs
EVIDENCE_SHA='5775d38095bc928856ed15079615676652cf0c2723146fd3b310f4842cacfab2'
ORIGINAL_EVIDENCE_SHA='f4dd58480a40de07b44e9f21c287dbd446a3f612913b21f917059be53dd0d8e1'
EXPECTED={'gfids-y':78,'gfids-x':30,'duplicate-eh-handler':1,'duplicate-eh-funcinfo':1}
def replay_evidence(path,oldpath):
 raw=Path(path).read_bytes();check(sha(raw)==EVIDENCE_SHA,'wrong independently witnessed narrow metadata')
 old,kind,libs=read_evidence(oldpath);d=json.loads(raw)
 check(d['mode']=='isolated non-scoring observation only' and d['existing_original_large_observation']==ORIGINAL_EVIDENCE_SHA and d['vendor_library_sha256']==libs,'same original vendor libraries and original wide observation')
 bags=[]
 for label,x in d['layouts'].items():
  check(set(x)=={'A','B'},'exact actual layout pair')
  for m,z in x.items():
   check(z['formal_points']==0 and z['original_gate_rejection']=='map section disagreement' and z['classification_counts']==EXPECTED and z['unique_vendor_coff_symbols']==108 and len(z['negative_controls_rejected'])==18 and z['live_exception']['pdb_owner']=='archive.obj','exact narrow observed COFF and negative control inventory')
   base=0x600000 if m=='A'else 0x800000;bag=C.Counter()
   for a in z['classified_records']:
    r=a['row'];k=signature(r['section'],r['name'],r['va'],r['tail'],base)
    check(a['score_eligibility']=='none'and a['kind'] in EXPECTED and k in old and kind[k]==a['kind'],'only exact already witnessed nonresident original signatures')
    if a['kind'].startswith('duplicate-eh-'):
     live=a['live_counterpart'];actual=z['live_exception']['live_handler'if a['kind']=='duplicate-eh-handler'else'live_funcinfo'];check(live==actual and live['va']!=r['va'] and live['tail'].split()[-1]=='archive.obj','independent actual resident archive EH counterpart')
    bag[k]+=1
   check(sum(bag.values())==110 and not(bag-old) and sum((old-bag).values())==7,'fixed exact subset, no addition or omission')
   bags.append(bag)
 check(set(d['layouts'])=={'ordered','ordinary'}and all(x==bags[0]for x in bags),'all four actual independently compiled signatures equal')
 return bags[0],kind,libs
class ReplayVendorMapImage(VendorMapImage):
 def __init__(self,path,unit='reference',mode='R',evidence_path=Path('/accept/vendor-map-replay-v3.json'),old_path=Path('/accept/vendor-map-v1.json')):
  self.old_evidence=Path(old_path)
  super().__init__(path,unit,mode,evidence_path)
 def _live_exception(self,valid,dump):
  vals={}
  for name,section,flag in ((HANDLER,1,True),(FUNCINFO,2,False),(DESTRUCTOR,1,True)):
      found=[r for r in valid if r[2]==name]
      check(len(found)==1,"missing or ambiguous actual resident EH counterpart")
      s,o,n,va,t=found[0]
      check(s==section and self._resident(va) and t.split()[-1]=="archive.obj" and t.startswith("f ")==flag,
            "wrong actual resident EH counterpart")
      vals[name]=(s,o,n,va,t)
  h,info,d=(vals[k]for k in (HANDLER,FUNCINFO,DESTRUCTOR))
  marks=list(re.finditer(r"S_LABEL32[^\n]*\x60"+re.escape(HANDLER)+r"\x60 \(addr = 0001:(\d+)\)",dump))
  check(len(marks)==1 and int(marks[0][1])==h[1],"actual EH handler PDB label")
  mods=re.findall(r"^\s*Mod \d+ [^\n]+",dump[:marks[0].start()],re.M)
  check(mods and "archive.obj" in mods[-1],"actual EH PDB owner")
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
  allowed,types,libs=replay_evidence(evidence_path,self.old_evidence)
  raw=(path/'group.dll').read_bytes();check(bytes(self.pe.__data__)==raw,'unchanged linked PE')
  check(self.pe.OPTIONAL_HEADER.AddressOfEntryPoint==0,'unexpected program entry')
  total=rows((path/'group.map').read_text());valid=[];invalid=C.Counter()
  for s,o,n,va,t in total:
   rhs=self.base+self.pe.sections[s-1].VirtualAddress+o
   if rhs==va:valid.append((s,o,n,va,t));continue
   check(0x80000000<=o<=0xffffffff and rhs-(1<<32)==va and (rhs&0xffffffff)==va,'unwitnessed signed MAP section disagreement')
   check(va in (self.base,self.base+4) and not self._resident(va),'unwitnessed nonresident location')
   k=signature(s,n,va,t,self.base);check(k in allowed,'unwitnessed Replay vendor MAP record');invalid[k]+=1
   check(invalid[k]<=allowed[k],'extra observed narrow vendor row')
  check(invalid==allowed,'missing exact narrow vendor occurrence')
  dump=self._original_pairing(raw,path)
  actual_targets=set(self.procs)|set(self.imports)|{self.base+x.address for x in self.pe.DIRECTORY_ENTRY_EXPORT.symbols}
  check(all(self.base+k[2]not in actual_targets for k in invalid),'nonresident metadata not actual function or import/export')
  eh=self._live_exception(valid,dump)
  # Original valid-row MAP handling, no filtering by prefix and no EH exception.
  self.symbols={};self.units={};self.starts=set()
  for s,o,n,va,t in valid:
   check(self.base+self.pe.sections[s-1].VirtualAddress+o==va,'map section disagreement')
   if n.startswith('$LN'):continue
   self.symbols.setdefault(n,va)
   if self.symbols[n]!=va:self.symbols[n]=None
   self.units[n]=t.split()[-1]
   if s==1 and t.startswith('f '):self.starts.add(va)
  check(all(self.base+k[2]not in self.starts for k in invalid),'nonresident metadata became a function start')
  for n in (HANDLER,FUNCINFO,DESTRUCTOR):check(self.symbols[n] is not None and self._resident(self.symbols[n])and self.units[n]=='archive.obj','actual resident archive EH identity preserved')
  check(set(x[0]for x in self.imports.values())=={'kernel32.dll'} and len(self.imports)==121,'actual true kernel32 SDK import scope')
  self.vendor_map_observation=dict(version='vendor-map-replay-v3',evidence_sha256=EVIDENCE_SHA,total_rows=len(total),unchanged_normal_rows=len(valid),non_scoring_records=sum(invalid.values()),classifications={k:sum(v for s,v in invalid.items()if types[s]==k)for k in EXPECTED},vendor_library_sha256=libs,live_exception=eh)
