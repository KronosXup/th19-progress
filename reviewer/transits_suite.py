"""The whole prior numerical program group plus the original interpolation helper
and the newly joined consumers, with no duplicated entry counts."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import transits_bloom,transits_probe,transits_curve
def run(seed,n,timer,activation,transfers):
    groups=[transits_bloom.run(seed,n,timer,activation),transits_curve.run(seed,transfers),transits_probe.run(seed,transfers)]
    check([len(t['observations'])for t in groups]==[146,1,11],'earlier coverage')
    obs={h:v for q in groups for h,v in q['observations'].items()}
    errors={h:v for q in groups for h,v in q['differences'].items()}
    check(len(obs)==158 and set(obs)==set(load('plan')['procedures']),'scope')
    total={k:sum(v['summary'][k]for v in groups)for k in ('roots','cases','invocations','failures')}
    check(total['invocations']==3*total['cases']and total['cases']==sum(q['cases']for q in obs.values()),'incomplete calls')
    return dict(summary=total,observations=obs,differences=errors,groups=[{k:v for k,v in q.items()if k not in ('observations','differences')}for q in groups])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
