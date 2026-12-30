"""Replay the two independent data owners with different predicted recipient and count."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_loss_event_probe import *
def perform(c,before,manager,side,value):
    resume(c,before,manager)
    c.call(SIDE,OBJ,args=(side,))
    a=c.call(SET,PROF,args=(value,))
    out=result(c,manager)
    wanted=min(7,max(-1,value))
    expected=paint(paint(before,manager+0x710-DATA,side),PROF+0x54-DATA,wanted)
    check(out[0]==expected and signed(a)==wanted,'active profile or manager changed')
    check(out[1]==((manager+0x710,4,side),(PROF+0x54,4,value&MASK),(PROF+0x54,4,wanted&MASK)),'unexpected write order')
    return out
def run(seed,n):
    cfg,cpus=start();stats=collections.Counter();dig={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c)
    r=keyed(seed,'life-side-rewind')
    for j in range(n):
        side=j%2;value=(-2147483648,-2,-1,0,1,6,7,8,2147483647,r.randint(-60,60))[j%10];init=bytearray(r.randbytes(SIZE))
        put(init,OTHER-DATA+0x710,4);initial=bytes(init)
        for m,c in cpus.items():
            a=perform(c,initial,OBJ,side,value)
            b=perform(c,initial,OTHER,1-side,6)
            if m=='R':ref=a,b
            check((a,b)==ref,'prediction drift')
            wrong=paint(initial,OTHER-DATA+0x710,get(b[0],OTHER-DATA+0x710))
            check(perform(c,wrong,OBJ,side,value)!=a,'missed stale manager')
            check(perform(c,initial,OTHER,side,value)!=a,'missed selection')
            check(perform(c,initial,OBJ,side,value)==a,'failed rewind')
            stats.update(['restored','stale_manager','stale_choice'])
            dig[m].update(hashed(a)+hashed(b))
    hashes={m:t.hexdigest()for m,t in dig.items()}
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
        history=stats,additional_credit=0,hashes=hashes,expected=hashes['R'],differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
