import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
import wk_spawn_clock_probe as prior_fixture
import wk_spawn_clock_probe_native as actual_fixture
prior_fixture.setup=actual_fixture.setup
from wk_dot_native_actor_v2_probe_fixed import direct
import wk_script_frame_suite as oldest
import wk_dot_writable_bank_suite as prior
def together(seed,*params):
    new={'0x4fd720','0x4fc530'};ss,ll=oldest.start,oldest.load
    def scope(q):
        assert new<=set(q['procedures'])and len(q['procedures'])==51
        return dict(q,procedures={h:v for h,v in q['procedures'].items()if h not in new})
    def start():q,w=ss();return scope(q),w
    def load(k):q=ll(k);return scope(q)if k=='plan'else q
    oldest.start=start;oldest.load=load
    try:a=prior.together(seed,*params[:-1])
    finally:oldest.start=ss;oldest.load=ll
    b=direct(seed,params[-1]);assert not a['observations'].keys()&b['observations'].keys()
    return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
