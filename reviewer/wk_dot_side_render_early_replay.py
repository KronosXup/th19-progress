"""Actual callbacks twice on retained camera/manager state, then independent fixture restore."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_side_render_early_probe import *
def run(seed,n):
    w=world2();counts={m:collections.Counter()for m in w};hashes={m:hashlib.sha256()for m in w};bad={}
    for j in range(n):
        side,cache,fog=fixture(j+192);ref=None
        for m,c in w.items():
            a=c.drawing(j+192,side,cache,fog,seed)
            b=c.drawing(j+193,side,cache,fog,seed,reset=False)
            z=c.drawing(j+192,side,cache,fog,seed)
            result=(a,b,z);d=counts[m];d['restored']+=int(a==z);d['second_hit']+=int(b['before_cache']==side+3);d['second_miss']+=int(b['before_cache']!=side+3);d['camera_calls']+=sum(len(v['camera'])for v in result);d['owner_changes']+=sum(v['owner']!=v['end'][1]for v in result);hashes[m].update(digest(result))
            if m=='R':
                for v in result:verify_oracle(c,side,v)
                check(a==z,'actual original restore');ref=result
            elif result!=ref:bad.setdefault(hex(H0),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.actual for c in w.values()),failures=sum(len(v)for v in bad.values())),differences=bad,details=dict(actual={m:c.actual for m,c in w.items()},counts={m:dict(v)for m,v in counts.items()},hashes={m:v.hexdigest()for m,v in hashes.items()},scope='Successive native callback on each retained owner/device state, same logical side, then each independently restored from initial fixture; D3DX/COM terminal model only.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
