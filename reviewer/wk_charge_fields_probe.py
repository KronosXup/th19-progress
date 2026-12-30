"""Finite clock, real float transition, live or stale animation slots, and the two field owners.
No substitute service is installed. Compare all outputs, writes and ordered helper calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
ORIN,SUIKA=0x41c9c0,0x426360
TABLES={ORIN:(0x5a901c,4,0x41ca40),SUIKA:(0x5a94b4,3,0x4264d0)}
SPEED,SLOTS,MANAGER=0x5c6418,0x596da0,0x5d19bc
TICK,SCALAR,LOOKUP=0x4026c0,0x402c30,0x4cb8b0
LOCAL=DATA+0x200
SELF=LOCAL+0x80
CONTEXT=LOCAL+0x300
PLAYER=LOCAL+0x600
POINT=LOCAL+0x220
POOL=LOCAL+0x3000
TOTAL=0x7300
OFF=SELF-LOCAL
FRACTION=(0.,.25,.5)
def slot(i):return POOL-LOCAL+0x754+0x64c*i
def f(n):return single(fbits(n))
def u(b,i):return get(b,i-LOCAL)
def w(b,i,v):put(b,i-LOCAL,v)
def vec(b,i):return bytes(b[i-LOCAL:i-LOCAL+12])
def setup(c,plan):
    c.v.hook_del(c.hook);vm=c.v
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'speed slot')
    vm.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    vm.mem_write(c.addr[MANAGER],word(POOL))
    c.logs=[];c.stores=[]
    if c.mode=='R':
        for role,(table,position,contact)in TABLES.items():
            for index,pc in ((position,role),(7,contact)):
                address=table+4*index
                check(address in c.img.reloc and get(c.read(address,4))==pc,'wrong virtual slot')
    def writes(vm,op,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(LOCAL<=p and p+n<=LOCAL+TOTAL,'unsupported destination '+hex(p))
        c.stores.append((p,n,value&((1<<(n*8))-1)))
    def call(vm,p,n,source):
        who=vm.reg_read(CX)
        if source==LOOKUP:
            check(who==POOL,'manager')
            c.logs.append(('lookup',who,get(c.read(vm.reg_read(SP)+4,4))))
        else:c.logs.append(('step',source,who))
    vm.hook_add(UC_HOOK_MEM_WRITE,writes)
    for source in (TICK,SCALAR,LOOKUP):
        pc=c.addr[source]
        vm.hook_add(UC_HOOK_CODE,call,source,begin=pc,end=pc)

def sample(seed,j,a):
    r=keyed(seed,hex(a)+'/motion/'+str(j))
    b=bytearray(r.randbytes(TOTAL))
    def wr(off,v):w(b,SELF+off,v)
    wr(0,TABLES[a][0]);wr(0x68,CONTEXT);w(b,CONTEXT+4,PLAYER)
    for i in range(3):
        w(b,PLAYER+0x68c+4*i,fbits(r.uniform(-360,740)))
        wr(0xdc+4*i,fbits(r.uniform(-150,290)))
    for k in [0x778,0x8a0]:
        for off in (0,4):w(b,PLAYER+k+off,r.choice((0,1,0xffffffff,65535,32768,0x80000000,0x7fffffff,r.getrandbits(32))))
    wr(0x18,fbits(-64.));wr(0x1c,fbits(-96.));wr(0x9c,fbits(9.))
    wr(0xa0,(0,1,2,3,8,60,-1,-10,20,17)[j%10])
    for k in [0x714,0x71c,0x734,0x73c]:w(b,POOL+k,0)
    for i,offset in enumerate((0xd4,) if a==ORIN else (0x60,0xa4,0xa8)):
        index=i+1
        valid=((0x1209+i)<<16)|index
        style=(j//(5**i)+j//13)%5
        token=(0,valid^65536,valid,valid,0x7abfffff)[style]
        wr(offset,token)
        put(b,slot(index)+0x4d8,valid);b[slot(index)+0x644]=int(style!=3)
    line=0xa4 if a==ORIN else 0x6c
    for i,x1 in enumerate((r.uniform(1,20),r.uniform(30,140),r.uniform(-.25,.25),r.uniform(-.25,.25),r.uniform(0,140))):
        wr(line+4*i,fbits(x1))
    method=(4,0,1,2,3,4,5,6,7,17)[(j//3)%10]
    frames=(0,1,5,10,20,60)[(j//7)%6]
    if method in (7,17)and j%11==0:frames=-1
    wr(line+40,frames);wr(line+44,method)
    for timer in (4,line+20):
        age=r.randrange(12)
        for i,val in enumerate((age-1,age,fbits(age+r.choice(FRACTION)),r.choice((0,1,65535,MASK)),r.getrandbits(32))):
            wr(timer+4*i,val)
    return bytes(b),fbits((0.,.25,.5,.99,1.,1.01,1.5,2.)[(j//2)%8])

def tick(b,p,speed):
    n=signed(u(b,p+4));fraction=single(u(b,p+8));normal=f(.99)<speed<f(1.01)
    value=f(fraction+(1. if normal else speed))
    for i,x1 in enumerate((n,n+1 if normal else int(value),fbits(value),0)):w(b,p+4*i,x1)
def interpolate(b,line,speed,trace,stats):
    trace.append(('step',SCALAR,line))
    n=signed(u(b,line+40));method=u(b,line+44)
    stats['method_'+str(method)]+=1
    timer=line+20
    if n>0:
        trace.append(('step',TICK,timer));tick(b,timer,speed)
        if signed(u(b,timer+4))>=n:
            flags=u(b,timer+16);stats['warm_end'if flags&1 else'cold_end']+=1
            for i,x1 in enumerate((n-1,n,fbits(n),0,flags|1)):w(b,timer+4*i,x1)
            w(b,line+40,0);n=0
    start,end=single(u(b,line)),single(u(b,line+4))
    if n==0:stats['complete']+=1;return start if method in (7,17)else end
    stats['moving']+=1
    if method==7:
        value=f(start+end);w(b,line,fbits(value))
    elif method==17:
        delta=single(u(b,line+12));value=f(start+delta)
        w(b,line,fbits(value));w(b,line+12,fbits(f(delta+end)))
    else:
        t=f(single(u(b,timer+8))/n);remaining=method>=4
        k=method-3 if remaining else method
        if remaining:t=f(1.-t)
        v=t
        for _ in range(k):v=f(v*t)
        if remaining:v=f(1.-v)
        value=f(f(f(end-start)*v)+start)
    w(b,line+16,fbits(value))
    return value
def expected(state,a,stats):
    data,speed_bits=state;b=bytearray(data);rate=single(speed_bits);trace=[]
    def value(offset):return u(b,SELF+offset)
    def place(off,token,size,order):
        trace.extend([('lookup',POOL,token)]*2)
        index=token&65535
        if not token or index==65535:stats['missing']+=1;return
        p=slot(index)
        if not b[p+0x644]or get(b,p+0x4d8)!=token:stats['stale']+=1;return
        stats['valid_'+order]+=1
        put(b,p+0x54,fbits(size));put(b,p+0x58,fbits(size))
        b[p+0x614:p+0x620]=vec(b,SELF+off)
    if a==ORIN:
        life=signed(value(0xa0))
        if life>0:
            radius=interpolate(b,SELF+0xa4,rate,trace,stats)
            place(0xdc,value(0xd4),radius,'remote')
            w(b,SELF+0xd8,fbits(radius));w(b,SELF+0xa0,life-1)
            stats['expiry'if life==1 else'live']+=1
        else:stats['negative'if life<0 else'dormant']+=1
    else:
        radius=interpolate(b,SELF+0x6c,rate,trace,stats)
        w(b,SELF+0x9c,fbits(radius))
        b[OFF+0x18:OFF+0x24]=vec(b,PLAYER+0x68c)
        place(0x18,value(0x60),radius,'main')
        for i in range(2):
            p=SELF+0xac+i*12
            for delta in (0,4):w(b,p+delta,fbits(f(signed(u(b,PLAYER+0x778+0x128*i+delta)))/128.))
            w(b,p+8,0);place(0xac+i*12,value(0xa4+4*i),radius,'satellite'+str(i))
        trace.append(('step',TICK,SELF+4));tick(b,SELF+4,rate)
    return (bytes(b),speed_bits),tuple(trace),0
def invoke(c,state,a,j):
    data,speed=state;c.write(LOCAL,data);c.v.mem_write(c.addr[SPEED],word(speed))
    c.logs.clear();c.stores.clear()
    ret=c.call(a,ecx=SELF,clobber=j,limit=180000)
    check(get(c.read(c.addr[SPEED],4))==speed and get(c.read(c.addr[MANAGER],4))==POOL,'global state changed')
    return ((c.read(LOCAL,TOTAL),speed),tuple(c.logs),ret),tuple(c.stores)
def signature(ans):
    (data,rate),events,result=ans
    return hashlib.sha256(data+word(rate)+repr((events,result)).encode()).digest()
def direct(seed,n):
    plan,cs=start()
    for c in cs.values():setup(c,plan)
    obs={};bad={}
    for a in (ORIN,SUIKA):
        h=hex(a);correct=hashlib.sha256();stats=Counter()
        hashes,stores=({m:hashlib.sha256()for m in cs}for _ in range(2))
        hooks={};blocks={}
        for m,c in cs.items():
            addr=c.addr[a];c.width=plan['procedures'][h]['length']if m=='R'else c.img.procs[addr][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=addr,end=addr+c.width-1)
        for j in range(n):
            initial=sample(seed,j,a);want=expected(initial,a,stats);correct.update(signature(want))
            for m,c in cs.items():
                current,writes=invoke(c,initial,a,j)
                hashes[m].update(signature(current));stores[m].update(repr(writes).encode())
                if m=='R':order=writes
                if current!=want or writes!=order:
                    problem=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,
                        offset=mismatch(want[0][0],current[0][0]),wanted=want[1],events=current[1],
                        return_code=current[2],write_delta=next((i for i,v in enumerate(zip(order,writes)) if v[0]!=v[1]),None))))
                    problem['n']+=1
        for m,c in cs.items():c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,c.width)
        obs[h]=dict(cases=n,failures=sum(t['n']for t in bad.get(h,{}).values()),models=[],paths=stats,
            expected=correct.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},
            writes={m:t.hexdigest()for m,t in stores.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=bad,summary=dict(cases=n*2,roots=2,invocations=sum(c.calls for c in cs.values()),failures=sum(r['failures']for r in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
