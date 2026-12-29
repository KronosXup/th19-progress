"""On each CPU execute the actual slot selector, numeric functions and postfix update.
All expectations are computed from the inputs, including the early out, signed zeros and exact threshold."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
import math
from collections import Counter
AT,STEP,ABS,ARG,SQRT,ROOT,SPEED,SLOT=0x40d270,0x4026c0,0x47a640,0x47a500,0x47a200,0x405000,0x5c6418,0x596da0
LONG=(0x4f0c80,0x4f0eb0)
SHORT=(0x525900,0x52e540,0x52e6c0)
ALL=SHORT+LONG
INDEX=dict(zip(ALL,(1,10,1,10,1)))
E=0x38d1b717
RATES=(1.,0.,.25,1.5,single(fbits(.99)),single(fbits(1.01)),single(fbits(.99)+1),single(fbits(1.01)-1),-.5,2.)
def f(x):return single(fbits(x))
def record(a):
    # extent, start of effects, active flags, velocity, scalar, angle
    return (0x1088,0xae8,0x6a8,0x65c,0x668,0x670)if a in LONG else (0x828,0x98,0x820,0x6c,0x84,0x78)
def prepare(c):
    c.v.hook_del(c.hook);c.events=[];c.bad=[];c.writes=[]
    gs=c.addr[SPEED]
    check(c.read(gs,4)==word(fbits(1.)) and get(c.read(c.addr[SLOT],4))==gs and c.addr[SLOT] in c.img.reloc,'incorrect live time source')
    check(not c.img.code(gs),'rate storage')
    c.v.mem_protect(gs&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    def writes(v,t,p,n,value,d):
        if STACK-65536<=p and p+n<=STACK:return
        if p<c.base or p+n>c.base+c.size:c.bad.append((hex(p),n));return
        c.writes.append((p-c.base,n))
    def mark(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k==AT:c.events.append((k,cx-c.base,get(c.read(sp+4,4))))
        if k==STEP:c.events.append((k,cx-c.base))
        if k==ROOT:c.events.append((k,v.reg_read(X0)&MASK))
        if k in (ABS,ARG,SQRT):
            count=2 if k==ARG else 1
            args=struct.unpack('<'+'d'*count,c.read(sp+4,count*8))
            check(all(math.isfinite(x)and x==f(x) for x in args),'not extended binary32 operands')
            c.events.append((k,*[fbits(x)for x in args]))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    for k in (AT,STEP,ABS,ARG,SQRT,ROOT):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,mark,k,begin=p,end=p)
def input_data(r,a,j):
    size,origin,flags,vec,scalar,angle=record(a);offset=origin+INDEX[a]*80
    b=bytearray(r.randbytes(size+32))
    now=(j%13)-5 if j%3 else r.randrange(-400,1200)
    life=now+[0,-2,1,2,3,4,9,1,1,5,7,9,12][j%13]
    tick=f(now+(.0,.25,.875,-.5)[j%4])
    vals=(now-1,now,fbits(tick),[0,1,65535,MASK,0,12][j%6],r.getrandbits(32))
    for i,n in enumerate(vals):put(b,16+offset+4*i,n)
    put(b,16+offset+52,life)
    mark=(2 if INDEX[a]==1 else 21)
    low=get(b,16+flags)
    put(b,16+flags,(low|(1<<mark))if (j//2)%2 else low&~(1<<mark))
    rate=RATES[(j//3)%len(RATES)]
    edge=[(0.,0.),(-0.,-0.),(single(E-1),0.),(single(E),-single(E)),(-single(E+1),-0.),(0.,single(E+1)),(0.,-single(E+1)),
          (3.,4.),(-3.,4.),(-4.,0.),(-4.,-0.),(4.,-0.),(-0.,4.),(1.,1.),(-1.,-1.)]
    q=j%31
    if q<len(edge):
        x,y=edge[q];vx=math.copysign(0.,x);vy=math.copysign(0.,y)
    else:x,y,vx,vy=[f(r.uniform(-6.,6.))for _ in range(4)]
    z,vz=[f(r.uniform(-4.,4.))for _ in range(2)]
    for idx,v in enumerate((x,y,z)):put(b,16+vec+4*idx,fbits(v))
    for idx,v in enumerate((vx,vy,vz)):put(b,16+offset+40+4*idx,fbits(v))
    for k in (angle,scalar,offset+20):put(b,16+k,fbits(r.uniform(-12.,12.)))
    return bytes(b),rate
def expected(a,b,rate):
    size,origin,flags,vec,scalar,angle=record(a);idx=INDEX[a];effect=origin+idx*80
    def u(k):return get(b,16+k)
    def val(k):return single(u(k))
    post=bytearray(b)
    def store(k,x):put(post,16+k,fbits(x))
    slot=(AT,origin,idx);seq=[slot,slot]
    bit=2 if idx==1 else 21
    cur=signed(u(effect+4));limit=signed(u(effect+52))
    if cur>=limit:
        put(post,16+flags,u(flags)&~(1<<bit))
        mark='expired_active'if u(flags)&(1<<bit)else'expired_clear'
        return bytes(post),1,seq,mark,[(flags,8)]
    seq.extend([slot,slot])
    store(scalar,f(rate*val(effect+20))+val(scalar))
    x,y,z=(f(val(vec+j)+f(rate*val(effect+40+j)))for j in (0,4,8))
    for j,n in zip((0,4,8),(x,y,z)):store(vec+j,n)
    need=abs(x)>single(E)
    seq.append((ABS,fbits(x)))
    if not need:seq.append((ABS,fbits(y)))
    mark='x_turn'if need else'y_turn'if abs(y)>single(E)else'threshold'if max(abs(x),abs(y))==single(E)else'still'
    changes=[(vec,12),(scalar,4),(effect,12)]
    if need or abs(y)>single(E):
        changes.append((angle,4))
        seq.append((ARG,fbits(y),fbits(x)))
        heading=f(math.atan2(y,x))
        if a in LONG:
            total=f(f(x*x)+f(y*y));seq.extend([(ROOT,fbits(total)),(SQRT,fbits(total))])
            store(scalar,math.sqrt(total))
        store(angle,heading)
    seq.extend([slot,(STEP,effect)])
    if u(effect+12):
        changes.append((effect+12,4));put(post,16+effect+12,0)
    put(post,16+effect,cur)
    inc=f(.99)<rate<f(1.01)
    after=f(val(effect+8)+(1. if inc else rate))
    put(post,16+effect+4,cur+1 if inc else int(after));store(effect+8,after)
    return bytes(post),0,seq,mark,changes
def observe(c,a,p,rate,j):
    size=record(a)[0];c.base=p;c.size=size
    c.bad.clear();c.events.clear();c.writes.clear()
    c.v.mem_write(c.addr[SPEED],word(fbits(rate)))
    value=c.call(a,p,edx=0x173655aa,clobber=j,limit=160000)
    check(c.read(c.addr[SPEED],4)==word(fbits(rate))and get(c.read(c.addr[SLOT],4))==c.addr[SPEED],'speed changed')
    check(not c.bad,'unexpected write '+str(c.bad[:2]))
    return c.read(p-16,size+32),value,c.events.copy(),c.writes.copy()
def enc(b,v,events):return b+word(v)+repr(events).encode()
def zone(changes):return {p+j for p,n in changes for j in range(n)}
def verify(observed,expected):
    actual,value,events,writes=observed;out,ret,seq,mark,bounds=expected
    i=mismatch(actual,out)
    if i!=None:return dict(first=i,expected=out[i:i+8].hex(),actual=actual[i:i+8].hex(),path=mark)
    if events!=seq:return dict(path=mark,observed=events,required=seq)
    if value!=ret:return dict(returned=value,required=ret)
    if zone(writes)!=zone(bounds):return dict(writes=writes,expected=bounds)
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():prepare(c)
    for a in ALL:
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];counts=Counter();bad=0;hooks={}
        source=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus};writes={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            pc=c.addr[a];extent=row['length']if m=='R'else c.img.procs[pc][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=pc,end=pc+extent-1),extent
        for j in range(n):
            p=DATA+0x500+16*r.randrange(150);buf,rate=input_data(r,a,j)
            want=expected(a,buf,rate)
            source.update(enc(*want[:3]));counts[want[3]]+=1
            counts['speed_'+str(RATES.index(rate))]+=1
            for m,c in cpus.items():
                c.write(p-16,buf)
                try:out=observe(c,a,p,rate,j)
                except Exception as ex:raise ValueError((h,j,m,str(ex),c.events[:12])) from ex
                hs[m].update(enc(*out[:3]));writes[m].update(repr(out[3]).encode())
                err=verify(out,want)
                if err:bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,**err))
        blocks={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);blocks[m]=c.seen(a,length)
        obs[h]=dict(cases=n,failures=bad,expected=source.hexdigest(),hashes={m:v.hexdigest()for m,v in hs.items()},
            paths=counts,models=[],stores={m:v.hexdigest()for m,v in writes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
