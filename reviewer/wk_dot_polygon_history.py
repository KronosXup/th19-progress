import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
import wk_dot_polygon_prior21 as prior,wk_dot_polygon_prior19 as old
import wk_dot_tsukasa_real_projectile_parent as parent
def test(seed,prior_seed,a,b,c,d,e,f,g,older_seed,aa,bb,cc,dd,ee,ff,parent_seed,parent_cases):
 z=prior.test(prior_seed,a,b,c,d,e,f,g);w=old.test(older_seed,aa,bb,cc,dd,ee,ff);x=parent.report(parent_seed,parent_cases)
 z['historical_seed']=prior_seed;z['older_observations']=w['observations'];z['older_summary']=w['summary'];z['historical_true_parent']=x
 return z
if __name__=='__main__':print(json.dumps(test(sys.argv[1],sys.argv[2],*(int(x)for x in sys.argv[3:10]),sys.argv[10],*(int(x)for x in sys.argv[11:17]),sys.argv[17],int(sys.argv[18]))))
