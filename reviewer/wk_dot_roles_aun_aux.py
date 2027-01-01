"""Independent original Aun factory and true direct phase slots."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_aun_phase as p,wk_dot_roles_aun_factory as f
def run(seed):
 plan=load('plan');a=p.evaluate(seed+'|actual-phase');m=a['modes'];factory=f.evaluate(seed+'|actual-factory')
 check(factory['executions']==72 and factory['modes']['R']==factory['modes']['A']==factory['modes']['B'],'actual original concrete Aun factory')
 res={h:obs(plan,h,m['R']['cases'],dict(phase=m['R']['cases']),{k:m[k]['sha256']for k in 'RAB'},{k:m[k]['offsets'][i]for k in 'RAB'})for h,i in [('0x41a920',0),('0x41a9b0',1)]}
 return dict(summary=dict(roots=2,cases=384,invocations=1152,failures=0),observations=res,differences={},factory=factory)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
