"""Three independent float quotients with a hidden result slot, plus live caller and recovery checks."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from collections import Counter
import math

DIV=0x407350
CLIENT=1  # Local test-only integer key for the actual exported C++ caller.
SIZE=384
# Each site has LEA local / PUSH local / MOVSS XMM2, two / MOV ECX, receiver / CALL.
SITES=((0x4ee10f,-0x80,None),(0x4eed20,-0x58,-0x30),(0x524c11,-0x78,12),(0x525070,-0x60,12))
ACCESS=[('read',k,4)for k in (0,4,8)]+[('write',k,4)for k in (0,4,8)]


def prepare(c):
    c.client=False;c.inside=False
    c.pc=c.addr[DIV];c.trace=[]
    c.body=body_bytes(c,DIV)
    if c.mode!='R':
        check(CLIENT not in c.addr,'client key already used')
        c.addr[CLIENT]=c.img.symbols['_divide_vec']
        c.wrapper_n=c.img.procs[c.addr[CLIENT]][0][1]

    def code(vm,ip,n,opaque):
        if ip==c.pc:
            check(not c.inside,'reentered divider')
            c.inside=True
            pointer=get(c.read(vm.reg_read(SP)+4,4))
            check(vm.reg_read(CX)==c.src and vm.reg_read(X0+2)&MASK==c.divisor,'receiver or XMM2')
            if c.client:
                check(STACK-65536<=pointer and pointer+12<=STACK,'caller missing stack object')
                c.dst=pointer
            check(pointer==c.dst,'unexpected hidden result slot')
            c.entered+=1
        if c.inside:
            check(c.pc<=ip and ip+n<=c.pc+c.body,'outside divider')
            if ip+n==c.pc+c.body:
                check(vm.reg_read(AX)==c.dst,'hidden result not returned in EAX')
                c.returned=c.read(c.dst,12)
                c.inside=False
        elif c.client:
            if c.mode=='R':check(c.site-15<=ip and ip+n<=c.site+5,'escaped call-site slice')
            else:check(c.addr[CLIENT]<=ip and ip+n<=c.addr[CLIENT]+c.wrapper_n,'escaped C++ wrapper')
        else:raise ValueError('unexpected instruction')
    def read(vm,kind,p,n,value,o):
        if not c.inside:return
        if c.src<=p and p+n<=c.src+12:
            c.trace.append(('read',p-c.src,n));return
        check(STACK-65536<=p and p+n<=STACK,'read other than source or frame')
    def write(vm,kind,p,n,value,o):
        if c.inside and c.dst<=p and p+n<=c.dst+12:
            c.trace.append(('write',p-c.dst,n));return
        if STACK-65536<=p and p+n<=STACK:return
        check(c.client and not c.inside and c.mode!='R' and c.out<=p and p+n<=c.out+12,'stray object write')
    c.v.hook_add(UC_HOOK_CODE,code)
    c.v.hook_add(UC_HOOK_MEM_READ,read)
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)


def values(r,i):
    # Use exact binary32 operands, including signed zero and boundaries near one.
    special=(0,0x80000000,0x3f800001,0xbf7fffff,0x3f800000,0x40000000,0x4b7fffff)
    if i%5==0:return [special[(i+j)%len(special)]for j in range(3)]
    return [fbits(r.uniform(-1.0e6,1.0e6))for _ in range(3)]


def divisor(r,i):
    if i%2==0:return fbits(2.)
    return fbits(r.choice((-2.,-1.,.125,3.,7.,-11.,r.uniform(.125,1024.))))


def source(r,i,off):
    data=bytearray(r.randbytes(SIZE))
    for k,bits in enumerate(values(r,i)):put(data,off+4*k,bits)
    return bytes(data)


def expected(data,src,dst,d):
    after=bytearray(data)
    for i in (0,4,8):
        x1=single(get(data,src+i));x2=single(d)
        check(math.isfinite(x1) and math.isfinite(x2) and x2!=0,'value domain')
        put(after,dst+i,fbits(x1/x2))
    return bytes(after)+word(DATA+dst)+repr(ACCESS).encode()


def begin(c,src,dst,d,client):
    c.src=DATA+src;c.dst=DATA+dst;c.out=DATA+dst;c.divisor=d;c.client=client
    c.trace.clear();c.entered=0;c.returned=None
    check(not c.inside,'incomplete call')


def call_divide(c,src,dst,d,i):
    begin(c,src,dst,d,False)
    args=(c.dst,)
    fp=(0x42f40000+i,0x4115abcd-i,d,0xc3010100+i)
    r=c.call(DIV,c.src,0x87654321^i,args,fp,clobber=i,limit=64)
    check(c.entered==1 and not c.inside and r==c.dst and c.returned==c.read(c.dst,12),'bad return')
    return c.read(DATA,SIZE)+word(r)+repr(c.trace).encode()


def test(seed,n):
    plan,cpus=start()
    for c in cpus.values():prepare(c)
    reference=hashlib.sha256();actual={k:hashlib.sha256() for k in cpus}
    r=keyed(seed,'vec3/div');bad={};h=hex(DIV);stats=Counter()
    for j in range(n):
        src=4*r.randrange(4,31);dst=4*r.randrange(50,85)
        if j%2:src,dst=dst,src
        data=source(r,j,src);d=divisor(r,j)
        stats['original_two' if d==fbits(2.) else 'alternate']+=1
        stats['negative_divisor']+=int(single(d)<0)
        stats['negative_zero_input']+=int(any(get(data,src+i)==0x80000000 for i in (0,4,8)))
        want=expected(data,src,dst,d);reference.update(want)
        for m,c in cpus.items():
            c.write(DATA,data);got=call_divide(c,src,dst,d,j);actual[m].update(got)
            if got!=want:
                row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,src=src,dst=dst,divisor=d,
                    first_difference=mismatch(want,got),observed_trace=c.trace[:],wanted=ACCESS)))
                row['n']+=1
    hashes={k:v.hexdigest()for k,v in actual.items()}
    check(bad or set(hashes.values())=={reference.hexdigest()},'hidden divergence')
    blocks={k:c.seen(DIV,c.body)for k,c in cpus.items()}
    failures=sum(t['n']for t in bad.get(h,{}).values())
    obs=dict(cases=n,failures=failures,hashes=hashes,expected=reference.hexdigest(),paths=stats,
             models=[],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    check(sum(c.calls for c in cpus.values())==n*3,'incomplete calls')
    return dict(observations={h:obs},differences=bad,summary=dict(roots=1,cases=n,invocations=3*n,failures=failures))


def client(c,data,src,dst,j):
    # Retail executes real instructions from the LEA to the return from this call.
    # The compiled customer directly uses the normal C++ by-value method.
    d=fbits(2.);begin(c,src,dst,d,True)
    c.write(DATA,data)
    if c.mode=='R':
        c.site,offset,where=SITES[j%len(SITES)]
        v=c.v;frame=STACK-8192-4*(j%13);sp=STACK-16384-4*(j%17)
        arena=frame-256
        v.mem_write(arena,bytes([0x7b])*512)
        v.mem_write(sp-64,bytes([0x7c])*128)
        v.reg_write(x.UC_X86_REG_EBP,frame);v.reg_write(SP,sp)
        v.reg_write(x.UC_X86_REG_EBX,frame+80)
        v.reg_write(X0+2,0xc0800000);v.reg_write(x.UC_X86_REG_MXCSR,0x1f80)
        v.mem_write(frame+(92 if where is None else where),word(c.src))
        before=c.read(arena,512)
        v.emu_start(c.site-15,c.site+5,count=96)
        check(v.reg_read(IP)==c.site+5 and v.reg_read(SP)==sp and v.reg_read(x.UC_X86_REG_EBP)==frame,
              'legacy caller stack')
        check(c.dst==frame+offset and v.reg_read(AX)==c.dst and c.read(DATA,SIZE)==data,'legacy receiver or return')
        check(c.read(arena,512)==before[:256+offset]+c.returned+before[268+offset:],'caller local overrun')
        actual=c.returned
    else:
        c.call(CLIENT,args=(c.out,c.src,d),pop=0,fp=(0,0,0xc0800000),clobber=j,limit=96)
        actual=c.read(c.out,12)
        check(c.read(DATA,SIZE)==data[:dst]+actual+data[dst+12:],'public wrapper overrun')
    check(c.entered==1 and not c.inside and c.trace==ACCESS and c.returned==actual,'not the real divider')
    return actual


def replay(seed,n):
    plan,cpus=start()
    for c in cpus.values():prepare(c)
    r=keyed(seed,'vec3/customer')
    truth=hashlib.sha256();actual={k:hashlib.sha256()for k in cpus}
    stats=Counter();sites=Counter()
    for j in range(n):
        src,dst,follow,pred=32,112,192,272
        data=source(r,j+1,src);d=divisor(r,j)
        one=expected(data,src,dst,fbits(2.));two=expected(one[:SIZE],dst,follow,d)
        wrong=expected(data,src,pred,fbits(-3.))
        original=data
        data=data[:pred]+bytes(b^255 for b in wrong[pred:pred+12])+data[pred+12:]
        one=expected(data,src,dst,fbits(2.));two=expected(one[:SIZE],dst,follow,d)
        want=one[dst:dst+12]+one+two;truth.update(want)
        sites[hex(SITES[j%4][0])]+=1
        for m,c in cpus.items():
            returned=client(c,data,src,dst,j)
            check(returned==one[dst:dst+12],'client result')
            c.write(DATA,data);start_buf=c.read(DATA,SIZE)
            x1=call_divide(c,src,dst,fbits(2.),j);middle=c.read(DATA,SIZE)
            x2=call_divide(c,dst,follow,d,j)
            check(x1==one and x2==two,'direct division')
            c.write(DATA,middle)
            check(call_divide(c,dst,follow,d,j+1)==two,'midpoint correction')
            stats['midpoint']+=1
            c.write(DATA,start_buf)
            call_divide(c,src,pred,fbits(-3.),j)
            speculative=c.read(DATA,SIZE)
            check(speculative[pred:pred+12]!=start_buf[pred:pred+12],'bad negative control')
            c.write(DATA,start_buf)
            x1=call_divide(c,src,dst,fbits(2.),j+2)
            x2=call_divide(c,dst,follow,d,j+2)
            got=returned+x1+x2
            check(got==want,'prediction correction')
            actual[m].update(got);stats['corrected']+=1
            c.write(DATA,start_buf[:pred]+speculative[pred:pred+12]+start_buf[pred+12:])
            check(mismatch(call_divide(c,src,dst,fbits(2.),j+3),one)==pred,'missing vector restore undetected')
            stats['omitted_vector']+=1
    hashes={k:v.hexdigest()for k,v in actual.items()}
    check(set(hashes.values())=={truth.hexdigest()} and len(sites)==4,'incomplete histories')
    count=sum(c.calls for c in cpus.values())+sum(sites.values())
    check(count==3*8*n,'incorrect invocation accounting')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=count,failures=0),differences={},
                expected=truth.hexdigest(),hashes=hashes,sites=sites,history=stats,additional_credit=0,
                scope='Retail LEA, PUSH, MOVSS and receiver load through the return. Rebuilt clients call their own internal method. No surrounding game-state execution.')


# Count only the method bodies, not the C++ calling wrappers.
TRACK=0x411260
SAMPLE=0x413df0
ZERO_WIDTH={TRACK:104,SAMPLE:36}

def body_bytes(c,a):
    if c.mode=='R':return load('plan')['procedures'][hex(a)]['length']
    return c.img.procs[c.addr[a]][0][1]

def stores(a):
    if a==TRACK:
        return [(i,4,0)for i in range(0,84,4)]+[(84,8,0)]+[(i,4,0)for i in range(92,104,4)]
    return [(i,4,0)for i in range(0,36,4)]

def watch(c):
    c.writes=[]
    def peek(v,k,p,n,value,data):
        check(STACK-65536<=p and p+n<=STACK,'read before initialization')
    def save(v,k,p,n,value,data):
        if STACK-65536<=p and p+n<=STACK:return
        check(c.start<=p and p+n<=c.start+c.length,'store outside the object')
        c.writes.append((p-c.start,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_READ,peek)
    c.v.hook_add(UC_HOOK_MEM_WRITE,save)

def direct(seed,n):
    q=test(seed,n)
    plan,cpus=start()
    for c in cpus.values():watch(c)
    rng=keyed(seed,'point-sample/track-default')
    for a,width in ZERO_WIDTH.items():
        h=hex(a);truth=hashlib.sha256();actual={m:hashlib.sha256()for m in cpus};paths=Counter()
        for j in range(n):
            buf=rng.randbytes(SIZE)
            off=4*rng.randrange(1,(SIZE-width)//4)
            if j%16==0:off=0
            if j%16==1:off=SIZE-width
            if j%16==2:buf=bytes([255])*SIZE
            paths['align_'+str(off%16)]+=1
            paths['edge']+=int(off==0 or off+width==SIZE)
            want=buf[:off]+bytes(width)+buf[off+width:]+word(DATA+off)+repr(stores(a)).encode()
            truth.update(want)
            for m,c in cpus.items():
                c.write(DATA,buf);c.start=DATA+off;c.length=width;c.writes.clear()
                ret=c.call(a,c.start,edx=rng.getrandbits(32),fp=(rng.getrandbits(128),),clobber=j,limit=64)
                seen=c.read(DATA,SIZE)+word(ret)+repr(c.writes).encode()
                actual[m].update(seen)
                if seen!=want:
                    r=q['differences'].setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(want,seen),writes=list(c.writes)))
                    r['n']+=1
        b={m:c.seen(a,body_bytes(c,a))for m,c in cpus.items()}
        lost=sum(r['n']for r in q['differences'].get(h,{}).values())
        q['observations'][h]=dict(cases=n,failures=lost,hashes={m:t.hexdigest()for m,t in actual.items()},
            expected=truth.hexdigest(),paths=paths,models=[],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'])
        for k,v in dict(roots=1,invocations=3*n,cases=n,failures=lost).items():q['summary'][k]+=v
    return q
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
