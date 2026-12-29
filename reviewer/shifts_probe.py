"""Separate arithmetic and device-event predictions. The candidate and reference never share state."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
TIMED=[0x4ba010,0x4ba250,0x4ba520,0x4ba6d0,0x4ba700,0x4ba7f0,0x4bab60]
EMIT=[0x4ba490,0x4ba5f0,0x4ba670,0x4ba790,0x4ba880]
DRAW=0x4ba8f0
ALL=TIMED+EMIT+[DRAW]
OBJ=DATA+0x400
ANM=DATA+0x100
PAUSED=DATA+0x800
DEV=DATA+0x1000
TABLE=DATA+0x1100
SIZE=0x1400
HOLDER=0x5d19bc
PAUSE=0x5d1a54
ENDING=0x5d19b4
SCALE=0x62eeb0
SPEED=0x5c6418
SLOTS=0x596da0
RNG=0x5c6638
LOCK=0x62aef8
GRAPH=0x62bb40
FIELD=0x62ce08
SCREEN=0x62ee90
G=0xbd4
ACTIVE=[0x2d4+396*j for j in range(4)]
DEVICE={44:3,47:2,57:3,67:4,83:5,89:2}
PORT=0x3500000
NATIVE=PORT+0x1000
PROJ=0x535ac0
ENTER=0x46230c
LEAVE=0x46231d
NEXT=0x402540
TICK=0x4026c0
COOKIE=0x462f2d
BANK=ANM+0x64c0efc
COUNT=ANM+0x64c0f64
RING=ANM+0x80c0f68
INIT=word(0x101)+bytes(36)+word(-1)+word(0)
KERNEL=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
def rnd(v):return single(fbits(v))
def f(buf,i):return single(get(buf,i))
def i(buf,j):return signed(get(buf,j))
def store(buf,j,x):put(buf,j,fbits(x))
def setup(c):
    v=c.v;g=c.addr[GRAPH]
    for base,n in [(0,4096),(BANK&~4095,8192),(RING&~4095,4096)]:v.mem_map(base,n,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,8192,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(PORT,b'\xcc'*8192)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    for k,n in [(GRAPH,G),(RNG,24),(LOCK,48)]:
        lo=c.addr[k];check(lo>=c.img.code_end,'nonwritable location')
        v.mem_protect(lo&~4095,((lo+n+4095)&~4095)-(lo&~4095),UC_PROT_READ|UC_PROT_WRITE)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'speed reference')
    c.logs=[];c.bad=[];c.trace=[];c.depth=0;c.held=False;c.os=Counter()
    def guard(vm,t,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:return
        for base,size,region in c.allowed:
            if base<=p and p+n<=base+size:
                c.trace.append((region,p-base,n,val&((1<<(8*n))-1)))
                return
        c.bad.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    def observe(vm,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k in (ENTER,LEAVE):
            check(get(c.read(sp+4,4))==c.addr[LOCK],'foreign lock')
            c.depth+=1 if k==ENTER else -1
            check(c.depth==int(k==ENTER),'lock depth')
            c.logs.append((k,))
        elif k==NEXT:
            check(cx==c.addr[RNG],'foreign RNG')
            c.logs.append((k,get(c.read(cx+4,4)),c.read(OBJ+0x30,20).hex()))
        elif k==TICK:
            check(cx==OBJ+0x30,'foreign tick')
            c.logs.append((k,c.read(OBJ+0x18,44).hex()))
        elif k==DRAW:
            c.logs.append((k,c.read(cx,16).hex(),v.reg_read(DX)))
        else:
            count=2 if k==PROJ else DEVICE[k]
            args=list(struct.unpack('<'+'I'*count,c.read(sp+4,4*count)))
            if k==PROJ:args=[val-g for val in args]
            else:
                check(args[0]==DEV,'device receiver')
                if k in (44,47):args[-1]-=g
                if k==83 and args[1]==5:
                    check(args[2]==2 and args[4]==20 and sp<args[3]<=STACK-80,'vertex count or stride')
                    args[3]=c.read(args[3],80).hex()
            ptr=get(c.read(g+0x904,4))-g
            check(ptr in ACTIVE,'invalid view')
            c.logs.append((k,tuple(args),c.read(ANM+0xc0,20).hex(),ptr,get(c.read(g+0x908,4)),c.read(BANK,20).hex(),c.read(COUNT,4).hex(),c.read(RING,8).hex()))
            v.reg_write(CX,0x12340000|len(c.logs));v.reg_write(DX,0xbcde0000|len(c.logs))
            v.reg_write(AX,c.reply);v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,get(c.read(sp,4)))
    for k in (ENTER,LEAVE,NEXT,TICK,DRAW,PROJ,*DEVICE):
        if k in DEVICE:
            p=PORT+8*k;c.addr[p]=p
        else:p=c.addr[k]
        v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
    if c.mode=='R':
        def os(v,p,n,k):
            sp=v.reg_read(SP)
            if k:
                check(get(c.read(sp+4,4))==LOCK+8 and c.held==(k==2),'OS lock mismatch')
                c.held=k==1
            c.os[k]+=1
            v.reg_write(AX,41 if not k else 0);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
        for j,name in enumerate(KERNEL):
            q=[a for a,item in c.img.imports.items()if item==('kernel32.dll',name)]
            check(len(q)==1,'OS entry')
            p=NATIVE+16*j;v.mem_write(q[0],word(p));v.hook_add(UC_HOOK_CODE,os,j,begin=p,end=p)
def fixture(r,j,a):
    data=bytearray(r.randbytes(SIZE));view=bytearray(r.randbytes(G))
    put(view,8,DEV);put(view,0x904,r.choice(ACTIVE));put(data,DEV-DATA,TABLE)
    for slot in range(90):put(data,TABLE-DATA+4*slot,PORT+slot*8 if slot in DEVICE else 0)
    for k in (0x1cc,0x1d0):store(data,k,r.randint(-2048,2048)/13.)
    stream=bytearray(r.randbytes(24));put(stream,4,r.choice([1,0,0x7ffffffe,0xfeffab1,r.getrandbits(31),r.getrandbits(31)]))
    put(stream,16,r.choice([1,2,3,7,17,0xffff00,65536,0xffffffff]))
    env=bytearray(r.randbytes(20)+word(r.choice([0,0,1,3,77,0x80000001,MASK]))+word(DATA+0x3000)+word(DATA+0x4000))
    size=r.choice([0,1,2,3,5,8,9,19,88,960])
    now=r.choice([-1,0,1,2,7,8,9,size-1,size,size+1,size+2,r.randint(0,21)])
    if size==0 and now<0:now=0
    if a==TIMED[0]:now=max(0,now)
    p=0x400;put(data,p+0x18,r.getrandbits(10));put(data,p+0x1c,size)
    if a in (TIMED[0],TIMED[1]):
        put(data,p+0x20,r.randint(0,12));put(data,p+0x24,r.randint(0,10));put(data,p+0x28,r.randint(0,6))
    if a==TIMED[2]:put(data,p+0x20,r.choice([0,1,2,3,7]))
    put(data,p+0x2c,r.randrange(2));put(data,p+0x34,now)
    frac=r.choice([0.,0.25,0.5,0.875,1.5]) if j%37 else r.choice([-1.,-2.5,3.25])
    store(data,p+0x38,now+frac)
    put(data,p+0x3c,r.choice([0,0,1,2,0xffffffff]));put(data,p+0x40,r.getrandbits(32))
    put(data,p+0x44,j%2 if a!=0x4ba5f0 else r.choice([0,1,2,-1]))
    if a==DRAW:
        for k in range(4):store(data,p+4*k,r.randint(-2048,2048)/17.)
    flags=r.choice([0,0,0,0,8,0x80,1,2,4,16,32,64,0x72,r.getrandbits(32)])
    put(data,0x940,flags)
    age=r.choice([0.,.125,.5,.99,.999,1.,1.01,1.001,1.5,2.,3.5])
    cfg=dict(paused=PAUSED if j%17 else 0,end=r.getrandbits(32) if j%13==1 else 0,
             rate=fbits(age),hook=j%9!=1,scale=fbits(r.choice([-2.5,-0.,0.,.57,1.,1.3,2.])),
             field=b''.join(word(r.randint(-2048,2048)if j%9 else r.getrandbits(32)) for k in range(4)),
             screen=word(r.randint(1,3900))+word(r.randint(1,2100)),
             color=r.getrandbits(32),reply=r.choice([0,1,MASK,0x8876017c]))
    return (bytes(data),bytes(view),bytes(stream),bytes(env)),cfg
def prepare(c,st,cfg):
    data,view,stream,env=st
    v=c.v;g=c.addr[GRAPH]
    c.write(DATA,data);c.reply=cfg['reply']
    for k,d in [(HOLDER,word(ANM)),(RNG,stream),(LOCK,INIT),(GRAPH,paint(view,0x904,g+get(view,0x904))),
                 (SLOTS,word(c.addr[SPEED]if cfg['hook'] else 0)),(SPEED,word(cfg['rate'])),
                 (PAUSE,word(cfg['paused'])),(ENDING,word(cfg['end'])),(SCALE,word(cfg['scale'])),
                 (FIELD,cfg['field']),(SCREEN,cfg['screen'])]:
        v.mem_write(c.addr[k],d)
    v.mem_write(BANK,env[:20]);v.mem_write(COUNT,env[20:24]);v.mem_write(RING,env[24:])
def snapshot(c):
    g=c.addr[GRAPH];view=c.read(g,G);ptr=get(view,0x904)-g
    check(ptr in ACTIVE,'invalid view result')
    return (c.read(DATA,SIZE),paint(view,0x904,ptr),c.read(c.addr[RNG],24),c.read(BANK,20)+c.read(COUNT,4)+c.read(RING,8))
def invoke(c,a,cfg,j):
    g=c.addr[GRAPH];stream=c.addr[RNG]
    c.logs.clear();c.trace.clear();c.os.clear()
    c.allowed=[]
    if a in TIMED:
        c.allowed=[(OBJ+0x18,4,'alpha'),(OBJ+0x20,4,'repeats'),(OBJ+0x30,20,'timer')]
        if a in TIMED[:2]:
            c.allowed+=[(stream+4,4,'seed'),(stream+20,4,'last')]
            c.allowed+=[(g+at+0x14c,24,'view'+str(j))for j,at in enumerate(ACTIVE)]
    else:
        c.allowed=[(BANK,20,'cache'),(ANM+0xc0,4,'count'),(COUNT,4,'pending'),(RING,8,'ring')]
        if a==0x4ba880:c.allowed+=[(g+0x904,8,'selected'),(ANM+0xc4,16,'bounds')]
    if a==DRAW:
        c.call(a,ecx=OBJ,edx=cfg['color'],clobber=j);ret=None
    else:ret=c.call(a,args=(OBJ,),pop=0,clobber=j)
    check(not c.depth and not c.held and c.read(c.addr[LOCK],48)==INIT,'lock state')
    if c.mode=='R':
        draws=sum(t[0]==NEXT for t in c.logs)
        check(c.os[1]==c.os[2]==draws and bool(c.os[0])==bool(draws),'OS draw count')
    for k,d in [(HOLDER,word(ANM)),(SPEED,word(cfg['rate'])),(FIELD,cfg['field']),(SCREEN,cfg['screen']),
                (SLOTS,word(c.addr[SPEED]if cfg['hook']else 0)),(PAUSE,word(cfg['paused'])),(ENDING,word(cfg['end'])),(SCALE,word(cfg['scale']))]:
        check(c.read(c.addr[k],len(d))==d,'input global changed')
    tr=[]
    for region,off,n,value in c.trace:
        if region=='selected'and off==0:value-=g
        tr.append((region,off,n,value))
    return snapshot(c),ret,list(c.logs),tr
def coverage(c,plan,a):
    def size(t):
        if c.mode!='R':return c.img.procs[c.addr[t]][0][1]
        if hex(t)in plan['procedures']:return plan['procedures'][hex(t)]['length']
        edge=plan['anchors'][hex(t)]
        if 'body'in edge:return edge['body']
        return {ENTER:17,LEAVE:30,COOKIE:9,PROJ:551}[t]
    allow=[]
    if a in TIMED:allow.append((TICK,size(TICK)))
    if a in TIMED[:2]:
        allow.extend((t,size(t)) for t in [NEXT,ENTER,LEAVE])
        if c.mode=='R':
            allow.append((COOKIE,size(COOKIE))) # Security check at 462460 in the original lock acquisition
            for p,n in ((0x46233b,300),(NATIVE,4096)):c.addr[p]=p;allow.append((p,n))
    if a in EMIT or a==DRAW:
        allow+=[(PORT+i*8,1)for i in DEVICE]
        allow.extend((t,size(t))for t in [0x4ca360,COOKIE,DRAW]if a!=t)
        if a==0x4ba880:
            allow.extend((t,size(t))for t in (0x401ae0,0x535a50,PROJ))
            check(not any(c.addr[PROJ]<p<c.addr[PROJ]+size(PROJ)for p,n in c.blocks),'projection escaped')
    return c.seen(a,size(a),allow)
