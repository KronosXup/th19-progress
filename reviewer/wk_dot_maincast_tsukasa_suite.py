"""Actual positive remaining-time predicate with true field/phase owner and animation event boundaries."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_maincast_tsukasa_phase as x
def run(seed):
 p=load('plan');z=x.evaluate(seed);a=z['results'];check(z['root_calls']==1920 and all(v['coverage']==[134,362,11]for v in a.values()),'original actual direct phase and predicate windows')
 res={'0x41e540':obs(p,'0x41e540',320,a['R']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['offsets'][2]for m in 'RAB'})}
 return dict(summary=dict(roots=1,cases=320,invocations=960,failures=0),observations=res,differences={},phase=z,additional_old_root_invocations=960)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
