import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
import wk_dot_referenced_shots_parent as prior
import wk_dot_ref_ex_parent as fresh
def both(seed,n,other):
    a=prior.exercise(seed,n,'core');b=fresh.go(seed,other,[0x5a8a68])
    return dict(summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')},differences={**a['differences'],**b['differences']},prior=a,new=b)
if __name__=='__main__':print(json.dumps(both(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
