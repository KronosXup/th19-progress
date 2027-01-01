import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
import wk_dot_contact_prior21 as prior,wk_dot_polygon_octagon as octagon,wk_dot_polygon_rectangle as rect
def test(seed,n1,n2,n3,n4,n5,n6,n7,n8,n9):
 q=prior.test(seed,n1,n2,n3,n4,n5,n6,n7);parts=[q,octagon.go(seed,n8),rect.go(seed,n9)]
 obs={};d={};summary={k:0 for k in q['summary']}
 for z in parts:
  check(not set(obs)&set(z['observations']),'all actual original roots unique');obs.update(z['observations']);d.update(z['differences'])
  for k in summary:summary[k]+=z['summary'][k]
 check(set(obs)==set(load('plan')['procedures'])-{'0x52afe0','0x52da30'} and not d and not summary['failures'],'actual native23 roots all behavior')
 return dict(summary=summary,observations=obs,differences=d,scalar_release_paths=q['scalar_release_paths'],old_release_paths=q['old_release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
