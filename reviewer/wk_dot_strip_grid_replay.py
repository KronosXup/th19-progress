"""Restore actual draw input state, with deliberate omitted source counterexample."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_strip_grid_probe import *
def run(seed,n):
    _,cs=start();ct=Counter();dig={m:hashlib.sha256()for m in cs}
    for c in cs.values():set_up(c)
    for j in range(n):
        init,want,allowed,src,nr,nc=fixture(seed,j,True);changed=bytearray(init);changed[src-DATA]^=0x55;changed=bytes(changed)
        for m,c in cs.items():
            a,ret,_=call(c,CALL,init,allowed,j);check(a==want and ret==0,'first golden')
            b,ret,_=call(c,CALL,changed,allowed,j);check(b!=a and ret==0,'changed live vertex')
            # Restore everything except the source byte; actual next draw
            # must observe the omission and produce a different vertex.
            omit=bytearray(init);omit[src-DATA]=changed[src-DATA]
            z,ret,_=call(c,CALL,bytes(omit),allowed,j)
            check(z!=a and z==b and ret==0,'missing source state detected');ct['detected omitted vertex']+=1
            r,ret,_=call(c,CALL,init,allowed,j)
            check(r==a==want and ret==0,'actual restored frame');ct['restored']+=1;dig[m].update(r)
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(counters=dict(ct),calls={m:c.calls for m,c in cs.items()},hashes={m:x.hexdigest()for m,x in dig.items()}))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
