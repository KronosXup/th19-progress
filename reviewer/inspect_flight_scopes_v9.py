"""Authorized per-root orchestration; original core inspect, identity and comparator unchanged."""
import sys,json,copy,collections,time
sys.path[:0]=['/judge','/libpy']
import inspect_bounds as frozen,inspect_module
from native_identity import identify,mapped
from gate133 import Image,check,sha
from pathlib import Path
from vendor_map_flight_guard_image_v1 import FlightGuardMapImage,EVIDENCE_SHA
def inspect():
 t=time.monotonic();plans=frozen.load('flight-scopes-v9');allobs={m:frozen.load(m)for m in 'AB'}
 receipt=frozen.load('vendor-map-flight-link-v9');aggregate=frozen.load('plan')
 check(receipt['version']=='flight-guard-native-scopes-v9' and receipt['plan_sha256']==sha(Path('/accept/plan.json').read_bytes())and receipt['root_scope_sha256']==aggregate['root_scope_sha256']==sha(Path('/accept/flight-scopes-v9.json').read_bytes()) and receipt['old_scope_sha256']==aggregate['old_scope_sha256']==sha(Path('/accept/flight-old-scopes-v9.json').read_bytes()),'exact real artifact and scope registration receipt')
 check(set(aggregate['procedures'])==set(plans) and all(aggregate['procedures'][h]==p['procedures'][h] and aggregate['native_entries'][h]==p['native_entries'][h]for h,p in plans.items()),'aggregate ledger exactly union of independent scopes')
 for m in 'AB':
  FlightGuardMapImage(Path('/artifacts/trial'+m),'battle',m)
  path=Path('/artifacts/trial'+m);check(receipt['artifacts'][m]=={k:sha((path/k).read_bytes())for k in ('group.dll','group.map','group.pdb')},'real receipt artifact binding')

 check(len(plans)==19 and all(set(p['procedures'])=={h} and set(p['native_entries'])=={h}for h,p in plans.items()),'exact independent single-root plan scopes')
 ranges=sorted((int(h,16),int(p['procedures'][h]['next'],16))for h,p in plans.items())
 check(all(a<b and (i==0 or ranges[i-1][1]<=a)for i,(a,b)in enumerate(ranges)),'disjoint original intervals')
 ref=Image(Path('/reference/original.exe'));imgs={m:FlightGuardMapImage(Path('/artifacts/trial'+m),'battle',m) for m in 'AB'}
 ident={h:{m:identify(img,p,ref)for m,img in imgs.items()}for h,p in plans.items()}
 for m in 'AB':
  physical=sorted((ident[h][m][1][int(h,16)],ident[h][m][1][int(h,16)]+p['procedures'][h]['span'])for h,p in plans.items())
  check(all(a<b and (i==0 or physical[i-1][1]<=a)for i,(a,b)in enumerate(physical)),'disjoint actual linked intervals')
  check(set(allobs[m]['observed'])=={hex(ident[h][m][1][int(h,16)])for h in plans},'all independently observed roots exactly')
 old=(frozen.load,frozen.Image,inspect_module.Image,frozen.mapped,inspect_module.mapped)
 totals=collections.Counter();controls=collections.Counter();entries={};rejected={};native=0
 try:
  frozen.Image=inspect_module.Image=FlightGuardMapImage;frozen.mapped=inspect_module.mapped=mapped
  for h,p in plans.items():
   def get(key):
    if key=='plan':return p
    if key in 'AB' and len(key)==1:
     a=hex(ident[h][key][1][int(h,16)]);z=allobs[key]
     return dict(z,observed={a:z['observed'][a]})
    return old[0](key)
   frozen.load=get
   ans=frozen.inspect()
   check(set(ans['entries'])=={h},'actual original unit gate single root')
   totals.update(ans['summary']);controls.update(ans['controls']);entries.update(ans['entries']);rejected.update(ans['unmatched'])
   s=p['native_entries'][h]
   for m,img in imgs.items():
    for k,v in [('slot',(s['slot']+1)%6),('retail_type',s['retail_type']+'wrong'),('linked_type',s['linked_type']+'wrong'),('pdb_name',s['pdb_name']+'wrong'),('symbol','?missingNativeIdentity@@YAXXZ')]:
     q=copy.deepcopy(p);q['native_entries'][h][k]=v
     try:identify(img,q,ref)
     except ValueError:native+=1
     else:raise ValueError('accepted wrong native identity')
 finally:frozen.load,frozen.Image,inspect_module.Image,frozen.mapped,inspect_module.mapped=old
 check(len(entries)==len(plans) and native==190,'all original and native controls')
 return dict(summary=dict(totals),entries=entries,controls=dict(controls,native_identity=native),unmatched=rejected,elapsed=time.monotonic()-t,vendor_map_observation={m:img.vendor_map_observation for m,img in imgs.items()},scope_version='flight-scopes-v9')
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
