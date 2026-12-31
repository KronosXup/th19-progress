import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_bank_resource_pair_suite as prior
from wk_dot_script_asset_probe import direct
def together(seed,*params):
    root='0x546000'
    original_start,original_load=prior.start,prior.load
    def scope(q):
        assert root in q['procedures']and len(q['procedures'])==38
        return dict(q,procedures={k:v for k,v in q['procedures'].items()if k!=root})
    def load(k):
        q=original_load(k);return scope(q)if k=='plan'else q
    def start():
        q,cpus=original_start();return scope(q),cpus
    prior.start=start;prior.load=load
    try:a=prior.extended(seed,*params[:-1])
    finally:prior.start=original_start;prior.load=original_load
    b=direct(seed,params[-1]);assert not a['observations'].keys()&b['observations'].keys()
    return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
