import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
import wk_dot_ref_ex_probe as fresh
import wk_dot_referenced_shots_probe as old
def both(seed,na,ns,nc,nb,nq):
    a=old.roots(seed,na,ns,nc);b=fresh.run(seed,nb,nq)
    check(not a['observations'].keys()&b['observations'].keys(),'duplicate roots')
    c={k:a['summary'][k]+b['summary'][k]for k in a['summary']}
    return dict(summary=c,observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],prior=dict(a,observations=None),new=dict(b,observations=None))
if __name__=='__main__':print(json.dumps(both(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
