"""Snapshot the complete initialized owner, then drive the real operations with bounded synthetic events.
The harness provides only the fixture's payload reference. No game frame scheduler is claimed.
No CPU loads another CPU's state. Snapshots include all 2,001 positions and all generation words."""
import sys
sys.path[:0]=['/judge','/libpy']
from projectile_probe import *
import math
READ,WRITE,UNIT=0x40dd00,0x40dd20,0x40dd80
OPEN,NEXT,END=0x40e0d0,0x40e0a0,0x40e070
GEN=0x813768
SCRATCH=B+SIZE+64
def f(value):return single(fbits(value))
def oracle_point(u,v):
    length=f(math.sqrt(f(f(u*u)+f(v*v))))
    if length<f(.01):return u,v
    return f(u/length),f(v/length)
def slots(k):return 0x60+k*WIDTH
def make_keys(r,n):
    mid=list(range(1,N-1));r.shuffle(mid)
    check(0<n and 3*n<=N,'unexpected pool window count')
    stream=[0,2000]+mid
    for j in range(n):
        events=[]
        for k in stream[j*3:j*3+3]:
            u=f(r.uniform(-320,320));v=f(r.uniform(-240,240))
            if not j%5 and not events:u,v=f(.006),f(.008)
            if j%7==1 and not events:u,v=0.,-0.
            value=r.randint(1,0x7fffffff)
            events.append((k,u,v,value,r.randint(-32,90),r.choice([1,2,5,6,10])))
        yield events
def project(memory,events):
    members=[]
    for k,u,v,value,t,period in events:
        a=slots(k);q=TABLE_TWO;old=get(memory,q+4)
        put(memory,GEN+4*k,value)
        put(memory,a+0x650,fbits(u));put(memory,a+0x654,fbits(v))
        du,dv=oracle_point(u,v);put(memory,a+0x65c,fbits(du));put(memory,a+0x660,fbits(dv))
        for base,number in [(0x101c,t+.5),(0x1030,t-.5),(0xfd8,float(t))]:
            p=a+base
            put(memory,p,int(number)-1);put(memory,p+4,int(number));put(memory,p+8,fbits(number));put(memory,p+12,0);put(memory,p+16,1)
        put(memory,a,B+a)
        if old:put(memory,a+4,old);put(memory,old-B+8,B+a)
        put(memory,q+4,B+a);put(memory,a+8,B+q);put(memory,q+12,B+q)
        if get(memory,q+16)==B+q:put(memory,q+16,B+a)
        members.insert(0,B+a)
    return members
def read(c,k):
    check(c.call(READ,ecx=B,args=(SCRATCH,k))==SCRATCH,'wrong generation return pointer')
    return get(c.read(SCRATCH,4))
def apply(c,events):
    ids=[]
    for k,u,v,value,t,period in events:
        a=B+slots(k);ids.insert(0,a)
        check(read(c,k)==0,'fresh slot carries an old generation')
        c.call(WRITE,ecx=B,args=(k,value));check(read(c,k)==value,'generation failed to publish')
        check(c.call(PAIR,ecx=a+0x650,fp=(0,fbits(u),fbits(v)))==a+0x650,'position receiver')
        c.call(UNIT,ecx=a+0x65c,edx=a+0x650)
        for pos,val in [(0x101c,t+.5),(0x1030,t-.5),(0xfd8,float(t))]:c.call(CLOCK,ecx=a+pos,fp=(0,fbits(val)))
        check(c.call(PERIOD,ecx=a+0xfd8,args=(period,))==int(t%period==0),'wrong timer boundary')
        # Caller-provided reference, not a game-side allocation. Test insertion and cursor operations in sequence.
        c.v.mem_write(a,word(a));c.call(INSERT,ecx=B+TABLE_TWO,args=(a,))
    for i,addr in enumerate(ids):check(c.call(OPEN if not i else NEXT,ecx=B)==addr,'cursor membership')
    c.call(END,ecx=B)
def checked(c):
    data=c.read(B,SIZE)
    check(get(data)==c.addr[TABLE]and not c.stray and c.read(0,4)==word(MASK),'owner identity or FS changed')
    return data
def digest(view):return hashlib.sha256(memoryview(view)[4:]).digest()
def run(seed,n):
    plan,cpus=start();errors={};r=keyed(seed,'pool-replay')
    p,raw,initial,args,ret,paths,order=generate(r,0,POOL);check(p==B,'base alignment')
    model=bytearray(initial[64:-64]);scores={m:hashlib.sha256()for m in cpus}
    reference=hashlib.sha256();edge=Counter()
    for c in cpus.values():
        setup(c,plan);c.v.mem_write(B-64,raw);c.top=POOL;c.base=B
        check(c.call(POOL,ecx=B,limit=20000000)==B and c.slots==N and c.order==order and c.batch==[(0x60,WIDTH,N)],'pool did not initialize')
        check(digest(checked(c))==digest(model),'incorrect initial memory')
    for j,events in enumerate(make_keys(r,n)):
        k=events[0][0];pos=GEN+k*4
        changed=[(idx,f(-u+.25),f(v-25.),w^0x80000000,t-10,d)for idx,u,v,w,t,d in events]
        projected=bytearray(model);project(projected,changed);predhash=digest(projected);del projected
        correct=bytearray(model);project(correct,events);good=digest(correct)
        check(good!=predhash,'prediction did not change');reference.update(good)
        for m,c in cpus.items():
            snap=checked(c);check(digest(snap)==digest(model),'state drift before speculation')
            apply(c,events)
            direct=digest(checked(c));c.v.mem_write(B,snap)
            apply(c,changed)
            prediction=checked(c);different=digest(prediction)
            check(direct!=different,'speculative outcome unchanged')
            # Restore all fields except one generation. A real read from this slot must report the stale token.
            c.v.mem_write(B,snap);c.v.mem_write(B+pos,prediction[pos:pos+4])
            stale=read(c,k)
            check(stale!=get(snap,pos) and stale==changed[0][3],'missed generation escaped')
            edge['omitted_generation_detected']+=1
            c.v.mem_write(B,snap);apply(c,events)
            replay=checked(c);result=digest(replay)
            if direct!=good or predhash!=different or result!=good:
                errors.setdefault(m,dict(window=j,first=mismatch(correct[4:],replay[4:]),bad_direct=direct!=good,bad_prediction=predhash!=different,bad_restore=result!=good))
            scores[m].update(result);edge['restored']+=1
            check(c.read(B-64,64)==raw[:64]and c.read(B+SIZE,64)==raw[-64:],'owner guard changed')
        model=correct
    sums={m:q.hexdigest()for m,q in scores.items()}
    check(not errors and set(sums.values())=={reference.hexdigest()},'pool replay '+str(errors))
    return dict(history=edge,differences=errors,expected=reference.hexdigest(),hashes=sums,
        summary=dict(cases=n,windows=n,roots=11,invocations=sum(c.calls for c in cpus.values()),failures=len(errors),slot_inputs=n*3,owner_bytes=SIZE,additional_credit=0))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
