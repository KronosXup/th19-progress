import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
import wk_dot_bomb_cohort_twin as twin,wk_dot_bomb_cohort_starts as starts,wk_dot_bomb_cohort_old_stops as stops
from bare import *
twin.ROLES=(twin.REI,twin.SEI);starts.ROLES=(starts.SANAE,)
def test(seed,st,twinseed,stopseed,nb,ns):
 parts=[starts.direct(st,nb,prior=True),twin.direct(twinseed,nb),stops.direct(stopseed,ns)]
 obs={};diff={};summary={k:0 for k in ('roots','cases','invocations','failures')}
 for w in parts:
  obs.update(w['observations']);diff.update(w['differences'])
  for k in summary:summary[k]+=w['summary'][k]
 return dict(summary=summary,observations=obs,differences=diff,historical_seeds=[st,twinseed,stopseed])
if __name__=='__main__':print(json.dumps(test(*sys.argv[1:5],int(sys.argv[5]),int(sys.argv[6]))))
