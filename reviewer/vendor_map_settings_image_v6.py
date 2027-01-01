"""Read-only identification of the exact x86 22000 inventory in the format group."""
from pathlib import Path
from collections import Counter
import json
from gate133 import check,sha
from vendor_map_image_v1 import VendorMapImage,read_evidence,rows,signature
import collections as C
EVIDENCE_SHA='f76de34f5255a3e187daab39401769474095ba5668a8ef27ae2a91a5380ed6af'
ORIGINAL_EVIDENCE_SHA='f4dd58480a40de07b44e9f21c287dbd446a3f612913b21f917059be53dd0d8e1'
UCRT='b37c09557bb7c2dc29da57f85c3dce85243d03b9e0312082a2468dcafd677956'
IMPORTS='4a9f74f3861ca91e855fbe3fec532b34ab7ca4408f716d63a7585a453767e429'
EXPECTED={'gfids-y':112}
def narrow_evidence(path,oldpath):
    raw=Path(path).read_bytes()
    check(sha(raw)==EVIDENCE_SHA,'unbound SDK observation')
    d=json.loads(raw)
    check(d['earlier_format']=='525c1ef672945324636eb6dd55526de2009daba05c4b125dd023e952be1c2ef4' and d['user32']=='f24b63f481aee97b0ad599c957dd72277b1bc44925b873dcebb2233586e37982','wrong source profile or USER32 archive')
    old,kinds,libs=read_evidence(oldpath)
    actual=dict(libs,libucrt=UCRT)
    check(d['mode']=='isolated observation only' and d['sdk']=='10.0.22000.194' and d['credit']==0 and
          d['existing_original_large_observation']==ORIGINAL_EVIDENCE_SHA and d['vendor_library_sha256']==actual,
          'wrong CRT set or predecessor')
    check(set(d['layouts'])=={'ordered','ordinary'} and d['different_coff_rows']==31 and
          len(d['different_members'])==19 and d['same_signature_count']==101,'wrong evidence scope')
    profiles=[]
    for group in d['layouts'].values():
        check(set(group)=={'A','B'},'missing witness pair')
        for mode,z in group.items():
            check(z['formal_points']==0 and z['original_gate_rejection']=='map section disagreement' and
                  z['classification_counts']==EXPECTED and z['unique_vendor_coff_symbols']==112 and
                  len(z['negative_controls_rejected'])==14,'incomplete stock evidence')
            check(len(z['actual_imports'])==110 and z['actual_imports_sha256']==IMPORTS and
                  sha(json.dumps(z['actual_imports'],separators=(',',':')).encode())==IMPORTS,'unbound Windows imports')
            bag=Counter();members=Counter();base=0x600000 if mode=='A' else 0x800000
            for a in z['classified_records']:
                r=a['row'];s=a['coff']
                k=signature(r['section'],r['name'],r['va'],r['tail'],base)
                check(a['score_eligibility']=='none' and a['kind']=='gfids-y' and
                      s['section_name']=='.gfids$y' and s['storage']=='Static' and s['name']==r['name'] and
                      s['relocations']==0 and s['value']==k[2] and 0<=s['value']<=s['bytes']-4 and
                      s['bytes']%4==0 and s['section_number']>0 and
                      {'IMAGE_SCN_CNT_INITIALIZED_DATA','IMAGE_SCN_MEM_READ'}<=set(s['flags']) and
                      not {'IMAGE_SCN_MEM_EXECUTE','IMAGE_SCN_MEM_WRITE','IMAGE_SCN_CNT_CODE'}&set(s['flags']),
                      'unexpected section, symbol, or permissions')
                if a['vendor_archive']=='libucrt':
                    check(k[3] in d['different_members'] and len(a['indices'])*4==s['bytes'] and
                          all(len(x)==4 and x[0]>=0 for x in a['indices']),'unwitnessed COFF index')
                    members[(k,a['member_sha256'],s['section_number'],tuple(map(tuple,a['indices'])))]+=1
                else:
                    check(k in old and kinds[k]==a['kind'],'unexpected non-UCRT record')
                bag[k]+=1
            check(sum(bag.values())==112 and sum((bag&old).values())==101 and
                  len(members)==sum(members.values())==31,'incorrect exact stock signatures')
            profiles.append((bag,members))
    check(all(p==profiles[0] for p in profiles),'inconsistent indexed metadata across recipes')
    bag=profiles[0][0]
    return bag,{k:'gfids-y' for k in bag},actual

class SettingsVendorMapImage(VendorMapImage):
 def __init__(self,path,unit='reference',mode='R',evidence_path=Path('/accept/vendor-map-settings-v6.json'),old_path=Path('/accept/vendor-map-v1.json')):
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
  pairs=sorted(self.imports.values());check(len(pairs)==110 and [(d,n)for d,n in pairs if d!='kernel32.dll']==[('user32.dll','MessageBoxW')] and sha(json.dumps(pairs,separators=(',',':')).encode())==IMPORTS,'actual exactly fixed original SDK KERNEL32 and one MessageBoxW import')
  self.vendor_map_observation=dict(version='vendor-map-settings-v6',evidence_sha256=EVIDENCE_SHA,total_rows=len(total),unchanged_normal_rows=len(valid),non_scoring_records=sum(invalid.values()),classifications={k:sum(v for s,v in invalid.items()if types[s]==k)for k in EXPECTED},vendor_library_sha256=libs)
