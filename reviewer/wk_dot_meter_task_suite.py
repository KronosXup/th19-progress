"""Actual original role meter registration, true task ownership and actual graphics overlay dispatch."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_parent_eight_suite import obs
import wk_dot_meter_task_lifetime as life
import wk_dot_meter_overlay as draw
def run(seed):
 p=load('plan');l=life.evaluate(seed);d=draw.evaluate(seed);a=l['modes'];b=d['results'];check(l['cases']==76 and l['executions']==228 and d['cases']==192 and d['executions']==576 and not any(v['failures']for v in a.values()),'actual normal 19-role factory and overlay case counts')
 check(a['R']==a['A']==a['B'],'actual full factory/registration, pause and cleanup observations')
 res={'0x412180':obs(p,'0x412180',76,a['R']['counts'],{m:(a[m]['sha256'],a[m]['flag_sha'])for m in 'RAB'},{m:a[m]['coverage']for m in 'RAB'}),'0x50dd30':obs(p,'0x50dd30',192,b['R']['counts'],{m:b[m]['sha256']for m in 'RAB'},{m:b[m]['covered']['0x50dd30']for m in 'RAB'})}
 return dict(summary=dict(roots=2,cases=268,invocations=804,failures=0),observations=res,differences={},native_lifecycle=l,registered_overlay=d)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
