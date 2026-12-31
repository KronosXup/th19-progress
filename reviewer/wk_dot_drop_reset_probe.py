import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_drop_area_probe import *
def direct(seed,n):
    plan,cs=start();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():attach(c)
    for j in range(n):
        data=keyed(seed,'direct-root-only-'+str(j)).randbytes(SIZE+32);addr=DATA+0x21000-(j%43)*17;ref=None
        for m,c in cs.items():
            got=reset(c,j,addr,data)
            if m=='R':ref=got
            else:check(got==ref,'actual complete object and direct write order')
            hashes[m].update(repr(got).encode())
    facts={m:d.hexdigest()for m,d in hashes.items()};cov={m:sorted(c.cover)for m,c in cs.items()}
    check(all(x==list(range(121))for x in cov.values())and len(set(facts.values()))==1,'complete original body and output')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),observations={hex(H):dict(cases=n,failures=0,expected=facts['R'],hashes=facts,same_observed_blocks=cov['R']==cov['A']==cov['B'],coverage={m:len(v)for m,v in cov.items()},blocks=cov,actual_events={m:dict(c.stats)for m,c in cs.items()},paths=dict(dirty_object=n),models=['actual clear function in each image, all nine actual root writes and canaries'])},differences={})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
