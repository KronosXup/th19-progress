"""Native successive lost-device cleanup on actual retained resource memory."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_lost_texture_banks_probe import *
def run(seed,n):
    _,cs=start();counts={m:Counter()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c)
    for j in range(n):
        f=fixture(seed+'|replay',j+120);a=oracle(f);g=(dict(a[0]),(f[1]+2)%6);second=oracle(g);truth=(a,second,a)
        for m,c in cs.items():
            x=run_one(c,f,j)[0];y=run_one(c,g,j+1,initialize=False)[0];z=run_one(c,f,j)[0];result=(x,y,z)
            counts[m]['restored']+=int(x==z);counts[m]['second_calls']+=1;counts[m]['release_calls']+=sum(len(v[1])for v in result);counts[m]['mutations']+=sum(bool(e[5])for v in result for e in v[1]);counts[m]['writes']+=sum(len(v[2])for v in result)
            digits[m].update(repr(result).encode())
            if m=='R':check(result==truth,'actual successive cleanup')
            elif result!=truth:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(len(x)for x in bad.values())),differences=bad,details=dict(actual={m:c.calls for m,c in cs.items()},counts={m:dict(v)for m,v in counts.items()},hashes={m:v.hexdigest()for m,v in digits.items()},scope='Actual successive cleanup on retained complete native resource state, then independent fixture restore. Controlled terminal Release only.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
