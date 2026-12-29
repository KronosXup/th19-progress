"""Verify virtual receiver replacement and real timer ticks. No renderer or device calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_screenflow_visual import *
def callbacks(c,owner=ROOT,head=CHILD,next_child=OTHER,backend=MEM,vt=VT,port=STUB):
    init(c,(ANIMATION,STEPS,SPEED))
    c.v.mem_write(c.addr[ANIMATION],word(backend))
    c.owner=owner;c.side=backend+0x710;c.kill=False
    if port==STUB:c.v.mem_map(port,4096,UC_PROT_READ|UC_PROT_EXEC)
    def method(v,p,n,slot):
        target=v.reg_read(CX);sp=v.reg_read(SP)
        check(target in (head,next_child) and get(c.read(target,4))==vt,'receiver mismatch')
        check(target==get(c.read(owner+20,4)),'stale receiver after exchange')
        c.virtual.append((slot,target,get(c.read(c.side,4)),get(c.read(owner+32,4))))
        key=target+4*slot+4
        c.write(key,word(get(c.read(key,4))+1))
        if slot==2 and c.exchange:c.write(owner+20,word(next_child))
        v.reg_write(AX,c.status if slot==2 else 0xff00cc33);v.reg_write(CX,0xd1420071)
        v.reg_write(DX,0x4094f85b);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
    def timer(v,p,n,_):
        check(v.reg_read(CX)==owner+28,'clock address')
        c.virtual.append(('clock',))
    for k in (2,3,4):
        p=port+32*k;c.v.hook_add(UC_HOOK_CODE,method,k,begin=p,end=p)
        c.write(vt+4*k,word(p))
    p=c.addr[CLOCK];c.v.hook_add(UC_HOOK_CODE,timer,begin=p,end=p)

def guard(c):
    callbacks(c)
    def monitor(v,k,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK:return
        check((p==c.side and n==4)or(ROOT+28<=p and p+n<=ROOT+44),'write outside callback')
        c.changes.append((p,n,x&((1<<(n*8))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,monitor)

def sample(r,j):
    b=bytearray(r.randbytes(EXTENT))
    def putv(p,x):put(b,p-DATA,x)
    for p in (CHILD,OTHER):putv(p,VT)
    for k in (2,3,4):putv(VT+4*k,STUB+32*k)
    putv(ROOT+20,(0,CHILD,CHILD,OTHER)[j%4]);putv(ROOT+56,j&1)
    cur=r.choice([-30,-1,0,1,30,65437]);v=f(cur+r.choice([.0,.25,.75]))
    for off,z in enumerate([cur-1,cur,fbits(v),(0,1,2,MASK)[(j//4)%4],r.getrandbits(32)]):putv(ROOT+28+off*4,z)
    rate=(None,.0,1.,.99,1.01,1.25,-.5,.75)[(j//7)%8]
    return bytes(b),None if rate is None else f(rate)
def predict(b,h,rate,result,swap,stats):
    data=bytearray(b);events=[];writes=[]
    def read(p):return get(data,p-DATA)
    def assign(p,x):
        put(data,p-DATA,x);writes.append((p,4,x&MASK))
    def call(k):
        ptr=read(ROOT+20)
        events.append((k,ptr,read(MEM+0x710),read(ROOT+32)));stats[str(k)]+=1
        offset=ptr+4+4*k;put(data,offset-DATA,read(offset)+1)
        if k==2 and swap:
            put(data,ROOT+20-DATA,OTHER)
            stats['changed']+=int(ptr!=OTHER)
    if not read(ROOT+20):stats['no_child']+=1
    if h==DRAW:
        if read(ROOT+20):call(3)
    else:
        assign(MEM+0x710,read(ROOT+56))
        if read(ROOT+20):
            call(2)
            if result:call(4)
            else:stats['no_advance']+=1
        events.append(('clock',));stats['clock']+=1
        tick=ROOT+28;cur=signed(read(tick+4));frac=single(read(tick+8))
        if read(tick+12):assign(tick+12,0)
        assign(tick,cur)
        unit=rate is None or f(.99)<rate<f(1.01)
        next_time=f(frac+(1. if unit else rate))
        put(data,tick+4-DATA,cur+1 if unit else int(next_time));put(data,tick+8-DATA,fbits(next_time))
        stats['unit'if unit else 'fraction']+=1
    return bytes(data),events
def run(seed,n):
    plan,cs=start();bad={};obs={}
    if hex(TICK) not in plan['procedures']:return obs,bad
    for c in cs.values():guard(c)
    for h in (TICK,DRAW):
        paths=Counter();r=keyed(seed,'dynamic/'+hex(h));truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
        for j in range(n):
            b,rate=sample(r,j)
            val=fbits(1. if rate is None else rate)
            for c in cs.values():
                c.write(DATA,b);c.v.mem_write(c.addr[SPEED],word(val));c.v.mem_write(c.addr[STEPS],word(0 if rate is None else c.addr[SPEED]))
            for k in (0,1):
                status=(0,1,256,MASK)[(j//4+k)%4];swap=bool(k==0 and j%4==1)
                b,events=predict(b,h,rate,status,swap,paths)
                truth.update(b+word(1)+repr(events).encode())
                for m,c in cs.items():
                    c.changes=[];c.virtual=[];c.status=status;c.exchange=swap
                    value=c.call(h,args=(ROOT,),pop=0,clobber=j*2+k)
                    actual=c.read(DATA,EXTENT)
                    hashes[m].update(actual+word(value)+repr(c.virtual).encode())
                    check(c.read(c.addr[ANIMATION],4)==word(MEM) and get(c.read(c.addr[STEPS],4))==(0 if rate is None else c.addr[SPEED]) and
                          c.read(c.addr[SPEED],4)==word(val),'globals changed')
                    if m=='R':old=c.changes
                    if b!=actual or value!=1 or events!=c.virtual or c.changes!=old:
                        note(bad,h,m,j*2+k,dict(offset=mismatch(b,actual),events=c.virtual,expected=events,writes=c.changes,correct=old))
        obs[hex(h)]=report(cs,plan,h,paths,n*2,bad,truth,hashes,['external dynamic child virtual methods'])
    return obs,bad
if __name__=='__main__':
    obs,bad=run(sys.argv[1],int(sys.argv[2]))
    print(json.dumps(dict(summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),failures=len(bad)),observations=obs,differences=bad)))
