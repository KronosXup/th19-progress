"""Repeat actual native initialization from each image's own independent fixture."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_display_defaults_probe import *
def run(seed,n):
    _,cs=start();counts={m:Counter()for m in cs};dig={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():configure(c)
    for j in range(n):
        f=fixture(seed+'|replay',j);middle=fixture(seed+'|intervening',j+1)
        orig=(oracle(f),oracle(middle),oracle(f))
        for m,c in cs.items():
            a=run_one(c,f,j)[0];b=run_one(c,middle,j+1)[0];z=run_one(c,f,j)[0]
            rows=(a,b,z);counts[m]['restored']+=int(a==z);counts[m]['changed_input']+=int(a!=b);counts[m]['COM_calls']+=sum(len(x[0])for x in rows);dig[m].update(repr(rows).encode())
            if rows!=orig:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    calls={m:c.calls for m,c in cs.items()}
    return dict(summary=dict(roots=1,cases=n,invocations=sum(calls.values()),failures=len(bad)),differences=bad,details=dict(actual=calls,counts={m:dict(v)for m,v in counts.items()},hashes={m:z.hexdigest()for m,z in dig.items()},scope='Actual calls, reinitializing each image from identical immutable independent input, intervening different owner/device/guard; no game rollback state injection.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
