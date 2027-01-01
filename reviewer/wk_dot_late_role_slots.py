"""Actual independent native child callback slots and actual Zanmu meter entries."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_parent_eight_suite import obs
import wk_dot_maincast_onmyo_finish as of,wk_dot_maincast_onmyo_draw as od,wk_dot_maincast_laser_finish as lf,wk_dot_maincast_laser_draw as ld,wk_dot_maincast_aun_draw as ad,wk_dot_maincast_zanmu_meter as zm
def run(seed):
 p=load('plan');roots=set(p['procedures']);res={};details={}
 for h,x in [('0x53bc20',of),('0x53bc40',od),('0x53d120',lf),('0x53d140',ld),('0x53f140',ad)]:
  if h in roots:
   z=x.evaluate(seed);res[h]=obs(p,h,z['cases'],z['census'],z['digests'],z['offsets']);details[h]=z
 if roots&{'0x42e580','0x42e620'}:
  z=zm.evaluate(seed);a=z['modes'];details['zanmu']=z
  for h,j in [('0x42e580',0),('0x42e620',1)]:
   if h in roots:res[h]=obs(p,h,a['R']['cases'],a['R']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['offsets'][j]for m in 'RAB'})
 check(set(res)==roots,'actual independent real role root set')
 n=sum(v['cases']for v in res.values());return dict(summary=dict(roots=len(res),cases=n,invocations=n*3,failures=0),observations=res,differences={},details=details)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
