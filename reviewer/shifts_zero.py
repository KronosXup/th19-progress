"""Compare artificial negative clock transitions in a zero-length envelope.
This is a numerical stress test beyond ordinary screen-event parameters. No credit assigned."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_ieee import *
def check_limits(seed,n):
    plan,cpus=start();a=TIMED[0];h=hex(a);r=keyed(seed,h)
    hashes={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256();failures=0;errors={};tally=Counter()
    for c in cpus.values():setup(c)
    for j in range(n):
        state,q=fixture(r,j,a)
        q=q|dict(end=0,paused=PAUSED,hook=True,rate=fbits(0.),scale=fbits([0.,-1.,2.][j%3]))
        data=bytearray(state[0]);put(data,0x940,0);put(data,P+0x34,0);store(data,P+0x38,-2.5)
        put(data,P+0x20,0);put(data,P+0x1c,0 if j%2 else 7)
        state=bytes(data),*state[1:]
        pred,ret,events,tags=simulate(a,state,q);tally.update(tags)
        for m,c in cpus.items():
            prepare(c,state,q)
            out,v,z,t=invoke(c,a,q,j)
            if m=='R':ref=pack(pred,ret,events,t);expected.update(ref)
            ob=pack(out,v,z,t);hashes[m].update(ob)
            if ob!=ref or c.bad:
                fails=mismatch(ob,ref);failures+=1
                errors.setdefault(m,dict(at=j,offset=fails,values=[x[fails:fails+20].hex()for x in (ob,ref)]if fails is not None else None,bad=c.bad[:2]))
                c.bad.clear()
    for c in cpus.values():coverage(c,plan,a)
    return dict(summary=dict(cases=n,invocations=sum(c.calls for c in cpus.values()),roots=1,failures=failures,additional_credit=0),
        history=tally,differences=errors,hashes={m:x.hexdigest()for m,x in hashes.items()},expected=expected.hexdigest())
if __name__=='__main__':print(json.dumps(check_limits(sys.argv[1],int(sys.argv[2]))))
