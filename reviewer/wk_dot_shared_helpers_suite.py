import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_field_style_suite as old
from wk_dot_shared_helpers_probe import direct
def together(seed,*params):
    a=old.extended(seed,*params[:-1]);b=direct(seed,params[-1])
    assert not a['observations'].keys()&b['observations'].keys()
    prior={k:v for k,v in a.items()if k not in ('observations','differences')}
    return dict(prior=prior,observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
