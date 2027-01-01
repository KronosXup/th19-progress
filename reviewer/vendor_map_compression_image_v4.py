"""Exact narrow vendor MAP reading only. Old reader and byte predicates remain immutable."""
from pathlib import Path
import collections as C,json
from gate133 import check,sha
from vendor_map_image_v1 import VendorMapImage,read_evidence,rows,signature
EVIDENCE_SHA='b81081e6aaff3aa925f630db772dcb1f39db511be9ae24f3c60f0ee676722616'
ORIGINAL_EVIDENCE_SHA='f4dd58480a40de07b44e9f21c287dbd446a3f612913b21f917059be53dd0d8e1'
EXPECTED={'gfids-y':78,'gfids-x':24}
def narrow_evidence(path,oldpath):
 raw=Path(path).read_bytes();check(sha(raw)==EVIDENCE_SHA,'wrong independently witnessed narrow metadata')
 old,kind,libs=read_evidence(oldpath);d=json.loads(raw)
 check(d['mode']=='isolated non-scoring observation only' and d['existing_original_large_observation']==ORIGINAL_EVIDENCE_SHA and d['vendor_library_sha256']==libs,'same original vendor libraries and original wide observation')
 bags=[]
 for label,x in d['layouts'].items():
  check(set(x)=={'A','B'},'exact actual layout pair')
  for m,z in x.items():
   check(z['formal_points']==0 and z['original_gate_rejection']=='map section disagreement' and z['classification_counts']==EXPECTED and z['unique_vendor_coff_symbols']==102 and len(z['negative_controls_rejected'])==14,'exact narrow observed COFF and negative control inventory')
   check(len(z['actual_imports'])==96 and sha(json.dumps(z['actual_imports'],separators=(',',':')).encode())==z['actual_imports_sha256']=='f9b5a008b480c597f246416820088379c16c9ddc675566c41cae2ea0b8a009bc','exact independently recorded import inventory');base=0x600000 if m=='A'else 0x800000;bag=C.Counter()
   for a in z['classified_records']:
    r=a['row'];k=signature(r['section'],r['name'],r['va'],r['tail'],base)
    check(a['score_eligibility']=='none'and a['kind'] in EXPECTED and k in old and kind[k]==a['kind'],'only exact already witnessed signatures, no EH data excluded')
    bag[k]+=1
   check(sum(bag.values())==102 and not(bag-old) and sum((old-bag).values())==15,'fixed exact subset, no addition or omission')
   bags.append(bag)
 check(set(d['layouts'])=={'ordered','ordinary'}and all(x==bags[0]for x in bags),'all four actual independently compiled signatures equal')
 return bags[0],kind,libs
class CompressionVendorMapImage(VendorMapImage):
 def __init__(self,path,unit='reference',mode='R',evidence_path=Path('/accept/vendor-map-compression-v4.json'),old_path=Path('/accept/vendor-map-v1.json')):
  self.old_evidence=Path(old_path)
  super().__init__(path,unit,mode,evidence_path)
 def _identify_nonresident_metadata(self,path,evidence_path):
  allowed,types,libs=narrow_evidence(evidence_path,self.old_evidence)
  raw=(path/'group.dll').read_bytes();check(bytes(self.pe.__data__)==raw,'unchanged linked PE')
  check(self.pe.OPTIONAL_HEADER.AddressOfEntryPoint==0,'unexpected program entry')
  total=rows((path/'group.map').read_text());valid=[];invalid=C.Counter()
  for s,o,n,va,t in total:
   rhs=self.base+self.pe.sections[s-1].VirtualAddress+o
   if rhs==va:valid.append((s,o,n,va,t));continue
   check(0x80000000<=o<=0xffffffff and rhs-(1<<32)==va and (rhs&0xffffffff)==va,'unwitnessed signed MAP section disagreement')
   check(va in (self.base,self.base+4) and not self._resident(va),'unwitnessed nonresident location')
   k=signature(s,n,va,t,self.base);check(k in allowed,'unwitnessed narrow vendor MAP record');invalid[k]+=1
   check(invalid[k]<=allowed[k],'extra observed narrow vendor row')
  check(invalid==allowed,'missing exact narrow vendor occurrence')
  self._original_pairing(raw,path)
  actual_targets=set(self.procs)|set(self.imports)|{self.base+x.address for x in self.pe.DIRECTORY_ENTRY_EXPORT.symbols}
  check(all(self.base+k[2]not in actual_targets for k in invalid),'nonresident metadata not actual function or import/export')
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
  pairs=sorted(self.imports.values());check(len(pairs)==96 and set(d for d,n in pairs)=={'kernel32.dll'} and sha(json.dumps(pairs,separators=(',',':')).encode())=='f9b5a008b480c597f246416820088379c16c9ddc675566c41cae2ea0b8a009bc','actual exactly fixed original SDK kernel32 import inventory only')
  self.vendor_map_observation=dict(version='vendor-map-compression-v4',evidence_sha256=EVIDENCE_SHA,total_rows=len(total),unchanged_normal_rows=len(valid),non_scoring_records=sum(invalid.values()),classifications={k:sum(v for s,v in invalid.items()if types[s]==k)for k in EXPECTED},vendor_library_sha256=libs)
