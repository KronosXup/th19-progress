"""Compare full initialized objects, arena bytes including guards, two mutexes and effect-call order.
The original uses its own memset, RNG, clock, lock and effect paths. The candidates use compiled single-block
storage and the byte-fill implementation. Only the original OS and process allocator boundaries are serviced."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE
OBJ=DATA+0x200
POS=DATA+0x920
BUFFER=DATA+0x4000
SIZE=0x640
MAX=0x2000
BASE=DATA+0x100
LOCKS=(0x62ad48,0x62aef8)
ENTER=0x46230c
LEAVE=0x46231d
THROW=0x4627e2
RNG=0x5c6638
NEXT=0x402540
NEW=0x47a4d0
DELETE=0x47a4db
FILL=0x465370
FADE=0x4048f0
SERVICE=0x3500000
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
EXPECTED={'timed_buffer':0x193c,'ramp_a':0x31c,'ramp_b':0x31c,'contact':0x108,'trail':0x418,'burst':0xa24}
MEMSIZE=POS+32-BASE
def configure(c):
    c.v.hook_del(c.hook)
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0x24,word(41))
    c.address_locks={c.addr[a]:i for i,a in enumerate(LOCKS)}
    c.arena=None if c.mode=='R'else c.img.symbols['_arena']
    for p in (*c.address_locks,c.addr[RNG],c.arena):
        if p is None:continue
        check(p>=c.img.code_end,'runtime in code')
        c.v.mem_protect(p&~4095,((p+48+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.system=Counter();c.held=set();c.operations=[];c.heap=BUFFER;c.used=0
    for p in c.address_locks:c.v.mem_write(p,LOCK_INIT)
    def return_boundary(v,sp,value,pop=0):
        ret=get(c.read(sp,4));check(c.img.code(ret),'unexpected service return address')
        v.reg_write(AX,value);v.reg_write(SP,sp+4+pop*4);v.reg_write(IP,ret)
    def event(v,p,n,a):
        sp=v.reg_read(SP)
        arg=get(c.read(sp+4,4))
        if a in (ENTER,LEAVE):
            c.operations.append(('enter' if a==ENTER else 'leave',c.address_locks[arg]))
        elif a==NEXT:
            check(v.reg_read(CX)==c.addr[RNG],'non-RNG4')
            c.operations.append(('draw',get(c.read(c.addr[RNG]+4,4))))
        elif a==FILL:
            args=struct.unpack('<3I',c.read(sp+4,12))
            c.operations.append(('fill',*args))
        elif a==NEW:
            c.operations.append(('reserve',arg))
            if c.mode=='R':
                check(not c.used and 0<arg<=MAX,'allocation invalid');c.used=arg
                return_boundary(v,sp,c.heap)
        elif a==DELETE:
            c.operations.append(('free',arg))
            if c.mode=='R':
                check(c.used and arg==c.heap,'invalid release');c.used=0
                return_boundary(v,sp,0)
        elif a==FADE:
            check(v.reg_read(CX)==OBJ,'wrong fade object')
            c.operations.append(('fade',*struct.unpack('<4I',c.read(sp+4,16))))
        elif a==THROW:
            raise AssertionError('exception on valid input')
    for a in (ENTER,LEAVE,NEXT,NEW,DELETE,FILL,FADE,THROW):
        q=c.addr[a];c.v.hook_add(UC_HOOK_CODE,event,a,begin=q,end=q)
    if c.mode=='R':
        c.v.mem_map(SERVICE,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,k):
            sp=v.reg_read(SP);c.system[k]+=1
            if k=='GetCurrentThreadId':return return_boundary(v,sp,41)
            lock=get(c.read(sp+4,4))-8;check(lock in c.address_locks,'bad lock')
            if k.startswith('Acquire'):
                check(lock not in c.held,'nested lock');c.held.add(lock)
            else:
                check(lock in c.held,'release before acquire');c.held.remove(lock)
            return_boundary(v,sp,0,1)
        for j,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            slot=[k for k,w in c.img.imports.items() if w==('kernel32.dll',name)]
            check(len(slot)==1,'missing system service '+name)
            q=SERVICE+32*j;c.v.mem_write(slot[0],word(q));c.v.hook_add(UC_HOOK_CODE,system,name,begin=q,end=q)
def fp(n):return single(fbits(n))
def time_fields(buf,p,n):
    flags=get(buf,p+16)
    if not flags&1:put(buf,p+12,0);put(buf,p+16,flags|1)
    put(buf,p,n-1);put(buf,p+4,n);put(buf,p+8,fbits(n))
def model(r,k,j):
    src=bytearray(r.randbytes(MEMSIZE));dst=src.copy();field=OBJ-BASE;pt=POS-BASE
    offset=r.choice([0,4,8,12,16,32,48])
    address=BUFFER+offset
    num=EXPECTED.get(k,r.randint(1,MAX));size=num+32
    heap=r.randbytes(size);mem=bytearray(heap)
    side=r.choice([0,1,-1,2,255,MASK])
    for i in (0,4,8):
        v=fbits(r.uniform(-20000,20000))if j%4 else r.choice([0,0x80000000,1,0x7f7fffff,0xff7fffff])
        put(src,pt+i,v);put(dst,pt+i,v)
    seed=r.choice([0,1,2147483646,MASK,r.getrandbits(32)])
    limit=r.choice([3,7,256,65535,0xffff00,2147483647,0xffffffff])
    rng=struct.pack('<6I',r.getrandbits(32),seed,r.getrandbits(32),r.getrandbits(32),limit,r.getrandbits(32))
    stream=bytearray(rng);events=[]
    init_used=0;ret=0;pop=0
    if k=='release':
        empty=(j&1)==0;init_used=0 if empty else num
        if not empty:events=[('enter',0),('free',address),('leave',0)]
        args=(0 if empty else address,);pop=1;final_used=0;ret=None
    else:
        events=[('enter',0),('reserve',num),('leave',0)];final_used=num
        if k=='reserve':args=(num,r.getrandbits(32));ret=address;pop=2
        else:
            put(dst,field+0x570,address);put(dst,field+0x574,num)
            skip=8 if k in ('ramp_a','contact')else 0
            leave=4 if k in ('ramp_b','burst')else 0
            events.append(('fill',address+skip,0,num-skip-leave));buf=bytearray(num)
            args=(OBJ,POS,side)
            if k=='timed_buffer':time_fields(buf,0x1928,0)
            else:
                events.extend([('draw',seed),('enter',1),('leave',1)])
                step=seed*48271%2147483647
                put(stream,4,step);put(stream,20,step)
                den=fp(fp(fp(limit)*.5)-1.)
                angle=fp(fp(fp(fp(step%limit)/den)-1.)*single(0x40490fdb))
                theta={'ramp_a':0x300,'ramp_b':0x300,'trail':0x400,'contact':0xf0,'burst':0xa08}[k]
                put(buf,theta,fbits(angle));time_fields(buf,theta+4,1)
                put(dst,field+0x18,19 if k in ('contact','ramp_a') else 15)
                dst[field+0x4cd]=1
                dst[field+0x614:field+0x620]=src[pt:pt+12]
                if k in ('ramp_a','ramp_b','contact'):dst[field+0x4bb]=int(k=='ramp_b')
                if k in ('ramp_a','ramp_b'):
                    for i in range(64):
                        at=0x200+4*i
                        put(buf,at,0xff505050 if k=='ramp_a' else 0xff0080ff)
                        if i<8:buf[at+(2 if k=='ramp_b' else 0)]=255-i*32
                        if i>=32:buf[at+3]=(255-(i-32)*16)&255
                if k=='ramp_b':
                    put(buf,0x318,side)
                    put(buf,0,fbits(single(get(src,pt))+(164 if side==0 else 476)))
                    put(buf,4,fbits(single(get(src,pt+4))+16))
                    events.append(('fade',64,0,255,0))
                    for p,v in [(0x140,255),(0x144,0),(0x150,255),(0x168,64),(0x16c,0)]:put(dst,field+p,v)
                    time_fields(dst,field+0x154,0)
                elif k=='contact':
                    for i in range(20):
                        at=0xa0+4*i;buf[at:at+4]=src[pt+12:pt+16]
                        if i>=10:buf[at+3]=255-(i-10)*24
                elif k=='trail':
                    buf[0x300:0x3c0]=struct.pack('<fff',-3,0,-16)*16
                elif k=='burst':
                    put(buf,0xa20,side)
                    buf[0x780:0x960]=struct.pack('<fff',0,0,4)*40
                    put(buf,0x960,fbits(fp(single(0x40490fdb)/180)*10))
            mem[16:16+num]=buf
    initial=(bytes(src),bytes(heap),rng,init_used)
    expected=(bytes(dst),bytes(mem),bytes(stream),final_used,ret,events)
    return address,dict(args=args,pop=pop,limit=170000),initial,expected
def bundle(x):
    return b''.join(x[:3])+repr(x[3:]).encode()
def test(seed,count):
    plan,cpus=start()
    for c in cpus.values():configure(c)
    obs={};issues={};n=0
    for h,row in plan['procedures'].items():
        if h not in ['0x4d7440', '0x4d74a0', '0x4d9880', '0x4da930', '0x4daaf0', '0x4dafd0', '0x4dc010', '0x4dc510']:continue
        r=keyed(seed,h);a=int(h,16);k=row['details']['kind']
        paths=Counter();fails=0;exp=hashlib.sha256();digest={m:hashlib.sha256()for m in cpus}
        hooks={}
        for m,c in cpus.items():
            p=c.addr[a];hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+row['length']-1)
        for j in range(count):
            addr,args,initial,expected=model(r,k,j)
            src,heap,rng,used=initial;paths.update(z[0]for z in expected[-1]);exp.update(bundle(expected));n+=1
            for m,c in cpus.items():
                c.heap=addr;c.used=used;c.operations.clear()
                c.write(BASE,src);c.write(addr-16,heap);c.v.mem_write(c.addr[RNG],rng)
                if c.arena:c.v.mem_write(c.arena,word(addr)+word(MAX)+word(used))
                result=c.call(a,**args,clobber=j)
                actual=(c.read(BASE,len(src)),c.read(addr-16,len(heap)),c.read(c.addr[RNG],24),
                    get(c.read(c.arena+8,4))if c.arena else c.used,None if expected[4]is None else result,list(c.operations))
                check(not c.held and all(c.read(x,48)==LOCK_INIT for x in c.address_locks),'lock drift')
                digest[m].update(bundle(actual))
                if expected!=actual:
                    fails+=1;off=mismatch(bundle(expected),bundle(actual))
                    first=[mismatch(x,y) if ix<3 else (x,y) for ix,(x,y)in enumerate(zip(expected,actual)) if x!=y]
                    issues.setdefault(h,{}).setdefault(m,dict(case=j,range=off,
                        expected=bundle(expected)[off:off+16].hex() if off is not None else None,observed=bundle(actual)[off:off+16].hex() if off is not None else None,
                        components=[i for i in range(len(actual))if actual[i]!=expected[i]],delta=first))
        seen={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m])
            seen[m]=c.seen(a,row['length']if m=='R'else c.img.procs[c.addr[a]][0][1])
        obs[h]=dict(cases=count,failures=fails,models=row['details']['models'],paths=paths,expected=exp.hexdigest(),hashes={m:q.hexdigest()for m,q in digest.items()},blocks=seen,
            same_observed_blocks=all(seen[m]['blocks']==seen['R']['blocks']for m in 'AB'))
    return dict(observations=obs,differences=issues,os=cpus['R'].system,
        summary=dict(cases=n,invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(x['failures']for x in obs.values()),models=['allocator interface','thread identity','SRW mutex']))
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
