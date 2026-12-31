"""Re-enter the same actual viewport function with independent saved field state."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_viewport_origin_probe import *
def run(seed,n):
    _,cs=start();counts={m:Counter()for m in cs};hashes={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c)
    for j in range(n):
        f=fixture(seed+'|replay',j+100);g=fixture(seed+'|intervening',j+100)
        a=oracle(f);g=(*g[:-1],a);b=oracle(g)
        truth=None
        for m,c in cs.items():
            r0=run_one(c,f,j);r1=run_one(c,g,j+1);r2=run_one(c,f,j)
            expected=(a,b,a)
            z=(r0,r1,r2);counts[m]['restored']+=int(r0==r2);counts[m]['changed_input']+=int(r0!=r1)
            counts[m]['writes']+=sum(len(x[1])for x in z);hashes[m].update(repr(z).encode())
            if m=='R':check(tuple(x[0]for x in z)==expected and r0==r2,'actual reference repeated setup');truth=z
            elif z!=truth:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(len(x)for x in bad.values())),differences=bad,details=dict(actual={m:c.calls for m,c in cs.items()},counts={m:dict(v)for m,v in counts.items()},hashes={m:v.hexdigest()for m,v in hashes.items()},scope='Actual repeated CPU viewport setup with derived intermediate region state, restoring each image from independent initial fields. No whole-game rollback claim.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
