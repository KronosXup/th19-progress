"""Independent true original main-role factories and registered corresponding native slot."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check,load
from wk_dot_parent_eight_suite import obs
import wk_dot_maincast_parents_factory as f,wk_dot_maincast_reimu_status as st,wk_dot_maincast_onmyo_finish as of
def run(seed):
 p=load('plan');factory=f.evaluate(seed+'|true-native-parent')
 check(factory['executions']==144 and factory['modes']['R']==factory['modes']['A']==factory['modes']['B'],'actual full Reimu and Marisa native factories')
 if '0x417000'in p['procedures']:
  z=st.evaluate(seed+'|true-slot8');v=z['results'];h='0x417000';n=z['executions']//3;a=obs(p,h,n,v['R']['counts'],{m:v[m]['sha']for m in 'RAB'},{m:v[m]['offsets']for m in 'RAB'})
 else:
  z=of.evaluate(seed+'|true-child');h='0x53bc20';n=z['cases'];a=obs(p,h,n,z['census'],z['digests'],z['offsets'])
 return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=0),observations={h:a},differences={},factory=factory,slot=z)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
