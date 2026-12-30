import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_field_lifecycle_probe import run

from wk_dot_field_volley_probe import direct as volley
def together(seed,*params):
    old=run(seed,params[0]);added=volley(seed,params[1]);a,b=old['observations'],added['observations']
    assert not set(a)&set(b) and len(a)==3 and set(b)=={'0x4f1340'}
    return dict(prior=old,added=added['summary'],observations=a|b,differences=old['differences']|added['differences'],summary={k:old['summary'][k]+added['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
