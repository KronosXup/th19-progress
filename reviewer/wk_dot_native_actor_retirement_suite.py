import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
import wk_script_frame_suite as oldest
import wk_dot_native_actor_v2_suite_fixed as prior
from wk_dot_native_actor_retirement_probe_v2 import direct
from bare import check,load
def together(seed,*params):
    add='0x411d40';ss,ll=oldest.start,oldest.load
    def scope(q):
        check(add in q['procedures'] and len(q['procedures'])==52,'actual new and all old scope')
        return dict(q,procedures={h:v for h,v in q['procedures'].items()if h!=add})
    def start():q,w=ss();return scope(q),w
    def read(k):q=ll(k);return scope(q)if k=='plan'else q
    oldest.start=start;oldest.load=read
    try:a=prior.together(seed,*params[:-1])
    finally:oldest.start=ss;oldest.load=ll
    b=direct(seed,params[-1])
    check(set(b['observations'])=={add}and not set(a['observations'])&set(b['observations'])and set(a['observations'])|set(b['observations'])==set(load('plan')['procedures']),'actual entire old plus new')
    return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
