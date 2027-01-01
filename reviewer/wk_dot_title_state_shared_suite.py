"""Real title controller state and original shared title/ability text paths."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_ability_text_line_probe import direct as ability
from wk_dot_title_line_skip import run as skip
from wk_dot_title_line_direct import run as direct
from wk_dot_title_state_direct import run as transition
def run(seed,n1,n2,n3,n4):
    p=load('plan');a=ability(seed,n1);b=skip(seed,n2);c=direct(seed,n3);t=transition(seed,n4)
    obs=a['observations']|b['observations']|c['observations']|t['observations']
    check(set(obs)==set(p['procedures']) and all(not x['differences'] and x['summary']['failures']==0 for x in (a,b,c,t)),
          'actual all four real title/ability roots')
    n=sum(v['cases'] for v in obs.values())
    return dict(summary=dict(roots=4,cases=n,invocations=3*n,failures=0),observations=obs,differences={},
                actual_prior_ability=a,actual_prior_skip=b,actual_mode_transition=t)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))

