"""RNG1 turn callbacks. The reference IAT has three modeled OS primitives.
Neither the random number, its state transitions, nor the angle comes from a service."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import reward_calls as system
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE

PULSE=0x54b0c0
AMP={0x54aa00:0.25,0x54ba40:0.2,0x54bb20:0.5}
ROOTS=(*AMP,PULSE)
PI=single(0x40490fdb)
ARENA=512
SELF=128
FIELDS=(0x6c,0x70,0xb8,0xbc)
RNG=system.RNG1
LOCK=system.LOCK
def f(x0):return single(fbits(x0))
def wrap(x0):
    tau=f(2*PI)
    if abs(x0)>PI:
        high=x0>PI
        for i in range(34):
            x0=f(x0-tau if high else x0+tau)
            if (x0<=PI if high else x0>=-PI):break
    return x0

def connect(c,plan):
    system.cpu_setup(c,plan)
    c.v.mem_write(0,word(MASK));c.changes=[]
    def write(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:return
        if p in (c.addr[RNG]+4,c.addr[RNG]+20) and n==4:return
        index=p-DATA-SELF
        check(index in FIELDS and n==4,'outside turn object '+hex(p))
        c.changes.append((index,value&MASK))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)

def initial(r,j,history=False):
    obj=bytearray(r.randbytes(ARENA));stream=bytearray(r.randbytes(24))
    seed=r.randrange(1,0x7fffffff)if history else r.choice((0,1,48271,0x7ffffffe,0x7fffffff,MASK,r.getrandbits(32)))
    maximum=0xffff00 if history else (1,3,7,17,18,19,20,21,22,31,32,256,65536,0xffff00,0x7fffffff,MASK)[j%16]
    put(stream,4,seed);put(stream,16,maximum)
    for k,v in zip(FIELDS,(r.choice([-1.,-0.,0.,.25,1.9999999,2.,2.01,10.,r.uniform(-2,4)]),
                           r.choice([0.,PI,-PI,2*PI,-2*PI,100*PI,-100*PI,r.uniform(-7.,7.)]),
                           r.choice([PI,-PI,0.,r.uniform(-8.,8.)]),r.choice([-.5,-0.,.0,.1,.2,r.uniform(-.5,.5)]))):
        put(obj,SELF+k,fbits(v))
    return bytes(obj),bytes(stream),r.randbytes(24),system.LOCK_INIT

def model(state,a,frame):
    arena,stream,four,lock=state
    obj=bytearray(arena);rng=bytearray(stream);events=[];writes=[]
    put(obj,SELF+28,frame)
    bound=get(rng,16)
    def draw():
        s=get(rng,4)
        x0=(s*48271)%2147483647
        events.extend([('next',1,s),('enter',),('leave',)])
        put(rng,4,x0);put(rng,20,x0)
        return f(x0%bound)
    def write(k,x0):
        v=fbits(x0);writes.append((k,v));put(obj,SELF+k,v)
    def read(k):return single(get(obj,SELF+k))
    if a in AMP:
        den=f(f(f(bound)/f(2*PI))-PI)
        phase=f(f(draw()/den)-PI)
        write(0x70,wrap(f(f(phase*f(AMP[a]))-f(PI/2))))
    else:
        if frame%30==0:
            den=f(f(f(bound)*.5)-1.)
            write(0xb8,f(f(PI/180.)*f(f(draw()/den)-1.)))
            write(0xbc,f(f(.2)*f(f(draw()/den)-1.)))
        write(0x70,wrap(f(read(0x70)+read(0xb8))))
        if read(0x6c)>=2. or read(0xbc)>=0:write(0x6c,f(read(0x6c)+read(0xbc)))
    return (bytes(obj),bytes(rng),four,lock),0,events,writes

def restore(c,s):
    arena,one,four,lock=s
    c.write(DATA,arena)
    for addr,b in [(RNG,one),(system.RNG4,four),(LOCK,lock)]:c.v.mem_write(c.addr[addr],b)
def snapshot(c):
    check(not c.held and c.read(0,4)==word(MASK),'FS or lock not restored')
    return (c.read(DATA,ARENA),c.read(c.addr[RNG],24),c.read(c.addr[system.RNG4],24),c.read(c.addr[LOCK],48))
def invoke(c,a,frame,token):
    c.write(DATA+SELF+28,word(frame))
    c.ops.clear();c.changes.clear()
    val=c.call(a,ecx=DATA+SELF,args=()if a==PULSE else(token,),clobber=token)
    return snapshot(c),val,c.ops[:],c.changes[:]
def digest(row):
    return b''.join(row[0])+repr(row[1:]).encode()
def direct(seed,count):
    plan,cpus=start();obs={};bad={}
    for c in cpus.values():connect(c,plan)
    for a in ROOTS:
        h=hex(a)
        if h not in plan['procedures']:continue
        r=keyed(seed,'wk_turn/'+h);truth=hashlib.sha256();paths=Counter()
        hashes={m:hashlib.sha256() for m in cpus}
        steps=4 if a==PULSE else 3;failed=0
        for j in range(count):
            state=initial(r,j)
            frame=(-122,-91,-61,-30,-29,-3,-1,0,1,27,29,30,31,58,90,r.randrange(-200,200))[j//5%16]
            if a!=PULSE and j%27==0:state=(state[0],paint(state[1],16,2),state[2],state[3])
            for c in cpus.values():restore(c,state)
            for k in range(steps):
                row=model(state,a,frame+k);state=row[0];truth.update(digest(row));token=r.getrandbits(32)
                paths['draws']+=len(row[2])//3
                if a==PULSE:
                    paths['sampled' if row[2]else'kept']+=1
                    paths['speed_added' if row[3][-1][0]==0x6c else'speed_held']+=1
                    paths['negative_frame']+=int(frame+k<0)
                else:
                    paths['wrapped_far']+=int(abs(single(get(state[0],SELF+0x70)))>PI)
                for m,c in cpus.items():
                    got=invoke(c,a,frame+k,token);hashes[m].update(digest(got))
                    if got!=row:
                        failed+=1
                        error=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(j=j,k=k,frame=frame+k,
                            object_offset=mismatch(row[0][0],got[0][0]),rng_offset=mismatch(row[0][1],got[0][1]),
                            expected=row[2:],actual=got[2:])))
                        error['n']+=1
        blocks={m:system.coverage(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=count*steps,failures=failed,paths=paths,models=['thread id and SRW lock primitives on retail'],
            hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    cases=sum(v['cases']for v in obs.values())
    check(sum(c.calls for c in cpus.values())==3*cases,'incomplete invocation count')
    return dict(summary=dict(roots=len(obs),cases=cases,invocations=3*cases,failures=sum(v['failures']for v in obs.values())),observations=obs,differences=bad)

def replay(seed,n):
    plan,cpus=start();r=keyed(seed,'turn/rollback')
    for c in cpus.values():connect(c,plan)
    truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};hist=Counter()
    for j in range(n):
        s=initial(r,j,True);start_state=s
        a=tuple(AMP)[j%3];b=tuple(AMP)[(j+1)%3]
        prefix=[(a,27),(PULSE,28)]
        actual=[(PULSE,29),(PULSE,30),(b,31),(PULSE,32)]
        wrong=[(PULSE,30),(PULSE,31),(PULSE,60)]
        target=[]
        for k,(func,frame) in enumerate(prefix+actual):
            row=model(s,func,frame);s=row[0];target.append(digest(row))
            if k==1:mid=s
        truth.update(b''.join(target))
        for m,c in cpus.items():
            def play(seq):return [digest(invoke(c,fn,fr,0x13370000+j)) for fn,fr in seq]
            restore(c,start_state)
            baseline=play(prefix+actual)
            check(baseline==target,'direct stream mismatch')
            restore(c,start_state)
            first=play(prefix);saved=snapshot(c)
            check(saved==mid and first==baseline[:2],'snapshot drift');hist['midpoint']+=1
            play(wrong);future=snapshot(c)
            check(future[1]!=saved[1] and future[0]!=saved[0],'indistinct prediction')
            restore(c,saved);fixed=play(actual)
            check(fixed==baseline[2:],'correction failed');hist['corrected']+=1
            hashes[m].update(b''.join(first+fixed))
            for part,key in ((0,'omitted_motion'),(1,'omitted_rng1')):
                damaged=list(saved);damaged[part]=future[part];restore(c,damaged)
                check(play(actual)!=fixed,'undetected missing state '+key);hist[key]+=1
    check(all(v==3*n for v in hist.values()),'negative history')
    return dict(summary=dict(roots=4,windows=n,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=hist,
                differences={},hashes={m:h.hexdigest()for m,h in hashes.items()},expected=truth.hexdigest(),additional_credit=0)
if __name__=='__main__':print(json.dumps((replay if sys.argv[-1]=='history' else direct)(sys.argv[1],int(sys.argv[2]))))
