"""Re-run the two- and four-part overlay paths on the same initial pool.
Supplementary client functions are also run on the rebuilt images. No parent-function credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_effect_calls_panel import *

def state_for(seed,j):
    state,gl,*_=generate(seed,j,PART)
    x=list(state);pool=bytearray(x[0]);free=bytearray(x[1])
    order=(4,6,7,8)
    for i,k in enumerate(order):
        p=mark(k)
        prev=ptr(order[i-1])+0x634 if i else FREES
        nxt=ptr(order[i+1])+0x634 if i+1<len(order)else 0
        struct.pack_into('<4I',pool,p+0x634,ptr(k),nxt,prev,FREES)
        put(pool,p+0x648,k);pool[p+0x644]=0
    put(free,4,ptr(4)+0x634);put(free,16,ptr(8)+0x634)
    x[0],x[1]=bytes(pool),bytes(free)
    x[9]=paint(x[9],0x197c0,0)
    return tuple(x),gl
def bind_client(c,key,fragment):
    found=[p for symbol,p in c.img.symbols.items()if fragment in symbol]
    check(len(found)==1 and c.img.code_start<=found[0]<c.img.code_end,'missing client')
    c.addr[key]=found[0]
def direct(seed,n):
    plan,cpu=start()
    h={m:hashlib.sha256()for m in cpu};stats=Counter()
    for m,c in cpu.items():
        instrument(c)
        if m!='R':
            bind_client(c,-1,'?show@SlotDisplay@@')
            bind_client(c,-2,'_set_secondary_cursor')
    for j in range(n):
        state,gl=state_for(seed,j)
        for m,c in cpu.items():
            start_frame(c,state,gl)
            own=tuple(c.read(p,n)for p,n in c.regions)
            check(own==state,'snapshot drift')
            def play(before,kind,client=False):
                start_frame(c,before,gl)
                c.issued.clear()
                if kind=='cursor':
                    # Both calls request the same cursor. The second sees the first handle.
                    for k in range(2):
                        if client:c.call(-2,args=(1,fbits(480.),fbits(392.)),pop=0,limit=240000)
                        else:c.call(CURSOR,fp=(0,fbits(480.),fbits(392.)),limit=240000)
                else:
                    expanded=kind=='expanded'
                    if client:c.call(-1,ecx=DISPLAY,args=(int(expanded),),limit=900000)
                    else:
                        for k in INDICES if expanded else INDICES[:2]:
                            c.call(PART,ecx=DISPLAY,args=(k,),limit=240000)
                check(not c.bad and not c.held and c.read(0,4)==word(MASK),'client memory boundary')
                check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unbalanced creation lock')
                after=tuple(c.read(p,n)for p,n in c.regions)
                return after,tuple(c.issued)
            expected='short' if j%2 else 'expanded'
            correct=play(own,expected)
            check(tuple(event[1] for event in correct[1])==(INDICES[:2]if j%2 else INDICES),'wrong sequence')
            guess=play(own,'expanded'if j%2 else'short')
            check(correct!=guess,'prediction indistinguishable')
            missing=list(own);missing[2]=guess[0][2]
            check(play(tuple(missing),expected)!=correct,'stale epoch missed')
            check(play(own,expected)==correct,'unrestored part sequence')
            first=play(own,'cursor')
            check(len(first[1])==1 and first[1][0][1]==17,'cursor was repeated')
            missing=list(own);missing[9]=first[0][9]
            check(not play(tuple(missing),'cursor')[1],'stale cursor did not suppress creation')
            check(play(own,'cursor')==first,'unrestored cursor')
            if m!='R':
                check(play(own,expected,True)==correct,'client altered part dispatch')
                check(play(own,'cursor',True)==first,'client altered cursor dispatch')
                stats['client_parts']+=1;stats['client_cursor']+=1
            for snap,requests in (correct,guess,first):
                h[m].update(b''.join(snap)+repr(requests).encode())
            stats.update([expected,'cursor','stale_cursor','stale_epoch','restored'])
    hashes={m:d.hexdigest()for m,d in h.items()};check(len(set(hashes.values()))==1,'replay divergence')
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),
                history=stats,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
