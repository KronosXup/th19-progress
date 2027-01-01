"""Original current owner factory and independently seeded typed remaining-time predicate."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_maincast_tsukasa_factory as f,wk_dot_maincast_tsukasa_phase as m
def run(seed):
 p=load('plan');factory=f.evaluate(seed+'|concrete-original');z=m.evaluate(seed+'|actual-phase');a=z['results']
 check(factory['executions']==72 and factory['modes']['R']==factory['modes']['A']==factory['modes']['B'],'actual full original Tsukasa factory')
 res={'0x41e540':obs(p,'0x41e540',320,a['R']['counts'],{q:a[q]['sha256']for q in 'RAB'},{q:a[q]['offsets'][2]for q in 'RAB'})}
 return dict(summary=dict(roots=1,cases=320,invocations=960,failures=0),observations=res,differences={},factory=factory,phase=z,additional_old_root_invocations=960)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
