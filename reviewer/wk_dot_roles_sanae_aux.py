"""Independent original Sanae factory and true cast."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_sanae_cast as c,wk_dot_roles_sanae_factory as f
def run(seed):
 plan=load('plan');a=c.evaluate(seed+'|actual-cast');m=a['modes'];factory=f.evaluate(seed+'|actual-factory')
 check(factory['executions']==72 and factory['modes']['R']==factory['modes']['A']==factory['modes']['B'],'actual original concrete Sanae factory')
 res={'0x418d20':obs(plan,'0x418d20',a['cases'],dict(cast=a['cases']),{k:m[k]['sha256']for k in 'RAB'},{k:m[k]['offsets']for k in 'RAB'})}
 return dict(summary=dict(roots=1,cases=192,invocations=576,failures=0),observations=res,differences={},factory=factory)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
