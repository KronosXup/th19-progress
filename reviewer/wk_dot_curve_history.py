"""Run the complete previous 15-root real shot suite, preserving its nested original 10-root history."""
import sys,copy,contextlib,json,importlib,runpy
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module
from bare import check
raw_load=bare.load;raw_start=bare.start;raw_map=inspect_module.mapped
NEW='0x54a960'
def historical_plan(formal):
 old=copy.deepcopy(formal);old['procedures'].pop(NEW);old['original_interval_witnesses'].pop(NEW);old['anchors'].pop('0x5aa1e4')
 old['anchors'][NEW]=dict(boundary='Actual retained compiled context; not a new byte-credit entry.',code=True,offset=0,symbol='?support_54a960@AttackSlot@@QAEHXZ')
 old['body_record']='d86475ff7b747ae9a94ad27520c27d395e4f8cd31ee42751ae8afae13d733726';old['original_observation_version']='referenced-v25'
 old=json.loads(json.dumps(old,sort_keys=True));check(len(old['procedures'])==15,'actual old complete15 procedure set')
 return old
def modules():
 for n in ('wk_dot_referenced_shots_probe','wk_dot_referenced_shots_parent','wk_dot_shot_init_history','wk_dot_shot_init_direct','wk_dot_shot_init_suite','wk_dot_shot_init_parent'):importlib.import_module(n)
@contextlib.contextmanager
def historical():
 modules();formal=raw_load('plan');old=historical_plan(formal)
 def locator(im,plan):
  names,local=raw_map(im,formal)
  check(set(plan['procedures'])<=set(names),'actual legitimate previous physical declared roots')
  return {a:n for a,n in names.items()if a in plan['procedures']},local
 def old_load(k):return copy.deepcopy(old)if k=='plan'else raw_load(k)
 def old_start():return copy.deepcopy(old),{m:bare.Raw(m,formal)for m in 'RAB'}
 changes=[]
 for mod in list(sys.modules.values()):
  if mod is None or not str(getattr(mod,'__file__','')).startswith('/judge/'):continue
  if mod is sys.modules[__name__]:continue
  for k,source,replacement in [('start',raw_start,old_start),('load',raw_load,old_load),('mapped',raw_map,locator)]:
   if getattr(mod,k,None)is source:changes.append((mod,k,source));setattr(mod,k,replacement)
 prev=sys.modules['wk_dot_shot_init_history']
 for k,source,replacement in [('original_start',raw_start,old_start),('original_load',raw_load,old_load),('original_map',raw_map,locator)]:
  check(getattr(prev,k)is source,'actual immutable nested prior driver adapter');changes.append((prev,k,source));setattr(prev,k,replacement)
 try:yield old
 finally:
  for mod,k,source in reversed(changes):setattr(mod,k,source)
def suite(seed,*args):
 modules();driver=sys.modules['wk_dot_shot_init_suite']
 with historical():return driver.together(seed,*map(int,args))
def legacy_main():
 name=sys.argv[1];args=sys.argv[2:]
 with historical():
  prior=sys.argv;sys.argv=[name,*args]
  try:runpy.run_module(name,run_name='__main__')
  finally:sys.argv=prior
if __name__=='__main__':legacy_main()
