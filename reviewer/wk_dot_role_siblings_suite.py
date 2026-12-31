import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_player_collision_suite as old
from wk_dot_player_collision_probe import direct as collision,GOALS
from wk_dot_role_siblings_probe import direct
def together(seed,*params):
    # The historical selection was the original two registered roots.
    # Preserve old tests and their exact input/observations after adding their
    # previously uncredited peer. The existing uncredited peer auxiliary is
    # also replayed unchanged by the original compound driver.
    saved=old.direct
    old.direct=lambda seed,n:collision(seed,n,selection={GOALS[1],GOALS[2]})
    try:a=old.together(seed,*params[:-1])
    finally:old.direct=saved
    b=direct(seed,params[-1])
    assert not a['observations'].keys()&b['observations'].keys()
    return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
