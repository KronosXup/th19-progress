"""Independently exercise actual factory->new transfer root with existing typed reset observation."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_shared_helpers_probe import transfer
def run(seed,n):
    obs,bad=transfer(seed,n)
    h='0x51c650';q=obs[h]
    assert q['paths']['0x51c250']==n
    return dict(summary=dict(roots=1,cases=n,invocations=sum(q['measured_calls'].values()),failures=len(bad)),differences=bad,details=q)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
