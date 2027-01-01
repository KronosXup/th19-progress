import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
import wk_dot_contact_prior19 as prior,wk_dot_guided_role_16 as a,wk_dot_guided_role_17 as b
def test(seed,n1,n2,n3,n4,n5,n6,nnew):
 q=prior.test(seed,n1,n2,n3,n4,n5,n6);roots=[q,a.go(seed,nnew),b.go(seed,nnew)]
 obs={};d={};summary={k:0 for k in q['summary']}
 for z in roots:
  check(not set(obs)&set(z['observations']),'unique real old and new root sets');obs.update(z['observations']);d.update(z['differences'])
  for k in summary:summary[k]+=z['summary'][k]
 check(set(obs)==set(load('plan')['procedures'])-{'0x52afe0','0x52da30','0x4272f0','0x5303f0'} and not d and not summary['failures'],'actual native21 full behavior')
 return dict(summary=summary,observations=obs,differences=d,scalar_release_paths=q['scalar_release_paths'],old_release_paths=q['old_release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
