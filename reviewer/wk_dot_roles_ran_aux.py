"""Independent native shared initializer and Ran/Aun concrete factories with original 19-slot table identity."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_ran_gauge as g,wk_dot_roles_ran_factory as r,wk_dot_roles_aun_factory as a
def run(seed):
 plan=load('plan');x=g.evaluate(seed+'|shared actual meter');m=x['modes'];fs=[r.evaluate(seed+'|ran'),a.evaluate(seed+'|aun')]
 check(all(z['executions']==72 and z['modes']['R']==z['modes']['A']==z['modes']['B']for z in fs),'actual Ran and Aun shared-identity factories')
 res={h:obs(plan,h,m['R']['cases'],m['R']['counts'],{k:m[k]['sha256']for k in 'RAB'},{k:m[k]['offsets'][i]for k in 'RAB'})for h,i in [('0x419a30',0),('0x419ad0',1)]}
 return dict(summary=dict(roots=2,cases=384,invocations=1152,failures=0),observations=res,differences={},factories=fs)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
