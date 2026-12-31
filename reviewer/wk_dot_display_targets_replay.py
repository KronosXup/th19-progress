"""Repeat actual release on remaining slots before restoring original independent fixture."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_display_targets_probe import *
def run(seed,n):
    _,cs=start();counts={m:Counter()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c)
    for j in range(n):
        f=fixture(seed+'|replay',j+210);other=fixture(seed+'|repeat',j+210)
        a=oracle(*f);g=(a[0],other[1],f[2]);second=oracle(*g)
        truth=(a,second,a)
        for m,c in cs.items():
            x=run_one(c,f,j)[0]
            y=run_one(c,g,j+1,initialize=False)[0]
            z=run_one(c,f,j)[0]
            v=(x,y,z);counts[m]['restored']+=int(x==z);counts[m]['second_calls']+=1
            counts[m]['release_calls']+=sum(len(i[1])for i in v);counts[m]['slot_writes']+=sum(len(i[2])for i in v)
            digits[m].update(repr(v).encode())
            if m=='R':check(v==truth,'actual repeated release oracle')
            elif v!=truth:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(len(r)for r in bad.values())),differences=bad,details=dict(actual={m:c.calls for m,c in cs.items()},counts={m:dict(v)for m,v in counts.items()},hashes={m:v.hexdigest()for m,v in digits.items()},scope='Two actual successive releases on retained native state, then restore each from independent fixture. Terminal COM models only.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
