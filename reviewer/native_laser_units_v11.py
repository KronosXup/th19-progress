"""Independently qualified narrow 18-root object identity. Original direct and virtual identity mechanisms are retained."""
from pathlib import Path
import json,re
import native_identity_v3 as direct
import native_identity as virtual_original
from native_identity import rtti
from inspect_module import mapped as original_mapped
from gate133 import check,sha,Image,ORIGINAL
EVIDENCE_SHA='46ddf9dfc075f2b6e08be0b8be1e466d51f0df5af7ac87c19928aee26ad099c3'
LOCK_SHA='e84e1094339272d9616a787e327db9d6c0085c0cbd6948d6a2c8acb77808925e'
LEGACY_SHA='59cce56ed6c272b72722aa818a7a98da8ba89620de70b98f74f8dc397e619fa8'
def legacy_record():
 p=Path('/accept/laser-legacy-seven-v11.json');raw=p.read_bytes();check(sha(raw)==LEGACY_SHA,'exact independently witnessed seven old service identities');return json.loads(raw)
def legacy_mapped(img,plan):
 # Same original label inventory, source owner, real entry, section, value and alias checks. Only these seven old non-scoring source owners have an exact separately witnessed mapping.
 old=legacy_record()['roots'];names={}
 for n,a in img.symbols.items():
  m=re.match(r'^\?f_([0-9a-f]{6})@',n)
  if not m:continue
  h='0x'+m[1];check(h not in names and a is not None,'ambiguous existing label');names[h]=n
 check(set(names)==set(plan['procedures'])==set(old),'all seven previous labels declared, no missing or hidden label')
 local={}
 for h,n in names.items():
  z=old[h];a=img.symbols[n];check(z['row']==plan['procedures'][h] and z['symbol']==n and img.code(a)and a in img.starts and img.units[n]==z['unit']and img.procs[a]==[(z['pdb_name'],z['row']['pdb'])],'exact previously observed old service identity')
  local[int(h,16)]=a
 for h,d in plan['anchors'].items():
  symbol=d['symbol'];check(h not in names and img.symbols.get(symbol)is not None,'ambiguous dependency')
  a=img.symbols[symbol]+d.get('offset',0);local[int(h,16)]=a;check(img.code(a)==d['code'],'wrong target section')
  if img.code(a):check(a in img.starts,'callee outside function entry')
  if 'value_sha256'in d:check(sha(img.read(a,d['width']))==d['value_sha256'],'wrong actual data')
 check(len(set(local.values()))==len(local),'aliased symbols')
 return names,local
def identify(img,plan,ref=None):
 p=Path('/accept/laser-exact-source-record-v11.json');raw=p.read_bytes();check(sha(raw)==EVIDENCE_SHA,'only exact independently observed laser source unit record');record=json.loads(raw)
 check(len(plan['native_entries'])==1 and set(plan['procedures'])==set(plan['native_entries'])|set(legacy_record()['roots']),'only one new actual root plus seven explicitly declared old roots')
 h=next(iter(plan['native_entries']));s=plan['native_entries'][h];row=plan['procedures'][h];z=record['items'].get(h)
 check(z and z['kind']==s['kind']and z['root']==s['symbol']and plan['unit_profile']==z['profile'],'only recorded exact root source owner')
 profile=z['profile']
 if s['kind']!='virtual':
  check(s['linked_chain']==z['caller']and set(profile)=={s['symbol'],*[v['symbol']for v in s['linked_chain']]},'exact recorded real caller profile')
 else:check(set(profile)=={s['symbol']},'exact actual virtual owner')
 if ref is None:
  p=Path('/reference/original.exe');check(sha(p.read_bytes())==ORIGINAL==plan['reference'],'original identity pin');ref=Image(p)
 def named(im,record,entry=True):
  n=record['symbol'];a=im.symbols.get(n)
  check(isinstance(n,str)and n.startswith('?')and (not entry or not re.match(r'^\?f_[0-9a-f]{6}@',n)),'explicit typed decorated name; native root cannot be address label')
  check(n in profile and a is not None and im.code(a)and a in im.starts and im.units[n]==profile[n],'actual independently recorded MAP owner')
  check(im.procs.get(a)==[(record['pdb_name'],record['pdb_length'])],'exact full native PDB procedure')
  return a
 if s['kind']!='virtual':
  old=direct.named;oldmap=virtual_original.frozen_mapped
  try:
   direct.named=named;virtual_original.frozen_mapped=legacy_mapped;return direct.identify(img,plan,ref)
  finally:direct.named=old;virtual_original.frozen_mapped=oldmap
 # Original virtual identity conditions, replacing only literal battle.obj by the externally fixed exact named source object.
 check(set(s)=={'kind','symbol','pdb_name','retail_vtable','retail_type','slot','linked_vtable','linked_type'}and s['kind']=='virtual','explicit virtual proof schema')
 legacy=dict(plan,procedures={h:r for h,r in plan['procedures'].items()if h not in plan['native_entries']},native_entries={});names,local=legacy_mapped(img,legacy)
 n=s['symbol'];a=int(h,16);a1=named(img,dict(symbol=n,pdb_name=s['pdb_name'],pdb_length=row['pdb']))
 t=int(s['retail_vtable'],16);slot=s['slot'];v=img.symbols.get(s['linked_vtable'])
 check(type(slot)is int and 0<=slot<128 and v is not None and s['linked_vtable'].startswith('??_7'),'explicit true virtual slot')
 check(rtti(ref,t)==s['retail_type']==z['virtual_type'] and rtti(img,v)==s['linked_type'] and slot==z['virtual_slot'],'actual RTTI owners')
 check(t+4*slot in ref.reloc and v+4*slot in img.reloc and ref.ptr(t+4*slot)==a and img.ptr(v+4*slot)==a1,'actual original and native virtual relocation')
 check(a not in local and a1 not in local.values()and n not in names.values(),'aliased native root')
 names[h]=n;local[a]=a1
 check(set(names)==set(plan['procedures'])and len(set(local.values()))==len(local),'complete unique actual native root')
 return names,local
def mapped(img,plan):return identify(img,plan)
def lock_identity(ref,img,profile):
 p=Path('/accept/laser-shared-lock-exact-v11.json');raw=p.read_bytes();check(sha(raw)==LOCK_SHA,'exact independently witnessed shared object data identity')
 record=json.loads(raw);z=record['layouts'][profile];base=img.symbols['_curve_slot_mutexes'];sel=img.symbols['?select@CurveMutexSet@@QAEPAULock@@I@Z'];root=img.symbols['?return_sample@CurveAllocator@@QAEXPAUCurveSample@@@Z']
 check(not img.code(base) and not img.code(base+95) and img.read(base,96)==ref.read(0x62ad18,96) and sha(img.read(base,96))==z['new_array_sha'],'same original complete 96-byte shared object data')
 check(img.read(sel,32)==ref.read(0x401890,32) and sha(img.read(sel,32))==z['selector_body_sha']and img.procs[sel][0][1]==18,'actual original 48-byte selector stride')
 from gate133 import read_target
 check(root+20 in img.reloc and 0x414d30+20 in ref.reloc and ref.ptr(0x414d30+20)==0x62ad18 and img.ptr(root+20)==base and read_target(img.read(root,80),root,25,'rel32')==sel,'actual shared array pointer and selector call')
 for w in z['actual_76_relocations']:
  a=int(w['original'],16)+w['offset'];b=img.symbols[w['linked_symbol']]+w['offset'];o=w['object_offset']
  check(o in (48,92)and a in ref.reloc and b in img.reloc and ref.ptr(a)==0x62ad18+o and img.ptr(b)==base+o,'actual old original/new relocated shared subobject field')
 check(len(z['actual_76_relocations'])==76 and sum(w['previous_formal_scope']for w in z['actual_76_relocations'])==56,'complete exact witnessed field set')
 return dict(non_scoring=True,object_offsets=[0,48,92],relocation_fields=76,formal_previous=56)
