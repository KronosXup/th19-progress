"""Exercise live frame histories. Every machine restores its own snapshot.
Include wrong predictions, a replay from the next boundary, and lost state controls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_exwave_probe import *
def scenario(seed,j,a):
    state,call=fixture(seed,j,a)
    b=bytearray(state[0])
    def w(p,x):set4(b,p,x)
    w(ROLE+0x88,0);w(ROLE+0x8c,1);w(ROLE+0x90,fbits(1.));w(ROLE+0x98,1)
    w(METER+0x1c,0);w(METER+0x38,20);w(METER+0x3c,0)
    w(PLAYER+0x2238,BANK);w(FREE+4,POOL);w(FREE+16,POOL+5*SLOT_WIDTH)
    for i in range(6):
        q=POOL+i*SLOT_WIDTH
        w(q,q);w(q+4,q+SLOT_WIDTH if i<5 else 0);w(q+8,q-SLOT_WIDTH if i else FREE);w(q+12,FREE)
    # A single rule issues exactly one shot on an even input, no shots otherwise.
    for n,x in [(0,2 if a==SCHEDULE else 0),(1,0),(0x32,0),(0x28,j%4),(120,255)]:
        b[RULES-BASE+n]=x
    b[RULES-BASE+0x29]=1
    return (bytes(b),*state[1:]),call
def window(c,initial,call,a,j):
    def step(frame,wrong=False):
        inputs=dict(call)
        if a in WAVES:
            previous=rd(c,METER+0x1c)
            c.write(METER+0x1c,word(previous+(0 if wrong else [120,210,100,180][frame])))
        elif a==SCHEDULE:inputs['args']=(2*frame+int(wrong),frame+1,call['args'][2])
        got=execute(c,a,inputs)
        if a==TAKE and wrong:got=execute(c,a,inputs)
        history=projection(got)if c.mode=='R'else got[3]
        marker=digest(got)+hashlib.sha256(repr((history,got[5])).encode()).digest()
        return got[0],marker
    c.booted=False
    restore(c,initial)
    c.booted=True
    side=load4(initial[0],ROLE+0xcc)
    init=execute(c,BOOT,dict(ecx=POOL,args=(side,),clobber=j))
    check(not init[1]and not init[4]and rd(c,ACTIVE+4)==0 and rd(c,FREE+4)==POOL and rd(c,SERIAL)==1,'fresh pool')
    first_boot=hashlib.sha256(init[0][0]+repr(init[3]).encode()).digest()
    saved,warm=step(0)
    check(rd(c,FREE+4)==POOL+SLOT_WIDTH and rd(c,ACTIVE+4)==POOL and rd(c,POOL+16)==1 and rd(c,SERIAL)==(side<<16|2),'issued a live slot')
    middle,first=step(1);_,second=step(2);final,third=step(3)
    restore(c,middle);check(step(2)[1]==second and step(3)==(final,third),'non-reproducible intermediate')
    restore(c,saved);forecast,different=step(1,True)
    check(different!=first and forecast!=middle,'bad prediction was not observable')
    restore(c,saved)
    check(step(1)==(middle,first)and step(2)[1]==second and step(3)==(final,third),'after correction')
    # Leave a real piece of the wrong forecast in an otherwise correct earlier snapshot.
    if a in WAVES:
        restore(c,(saved[0],forecast[1],*saved[2:]));omitted='rng'
        # A zero-credit prediction performs no draw. Keep an incorrect draw from the later live state instead.
        if forecast[1]==saved[1]:restore(c,(saved[0],final[1],*saved[2:]))
    else:
        b=bytearray(saved[0]);loc=SERIAL if a==TAKE else FREE+4
        source=forecast[0] if a==TAKE else final[0]
        set4(b,loc,load4(source,loc));restore(c,(bytes(b),*saved[1:]));omitted='serial'if a==TAKE else 'free'
    check(step(1)[1]!=first,'undetected missing restore '+omitted)
    return b''.join((first_boot,warm,first,second,third,different)),omitted
def history(seed,n):
    plan,cs=start()
    for c in cs.values():configure(c,plan)
    stats=Counter();hashes={m:hashlib.sha256()for m in cs}
    for a in (TAKE,SCHEDULE,*WAVES):
        for j in range(n):
            state,call=scenario(seed,j,a)
            for m,c in cs.items():
                try:record,missing=window(c,state,call,a,j)
                except Exception as ex:raise ValueError(f'{a:x}/{m}/{j}: '+str(ex))from ex
                if m=='R':prior=record
                check(record==prior,'different replay')
                hashes[m].update(record);stats['miss_'+missing]+=1;stats['restored']+=1
    actual={m:t.hexdigest()for m,t in hashes.items()}
    check(len(set(actual.values()))==1,'history drift')
    return dict(summary=dict(roots=6,cases=5*n,windows=5*n,invocations=sum(c.calls for c in cs.values()),failures=0),
        hashes=actual,expected=actual['R'],history=stats,differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
