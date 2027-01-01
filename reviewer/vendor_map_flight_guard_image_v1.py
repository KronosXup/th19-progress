"""Authorized narrow original stock metadata observation, non-scoring; no broad MAP filter."""
from pathlib import Path
from collections import Counter
import json
from gate133 import check,sha
from vendor_map_image_v1 import VendorMapImage,read_evidence,rows,signature
EVIDENCE_SHA='4956a2064a62720c73550f7d3ee34c59d4cadebb60ead32e970e2e198a5724e3'
OLDV4='b81081e6aaff3aa925f630db772dcb1f39db511be9ae24f3c60f0ee676722616'
EXPECTED=Counter({(2,'__guard_fids__',0,'libcmt:guard_support.obj'):2,(2,'__guard_fids___guard_icall_checks_enforced',0,'libcmt:guard_support.obj'):1})
IMPORTS=[('kernel32.dll','IsProcessorFeaturePresent')]
def exact_guard_evidence(path,oldpath,v4path):
 raw=Path(path).read_bytes();check(sha(raw)==EVIDENCE_SHA,'unbound exact three vendor metadata observation');d=json.loads(raw)
 check(d['version']=='vendor-map-flight-guard-exact-three-v1'and d['formal_points']==0 and d['old_v4_sha256']==OLDV4,'wrong narrow metadata scope')
 old,kinds,libs=read_evidence(oldpath);raw4=Path(v4path).read_bytes();check(sha(raw4)==OLDV4,'old exact v4 evidence changed');v4=json.loads(raw4)
 check(d['stock']['libcmt.lib']==libs['libcmt']==v4['vendor_library_sha256']['libcmt']and d['stock']['libvcruntime.lib']==libs['libvcruntime'],'actual same official stock archive identities')
 check(all(old[k]>=n and kinds[k]=='gfids-y'for k,n in EXPECTED.items()),'three signatures independently old-witnessed')
 oldrows=[x for x in v4['layouts']['ordered']['A']['classified_records']if x['row']['tail']=='libcmt:guard_support.obj'and x['coff']['section_number']in (11,12,54) and x['row']['name']in ('__guard_fids__','__guard_fids___guard_icall_checks_enforced')]
 check(len(oldrows)==3 and d['old_exact_records']==oldrows and all(x['member_sha256']==d['member_sha256'] and x['score_eligibility']=='none'for x in oldrows),'exact original archive member and section identities')
 check(sorted(x['section']for x in d['coff'])==[11,12,54],'exact three COFF sections')
 for c in d['coff']:
  z=next(x['coff']for x in oldrows if x['coff']['section_number']==c['section']);check(c['name']==z['name']and c['section_name']==z['section_name']=='.gfids$y'and c['size']==z['bytes']==4 and c['value']==z['value']==0 and c['storage']==3 and z['storage']=='Static'and c['relocs']==z['relocations']==0 and int(c['flags'],16)&0xe0000020==0x40000000,'actual read-only non-executable COFF metadata')
 check(set(d['layouts'])=={'A','B','ordinary/A','ordinary/B'},'four real layouts required')
 for mode,z in d['layouts'].items():
  b=0x600000 if mode.endswith('A')else 0x800000;bag=Counter(signature(x[0],x[2],x[3],x[4],b)for x in z['bad'])
  check(bag==EXPECTED and z['paired_pdb']and len(z['negative_rejected'])==17 and not z['header_relocation_targets'] and [(x[0].lower(),x[1])for x in z['imports']]==IMPORTS and z['formal_points']==0,'exact real four-layout nonresident evidence')
 return EXPECTED,d
class FlightGuardMapImage(VendorMapImage):
 def __init__(self,path,unit='reference',mode='R',evidence_path=Path('/accept/vendor-map-flight-guard-v1.json'),oldpath=Path('/accept/vendor-map-v1.json'),v4path=Path('/accept/vendor-map-compression-v4.json')):
  self.oldpath=Path(oldpath);self.v4path=Path(v4path);super().__init__(path,unit,mode,evidence_path)
 def _identify_nonresident_metadata(self,path,evidence_path):
  allowed,d=exact_guard_evidence(evidence_path,self.oldpath,self.v4path);raw=(path/'group.dll').read_bytes();check(bytes(self.pe.__data__)==raw and self.pe.OPTIONAL_HEADER.AddressOfEntryPoint==0,'original real image and no entry')
  total=rows((path/'group.map').read_text());valid=[];invalid=Counter()
  for s,o,n,va,t in total:
   rhs=self.base+self.pe.sections[s-1].VirtualAddress+o
   if rhs==va:valid.append((s,o,n,va,t));continue
   check(0x80000000<=o<=0xffffffff and rhs-(1<<32)==va and (rhs&0xffffffff)==va,'unwitnessed signed MAP section disagreement')
   check(va==self.base and not self._resident(va),'unwitnessed nonresident location')
   k=signature(s,n,va,t,self.base);check(k in allowed,'unknown exact vendor signature');invalid[k]+=1;check(invalid[k]<=allowed[k],'extra exact vendor occurrence')
  check(invalid==allowed and len(valid) in (3657,3673),'missing exact profile or unexpected ordinary MAP inventory')
  self._original_pairing(raw,path)
  actual=set(self.procs)|set(self.imports)|{self.base+x.address for x in self.pe.DIRECTORY_ENTRY_EXPORT.symbols}
  check(self.base not in actual and all(self.ptr(a)!=self.base for a in self.reloc),'nonresident row is a real target or relocation')
  # Original positive row handling: same normal row order, aliases, owners and starts.
  self.symbols={};self.units={};self.starts=set()
  for s,o,n,va,t in valid:
   check(self.base+self.pe.sections[s-1].VirtualAddress+o==va,'map section disagreement')
   if n.startswith('$LN'):continue
   self.symbols.setdefault(n,va)
   if self.symbols[n]!=va:self.symbols[n]=None
   self.units[n]=t.split()[-1]
   if s==1 and t.startswith('f '):self.starts.add(va)
  check(self.base not in self.starts and sorted(self.imports.values())==IMPORTS,'nonresident metadata target or unexpected real import')
  self.vendor_map_observation=dict(version='vendor-map-flight-guard-exact-three-v1',evidence_sha256=EVIDENCE_SHA,normal_rows=len(valid),non_scoring_records=3,actual_imports=IMPORTS)
