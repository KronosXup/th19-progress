"""Original main-role EX parent slots and concrete child drawing; independent actual RNG and original/native code."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_maincast_reimu_wave as rw,wk_dot_maincast_marisa_wave as mw,wk_dot_maincast_retire as rt,wk_dot_maincast_reimu_status as st,wk_dot_maincast_onmyo_finish as of,wk_dot_maincast_onmyo_draw as od,wk_dot_maincast_laser_finish as lf,wk_dot_maincast_laser_draw as ld,wk_dot_maincast_aun_draw as ad
def run(seed):
 plan=load('plan');roots=set(plan['procedures']);res={};details={}
 for h,mod in [('0x53ac80',rw),('0x53cbe0',mw)]:
  if h not in roots:continue
  z=mod.evaluate(seed);v=z['results'];res[h]=obs(plan,h,z['cases'],v['R']['counts'],{m:v[m]['sha256']for m in 'RAB'},{m:v[m]['offsets']for m in 'RAB'});details[h]=z
 if {'0x53af00','0x53cea0'}&roots:
  z=rt.evaluate(seed);v=z['states']
  for h,role in [('0x53af00','Reimu'),('0x53cea0','Marisa')]:
   if h in roots:res[h]=obs(plan,h,144,v['R']['roles'][role]['counts'],{m:v[m]['sha256']for m in 'RAB'},{m:v[m]['roles'][role]['offsets']for m in 'RAB'})
  details['retirement']=z
 if '0x417000' in roots:
  z=st.evaluate(seed);v=z['results'];res['0x417000']=obs(plan,'0x417000',z['executions']//3,v['R']['counts'],{m:v[m]['sha']for m in 'RAB'},{m:v[m]['offsets']for m in 'RAB'});details['status']=z
 for h,mod in [('0x53bc20',of),('0x53bc40',od),('0x53d120',lf),('0x53d140',ld),('0x53f140',ad)]:
  if h not in roots:continue
  z=mod.evaluate(seed);res[h]=obs(plan,h,z['cases'],z['census'],z['digests'],z['offsets']);details[h]=z
 check(set(res)==roots,'actual independent registered original roots')
 n=sum(v['cases']for v in res.values())
 return dict(summary=dict(roots=len(res),cases=n,invocations=n*3,failures=0),observations=res,differences={},details=details)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
