"""Strict opt-in native C++ entry identity; the existing address-label gate remains unchanged.
A real typed PDB procedure and direct RTTI vtable relocation are jointly required.
No matching by bytes, ordinal, subtype guess, address arithmetic, exports or wrappers.
"""
import sys,re
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,check,sha,ORIGINAL
from inspect_module import mapped as frozen_mapped
def rtti(im,table):
    check(not im.code(table) and table-4 in im.reloc,'vtable COL relocation')
    c=im.ptr(table-4);check(not im.code(c) and c+12 in im.reloc,'RTTI type descriptor relocation')
    t=im.ptr(c+12);check(not im.code(t),'RTTI descriptor data')
    return im.read(t+8,128).split(b'\0')[0].decode('ascii')
def identify(img,plan,ref=None):
    roots=plan['procedures'];spec=plan.get('native_entries',{})
    if not spec:return frozen_mapped(img,plan)
    check(isinstance(spec,dict)and spec.keys()<=roots.keys()and spec,'explicit native roots only')
    legacy=dict(plan,procedures={h:r for h,r in roots.items()if h not in spec})
    names,local=frozen_mapped(img,legacy)
    if ref is None:
        path=Path('/reference/original.exe')
        check(sha(path.read_bytes())==ORIGINAL==plan['reference'],'original identity pin')
        ref=Image(path)
    for h,s in spec.items():
        check(set(s)=={'kind','symbol','pdb_name','retail_vtable','retail_type','slot','linked_vtable','linked_type'}and s['kind']=='virtual','explicit virtual proof schema')
        n=s['symbol'];a=int(h,16);p=img.symbols.get(n)
        check(isinstance(n,str)and n.startswith('?')and not re.match(r'^\?f_[0-9a-f]{6}@',n),'native decorated symbol')
        check(p is not None and img.code(p)and p in img.starts and img.units[n]=='battle.obj','native procedure identity')
        check(img.procs.get(p)==[(s['pdb_name'],roots[h]['pdb'])],'exact full native PDB procedure')
        t=int(s['retail_vtable'],16);slot=s['slot'];q=img.symbols.get(s['linked_vtable'])
        check(isinstance(slot,int)and 0<=slot<128 and q is not None,'explicit virtual slot')
        check(s['linked_vtable'].startswith('??_7')and rtti(ref,t)==s['retail_type']and rtti(img,q)==s['linked_type'],'actual RTTI owners')
        check(t+4*slot in ref.reloc and q+4*slot in img.reloc and ref.ptr(t+4*slot)==a and img.ptr(q+4*slot)==p,'direct original and native virtual slot')
        check(a not in local and p not in local.values()and n not in names.values(),'aliased native root')
        names[h]=n;local[a]=p
    check(set(names)==set(roots)and len(set(local.values()))==len(local),'complete unique typed entry set')
    return names,local
def mapped(img,plan):return identify(img,plan)
