"""Run the exact historical behavioral drivers with real present functions and restored old plan."""
import sys,copy,contextlib,json,importlib,runpy
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module
from bare import check
original_load=bare.load;original_start=bare.start;original_map=inspect_module.mapped
@contextlib.contextmanager
def historical():
 formal=original_load('plan');old=copy.deepcopy(formal);old['procedures'].pop('0x537aa0')
 restored={}
 for h,e in list(old['anchors'].items()):
  if 'behavior_row'in e:
   old['procedures'][h]=e['behavior_row'];restored[h]=e['prior_linked_name'];old['anchors'].pop(h)
 for h,e in old['anchors'].items():
  if 'historical_symbol'in e:e['symbol']=e.pop('historical_symbol')
 old=json.loads(json.dumps(old,sort_keys=True))
 check(len(restored)==36 and len(old['procedures'])==153,'actual complete prior 153-row behavioral plan')
 def locator(im,plan):
  names,local=original_map(im,formal)
  if '0x537aa0'in plan['procedures']:return names,local
  real={h:(formal['anchors'][h]['symbol']if h in restored else names[h])for h in old['procedures']}
  check(all(im.symbols[name]==local[int(h,16)]for h,name in real.items()),'actual historical real member locations')
  return real,{a:b for a,b in local.items()if a!=0x537aa0}
 def old_load(k):return copy.deepcopy(old)if k=='plan'else original_load(k)
 def old_start():
  image={m:bare.Raw(m,formal)for m in 'RAB'}
  for c in image.values():c.addr.pop(0x537aa0)
  return copy.deepcopy(old),image
 changes=[]
 for mod in list(sys.modules.values()):
  if mod is None or not str(getattr(mod,'__file__','')).startswith('/judge/'):continue
  if mod is sys.modules[__name__]:continue
  for k,source,replacement in [('start',original_start,old_start),('load',original_load,old_load),('mapped',original_map,locator)]:
   if getattr(mod,k,None)is source:changes.append((mod,k,source));setattr(mod,k,replacement)
 try:yield old
 finally:
  for mod,k,source in reversed(changes):setattr(mod,k,source)
def main(seed,*args):
 import wk_gauge_rows_suite as driver
 with historical():return driver.complete(seed,*map(int,args))
def legacy_main():
 name=sys.argv[1];args=sys.argv[2:];importlib.import_module(name)
 with historical():
  prior=sys.argv;sys.argv=[name,*args]
  try:runpy.run_module(name,run_name='__main__')
  finally:sys.argv=prior
if __name__=='__main__':legacy_main()
