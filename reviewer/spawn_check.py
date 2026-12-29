"""Observe allocation, template copy, numeric program update, coordinate composition, list insertion and handle issue.
Each side owns its entire buffer and free list. No object factory, clock operation, RNG, lock or list method is
replaced. Only the three OS imports in the reference are supplied. Image code is always read-only."""
import sys
sys.path[:0]=['/judge','/libpy']
from active_single import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
POOL=0x10000000
GROUPS=POOL+0x714
FREES=POOL+0x64c076c
RESOURCES=POOL+0x64c0780
GEN=POOL+0x8200f7c
ORIGIN=DATA+0x1000
ORIGINALS=DATA+0x2000
SCRIPTS=DATA+0x4300
CODE=DATA+0x4800
AUX=DATA+0x6000
OUTPUT=DATA+0x6100
DIRECT=DATA+0x6110
INPUT=DATA+0x6120
ARG=DATA+0x6130
PREVIOUS=DATA+0x6600
CREATE=0x4cb960
SWAP=0x4cb1e0
SIMPLE=0x405530
COPY=0x403d90
POINT=0x404230
LOOKUP=0x4cb8b0
SCALE=0x62eeb0
OFFSETS=0x62ce48
CREATION=0x62aec8
ATTACH=(0x4cbd70,0x4cbe00,0x4cbea0,0x4cbf30)
OPERATIONS=(COPY,POINT,SIMPLE,SWAP,CREATE,*ATTACH)
STEP=0x64c
N=9
SPAN=0x754+STEP*N
def mark(j):return 0x754+STEP*j
def ptr(j):return POOL+mark(j)
def setup(c):
    c.v.hook_del(c.hook)
    for p,n in [(0,4096),(POOL,0x6000),(FREES&~4095,4096),(GEN&~4095,4096)]:c.v.mem_map(p,n,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(0x24,word(41))
    c.mutex={c.addr[CREATION]:0,c.addr[LOCK]:1}
    for a,n in [(CREATION,48),(LOCK,48),(RNG3,24),(RNG4,24),(SPEED,4),(ANM,4),(SCALE,4),(OFFSETS,16),(VIEW,72)]:
        p=c.addr[a];check(p>=c.img.code_end,'non-data state')
        c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    for p in c.mutex:c.v.mem_write(p,LOCK_INIT)
    c.v.mem_write(c.addr[ANM],word(POOL))
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'invalid speed slot')
    c.held=set();c.callsites=[];c.bad=[];c.os=Counter();c.draws=[];c.head=[]
    c.regions=[(POOL,SPAN),(FREES,0x414),(GEN,4),(ORIGIN,0x5700),(c.addr[RNG3],24),(c.addr[RNG4],24),(c.addr[SPEED],4),(c.addr[LOCK],48),(c.addr[CREATION],48)]
    def write(v,k,address,n,val,arg):
        if STACK-65536<=address and address+n<=STACK:return
        if address==0 and n==4:return
        if not any(p<=address and address+n<=p+m for p,m in c.regions):c.bad.append((hex(address),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    def record(v,p,n,a):
        sp=v.reg_read(SP);this=v.reg_read(CX)
        if a in (0x46230c,0x46231d):
            kind=c.mutex[get(c.read(sp+4,4))]
            c.callsites.append(('enter' if a==0x46230c else 'leave',kind))
        elif a==NEXT:
            ix={c.addr[RNG3]:3,c.addr[RNG4]:4}[this]
            c.draws.append(ix);c.callsites.append(('next',ix))
        elif a in ATTACH:
            c.callsites.append(('attach',hex(a),this,get(c.read(sp+8,4))))
        elif a==COPY:
            c.callsites.append(('template',this,*struct.unpack('<2I',c.read(sp+4,8))))
        elif a==VM:
            c.callsites.append(('run',this))
        elif a==CREATE:
            # The first nominal file argument is unused by this target. All semantic arguments recorded.
            c.callsites.append(('create',this,*struct.unpack('<6I',c.read(sp+12,24))[:-1]))
        elif a==0x4cacd0:c.callsites.append(('take',))
        elif a==POINT:c.callsites.append(('position',this))
        elif a==LOOKUP:c.callsites.append(('lookup',this,get(c.read(sp+4,4))))
    for a in (0x46230c,0x46231d,NEXT,COPY,VM,CREATE,0x4cacd0,POINT,LOOKUP,*ATTACH):
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,record,a,begin=p,end=p)
    if c.mode=='R':
        c.v.mem_map(OS_BOUNDARY,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os(v,p,n,k):
            sp=v.reg_read(SP);ret=get(c.read(sp,4));pop=0
            if k=='GetCurrentThreadId':val=41
            else:
                key=get(c.read(sp+4,4))-8;check(key in c.mutex,'unknown lock target')
                if k.startswith('Acquire'):
                    check(key not in c.held,'double acquire');c.held.add(key)
                else:
                    check(key in c.held,'unmatched unlock');c.held.remove(key)
                pop=4;val=0
            c.os[k]+=1;v.reg_write(AX,val);v.reg_write(SP,sp+4+pop);v.reg_write(IP,ret)
        for i,k in enumerate(OS_NAMES):
            slots=[a for a,v in c.img.imports.items()if v==('kernel32.dll',k)]
            check(len(slots)==1,'import slot')
            a=OS_BOUNDARY+i*16;c.v.mem_write(slots[0],word(a));c.v.hook_add(UC_HOOK_CODE,os,k,begin=a,end=a)
    return c

def seed_state(seed,j,a):
    r=keyed(seed,hex(a)+'.'+str(j));_,code=program(seed,j)
    ob=bytearray(r.randbytes(SPAN))
    bank=bytearray(r.randbytes(0x5700));table=bytearray(0x414)
    n=r.randrange(4);file=r.randrange(32)
    val=0x87650000|5
    current=(val if j%4 else (val^0x10000))
    gen=r.choice([0,1,65534,65535,MASK,r.getrandbits(32)])
    pref=j%2;opts=(j*13)%64
    layer=r.choice([-1,-2,0,2,10,15,23,24,34,47]);angle=fbits(r.uniform(-3,3))
    given=INPUT if j%3 else 0;direct=DIRECT if j%5 else 0
    level=0 if a==SIMPLE else layer
    put(ob,0x710,pref)
    put(bank,0,file);put(bank,0x210,ORIGINALS);put(bank,0x224,SCRIPTS)
    put(table,20+file*4,ORIGIN);put(bank,SCRIPTS-ORIGIN+4*n,CODE)
    bank[CODE-ORIGIN:CODE-ORIGIN+len(code)]=code
    put(bank,ARG-ORIGIN,current)
    for k in range(3):put(bank,INPUT-ORIGIN+4*k,fbits(r.uniform(-512.,512.)))
    # Build distinct lists for each queue. The normal free list has an explicit sentinel.
    for i in range(4):
        o=mark(i);head=0x714+32*(i//2)+(i%2)*8;node=ptr(i)+0x50c
        present=(i+j)%3!=0
        put(ob,head,node if present else 0);put(ob,head+4,node if present else 0)
        ob[o+0x50c:o+0x51c]=word(ptr(i))+bytes(12)
    order=[4,6,7] if j%3 else [4]
    put(table,4,ptr(order[0])+0x634);put(table,16,ptr(order[-1])+0x634)
    for h,i in enumerate(order):
        q=mark(i)
        ob[q+0x644]=0;put(ob,q+0x648,i)
        before=FREES if h==0 else ptr(order[h-1])+0x634
        after=0 if h==len(order)-1 else ptr(order[h+1])+0x634
        ob[q+0x634:q+0x644]=word(ptr(i))+word(after)+word(before)+word(FREES)
    put(ob,mark(5)+0x4d8,val);ob[mark(5)+0x644]=1
    put(ob,mark(5)+0x1c,file);put(ob,mark(5)+0x20,file)
    k=ORIGINALS-ORIGIN+n*WIDTH
    for buf,base in [(bank,k),(ob,mark(4)),(ob,mark(5)),(ob,mark(6))]:
        put(buf,base+0x1c,file);put(buf,base+0x20,file)
        put(buf,base+0x28,n);put(buf,base+0x2c,0)
        for field in (*NO_TWEEN,0x454,0x5f4,0x5f8,0x564,0x568):put(buf,base+field,0)
        for field in (*VALS.values(),0x4a0,0x4a4,0x4a8,0x614,0x618,0x61c,0x54,0x58):
            put(buf,base+field,fbits(r.uniform(-8,8)))
        for field in INTS.values():put(buf,base+field,r.randrange(1,32000))
        put(buf,base+0x4bc,r.choice([0,0x10,0x100,0x40000]))
        put(buf,base+0x56c,fbits(r.choice([0.,.25,1.5])))
        buf[base+0x4b4]=1;buf[base+0x4b7]=0;buf[base+0x4c0]=1
        buf[base+0x4c4:base+0x4c6]=bytes(2)
        buf[base+0x4cd]=r.randrange(3);buf[base+0x4ce]=r.randrange(6)
    if a==POINT and j%3:
        put(ob,mark(4)+0x564,ptr(5))
        if j%3==2:put(ob,mark(5)+0x564,ptr(6))
    if a in ATTACH:put(ob,mark(4)+0x4dc,(0xf00d<<16)|4)
    globals_={SCALE:word(fbits(r.choice([.5,1.,1.25,2.]))),OFFSETS:struct.pack('<4i',16,17,328,-9),VIEW:struct.pack('<18f',*[r.uniform(-15,15)for _ in range(18)])}
    def stream():return struct.pack('<6I',0,r.randrange(1,0x7fffffff),0,0,0xffff00,0)
    speed=word(fbits(r.choice([0.,.5,.99,1.,1.01,1.5])))
    state=(bytes(ob),bytes(table),word(gen),bytes(bank),stream(),stream(),speed,LOCK_INIT,LOCK_INIT)
    active=True
    if a==CREATE:cx=ORIGIN;args=(OUTPUT,file,n,given,angle,layer,opts,direct);ret=OUTPUT
    elif a==SIMPLE:cx=ORIGIN;args=(OUTPUT,file,n,layer,0);ret=OUTPUT;opts=0
    elif a==SWAP:cx=ARG;args=(n,);ret=None;opts=0;active=current==val
    elif a==COPY:cx=ORIGIN;args=(ptr(4),n);ret=None
    elif a==POINT:cx=ptr(4);args=(OUTPUT,);ret=OUTPUT
    else:cx=GROUPS+32*pref;args=(OUTPUT,ptr(4));ret=OUTPUT
    info=dict(a=a,case=j,opts=opts,active=active,generation=gen,direct=direct,chosen=n,pref=pref)
    return state,globals_,dict(ecx=cx,args=args,clobber=j,limit=150000),ret,info
def start_frame(c,buffers,globals_):
    check(len(buffers)==len(c.regions),'layout size')
    for (p,n),data in zip(c.regions,buffers):
        check(len(data)==n,'fixture overflow '+hex(p))
        c.v.mem_write(p,data)
    for a,b in globals_.items():c.v.mem_write(c.addr[a],b)
    c.v.mem_write(0,word(MASK));c.callsites.clear();c.draws.clear();c.bad.clear()
def perform(c,params,ret):
    check(not c.held,'preexisting lock')
    result=c.call(params['addr'],**{k:v for k,v in params.items()if k!='addr'})
    check(not c.bad,'write outside fixture '+str(c.bad[:3]))
    check(not c.held and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'held or modified locks')
    check(get(c.read(0,4))==MASK,'changed exception chain')
    after=tuple(c.read(p,n)for p,n in c.regions)
    return after,tuple(c.callsites),None if ret is None else result
def trace_hash(x):
    return hashlib.sha256(b''.join(x[0])+repr(x[1:]).encode()).digest()
def reason(x,y):
    for idx,(a,b)in enumerate(zip(x[0],y[0])):
        if a!=b:
            at=mismatch(a,b)
            return dict(region=idx,offset=hex(at),expected=a[at:at+12].hex(),got=b[at:at+12].hex())
    if x[1]!=y[1]:return dict(reference=x[1][:12],candidate=y[1][:12])
    if x[2]!=y[2]:return dict(returns=[x[2],y[2]])
def expect(start,info,output,ret):
    ob,table,epoch,bank,s3,s4,speed,lock,creation=output[0]
    a=info['a'];opts=info['opts']
    check(output[2]==ret,'wrong pointer or return convention')
    check(speed==start[6],'unrestored speed')
    if a in (SIMPLE,CREATE,SWAP) and info['active']:
        vr=output[1];roles=[v[0]for v in vr]
        for op in ['create','take','template','run','position','attach']:check(roles.count(op)==1,'unexpected '+op+str(roles))
        check(get(table,4)==get(start[0],mark(4)+0x638),'free queue not advanced')
        check(ob[mark(4)+0x644]!=0 and get(ob,mark(4)+0x4dc)==4,'slot not owned')
        check(get(ob,mark(4)+0x57c)==opts,'discarded options')
        check(get(bank,0x238)==(get(start[3],0x238)+1)&MASK,'allocation count')
        check(get(ob,mark(4)+0x508)==GROUPS+32*int(bool(info['pref']or opts&16)),'wrong group')
        if a==CREATE and info['direct']:check(get(bank,DIRECT-ORIGIN)==ptr(4),'wrong direct instance')
        check((a!=SWAP)or(get(ob,mark(5)+0x2c)==MASK and not ob[mark(5)+0x4b4]),'old phase not stopped')
    if a in ATTACH or (a in (SIMPLE,CREATE,SWAP)and info['active']):
        high=((info['generation']+1)&65535)or 1
        bits=(high<<16)|4
        check(get(epoch)==high and get(ob,mark(4)+0x4d8)==bits,'generation or handle mismatch')
        check(get(bank,(ARG if a==SWAP else OUTPUT)-ORIGIN)==bits,'caller did not receive handle')
    if a==SWAP and not info['active']:check(start==output[0],'invalid handle should not create')
    for code,idx in ((3,4),(4,5)):
        draws=output[1].count(('next',code))
        tmp=bytearray(start[idx]);seed=get(tmp,4)
        for _ in range(draws):
            seed=(seed*48271)%2147483647;put(tmp,4,seed);put(tmp,20,seed)
        check(output[0][idx]==tmp,'unexpected stream change')
def test(seed,count,which=()):
    plan,cpus=start()
    for c in cpus.values():setup(c)
    stats=Counter();witness={};differences={}
    for a in OPERATIONS:
        h=hex(a)
        if which and h not in which:continue
        row=plan['procedures'][h];traces={};images={};fails=0
        outputs={m:hashlib.sha256()for m in cpus};paths=Counter();receivers=Counter()
        for m,c in cpus.items():
            p=c.addr[a];size=row['length'] if m=='R'else c.img.procs[p][0][1]
            traces[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1)
        for j in range(count):
            state,globals_,params,ret,info=seed_state(seed,j,a);params['addr']=a
            actual={}
            for m,c in cpus.items():
                start_frame(c,state,globals_)
                try:
                    got=actual[m]=perform(c,params,ret)
                    if m=='R':
                        expect(state,info,got,ret)
                        paths.update(p[0]for p in got[1]);receivers.update(str(x)for x in c.draws)
                        stats['cases']+=1
                        if a in (CREATE,SIMPLE,SWAP)and info['active']:
                            stats['created']+=1
                            stats['used_stream']+=bool(c.draws)
                except Exception as ex:raise ValueError(f'root {h} case {j} mode {m} pc {c.v.reg_read(IP):x} trace '+repr(c.callsites[-6:])+' '+str(ex))from ex
                outputs[m].update(trace_hash(got))
                if actual['R']!=got:
                    fails+=1
                    differences.setdefault(h,{}).setdefault(m,dict(case=j,info=info,first=reason(actual['R'],got)))
                stats['invocations']+=1
        for m,c in cpus.items():
            c.v.hook_del(traces[m]);size=row['length']if m=='R'else c.img.procs[c.addr[a]][0][1]
            images[m]=c.seen(a,size)
        witness[h]=dict(cases=count,failures=fails,paths=paths,receivers=receivers,expected=outputs['R'].hexdigest(),hashes={m:x.hexdigest()for m,x in outputs.items()},
            models=row['details'].get('models',[]),images=images,same_observed_blocks=all(images[m]['blocks']==images['R']['blocks']for m in 'AB'))
    stats.update({'roots':len(witness),'failures':sum(x['failures'] for x in witness.values())})
    return dict(summary=stats,observations=witness,differences=differences,os=cpus['R'].os,
        domain='Initialized free list, acyclic nonrotated parent cases, numeric execution, no heap fallback. Slot failure never supplied by a hook.')
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),sys.argv[3:])))
