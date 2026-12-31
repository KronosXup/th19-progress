import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_viewport_origin_suite import together as old
from wk_dot_display_targets_probe import direct
def together(seed,n0,n1,n2,n3):
    a=old(seed,n0,n1,n2);b=direct(seed,n3)
    assert not a['observations'].keys()&b['observations'].keys()
    return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
