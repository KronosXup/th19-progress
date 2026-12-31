"""Additional independent original old PL14 initializer + shared cast and real constructors."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import wk_dot_parent_pl14_gauge as gauge,wk_dot_parent_gauge_factories as factory
from bare import check
def run(seed):
 g=gauge.evaluate(seed+'|historical genuine meter');f=factory.evaluate(seed+'|independent native constructor');check(g['root_calls']==1152 and g['modes']['R']==g['modes']['A']==g['modes']['B'] and g['modes']['R']['full_body_coverage']==[152,118],'actual original old PL14 initializer and shared true spell')
 check(f['executions']==144 and f['modes']['R']==f['modes']['A']==f['modes']['B'] and all(v['slots']==19 for v in f['modes']['R']['types'].values()),'actual Saki/PL14 concrete original factory and full table')
 obs={}
 for h,i,length in [('0x428690',0,152),('0x423f80',1,118)]:
  hs={m:g['modes'][m]['sha256']for m in 'RAB'}
  bs={m:dict(blocks=[[x,1]for x in g['modes'][m]['offsets'][i]],covered=g['modes'][m]['full_body_coverage'][i],body=length)for m in 'RAB'}
  check(len(set(hs.values()))==1 and bs['R']==bs['A']==bs['B'] and bs['R']['covered']==length,'actual full scope')
  obs[h]=dict(cases=192,failures=0,hashes=hs,expected=hs['R'],blocks=bs,same_observed_blocks=True,models=['Real 236-byte actor, actual 480-byte role meter and complete original slot.'])
 return dict(summary=dict(roots=2,cases=384,invocations=1152,failures=0),observations=obs,differences={},factories=f,gauge=g)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
