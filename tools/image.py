"""Recheck MSVC images, including every registered address field. Never executes an image."""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "audit"))
from gate133 import Image, ORIGINAL, check, read_target, scan, sha  # noqa: E402
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import (X86_INS_CALL, X86_INS_MOV, X86_INS_PUSH, X86_OP_IMM,
                          X86_OP_MEM, X86_OP_REG, X86_REG_ECX)


def rtti(image, table):
    check(not image.code(table) and table - 4 in image.reloc, "vtable COL relocation")
    col = image.ptr(table - 4)
    check(not image.code(col) and col + 12 in image.reloc, "RTTI descriptor relocation")
    descriptor = image.ptr(col + 12)
    check(not image.code(descriptor), "RTTI descriptor data")
    return image.read(descriptor + 8, 128).split(b"\0")[0].decode("ascii")


def instructions(im,a,n):
    d=Cs(CS_ARCH_X86,CS_MODE_32);d.detail=True
    check(im.code(a) and im.code(a+n-1) and 0<n<=100000,'real procedure code extent')
    return list(d.disasm(im.read(a,n),a))
def call_site(im,a,n,k,target):
    check(type(k)is int and 0<=k<=n-5,'direct call offset in actual procedure')
    ins=[x for x in instructions(im,a,n)if x.address==a+k]
    check(len(ins)==1 and ins[0].id==X86_INS_CALL and ins[0].size==5 and len(ins[0].operands)==1 and ins[0].operands[0].type==X86_OP_IMM and ins[0].operands[0].imm==target,'actual direct instruction-bound call')
def store_vptr(im,a,body,off,table):
    check(a+off in im.reloc and im.ptr(a+off)==table,'actual relocated constructor vptr store')
    code=instructions(im,a,body)
    hit=[x for x in code if x.address-a+x.imm_offset==off and x.imm_size==4]
    check(len(hit)==1,'actual vptr instruction boundary');x=hit[0]
    check(x.id==X86_INS_MOV and len(x.operands)==2 and x.operands[0].type==X86_OP_MEM and x.operands[0].mem.disp==0 and not x.operands[0].mem.index and x.operands[1].type==X86_OP_IMM and x.operands[1].imm==table,'actual this-vptr initialization')
    base=x.operands[0].mem.base
    check(any(z.address<x.address and z.id==X86_INS_MOV and len(z.operands)==2 and z.operands[0].type==X86_OP_REG and z.operands[0].reg==base and z.operands[1].type==X86_OP_REG and z.operands[1].reg==X86_REG_ECX for z in code)or base==X86_REG_ECX,'actual constructor receiver')
def template_witness(ref,s):
    token=s['template_type'];w=s['retail_type_witness']
    check(isinstance(token,str)and token and token in s['symbol']and token in s['pdb_name']and s['symbol'].startswith('??$'),'actual native specialized template type')
    check(set(w)=={'instruction','address','length','sha256'}and type(w['length'])is int and 0<w['length']<=512,'explicit original type descriptor witness')
    at=int(w['instruction'],16);ptr=int(w['address'],16);raw=ref.read(ptr,w['length'])
    check(not ref.code(ptr)and raw.endswith(b"\0")and sha(raw)==w['sha256']and token.encode('ascii')in raw,'actual original typed description')
    check(at+1 in ref.reloc and ref.ptr(at+1)==ptr,'actual original type descriptor reference')
    ins=instructions(ref,at,10)
    check(len(ins)==2 and ins[0].id==X86_INS_PUSH and ins[0].size==5 and ins[0].operands[0].type==X86_OP_IMM and ins[0].operands[0].imm==ptr,'real typed allocation argument')
    q=ins[1];check(q.address==at+5 and q.id==X86_INS_CALL and q.size==5 and q.operands[0].type==X86_OP_IMM and q.operands[0].imm==int(s['retail_chain'][0]['address'],16),'actual original typed upstream direct call')


def native_owner(doc, h, symbol):
    if doc.get('build_recipe', {}).get('profile') != 'laser-native-v11':
        return 'battle.obj'
    check(doc['module'] == 'wk_dot_laser_unified_native', 'four-unit identity')
    owner = doc['unit_owners'][h][symbol]
    check(owner in ('battle.obj', 'beam_legacy.obj', 'laser_pool.obj'), 'source owner')
    return owner


def native_caller(image, record, doc, h):
    check(set(record) == {'symbol','pdb_name','pdb_length','offset'}, 'linked chain schema')
    name = record['symbol']
    check(isinstance(name,str) and name.startswith('?'), 'typed direct caller name')
    a = image.symbols.get(name)
    check(a is not None and image.code(a) and a in image.starts and image.units[name]==native_owner(doc,h,name),
          'actual typed caller MAP')
    check(image.procs.get(a) == [(record['pdb_name'],record['pdb_length'])], 'actual typed caller PDB')
    return a


def native_nonvirtual(image, original, doc, h, s, p, kind, index):
    keys = {'kind','symbol','pdb_name','pdb_length','layout_rva','retail_chain','linked_chain','layout_callers'}
    if s['kind']=='constructor':
        keys |= {'retail_vtable','retail_type','linked_vtable','linked_type','vptr_field','body_length','vptr_reference'}
    elif s['kind']=='template':
        keys |= {'template_type','retail_type_witness'}
    else:
        check(s['kind']=='direct', h+' explicit nonvirtual kind')
    check(set(s)==keys, h+' nonvirtual proof schema')
    a=int(h,16)
    rr=s['retail_chain']; ll=s['linked_chain']
    check(isinstance(rr,list) and isinstance(ll,list) and 1<=len(rr)<=8 and 1<=len(ll)<=8,
          h+' explicit real caller chains')
    ra=[]; la=[]
    for row in rr:
        check(set(row)=={'address','length','offset'} and type(row['length']) is int
              and type(row['offset']) is int and 0<=row['offset']<=row['length']-5,
              h+' retail chain schema')
        ra.append(int(row['address'],16))
    for row in ll:
        la.append(native_caller(image,row,doc,h))
    check(len(set(ra+[a]))==len(ra)+1 and len(set(la+[p]))==len(la)+1, h+' no repeated caller identity')
    links=s['layout_callers']
    check(set(links)=={'primary','ordinary'} and len(links[kind])==2
          and links[kind][index]==[hex(x-image.base)for x in la], h+' verified actual caller layout')
    for i,row in enumerate(ll):
        call_site(image,la[i],row['pdb_length'],row['offset'],(la+[p])[i+1])
    if original is not None:
        for i,row in enumerate(rr):
            call_site(original,ra[i],row['length'],row['offset'],(ra+[a])[i+1])
    if s['kind']=='constructor':
        off=s['vptr_field']; body=s['body_length']; t=int(s['retail_vtable'],16)
        q=image.symbols.get(s['linked_vtable'])
        check(s['symbol'].startswith('??0') and s['linked_vtable'].startswith('??_7')
              and q is not None and rtti(image,q)==s['linked_type'], h+' actual constructor type')
        check(type(body)is int and type(off)is int and 0<=off<=body-4
              and s['vptr_reference']==[off,'abs32',s['retail_vtable']], h+' exact constructor vptr field')
        if h in doc['entries']:
            e=doc['entries'][h]
            check(body==e['body'] and s['vptr_reference'] in [f[:3]for f in e['fields']],
                  h+' constructor operand belongs to credited original interval')
        store_vptr(image,p,body,off,q)
        if original is not None:
            check(rtti(original,t)==s['retail_type'],h+' actual original constructor RTTI')
            store_vptr(original,a,body,off,t)
    elif s['kind']=='template':
        token=s['template_type']; w=s['retail_type_witness']
        check(isinstance(token,str) and token and token in s['symbol'] and token in s['pdb_name']
              and s['symbol'].startswith('??$'),h+' actual template identity')
        check(set(w)=={'instruction','address','length','sha256'} and type(w['length'])is int
              and 0<w['length']<=512 and re.fullmatch(r'[0-9a-f]{64}',w['sha256']),
              h+' original descriptor location and fingerprint')
        if original is not None:
            template_witness(original,s)


def native_identity(image, original, doc, kind, index):
    """Verify explicitly named native procedures, typed slots and real native call chains."""
    specs = doc.get("native_entries", {})
    credited = doc["entries"]
    seen = {image.symbols.get(e["symbol"]) for h, e in credited.items() if h not in specs}
    for h, s in specs.items():
        if s['kind']=='virtual':
            check(set(s) == {"kind", "symbol", "pdb_name", "pdb_length", "retail_vtable",
                             "retail_type", "slot", "linked_vtable", "linked_type", "layout_rva"},
                  h + " native schema")
        name = s["symbol"]
        check(isinstance(name, str) and name.startswith("?") and not re.match(r"^\?f_[0-9a-f]{6}@", name),
              h + " decorated symbol")
        p = image.symbols.get(name)
        check(p is not None and image.code(p) and p in image.starts
              and image.units[name] == native_owner(doc,h,name) and p not in seen, h + " unique native procedure")
        check(image.procs.get(p) == [(s["pdb_name"], s["pdb_length"])], h + " full typed PDB procedure")
        layouts = s["layout_rva"][kind]
        check(len(layouts) == 2 and layouts[0] != layouts[1]
              and p - image.base == int(layouts[index], 16), h + " native layout")
        if s['kind']=='virtual':
            q = image.symbols.get(s["linked_vtable"])
            slot = s["slot"]
            check(type(slot) is int and 0 <= slot < 128 and q is not None
                  and s["linked_vtable"].startswith("??_7") and rtti(image, q) == s["linked_type"],
                  h + " actual linked RTTI owner")
            check(q + 4 * slot in image.reloc and image.ptr(q + 4 * slot) == p, h + " direct native virtual slot")
            if original is not None:
                t = int(s["retail_vtable"], 16)
                check(rtti(original, t) == s["retail_type"] and t + 4 * slot in original.reloc
                      and original.ptr(t + 4 * slot) == int(h, 16), h + " direct original virtual slot")
        elif s['kind'] == 'array_callback':
            check(original is not None, 'array callback verification requires --original')
            check(doc['module'] == 'wk_dot_replay_native' and h == '0x430280', 'callback scope')
            sys.path.insert(0, str(ROOT / "reviewer"))
            try:
                from native_identity_replay_v4 import array_identity
            finally:
                sys.path.remove(str(ROOT / "reviewer"))
            row = credited[h]
            proof = {k:v for k,v in s.items() if k not in ('layout_rva','pdb_length')}
            plan = {'procedures':{h:{'length':row['body'], 'pdb':row['pdb_length'], 'span':row['span']}}}
            check(p == array_identity(image, plan, original, h, proof), 'array callback target')
        else:
            native_nonvirtual(image, original, doc, h, s, p, kind, index)
        if h in credited:
            entry = credited[h]
            check(entry["symbol"] == name and entry["pdb_length"] == s["pdb_length"],
                  h + " credited native identity")
        seen.add(p)


def compare(image, original, doc, kind, index):
    """Use independent MAP/PDB information and verify both directions of each reference."""
    native_identity(image, original, doc, kind, index)
    hits = 0
    for h, entry in doc["entries"].items():
        if kind not in entry:
            continue
        item = entry[kind][index]
        start = int(h, 16)
        size = entry["span"]
        p = image.symbols.get(entry["symbol"])
        check(p in image.starts and p - image.base == int(item["rva"], 16), h + " MAP")
        check(min(q for q in image.starts if q > p) - p == size, h + " next entry")
        check([v[1] for v in image.procs[p]] == [entry["pdb_length"]], h + " PDB")
        linked = image.read(p, size)
        layout = {"length": entry["body"], "span": size,
                  "fields": [t[:3] for t in entry["fields"]]}
        scan(image, p, layout)
        if original is not None:
            scan(original, start, layout)
        buf = bytearray(linked)
        covered = set()
        for off, category, target, label, delta in entry["fields"]:
            region = set(range(off, off + 4))
            check(not covered & region and 0 <= off <= size - 4, h + " overlap")
            covered.update(region)
            linked_target = image.symbols.get(label)
            check(linked_target is not None, h + " unresolved " + label)
            check(read_target(linked, p, off, category) == linked_target + delta,
                  h + " symbol at +" + str(off))
            check((p + off in image.reloc) == (category == "abs32"), h + " relocation")
            value = int(target, 16)
            if category == "rel32":
                value -= start + off + 4
            else:
                check(category == "abs32", h + " field kind")
            struct.pack_into("<I", buf, off, value & 0xffffffff)
        check({q - p for q in image.reloc if p <= q < p + size} ==
              {off for off, k, *_ in entry["fields"] if k == "abs32"}, h + " relocations")
        check(sha(linked) == item["digest"], h + " candidate bytes")
        check(sha(buf) == entry["sha256"], h + " interval")
        check(sha(buf[:entry["body"]]) == entry["body_sha256"], h + " body")
        check((linked == buf) == item["raw"], h + " raw status")
        if original is not None:
            check(buf == original.read(start, size), h + " original bytes")
        hits += 1
    check(hits > 0, "empty comparison")
    return hits


def stock_image(folder, mode, profile):
    """Only exact, nonresident MAP records from the independently observed group may be omitted."""
    sys.path.insert(0, str(ROOT / "reviewer"))
    try:
        from vendor_map_image_v1 import VendorMapImage, rows, signature, HANDLER, FUNCINFO, DESTRUCTOR
        if profile["profile"] == "vendor-stock-v5":
            from vendor_map_replay_image_v3 import ReplayVendorMapImage
    finally:
        sys.path.pop(0)

    def digest(values):
        return sha(json.dumps(sorted(values), ensure_ascii=True, separators=(",", ":")).encode("ascii"))

    class ObservedImage(VendorMapImage):
        def _identify_nonresident_metadata(self, path, evidence_path):
            raw = (path / "group.dll").read_bytes()
            check(bytes(self.pe.__data__) == raw and not self.pe.OPTIONAL_HEADER.AddressOfEntryPoint,
                  "inconsistent test image")
            positive = []
            rejected = []
            for section, offset, name, address, tail in rows((path / "group.map").read_text()):
                rhs = self.base + self.pe.sections[section - 1].VirtualAddress + offset
                if rhs == address:
                    positive.append((section, offset, name, address, tail))
                    continue
                check(0x80000000 <= offset <= 0xffffffff and rhs - (1 << 32) == address and
                      rhs & 0xffffffff == address, "unrecognized section offset")
                check(address in (self.base, self.base + 4) and not self._resident(address),
                      "unexpected resident record")
                rejected.append(signature(section, name, address, tail, self.base))
            check(len(rejected) == profile["header_records"] and
                  digest(rejected) == profile["header_sha256"], "unexpected MAP metadata inventory")
            check(len(self.imports) == profile["imports"] and
                  digest(self.imports.values()) == profile["imports_sha256"], "import inventory")
            if profile["profile"] == "vendor-stock-v9":
                check(len(rejected) == 3 and len(positive) in (3657, 3673)
                      and all(x[2] == 0 for x in rejected)
                      and all(self.ptr(a) != self.base for a in self.reloc), "flight metadata scope")
            dump = self._original_pairing(raw, path)
            claimed = set(self.procs) | set(self.imports)
            claimed.update(self.base + x.address for x in self.pe.DIRECTORY_ENTRY_EXPORT.symbols)
            check(not any(self.base + x[2] in claimed for x in rejected), "actual code or import/export")
            if profile["exception_pair"]:
                if profile["profile"] == "vendor-stock-v5":
                    ReplayVendorMapImage._live_exception(self, positive, dump)
                else:
                    self._live_exception(positive, dump)
            self.symbols, self.units, self.starts = {}, {}, set()
            for section, offset, name, address, tail in positive:
                check(self.base + self.pe.sections[section - 1].VirtualAddress + offset == address,
                      "MAP address")
                if name.startswith("$LN"):
                    continue
                self.symbols.setdefault(name, address)
                if self.symbols[name] != address:
                    self.symbols[name] = None
                self.units[name] = tail.split()[-1]
                if section == 1 and tail.startswith("f "):
                    self.starts.add(address)
            check(not any(self.base + x[2] in self.starts for x in rejected), "entry metadata")
            if profile["exception_pair"]:
                owner = "archive.obj" if profile["profile"] == "vendor-stock-v5" else "battle.obj"
                for name in (HANDLER, FUNCINFO, DESTRUCTOR):
                    check(self.symbols[name] is not None and self._resident(self.symbols[name]) and
                          self.units[name] == owner, "live exception owner")
            self.vendor_map_observation = profile

    img = ObservedImage(folder, "trial", mode)
    check(img.vendor_map_observation == profile, "missing expected metadata")
    return img


def run(group, builds, kind, original=None):
    doc = json.loads((ROOT / "proof" / (group + ".json")).read_bytes())
    counts = []
    for i, mode in enumerate("AB"):
        image = (stock_image(builds / mode, mode, doc["stock"]) if "stock" in doc
                 else Image(builds / mode, "trial", mode))
        counts.append(compare(image, original, doc, kind, i))
    check(counts[0] == counts[1], "different layout counts")
    return counts[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=sorted(t.stem for t in (ROOT / "proof").glob("*.json")))
    p.add_argument("builds", type=Path, help="parent folder of A and B")
    p.add_argument("--kind", choices=("ordinary", "primary"), default="ordinary")
    p.add_argument("--original", type=Path)
    a = p.parse_args()
    n = run(a.group, a.builds, a.kind, Image(a.original) if a.original else None)
    print(a.group, a.kind, n, "credited intervals checked in both layouts",
          "against original" if a.original else "against reference hashes")


if __name__ == "__main__":
    main()
