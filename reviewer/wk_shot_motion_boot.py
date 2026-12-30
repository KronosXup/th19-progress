"""A repeated pool lifecycle with a controlled activation input.
Activation is a fixture, not a scored function. The tested routines build and return lists."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_shot_motion_cleanup import *

def install_slots(buf,pool,n):
    active=pool+0x1283c;free=active+40
    selected=[pool+i*SLOT for i in range(n)]
    check(at(buf,free+4)==pool and at(buf,free+16)==pool+255*SLOT,'initial free list')
    for i,e in enumerate(selected):
        check(at(buf,e+4)==e+SLOT and at(buf,e+12)==free and at(buf,e+0x120)==pool,'initial owner')
        for offset,v in [(16,1),(20,0),(0x9c,43+i),(0xdc,0),(0x118,128)]:set32(buf,e+offset,v)
    head=pool+n*SLOT
    set32(buf,free+4,head);set32(buf,head+8,free)
    queue(buf,active,selected)
    set32(buf,pool+0x12804,n*17+1)
    return selected

def run(seed,n):
    plan,cpus=start();r=keyed(seed,'wk_attack-cycle')
    for c in cpus.values():open_lifecycle(c)
    hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256();stats=Counter()
    for j in range(n):
        pool=DATA+0x3000+4*(j%8);side=j%2;player=pool-0x22f8
        caller=bytearray(r.randbytes(120));put(caller,4+side*60,player);put(caller,side*60+48,0)
        before=r.randbytes(SIZE);k=2+j%9
        symbol_fields=[pool+i*SLOT+0x124 for i in range(256)]+[pool+0x1293c]
        for m,c in cpus.items():
            c.v.mem_write(c.addr[S],bytes(caller));c.v.mem_write(c.addr[ANIM],word(SCENE))
            c.v.mem_write(c.addr[LOCK],IDLE);c.wanted_delete=0;c.owned=0
            if m!='R':c.v.mem_write(c.ticket,bytes(12))
            def invoke(fn,who):
                c.events.clear();c.active=fn;c.pool=pool;c.bad.clear()
                c.call(fn,ecx=who,args=(side,)if fn==INIT else(),limit=400000,clobber=j)
                check(not c.bad and not c.held and c.read(c.addr[S],120)==bytes(caller)and
                      c.read(c.addr[LOCK],48)==IDLE and c.read(0,4)==word(MASK),'unexpected writes')
                return c.read(DATA,SIZE),c.events[:]
            def canonical(image):
                b=bytearray(image)
                for field in symbol_fields:
                    check(at(b,field)==c.addr[S]+60*side,'incorrect context')
                    set32(b,field,S+60*side)
                return b
            c.write(DATA,before)
            init,events=invoke(INIT,pool)
            check(events==[(Q,pool+0x1283c,0),(Q,pool+0x12864,0)],'no queue reset')
            state=bytearray(init)
            live=install_slots(state,pool,k)
            # Expected outcomes come from the declarative queue operations and
            # this image's own verified input. They never enter the machine.
            previous=canonical(state)
            changes=Counter()
            one,order=predict(previous,caller,live[0],live,RELEASE,changes)
            final,last=predict(bytearray(one),caller,pool,live[1:],RESET,changes)
            check(at(final,pool+0x12840)==0 and at(final,pool+0x12868)==live[-1],'final topology')
            def signature(p,t):return hashlib.sha256(bytes(p)+repr(t).encode()).digest()
            expected=signature(one,order)+signature(final,last)
            if m=='R':truth.update(expected)
            def committed():
                start,events=invoke(RELEASE,live[0])
                end,second=invoke(RESET,pool)
                return signature(canonical(start),events)+signature(canonical(end),second)
            c.write(DATA,state);direct=committed();check(direct==expected,'direct lifecycle')
            c.write(DATA,before);again,_=invoke(INIT,pool)
            restored=bytearray(again);install_slots(restored,pool,k)
            check(restored==state,'unrepeatable initialization');stats['midpoint']+=1
            c.write(DATA,restored);snapshot=c.read(DATA,SIZE)
            future,_=invoke(RELEASE,live[-1])
            later,_=invoke(RESET,pool)
            c.write(DATA,snapshot);fixed=committed()
            check(fixed==direct,'corrected lifecycle differed');stats['corrected']+=1;hashes[m].update(fixed)
            # The wrongly retained chain is still valid, with the last slot already released.
            c.write(DATA,future);check(committed()!=fixed,'missed stale chain');stats['omitted_chain']+=1
            c.write(DATA,snapshot)
            first=pool+0x12800-DATA
            c.write(DATA+first,later[first:first+60])
            check(committed()!=fixed,'missed stale timer');stats['omitted_timers']+=1
    check(len({truth.hexdigest(),*(h.hexdigest() for h in hashes.values())})==1,'cross-image lifecycle')
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
        expected=truth.hexdigest(),hashes={m:h.hexdigest()for m,h in hashes.items()},history=stats,differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
