"""Use the original 16-entry observer, including its negative and zero-duration cases."""
import sys
sys.path[:0]=['/judge','/libpy']
from tween_probe import *
def inspect_all(seed,count):
    p=load('plan');obs=run(seed,count)
    check(obs['observations'].keys()==p['procedures'].keys()and obs['summary']['roots']==16,'curve group')
    check(all(t['cases']==count for t in obs['observations'].values()),'input count')
    s=obs['observations']['0x402c30'];r=s['blocks']
    check(s['same_observed_blocks']and not s['failures']and r['A']==r['B']==r['R']and
        r['R']['body']==r['R']['covered']==413 and set(s['hashes'].values())=={s['expected']},'scalar evidence')
    return obs
if __name__=='__main__':print(json.dumps(inspect_all(sys.argv[1],int(sys.argv[2]))))
