"""Compare each display state change, cache update and numeric vertex buffer. No external device is accessed."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
LOOKUP=0x405030
FAN=0x4c5fa0
STRIP=0x4c6210
BLEND=0x4c9dc0
STAGE=0x4ca0e0
RESET=0x4ca3c0
FIXED=0x4ca410
FLUSH=0x4ca360
ROOTS=(LOOKUP,FAN,STRIP,BLEND,RESET,FIXED)
ANM=DATA+0x100
DEV=DATA+0x300
VT=DATA+0x400
ITEM=DATA+0x600
VERTEX=DATA+0xc00
SOURCE=DATA+0x1300
TARGET=DATA+0x1600
META=DATA+0x1900
SURFACE=DATA+0x1c00
SIZE=0x3500
RES=ANM+0x64c0780
BUFFER=ANM+0x64c0f68
PENDING=ANM+0x64c0f64
RING=ANM+0x80c0f68
COLORED=ANM+0x8200f74
CACHE=ANM+0x64c0efc
FLAG=0x62c710
GLOBAL=0x5d19bc
DEVICE=0x62bb48
PORT=0x3500000
SLOTS={57:3,65:3,67:4,69:4,83:5,89:2}
LOCATIONS=[(DATA,SIZE),(RES,1024),(CACHE,20),(PENDING,4),(RING,12),(COLORED,8)]
BLENDS={0:(5,6,1),1:(5,2,1),2:(5,2,3),3:(2,1,1),4:(10,4,1),5:(9,1,1),6:(4,6,1),7:(7,8,1),8:(5,2,4),9:(5,2,5)}
STAGES={0:(2,0,2,0,4,4),1:(2,3,2,3,4,4),2:(0,0,0,0,2,2),3:(2,0,2,0,3,4)}
def summary(dev,head,cache,pending,ring,z):
    return (head.hex(),dev,cache.hex(),pending.hex(),ring.hex(),z)
def setup(c):
    v=c.v
    v.mem_map(RES&~4095,8192,UC_PROT_READ|UC_PROT_WRITE)
    for p in [RING,COLORED]:v.mem_map(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    v.mem_write(c.addr[GLOBAL],word(ANM));v.mem_write(c.addr[DEVICE],word(DEV))
    check(c.addr[FLAG]>=c.img.code_end,'flag location')
    v.mem_protect(c.addr[FLAG]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.writes=[];c.events=[];c.bad=[]
    def watch(vm,k,p,n,val,unused):
        if STACK-65536<=p and p+n<=STACK:return
        if p==c.addr[FLAG]:p=FLAG
        if not any(base<=p and p+n<=base+size for base,size in c.allowed):c.bad.append((hex(p),n))
        c.writes.append((p,n,val&((1<<(8*n))-1)))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    def endpoint(vm,p,n,slot):
        sp=v.reg_read(SP)
        args=struct.unpack('<'+'I'*SLOTS[slot],c.read(sp+4,4*SLOTS[slot]))
        check(args[0]==DEV,'device pointer')
        ctx=summary(c.read(ANM,1)[0],c.read(ANM+0xbc,24),c.read(CACHE,20),c.read(PENDING,4),c.read(RING,12),get(c.read(c.addr[FLAG],4)))
        extra=''
        if slot==83 and args[1]in (5,6):
            check(args[4]==28 and args[2]+2==c.count and args[3]==VERTEX,'vertex size, stride or count')
            extra=hashlib.sha256(c.read(VERTEX,c.count*28)).hexdigest()
        c.events.append((slot,args,ctx,extra))
        v.reg_write(CX,0xd0120000|len(c.events));v.reg_write(DX,0xa1230000|len(c.events))
        v.reg_write(AX,c.result);v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,get(c.read(sp,4)))
    for k in SLOTS:
        p=PORT+k*8;c.addr[p]=p
        v.hook_add(UC_HOOK_CODE,endpoint,k,begin=p,end=p)
def new(r,j,a):
    b=bytearray(r.randbytes(SIZE));ref=bytearray(r.randbytes(1024));cache=bytearray(r.randbytes(20))
    put(b,DEV-DATA,VT)
    for k in range(90):put(b,VT-DATA+4*k,PORT+8*k if k in SLOTS else 0)
    pos=ITEM-DATA;x=ANM-DATA
    n=33 if a==FIXED else r.choice([3,4,5,6,7,8,9,17,21,31,32,33,43])
    bank=r.randrange(256);group=r.choice([0,1,2,5,32,63,r.randrange(64)])
    if bank==group:bank=65
    idx=r.randrange(6);slot=r.choice([0,1,17,127,255,r.randrange(256)])
    texture=(group<<8)+slot
    put(b,pos+0x20,bank);put(b,pos+0x24,idx);put(b,pos+0x570,VERTEX)
    put(ref,4*bank,SOURCE);put(ref,4*group,TARGET)
    put(b,SOURCE-DATA+0x220,META);put(b,TARGET-DATA+0x228,SURFACE)
    put(b,META-DATA+idx*88+8,texture);put(b,SURFACE-DATA+slot*24,r.choice([0,0x7fff0044,0x41700,r.getrandbits(32)]))
    for u in range(n):
        for col in [0,4]:put(b,VERTEX-DATA+28*u+col,fbits(r.randint(-100000,100000)/23.))
    for col in [0xcc,0xd0]:put(b,x+col,fbits(r.choice([-0.,0.,1.25,r.randint(-1000,1000)/7.])))
    for k in [0x4b4,0x4b5,0x4af]:b[pos+k]=r.randint(1,255)
    if j%7 in (0,1,2):b[pos+[0x4b4,0x4b5,0x4af][j%7]]=0
    mode=j%12 if j%24<12 else r.randrange(256)
    for k,val,i in [(0x4bb,mode,4),(0x4c1,r.choice([0,1,2,128]),10),(0x4ca,r.choice([0,1,2,3,255]),11),(0x4c9,r.choice([0,1,2,3,255]),12)]:
        b[pos+k]=val;cache[i]=val if r.randrange(3)==0 else val^0xff
    cache[6]=r.choice([0,1,2,3,11,255])
    put(cache,0,texture if j%3==0 else r.choice([MASK,texture^1]))
    b[x]=r.choice([0,1,2,3,255]);b[pos+0x4c2]=r.choice([0,1,2,3,255])
    flags=get(b,pos+0x4bc)
    put(b,pos+0x4bc,(flags|0x20000)if j%5==2 else (flags&~0x20000))
    current=DATA+0x3600;prev=DATA+0x3700
    state=tuple(map(bytes,(b,ref,cache,word(r.choice([0,0,1,2,17,0x80000001])),word(current)+word(prev)+r.randbytes(4),r.randbytes(8),word(r.choice([0,0,1,2,255])))))
    mode2=j%5 if j%5!=4 else 255
    return state,dict(count=n,texture=texture,stage=mode2,reply=r.choice([0,1,MASK,0x88760044]))
def load_state(c,st):
    for (p,n),buf in zip(LOCATIONS,st):
        check(len(buf)==n,'unexpected segment')
        c.v.mem_write(p,buf)
    c.v.mem_write(c.addr[FLAG],st[-1])
def current(c):return tuple(c.read(p,n)for p,n in LOCATIONS)+(c.read(c.addr[FLAG],4),)
def run_once(c,a,q,j):
    c.writes.clear();c.events.clear();c.count=q['count'];c.result=q['reply']
    c.allowed=[]
    if a in (FAN,STRIP,FIXED,BLEND,STAGE):
        c.allowed=[(ANM+0xbc,8),(CACHE,20),(PENDING,4),(RING,12)]
    if a in (FAN,STRIP,FIXED):
        c.allowed+=[(ITEM+0x4bc,4),(FLAG,4)]
        c.allowed.extend((VERTEX+28*k,8)for k in range(q['count']))
    if a in (STAGE,STRIP):c.allowed.append((ANM,1))
    if a==RESET:c.allowed=[(PENDING,4),(RING,12),(COLORED,8)]
    args={LOOKUP:dict(ecx=ANM,args=(q['texture'],)),FAN:dict(ecx=ANM,args=(ITEM,VERTEX,q['count'])),
          STRIP:dict(ecx=ANM,args=(ITEM,VERTEX,q['count'])),BLEND:dict(ecx=ANM,args=(ITEM,)),
          STAGE:dict(ecx=ANM,args=(q['stage'],)),FIXED:dict(args=(ITEM,),pop=0),RESET:{}}[a]
    ret=c.call(a,**args,clobber=j)
    check(get(c.read(c.addr[GLOBAL],4))==ANM and get(c.read(c.addr[DEVICE],4))==DEV,'static pointer changed')
    return current(c),ret if a in (LOOKUP,FAN,STRIP,FIXED)else None,list(c.events),list(c.writes)
def simulate(a,state,q):
    b,resources,cache,pending,ring,col,flag=map(bytearray,state);x=ANM-DATA;pos=ITEM-DATA
    tags=[];events=[]
    def device(slot,*args):
        ctx=summary(b[x],b[x+0xbc:x+0xd4],cache,pending,ring,get(flag))
        extra=''
        if slot==83 and args[0]in (5,6):extra=hashlib.sha256(b[VERTEX-DATA:VERTEX-DATA+28*q['count']]).hexdigest()
        events.append((slot,(DEV,*args),ctx,extra))
    def texture(id):
        block=get(resources,4*(id>>8))-DATA;return get(b,get(b,block+0x228)-DATA+(id&255)*24)
    def flush():
        if not get(pending):return
        device(89,0x144);device(83,4,(2*get(pending))&MASK,get(ring,4),28);tags.append('flushed')
        put(b,x+0xc0,get(b,x+0xc0)+1);put(ring,4,get(ring));put(pending,0,0)
    def prepare_blend():
        mode=b[pos+0x4bb]
        if cache[4]!=mode:
            flush();cache[4]=mode
            tags.append('blend_'+str(mode if mode<=9 else 'other'))
            for k,v in [(15,1),(206,1),(207,2),(208,1),(209,1)]:device(57,k,v)
            if mode==3:device(57,15,0)
            src,dst,op=BLENDS.get(mode,BLENDS[0])
            for k,v in [(19,src),(20,dst),(171,op)]:device(57,k,v)
        else:tags.append('cached_blend')
        if cache[10]!=b[pos+0x4c1]:
            flush();cache[10]=b[pos+0x4c1];flt=1 if cache[10]else 2
            device(69,0,5,flt);device(69,0,6,flt)
        for k,off,idx in [(11,0x4ca,1),(12,0x4c9,2)]:
            val=b[pos+off]
            if cache[k]==val:continue
            flush();cache[k]=val
            if val<3:device(69,0,idx,[1,3,2][val])
        put(b,x+0xbc,get(b,x+0xbc)+1)
    def stage(mode):
        if b[x]==mode:return
        flush();tags.append('stage_'+str(mode))
        for op,val in zip([5,6,2,3,4,1],STAGES.get(mode,STAGES[0])):device(67,0,op,val)
        b[x]=mode
    def use():
        origin=get(resources,4*get(b,pos+0x20))-DATA
        key=get(b,get(b,origin+0x220)-DATA+get(b,pos+0x24)*88+8)
        if get(cache)==key:tags.append('cached_texture');return
        put(cache,0,key);device(65,0,texture(key));tags.append('set_texture')
    ret=None
    if a==LOOKUP:ret=texture(q['texture'])
    elif a==RESET:
        put(pending,0,0);ring[:]=word(BUFFER)*2+word(0);col[:]=word(RING+12)*2
    elif a==BLEND:prepare_blend()
    elif a==STAGE:stage(q['stage'])
    elif a==STRIP and not all(b[pos+k] for k in (0x4b4,0x4b5,0x4af)):
        ret=MASK;tags.append('early')
    else:
        flush()
        flags=get(b,pos+0x4bc)
        if not (flags&0x20000):
            put(b,pos+0x4bc,flags|0x20000);tags.append('translate')
            for j in range(q['count']):
                for axis in (0,4):
                    p=VERTEX-DATA+28*j+axis
                    put(b,p,fbits(single(get(b,p))+single(get(b,x+0xcc+axis))))
        else:tags.append('already_translated')
        if a==STRIP:use()
        if cache[6]!=3:
            device(89,0x144)
            if a==STRIP:
                device(67,0,6,0);device(67,0,3,0)
            cache[6]=3
        prepare_blend()
        if a==STRIP:stage(3 if b[pos+0x4c2]==3 else 0)
        else:
            use()
            if get(flag):flush();put(flag,0,0);device(57,14,0)
            if cache[6]!=1:device(67,0,6,0);device(67,0,3,0);cache[6]=1
        device(83,5 if a==STRIP else 6,q['count']-2,VERTEX,28);ret=0
    return tuple(map(bytes,(b,resources,cache,pending,ring,col,flag))),ret,events,tags
def encode(st,result,logs,writes):return b''.join(st)+(b''if result is None else word(result))+repr((logs,writes)).encode()
def blocks(c,plan,a):
    def extent(k):
        if c.mode!='R':return c.img.procs[c.addr[k]][0][1]
        if k==STAGE:return 428
        return plan['procedures'][hex(k)]['length']
    allow=[]
    if a in (STRIP,FAN,FIXED,BLEND,STAGE):
        allow=[(PORT+8*i,1)for i in SLOTS];allow.append((FLUSH,extent(FLUSH)))
        if a==STRIP:allow.append((STAGE,extent(STAGE)))
        if a==FIXED:allow.append((FAN,extent(FAN)))
        if a in (STRIP,FAN,FIXED):allow.append((BLEND,extent(BLEND)))
    n=extent(a)
    if a in (STRIP,BLEND,LOOKUP):
        t=plan['procedures'][hex(a)]
        check(n==(t['length']if c.mode=='R'else t['pdb']),'declared extent mismatch')
        n=t['length']
    return c.seen(a,n,allow)
def exercise(seed,count,addresses=ROOTS):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a in addresses:
        h=hex(a);r=keyed(seed,h);sample=plan['procedures'].get(h,{});stats=Counter()
        expected=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(count):
            st,q=new(r,j,a);target,ret,events,tags=simulate(a,st,q);stats.update(tags)
            for m,c in cpus.items():
                load_state(c,st)
                try:after,result,logs,writes=run_once(c,a,q,j)
                except Exception as e:raise ValueError((h,m,j,c.bad[:2],str(e)))from e
                if m=='R':actual_trace=writes;want=encode(target,ret,events,writes);expected.update(want)
                data=encode(after,result,logs,writes);hs[m].update(data)
                if data!=want or c.bad:
                    fails+=1;k=mismatch(data,want);z=mismatch(logs,events)
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,first=k,at=[x[k:k+12].hex()for x in (data,want)]if k is not None else None,
                      event=z,observed=logs[z]if z is not None else logs[:1],expected=events[z]if z is not None else events[:1],ret=[ret,result],
                      writes=[writes[:5],actual_trace[:5]]if writes!=actual_trace else None,outside=c.bad[:3]))
                    c.bad.clear()
        marks={m:blocks(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=count,models=sample.get('details',{}).get('models',[]),paths=stats,failures=fails,expected=expected.hexdigest(),
                    hashes={m:x.hexdigest()for m,x in hs.items()},blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=count*len(obs),invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(t['failures']for t in obs.values())))
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]),ROOTS+(STAGE,))))
