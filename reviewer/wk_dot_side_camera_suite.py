import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_side_camera_old_boundary import run
from wk_dot_side_camera_probe import direct
def both(seed,*params):
    a=run(seed,*params[:-1]);b=direct(seed,params[-1])
    assert set(a['observations']).isdisjoint(b['observations'])
    return dict(prior={'summary':a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(both(sys.argv[1],*map(int,sys.argv[2:]))))
