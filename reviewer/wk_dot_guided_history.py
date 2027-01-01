import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from bare import *
import wk_dot_guided_prior19 as prior
import wk_dot_tsukasa_real_projectile_parent as rect
def test(seed,prior_seed,a,b,c,d,e,f,rect_seed,rect_cases):
 z=prior.test(prior_seed,a,b,c,d,e,f);x=rect.report(rect_seed,rect_cases)
 z['historical_seed']=prior_seed;z['historical_true_parent']=x
 return z
if __name__=='__main__':print(json.dumps(test(sys.argv[1],sys.argv[2],*(int(x)for x in sys.argv[3:9]),sys.argv[9],int(sys.argv[10]))))
