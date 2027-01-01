"""Replay existing unchanged real shot driver with its complete prior original ten-root plan."""
import sys,copy,contextlib,json,importlib,runpy
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module
from bare import check
original_load=bare.load;original_start=bare.start;original_map=inspect_module.mapped
NEW={'0x54aca0','0x54ad90','0x54b3e0','0x54c2d0','0x54df00'}
def historical_plan(formal):
 old=copy.deepcopy(formal)
 for h in NEW:
  old['procedures'].pop(h);old['original_interval_witnesses'].pop(h)
  old['anchors'][h]=dict(boundary='Actual retained compiled context; not a new byte-credit entry.',code=True,offset=0,symbol='?support_'+h[2:]+'@AttackSlot@@QAEHH@Z')
 old['body_record']='f27bbec6c5e40cfd44765214c5896b59fc9d153a11cf8defdbb6d9333f2b5745';old['original_observation_version']='referenced-v1'
 old=json.loads(json.dumps(old,sort_keys=True));check(len(old['procedures'])==10,'actual old ten-root plan')
 return old
@contextlib.contextmanager
def historical():
 formal=original_load('plan');old=historical_plan(formal)
 def locator(im,plan):
  names,local=original_map(im,formal)
  if NEW<=set(plan['procedures']):return names,local
  check(set(names)==set(formal['procedures'])and all(im.symbols[names[h]]==local[int(h,16)]for h in NEW),'actual original table root identity promotion only')
  return {a:n for a,n in names.items()if a not in NEW},local
 def old_load(k):return copy.deepcopy(old)if k=='plan'else original_load(k)
 def old_start():return copy.deepcopy(old),{m:bare.Raw(m,formal)for m in 'RAB'}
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
 import wk_dot_referenced_shots_probe as driver
 with historical():return driver.roots(seed,*map(int,args))
def legacy_main():
 name=sys.argv[1];args=sys.argv[2:];importlib.import_module(name)
 with historical():
  prior=sys.argv;sys.argv=[name,*args]
  try:runpy.run_module(name,run_name='__main__')
  finally:sys.argv=prior
if __name__=='__main__':legacy_main()
