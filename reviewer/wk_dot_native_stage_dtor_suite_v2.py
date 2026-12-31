import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from wk_dot_stage_mesh_probe import direct as earlier
from wk_dot_native_stage_dtor_probe_v2 import direct
from bare import check,load
def together(seed,*params):
 a=earlier(seed,params[0]);b=direct(seed,params[1])
 check(set(a['observations'])|set(b['observations'])==set(load('plan')['procedures']) and not a['observations'].keys()&b['observations'].keys(),'full old and new roots')
 return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
