"""Independent per-image RNG4-call counting through the unmodified real bows observer."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import bows_probe as b
from collections import Counter
def run(seed,n):
    b.TYPES={b.LEAD:None}
    orig=b.run_one;counts=Counter();cases=Counter()
    def counted(c,a,q,j):
        z=orig(c,a,q,j)
        # Count the real calls captured by the existing native observer,
        # separately in the original executable and both compiled layouts.
        counts[c.mode]+=sum(k[1]==4 for k in c.seq)
        cases[c.mode]+=1
        return z
    b.run_one=counted
    try:r=b.run(seed,n)
    finally:b.run_one=orig
    h=hex(b.LEAD)
    assert set(cases)==set('RAB') and set(cases.values())=={n}
    assert set(counts)==set('RAB') and set(counts.values())=={r['observations'][h]['paths']['rng4']}
    assert not r['differences'] and not r['summary']['failures']
    return dict(summary=r['summary'],differences=r['differences'],details=dict(rng4=dict(counts),actual_calls=dict(cases),hashes=r['observations'][h]['hashes'],observed_paths=r['observations'][h]['paths']))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
