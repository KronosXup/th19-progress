"""Independent original and actual native Sanae cast and retirement, with concrete child destruction."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_sanae_cast as c,wk_dot_roles_sanae_retire as r
def run(seed):
 plan=load('plan');a=c.evaluate(seed);b=r.evaluate(seed);x=a['modes'];y=b['states'];res={}
 res['0x418d20']=obs(plan,'0x418d20',a['cases'],dict(cast=a['cases']),{m:x[m]['sha256']for m in 'RAB'},{m:x[m]['offsets']for m in 'RAB'})
 res['0x53e330']=obs(plan,'0x53e330',b['scenarios'],y['R']['roles']['Sanae']['counts'],{m:y[m]['sha256']for m in 'RAB'},{m:y[m]['roles']['Sanae']['offsets']for m in 'RAB'})
 n=sum(z['cases']for z in res.values());check(n*3==a['executions']+b['executions'],'actual root count')
 return dict(summary=dict(roots=2,cases=n,invocations=n*3,failures=0),observations=res,differences={},cast=a,retire=b)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
