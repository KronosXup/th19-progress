"""Measure parameter operations, all 32 curve identifiers, object interpolation and boundary cases on three CPUs.
Checks explicit outputs, returned registers, full memory, speed, and the entire observable control-flow set."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE
BASE0=DATA+0x200
OBJ=BASE0+64
SRC=OBJ+0x550
OUTPUT=OBJ+0x5a0
SPEED=0x5c6418
SLOT=0x596da0
N=0x640
TYPES={'integer':(1,True),'scalar':(1,False),'pair':(2,False),'vector':(3,False),'phase':(1,False),'triple':(3,True)}
PLACEMENTS={0x90:'vector',0xe8:'triple',0x140:'integer',0x170:'vector',0x1c8:'phase',0x1f8:'pair',0x23c:'pair',0x280:'pair',0x2c4:'triple',0x31c:'integer',0x34c:'scalar',0x37c:'scalar'}
def populate(buf,offset,r,k,method,case):
    n,ints=TYPES[k]
    for i in range(n*5):put(buf,offset+i*4,r.randint(-155,315)if ints else fbits(r.uniform(-18,18)))
    limit=r.choice([1,3,5,60,120,300])
    if case%9==0:limit=0
    if case%9==1 and method in(7,17):limit=-1
    tick=r.randrange(0,max(1,limit)+1)
    p=offset+20*n
    put(buf,p,tick-1);put(buf,p+4,tick);put(buf,p+8,fbits(tick+r.choice([0,.25,.75])))
    put(buf,p+12,r.choice([0,1,65535,MASK]))
    put(buf,p+20,limit);put(buf,p+24,method)
def one(r,k,j):
    b=bytearray(r.randbytes(N));p=OBJ-BASE0;s=SRC-BASE0
    speed=fbits(r.choice([0.,.25,.99,1.,1.01,1.25,2.]))
    mode=j%34-1;f=fbits(r.uniform(-1024,1024));z=fbits(r.uniform(-1024,1024))
    cx=OBJ;args=();fp=();what='none'
    if k in TYPES:
        populate(b,p,r,k,mode,j)
        if k=='integer':what='eax'
        elif k=='scalar':what='float'
        else:args=(OUTPUT,);what='output'
    elif k=='update_channels':
        for idx,(ix,ty)in enumerate(PLACEMENTS.items()):
            chosen=(j+idx)%32
            populate(b,p+ix,r,ty,chosen,j+idx)
        put(b,p+0x4bc,4*(j%2))
    elif k=='multiply':
        args=(OUTPUT,);fp=(0,0,f);what='output'
        for t in range(3):put(b,p+t*4,fbits(r.uniform(-1000,1000)))
    elif k=='angle_add':put(b,p,f);put(b,s,z);args=(OUTPUT,SRC);what='output'
    elif k=='angle_product':put(b,p,f);args=(OUTPUT,);fp=(0,0,z);what='output'
    elif k=='distance':fp=(f,z);what='float'
    elif k=='easing':
        cx=mode&MASK
        d=0 if (j//34)%7==0 else r.choice([1,3,64,120])
        t=r.choice([0,d*.5,d,r.uniform(-.05,1.05)*d])
        fp=(0,fbits(t),fbits(d));what='float'
    elif k in ('first','last','tangent'):args=(SRC,)
    elif k=='method':args=(r.getrandbits(32),)
    else:raise ValueError(k)
    return bytes(b),speed,dict(ecx=cx,args=args,fp=fp,clobber=j,limit=180000),what,mode
def setup():
    plan,cpus=start()
    def protect(v,t,p,n,val,c):
        if STACK-65536<=p and p+n<=STACK:return
        if BASE0<=p and p+n<=BASE0+N:return
        c.bad.append((hex(p),n))
    for c in cpus.values():
        c.v.hook_del(c.hook);c.bad=[]
        check(get(c.read(c.addr[SLOT],4))==c.addr[SPEED],'unrelated rate')
        c.v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.hook_add(UC_HOOK_MEM_WRITE,protect,c)
    return plan,cpus
def run(seed,count,selected=()):
    plan,cpus=setup();obs={};issues={};total=0
    for h,row in plan['procedures'].items():
        if selected and h not in selected:continue
        a=int(h,16);r=keyed(seed,h);k=row['details']['kind']
        digests={m:hashlib.sha256()for m in cpus};fails=0;failure_modes=Counter();hooks={};images={}
        for m,c in cpus.items():
            q=c.addr[a];n=row['length'] if m=='R'else c.img.procs[q][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=q,end=q+n-1)
        for j in range(count):
            src,speed,params,what,mode=one(r,k,j)
            for m,c in cpus.items():
                c.write(BASE0,src);c.v.mem_write(c.addr[SPEED],word(speed))
                try:ret=c.call(a,**params)
                except Exception as ex:raise ValueError(f'{h} {j} {m} mode={mode} ip={c.v.reg_read(IP):x} '+str(ex))from ex
                check(not c.bad and c.read(c.addr[SPEED],4)==word(speed),'unauthorized write '+repr(c.bad))
                if what=='output':check(ret==OUTPUT,'not output pointer '+h+' '+m+' '+hex(ret))
                value=c.v.reg_read(X0)&MASK if what=='float'else ret
                out=c.read(BASE0,N)+(word(value)if what!='none'else b'')
                if m=='R':
                    ref=out;total+=1
                    if k in ('first','last','tangent','method'):
                        at={'first':0,'last':4,'tangent':8,'method':44}[k]
                        expected=paint(src,64+at,params['args'][0]if k=='method'else get(src,SRC-BASE0))
                        check(out==expected,'incorrect parameter model')
                digests[m].update(out)
                if out!=ref:
                    fails+=1;failure_modes[str(mode)]+=1
                    i=mismatch(ref,out)
                    issues.setdefault(h,{}).setdefault(m,dict(case=j,mode=mode,speed=speed,first=i,expected=ref[i:i+12].hex(),actual=out[i:i+12].hex(),args=params))
        for m,c in cpus.items():
            c.v.hook_del(hooks[m])
            n=row['length']if m=='R'else c.img.procs[c.addr[a]][0][1]
            images[m]=c.seen(a,n)
        hashes={m:x.hexdigest()for m,x in digests.items()}
        obs[h]=dict(cases=count,failures=fails,failure_modes=failure_modes,hashes=hashes,expected=hashes['R'],models=[],
                    same_observed_blocks=images['R']==images['A']==images['B'],blocks=images)
    return dict(differences=issues,observations=obs,summary=dict(cases=total,invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures'] for t in obs.values()),roots=len(obs),services=[]))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),sys.argv[3:])))
