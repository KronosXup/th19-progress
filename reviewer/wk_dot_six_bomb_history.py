import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from bare import *
import wk_dot_six_bomb_prior as before,wk_dot_six_bomb_old_stops as stops,wk_dot_six_bomb_old_start as marisa,wk_dot_six_bomb_old_deletes as deletes
def test(seed,pseed,stseed,marseed,dseed,a,b,c,ns,nm,nd):
 parts=[before.test(pseed,a,b,c),stops.direct(stseed,ns),marisa.test(marseed,nm),deletes.test(dseed,nd)]
 obs={};diff={};summary={k:0 for k in ('roots','cases','invocations','failures')}
 for w in parts:
  check(not set(obs)&set(w['observations']),'no repeated existing historical root')
  obs.update(w['observations']);diff.update(w['differences'])
  for k in summary:summary[k]+=w['summary'][k]
 return dict(summary=summary,observations=obs,differences=diff,historical_seeds=[pseed,stseed,marseed,dseed])
if __name__=='__main__':print(json.dumps(test(*sys.argv[1:6],*(int(x)for x in sys.argv[6:]))))
