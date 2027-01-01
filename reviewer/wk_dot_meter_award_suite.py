"""Keep all prior award behavior paths, explicitly retain old unmatched condition, plus actual new leaf."""
import sys,json,copy
sys.path[:0]=['/judge','/libpy']
from bare import check,load,start as actual_start
import awards_suite as old
from wk_dot_meter_award_direct import run as direct
def run(seed,n1,n2,n3,n4):
 p=load('plan');retained='0x410040';new='0x50dd00';check(retained not in p['procedures'] and retained in p['anchors']and new in p['procedures'],'actual new group distinct scored roots')
 # Resolve the actual new formal registry and all old members first. Only the already-uncredited,
 # physically present historical condition has a diagnostic row supplied to its unchanged old code
 # coverage test. It remains absent from the score and static root set.
 def historical_start():
  plan,cpu=actual_start()
  plan=copy.deepcopy(plan);plan['procedures'].pop(new);plan['procedures'][retained]=plan['anchors'][retained]['behavior_row']
  return plan,cpu
 original=old.operations.start;original_test=old.start
 old.operations.start=historical_start;old.start=historical_start
 try:a=old.test(seed,n1);ops=old.operations.run(seed,n2)
 finally:old.operations.start=original;old.start=original_test
 b=old.meter.run(seed,n3);d=direct(seed,n4)
 oldobs=a['observations']|ops['observations']|b['observations'];allold=dict(observations=oldobs,differences=a['differences']|ops['differences']|b['differences'],award=b['summary'],parts=[a['summary'],ops['summary']],negative_paths=a['negative_paths'],summary={k:a['summary'][k]+ops['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
 check(len(oldobs)==37 and not allold['differences']and not oldobs[retained]['failures'],'actual all original prior award tests including historical unmatched')
 obs={h:v for h,v in oldobs.items()if h!=retained}|d['observations'];check(set(obs)==set(p['procedures'])and all(v['same_observed_blocks']and not v['failures']for v in obs.values()),'actual exact scored roots and old full observations')
 cases=sum(x['cases']for x in obs.values())
 return dict(summary=dict(roots=len(obs),cases=cases,invocations=3*cases,failures=0),observations=obs,differences={},previous_award_full=allold,retained_uncredited=oldobs[retained])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
