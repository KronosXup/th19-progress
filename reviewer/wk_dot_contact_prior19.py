import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
import wk_dot_contact_prior17 as prior,wk_dot_tsukasa_native_starts as starts
from bare import *
def test(seed,n1,n2,n3,n4,n5,nnew):
 starts.ROLES=(starts.TSU,starts.TOU)
 a=prior.test(seed,n1,n2,n3,n4,n5);b=starts.direct(seed,nnew,prior=True)
 check(not set(a['observations'])&set(b['observations']),'actual unique root cases')
 obs=a['observations']|b['observations'];summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']};diff=a['differences']|b['differences']
 check(set(obs)==set(load('plan')['procedures'])-{'0x52afe0','0x52da30','0x42abe0','0x42c020','0x4272f0','0x5303f0'} and not diff and not summary['failures'],'all nineteen actual roots')
 return dict(summary=summary,observations=obs,differences=diff,scalar_release_paths=a['scalar_release_paths'],old_release_paths=a['old_release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
