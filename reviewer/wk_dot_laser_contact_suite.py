import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
import wk_dot_contact_prior23 as prior,wk_dot_laser_contact_roots as new
def test(seed,n1,n2,n3,n4,n5,n6,n7,n8,n9,n10):
 a=prior.test(seed,n1,n2,n3,n4,n5,n6,n7,n8,n9);b=new.go(seed,n10)
 check(not set(a['observations'])&set(b['observations']),'unique actual prior23 and two new roots')
 obs=a['observations']|b['observations'];d=a['differences']|b['differences'];summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']}
 check(set(obs)==set(load('plan')['procedures'])and not d and not summary['failures'],'actual full25 roots and behavior')
 return dict(summary=summary,observations=obs,differences=d,scalar_release_paths=a['scalar_release_paths'],old_release_paths=a['old_release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
