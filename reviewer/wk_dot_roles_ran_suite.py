"""Independent original and real native Ran parents. Full 84-byte requests and genuine RNG; no GPU/audio."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_ran_wave as w,wk_dot_roles_ran_gauge as g
def run(seed):
 plan=load('plan');res={};a=g.evaluate(seed);b=w.evaluate(seed);x=a['modes'];y=b['results']
 for h,j in [('0x419a30',0),('0x419ad0',1)]:
  res[h]=obs(plan,h,x['R']['cases'],x['R']['counts'],{m:x[m]['sha256']for m in 'RAB'},{m:x[m]['offsets'][j]for m in 'RAB'})
 res['0x419c00']=obs(plan,'0x419c00',b['cases'],y['R']['counts'],{m:y[m]['sha256']for m in 'RAB'},{m:y[m]['offsets']for m in 'RAB'})
 n=sum(z['cases']for z in res.values());check(n*3==a['root_calls']+b['executions'],'actual root count')
 return dict(summary=dict(roots=3,cases=n,invocations=n*3,failures=0),observations=res,differences={},meter=a,wave=b)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
