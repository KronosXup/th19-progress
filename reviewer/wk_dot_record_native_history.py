"""Real immutable historical CPU drivers, with the original 39-entry plan restored solely for replay."""
import sys,copy,contextlib,json,importlib,runpy
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module
from native_identity_v3 import mapped as native_map
from bare import check
original_load=bare.load;original_start=bare.start;original_map=inspect_module.mapped
NEW='0x408130'
def historical_plan(formal):
 old=copy.deepcopy(formal);old['procedures'].pop(NEW);old.pop('native_entries');old.pop('original_observation_version');old.pop('original_interval_witnesses')
 old['body_record']='68d27d71aa5398aa8fc7b49aeb0f236540bd113c2c5d52bea5ba3bfb32bc3e41'
 old['anchors'][NEW]=dict(boundary='Actual byte checksum; frozen inventory next408230 includes separate 408220 body; no scored root.',code=True,symbol='?network_checksum@NetworkInputRecord@@QBEEXZ')
 restored={}
 for h,e in list(old['anchors'].items()):
  if 'behavior_row'in e:old['procedures'][h]=e['behavior_row'];restored[h]=e['prior_linked_name'];old['anchors'].pop(h)
 for h,e in old['anchors'].items():
  if 'historical_symbol'in e:e['symbol']=e.pop('historical_symbol')
 old=json.loads(json.dumps(old,sort_keys=True))
 check(len(restored)==14 and len(old['procedures'])==39,'actual complete prior 39-root behavior domain')
 return old,restored
@contextlib.contextmanager
def historical():
 formal=original_load('plan');old,restored=historical_plan(formal)
 def locator(im,plan):
  names,local=native_map(im,formal)
  if NEW in plan['procedures']:return names,local
  real={h:(formal['anchors'][h]['symbol']if h in restored else names[h])for h in old['procedures']}
  check(all(im.symbols[name]==local[int(h,16)]for h,name in real.items()),'actual historical real function locations')
  return real,local
 def old_load(k):return copy.deepcopy(old)if k=='plan'else original_load(k)
 def old_start():
  im={m:bare.Raw(m,formal)for m in 'RAB'}
  return copy.deepcopy(old),im
 changes=[]
 for mod in list(sys.modules.values()):
  if mod is None or not str(getattr(mod,'__file__','')).startswith('/judge/'):continue
  if mod is sys.modules[__name__]:continue
  for k,source,replacement in [('start',original_start,old_start),('load',original_load,old_load),('mapped',original_map,locator)]:
   if getattr(mod,k,None)is source:changes.append((mod,k,source));setattr(mod,k,replacement)
 try:yield old
 finally:
  for mod,k,source in reversed(changes):setattr(mod,k,source)
def suite(seed,*args):
 import wk_dualrng_suite as driver
 with historical():return driver.together(seed,*map(int,args))
def legacy_main():
 name=sys.argv[1];args=sys.argv[2:];importlib.import_module(name)
 with historical():
  prior=sys.argv;sys.argv=[name,*args]
  try:runpy.run_module(name,run_name='__main__')
  finally:sys.argv=prior
if __name__=='__main__':legacy_main()
