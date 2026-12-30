"""Cancel a trigger once as a prediction with a notice, then commit silently.
Verify that the per-image queue and active bit must both be restored."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_segments_event import *
def direct(seed,n):
    plan,cpu=start();stats=Counter();dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():install(c)
    for j in range(n):
        predicted=fixture(seed,20*j+3+4*(j%2))
        state,gl,kw=predicted
        real=list(state);p=OWNER-BASE+0x7c
        real[9]=paint(state[9],p,get(state[9],p)&~0x80)
        actual=tuple(real),gl,kw
        for m,c in cpu.items():
            expected=run_trigger(c,actual)
            speculative=run_trigger(c,predicted)
            check(expected[0][0][12]!=speculative[0][0][12],'not a posting prediction')
            for k,role in ((9,'state_omitted'),(12,'notice_omitted')):
                wrong=real.copy();wrong[k]=speculative[0][0][k]
                check(run_trigger(c,(tuple(wrong),gl,kw))!=expected,'missed '+role)
                stats[role]+=1
            check(run_trigger(c,actual)==expected,'replay drift')
            stats['restored']+=1
            for v in (expected,speculative):dig[m].update(trace_hash(v[0])+repr(v[1]).encode())
    hashes={m:z.hexdigest()for m,z in dig.items()}
    check(len(set(hashes.values()))==1,'image-dependent hashes')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=stats,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
