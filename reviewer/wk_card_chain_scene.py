"""Compare the live notification, scene broadcast and track lifetime on independent CPUs.
The curve beam reuses beam_probe's original two virtual method models.
The notification and track cases execute the installed callbacks and VM directly."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import beam_probe as beam

INTERRUPT,BROADCAST,TRACK,CURVE=0x40cdb0,0x4eba70,0x4ebe70,0x527e40
WIDTH=0x634
FIXED=0x3c4
DYNAMIC=0x4000
COUNTS=0x7800
TRACKS=0x7840
FIRST=0x7900
BANK=0x7d00
SCRIPTS=0x7f80
PROGRAM=0x7fc0
SIZE=0x8100
CALLBACKS=(0,0x4dbe90,0x4da890,0x4dafc0,0x4dc500,0x4db530)
ACTION_TABLE=0x596420
BASE=beam.BASE
f=beam.f

def setup(c,a):
    if a==CURVE:
        beam.initial(c)
        if c.mode=='R':check(get(c.read(0x5a87e8,4))==CURVE,'curve slot 7')
    else:
        c.v.hook_del(c.hook)
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.mem_write(0,word(MASK))
        c.v.mem_map(beam.TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.mem_write(c.addr[0x5d19bc],word(BASE))
        c.v.mem_protect(c.addr[beam.RATE]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.trace=[];c.stray=[];c.seh=[]
        def write(vm,what,p,n,v,arg):
            if STACK-65536<=p and p+n<=STACK:return
            if p==0 and n==4:c.seh.append(v&MASK);return
            if p==c.addr[beam.RATE]and n==4:c.trace.append(('speed',v&MASK));return
            if BASE<=p and p+n<=BASE+c.size:return
            c.stray.append((p,n))
        def observe(vm,p,n,k):
            if k==beam.ADV:c.trace.append(('advance',vm.reg_read(CX)-BASE))
            else:
                obj,code=struct.unpack('<2I',c.read(vm.reg_read(SP)+4,8))
                c.trace.append(('action',CALLBACKS.index(k),obj-BASE,code,get(c.read(obj+0x454,4))))
        c.v.hook_add(UC_HOOK_MEM_WRITE,write)
        for k in (*CALLBACKS[1:],beam.ADV):
            p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
        for i,k in enumerate(CALLBACKS):
            check(get(c.read(c.addr[ACTION_TABLE]+4*i,4))==(c.addr[k]if k else 0),'action table')
    c.n=load('plan')['procedures'][hex(a)]['length'] if c.mode=='R'else c.img.procs[c.addr[a]][0][1]
    p=c.addr[a];c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def rate_for(j):return f((0.,.5,.99,.995,1.,1.005,1.01,1.5,2.)[j%9])
def object_input(d,p,r,op):
    d[p:p+WIDTH]=bytes(WIDTH)
    put(d,p+0x2c,0 if op=='finish'else -1 if op=='stopped'else 0)
    d[p+0x4b4]=1
    put(d,p+0x4bc,(16 if r.randrange(4)==0 else 0)|(0x200000 if op=='disabled'else 0))
    put(d,p+0x4fc,fbits(.5))
def model_step(out,p,speed,wired,trace):
    trace.append(('advance',p))
    flags=get(out,p+0x4bc)
    timing=speed
    if flags&16:timing=1.;trace.append(('speed',fbits(1.)))
    if signed(get(out,p+0x2c))>=0 and not flags&0x200000:
        beam.tick(out,p+0x4f4,timing,wired)
        put(out,p+0x2c,-1)
        out[p+0x4b4]=0
    trace.append(('speed',fbits(speed)))
def scene(seed,j,a):
    r=keyed(seed,'scene/'+hex(a)+'/'+str(j));speed=rate_for(j)
    d=bytearray(r.randbytes(SIZE));stats=Counter();trace=[]
    count=(-1,0,1,2,3,4,5)[j%7]
    total=(0,2,1,4,3,5,6,7)[j%8]
    missing=j%6==1 and a==BROADCAST
    put(d,0x35e8,0 if missing else BASE+DYNAMIC)
    put(d,0x35ec,BASE+COUNTS);put(d,0x35f0,BASE+TRACKS)
    struct.pack_into('<hh',d,COUNTS,count,total if j%11 else -2)
    put(d,BANK+0x224,BASE+SCRIPTS);put(d,SCRIPTS,BASE+PROGRAM)
    struct.pack_into('<hHhHhHhH',d,PROGRAM,1,8,0,0,-1,8,0,0)
    if a in (INTERRUPT,BROADCAST):
        code=(0,1,7,8,9,10,MASK,123)[j%8]
        locs=[FIXED]if a==INTERRUPT else [DYNAMIC+i*WIDTH for i in range(0 if missing or j%11==0 else total)]+[FIXED+i*WIDTH for i in range(8)]
        for i,p in enumerate(locs):
            object_input(d,p,r,'stopped' if (j+i)%2 else 'disabled')
            put(d,p+0x454,r.getrandbits(32))
            cb=(0,3,4,5)[(j+i)%4]
            put(d,p+0x604,cb)
        params=dict(ecx=BASE+(FIXED if a==INTERRUPT else 0),args=(code,))
        out=d.copy()
        if a==BROADCAST:
            stats['no_array'if missing else 'with_array']+=1
            stats['fixed']+=8;stats['variable']+=len(locs)-8
        for p in locs:
            cb=get(out,p+0x604)
            stats['callback_'+str(cb)]+=1
            if cb:trace.append(('action',cb,p,code,get(out,p+0x454)))
            put(out,p+0x454,code)
            model_step(out,p,speed,True,trace)
        ret=None
    else:
        params=dict(ecx=BASE)
        total=8;struct.pack_into('<h',d,COUNTS+2,total)
        for i in range(total):
            object_input(d,DYNAMIC+i*WIDTH,r,('stopped','finish','disabled')[(j+i)%3])
        for i in range(max(count,0)):
            start=FIRST+128*i;put(d,TRACKS+4*i,BASE+start);d[start+3]=r.getrandbits(7)*2+int((j+i)%4!=2)
            item=start+0x1c
            for k in range((j+i)%6):
                stride=r.choice((8,12,16));struct.pack_into('<4h',d,item,k,stride,0,r.randrange(total))
                item+=stride
            struct.pack_into('<4h',d,item,-1,8,0,-1)
        out=d.copy()
        if count<=0:stats['no_tracks']+=1
        for i in range(max(count,0)):
            start=get(d,TRACKS+4*i)-BASE
            if not d[start+3]&1:stats['skipped']+=1;continue
            item=start+0x1c;alive=False
            while True:
                op,stride,_,slot=struct.unpack_from('<4h',d,item)
                if op<0:break
                p=DYNAMIC+WIDTH*slot
                model_step(out,p,speed,True,trace)
                alive|=signed(get(out,p+0x2c))>=0
                stats['stride_'+str(stride)]+=1
                item+=stride
            if not alive:out[start+3]&=~1
            stats['running' if alive else 'finished']+=1
        ret=0
    return bytes(d),bytes(out),params,ret,trace,stats,speed,True,0
def curve(seed,j):
    r=keyed(seed,'curve/'+str(j));speed=rate_for(j);t=beam.ACTOR
    d=bytearray(r.randbytes(beam.SIZE))
    put(d,t,BASE+beam.VIRTUAL);put(d,beam.VIRTUAL+0x18,beam.PORT);put(d,beam.VIRTUAL+0x50,beam.PORT+16)
    put(d,beam.BANK+0x224,BASE+beam.SCRIPTS);put(d,beam.SCRIPTS,BASE+beam.PROGRAM)
    struct.pack_into('<hHhHhHhH',d,beam.PROGRAM,1,8,0,0,-1,8,0,0)
    reply=(0,0,MASK,0,1,0,0)[j%7]
    wired=(j//2)%4!=0
    for k in range(2):object_input(d,t+0xcf4+WIDTH*k,r,('finish','stopped','disabled')[(j+k)%3])
    now=r.randrange(-100,200)
    put(d,t+0x50,now);put(d,t+0x54,fbits(now+.5));put(d,t+0x58,r.choice((0,1,2,MASK)))
    put(d,t+0x8c,fbits(r.uniform(-5,10)));put(d,t+0x90,fbits(r.uniform(-3,3)))
    trace=[('status',t,reply)];stats=Counter()
    out=d.copy()
    if reply:ret=MASK;stats['early']+=1
    else:
        trace.append(('configure',t,0));ret=0;stats['continue']+=1
        for k in range(2):model_step(out,t+0xcf4+WIDTH*k,speed,wired,trace)
        delta=f(beam.fp(d,t+0x90)*beam.fp(d,t+0x8c))
        if wired and not f(.99)<speed<f(1.01):delta=f(delta*speed);stats['scaled']+=1
        else:stats['unscaled']+=1
        put(out,t+0x58,0);put(out,t+0x4c,now)
        value=f(beam.fp(d,t+0x54)+delta);put(out,t+0x54,fbits(value));put(out,t+0x50,int(value))
        put(out,t+0x18,get(d,t+0x18)&~0x20)
    return bytes(d),bytes(out),dict(ecx=BASE+t),ret,trace,stats,speed,wired,reply
def invoke(c,a,j,case):
    d,out,params,ret,trace,stats,speed,wired,reply=case
    c.size=len(d);c.reply=reply;c.trace.clear();c.stray.clear()
    if hasattr(c,'seh'):c.seh.clear()
    ptr=BASE+(beam.BANK if a==CURVE else BANK)
    c.v.mem_write(beam.TABLE,word(ptr));c.v.mem_write(c.addr[beam.RATE],word(fbits(speed)))
    c.v.mem_write(c.addr[beam.SLOTS],word(c.addr[beam.RATE]if wired else 0))
    c.write(BASE,d)
    val=c.call(a,**params,clobber=j,limit=400000)
    check(not c.stray and c.read(0,4)==word(MASK)and c.read(beam.TABLE,4)==word(ptr),'stray write or unrecovered registration')
    check(c.read(c.addr[beam.RATE],4)==word(fbits(speed)),'unrestored speed')
    if hasattr(c,'seh'):
        check(len(c.seh)%2==0 and all(STACK-65536<=x<STACK and y==MASK for x,y in zip(c.seh[::2],c.seh[1::2])),'unpaired FS registration')
    return c.read(BASE,len(d)),c.trace[:],val if ret is not None else None
def packed(state):return state[0]+repr(state[1:]).encode()
def direct(seed,n):
    obs={};diffs={}
    for a in (INTERRUPT,BROADCAST,TRACK,CURVE):
        h=hex(a);plan,cpu=start()
        for c in cpu.values():setup(c,a)
        hashes={m:hashlib.sha256()for m in cpu};wanted=hashlib.sha256();stats=Counter();bad=0
        for j in range(n):
            case=curve(seed,j)if a==CURVE else scene(seed,j,a)
            goal=case[1],case[4],case[3]
            wanted.update(packed(goal));stats.update(case[5])
            for m,c in cpu.items():
                got=invoke(c,a,j,case)
                hashes[m].update(packed(got))
                if got!=goal:
                    bad+=1
                    d=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(goal[0],got[0]),returns=[goal[2],got[2]],trace_expected=goal[1][:24],trace_actual=got[1][:24]))
                    d['n']+=1
        blocks={m:c.seen(a,c.n)for m,c in cpu.items()}
        obs[h]=dict(cases=n,failures=bad,models=['LaserCurve status and configure']if a==CURVE else [],
            hashes={m:v.hexdigest()for m,v in hashes.items()},expected=wanted.hexdigest(),paths=stats,
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=4,cases=4*n,invocations=12*n,failures=sum(q['failures']for q in obs.values())),differences=diffs,observations=obs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
