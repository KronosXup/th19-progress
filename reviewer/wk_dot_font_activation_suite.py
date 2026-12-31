import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_font_activation_old_bridge import run
from wk_dot_font_activation_probe import direct
def together(seed,n0,n1,n2,n3,n4):
 a=run(seed,n0,n1,n2,n3);b=direct(seed,n4)
 assert not a['observations'].keys()&b['observations'].keys()
 return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
