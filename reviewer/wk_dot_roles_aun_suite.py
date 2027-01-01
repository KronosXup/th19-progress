"""Independent original and actual native Aun target, cast, wave, parent retire, child submission."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_parent_eight_suite import obs
import wk_dot_roles_aun_phase as p,wk_dot_roles_aun_wave as w,wk_dot_roles_aun_retire as r,wk_dot_roles_aun_finish as f
def run(seed):
 plan=load('plan');a=p.evaluate(seed);b=w.evaluate(seed);c=r.evaluate(seed);d=f.evaluate(seed);x=a['modes'];y=b['results'];z=c['states'];res={}
 for h,j in [('0x41a920',0),('0x41a9b0',1)]:
  res[h]=obs(plan,h,x['R']['cases'],dict(phase=x['R']['cases']),{m:x[m]['sha256']for m in 'RAB'},{m:x[m]['offsets'][j]for m in 'RAB'})
 res['0x53eb60']=obs(plan,'0x53eb60',b['cases'],y['R']['counts'],{m:y[m]['sha256']for m in 'RAB'},{m:y[m]['offsets']for m in 'RAB'})
 res['0x53ee50']=obs(plan,'0x53ee50',c['scenarios'],z['R']['roles']['Aun']['counts'],{m:z[m]['sha256']for m in 'RAB'},{m:z[m]['roles']['Aun']['offsets']for m in 'RAB'})
 res['0x53f120']=obs(plan,'0x53f120',d['cases'],d['census'],d['digests'],d['offsets'])
 n=sum(v['cases']for v in res.values());check(n*3==a['executions']+b['executions']+c['executions']+3*d['cases'],'actual root count')
 return dict(summary=dict(roots=5,cases=n,invocations=n*3,failures=0),observations=res,differences={},phase=a,wave=b,retire=c,finish=d)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
