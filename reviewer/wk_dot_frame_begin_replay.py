"""Repeat original frame on actual retained state, then independently restore fixture."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_frame_begin_probe import *
def run(seed,n):
    _,w=start();counts={m:Counter()for m in w};hashes={m:hashlib.sha256()for m in w};bad={}
    for c in w.values():setup(c)
    for j in range(n):
        f=fixture(seed+'|replay',j);ref=None
        for m,c in w.items():
            a=run_one(c,f,j)[0];b=run_one(c,f,j+1,initialize=False)[0];z=run_one(c,f,j)[0];v=(a,b,z);d=counts[m];d['restored']+=int(a==z);d['second_calls']+=1;d['clear_calls']+=sum(k=='clear'for r in v for k,_ in r['events']);d['owner_changes']+=sum(r['manager_before']!=r['state'][-2]for r in v);d['actual_writes']+=sum(len(r['writes'])for r in v);d['cookie_checks']+=sum(k[0]=='cookie'for r in v for k in r['helpers']);hashes[m].update(repr(v).encode())
            if m=='R':
                for x in v:oracle(x)
                check(a==z,'actual frame restore');ref=v
            elif v!=ref:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in w.values()),failures=sum(len(v)for v in bad.values())),differences=bad,details=dict(actual={m:c.calls for m,c in w.items()},counts={m:dict(v)for m,v in counts.items()},hashes={m:v.hexdigest()for m,v in hashes.items()},scope='Actual successive frame clear and mode selection on retained resource/cache state, independent original state restore. Actual cookie validation; projection and COM terminal boundaries.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
