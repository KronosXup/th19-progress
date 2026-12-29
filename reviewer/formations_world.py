"""Isolated execution of two-clock creation. Only heap and OS synchronization are modeled.
Use separate images of the two eligible sides. Never copy reference state to another processor."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
RESOURCE,ALLOC,NEW,ENTER,LEAVE,LOCK=0x5a7220,0x4d6b50,0x4633bd,0x46230c,0x46231d,0x62ad48
MOVE,QUEUE,OWNER,START,ADJUST,CHECK=0x4111e0,0x40e330,0x4172e0,0x417650,0x4121a0,0x462f2d
TABLE,READY,LEVEL,MODE,BONUS,SIDES=0x5a8a68,0x417210,0x62b250,0x62b254,0x62ba80,0x5d1a60
GLOBAL=(LEVEL,MODE,BONUS)
PORT=0x3500000
PLAYERS=DATA+0x10000
STEP=0x100
SIZE=212
BASE=(0x4171a0,START,READY)
# Each record names storage extent, original dispatch table, deletion operation and binding.
FACTORY={
 0x53ded0:(232,0x5a8cc0,0x418df0,0x416fd0),0x53e760:(256,0x5a8d7c,0x41a1a0,0x419a30),
 0x541280:(228,0x5a8fb0,0x41b550,0x416fd0),0x541db0:(256,0x5a906c,0x41a1a0,0x416fd0),
 0x542190:(308,0x5a9128,0x41ec60,0x416fd0),0x542570:(308,0x5a9208,0x41ec60,0x420260),
 0x5429c0:(312,0x5a92d0,0x422810,0x421ee0),0x542dc0:(236,0x5a938c,0x424420,0x423e40),
 0x543200:(288,0x5a9448,0x425970,0x416fd0),0x5435b0:(236,0x5a9504,0x424420,0x416fd0),
 0x543940:(236,0x5a95c0,0x424420,0x428690),0x543c90:(236,0x5a967c,0x424420,0x416fd0),
 0x544030:(236,0x5a9744,0x424420,0x42b670),0x544360:(236,0x5a9800,0x424420,0x416fd0),
 0x5446b0:(304,0x5a98e0,0x42efb0,0x42e580)}
TIER={0x419a30:((30,30,30,30),240),0x420260:((32,32,32,32),240),0x421ee0:((10,14,16,20),240),
    0x423e40:((12,15,17,20),240),0x428690:((30,30,30,30),300),0x42e580:((8,10,12,16),300)}
BIND={k[3] for k in FACTORY.values()}
DIRECT=(0x420260,0x421ee0,0x428690,0x42b670)
ALL=(ADJUST,OWNER,*DIRECT,*FACTORY)
def table(c,tab,i,key):
    p=c.addr[tab]+4*i
    check(p in c.img.reloc and get(c.read(p,4))==c.addr[key]and c.img.code(c.addr[key]),'misdirected method '+hex(tab))
    return key
def check_tables(c,plan):
    for f,record in FACTORY.items():
        n,t,drop,act=record
        item=plan['procedures'][hex(f)]['details']
        check(item['size']==n and item['table']==hex(t),'incorrect factory binding')
        ops=(drop,act,READY)
        check(plan['anchors'][hex(t)]['pointers']==list(map(hex,ops)),'bad prefix')
        for i,x in enumerate(ops):table(c,t,i,x)
    check(plan['anchors'][hex(TABLE)]['pointers']==list(map(hex,BASE)),'base prefix')
    for i,x in enumerate(BASE):table(c,TABLE,i,x)
    table(c,RESOURCE,1,ALLOC)
def page(c,p,n):
    check(p>=c.img.code_end and not c.img.code(p),'unexpected data section')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def terminate(c,v,sp,pop,value=0):
    pc=get(c.read(sp,4));check(c.img.code(pc),'invalid continuation')
    v.reg_write(AX,value);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,pc)
def setup(c,plan):
    check_tables(c,plan)
    v=c.v;v.hook_del(c.hook);v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.lock=c.addr[LOCK];c.heap=None if c.mode=='R'else c.img.symbols['_factory_heap']
    page(c,c.lock,48)
    for a in GLOBAL:page(c,c.addr[a],4)
    if c.heap:page(c,c.heap,16)
    c.events=[];c.bad=[];c.service=Counter();c.allocations=0;c.held=False;c.extra=[];c.target=0;c.extent=0
    def write(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.target<=p and p+n<=c.target+c.extent and (not c.factory or c.allocations==1):return
        if c.factory:
            if p==0 and n==4:return
            if c.lock<=p and p+n<=c.lock+48:return
            if c.heap and c.heap+8<=p and p+n<=c.heap+16:return
        if c.params and n==4:
            if p==c.addr[MODE]or p==c.addr[BONUS]and c.expected_mode==0 or c.tuned and p==c.addr[LEVEL]:
                c.updates.append((next(k for k in GLOBAL if c.addr[k]==p),value&MASK));return
            if p in (c.params+0x38,c.params+0x40):
                c.updates.append((p-c.params,value&MASK));return
        if any(i<=p and p+n<=e for i,e in c.extra):return
        c.bad.append((hex(p),n))
    def mark(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX);arg=get(c.read(sp+4,4))
        if k in (ENTER,LEAVE):
            check(arg==c.lock,'other storage lock')
            c.events.append((k,get(c.read(c.lock+44,4))))
        elif k==ALLOC:
            check(get(c.read(cx,4))==c.addr[RESOURCE] and arg==c.extent and get(c.read(sp+8,4))==4,'unexpected allocation')
            c.events.append((k,arg,4))
        elif k==NEW:
            check(arg==c.extent and not c.allocations and c.factory,'incorrect allocation extent')
            check(c.read(c.lock+40,8)==word(41)+word(c.depth+1),'unguarded storage')
            c.events.append((k,arg));c.allocations+=1
            if c.mode=='R':c.service['heap']+=1;terminate(c,v,sp,0,c.target)
        elif k==OWNER:
            check(cx==c.target and c.read(cx,c.extent)==c.initial,'owner storage modified before constructor')
            c.events.append((k,cx))
        elif k==MOVE:
            check(cx==c.target+24 and c.read(c.target,24)==word(c.addr[TABLE])+bytes(20),'motion called out of sequence')
            c.events.append((k,cx))
        elif k==QUEUE:
            check(cx==c.target+96 and arg==0 and c.read(cx,16)==bytes(16),'wrong queue head')
            if c.events[-1][0]==MOVE:check(c.read(c.target+24,72)==bytes(72),'motion is not cleared')
            else:check(c.events[-1][0]==QUEUE and c.read(c.target+136,76)==bytes(76),'incomplete owner reset')
            c.events.append((k,cx,arg))
        elif k in BIND or k==START:
            check(cx==c.target and arg==c.side and get(c.read(cx,4))==c.addr[c.table],'wrong side binding')
            c.events.append((k,arg))
        elif k==ADJUST:
            check(cx==c.params,'unrelated side data')
            c.events.append((k,cx,arg,get(c.read(sp+8,4))))
        elif k==CHECK:
            # The retail lock runtime checks its own frame before returning to enter().
            # That is a runtime-internal check. The tier lookup has a separate caller check.
            if c.mode=='R' and get(c.read(sp,4))==0x462465:
                check(c.factory and c.events[-1][0]==ENTER and not c.allocations,'lock check out of phase')
                c.service['retail_lock_cookie']+=1
                c.lock_checks+=1
            else:c.events.append((k,))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for k in (ENTER,LEAVE,ALLOC,NEW,OWNER,MOVE,QUEUE,START,ADJUST,CHECK,*BIND):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,mark,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def primitive(v,p,n,code):
            sp=v.reg_read(SP);c.service[code]+=1
            if code=='GetCurrentThreadId':terminate(c,v,sp,0,41);return
            check(get(c.read(sp+4,4))==c.lock+8,'unknown OS lock')
            if code.startswith('Acquire'):
                check(not c.held,'competing lock owner');c.held=True
            else:check(c.held,'release of unowned lock');c.held=False
            terminate(c,v,sp,1)
        for j,code in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            entries=[k for k,w in c.img.imports.items()if w==('kernel32.dll',code)]
            check(len(entries)==1,'missing OS primitive')
            p=PORT+j*16;v.mem_write(entries[0],word(p));v.hook_add(UC_HOOK_CODE,primitive,code,begin=p,end=p)
def globals_read(c):return tuple(signed(get(c.read(c.addr[a],4)))for a in GLOBAL)
def initialize(c,ctx,values):
    c.actors=ctx[:120]
    c.v.mem_write(c.addr[SIDES],c.actors)
    c.write(PLAYERS,ctx[120:])
    for a,v in zip(GLOBAL,values):c.v.mem_write(c.addr[a],word(v))
def scene(r,j):
    ctx=bytearray(r.randbytes(120+2*STEP))
    for i in range(2):put(ctx,i*60,i);put(ctx,i*60+56,PLAYERS+i*STEP)
    values=((-1,0,1,2,3,-123,2,3)[(j//2)%8],(-1000,0,1,2,3,4,0,7,0)[(j//3)%9],
       (-20,0,1,999,1000,9000,r.randint(-1500,3000))[(j//5)%7])
    return bytes(ctx),values
def prepare(c,a,p,extent,table,side,depth,act,buf):
    c.factory=a in FACTORY
    c.target=p;c.table=table;c.extent=extent;c.side=side;c.depth=depth;c.allocations=0
    c.lock_checks=0;c.initial=bytes(buf[16:-16]);c.extra.clear();c.bad.clear();c.events.clear();c.updates=[]
    c.tuned=act in TIER
    c.params=PLAYERS+side*STEP if c.tuned or a==ADJUST else 0
    c.expected_mode=max(0,min(3,globals_read(c)[1]))
    if c.factory:
        c.locked=bytearray(word(0x101)+bytes(36)+word(41 if depth else MASK)+word(depth))
        if depth:put(c.locked,8,41)
        c.held=bool(depth)
        c.v.mem_write(c.lock,bytes(c.locked))
        c.room=(extent+15)&~15
        if c.heap:c.v.mem_write(c.heap,word(p)+word(c.room)+bytes(8))
def profile(a):
    if a in FACTORY:return FACTORY[a]
    if a in BIND:return next(rec for rec in FACTORY.values()if rec[3]==a)
    return SIZE,TABLE,BASE[0],None
def defaults(a,b):
    n=FACTORY[a][0]
    if n in (228,232,236,256):
        put(b,16+0xd8,10)
        if n==236:put(b,16+0xe4,100)
        if n==256:put(b,16+0xe8,30 if a==0x53e760 else 100)
    if n in (308,312):put(b,16+0x10c,10);put(b,16+0x11c,100)
    if n==288:put(b,16+0x10c,10);put(b,16+0x118,100)
    if n==304:put(b,16+0x118,10)
def start_timer(buf,offset,value):
    flags=get(buf,16+offset+16)
    if not flags&1:put(buf,16+offset+12,0);put(buf,16+offset+16,flags|1)
    put(buf,16+offset,value-1);put(buf,16+offset+4,value);put(buf,16+offset+8,fbits(float(value)))
def step(c,a,p,side,depth,clobber,args=None,owner=None):
    n,t,drop,act=profile(a if owner is None else owner)
    if owner is not None:check(owner in FACTORY and act==a,"wrong table for rebind")
    before=c.read(p-16,n+32);post=bytearray(before)
    people=bytearray(c.read(PLAYERS,2*STEP))
    level,mode,bonus=globals_read(c)
    prepare(c,a,p,n,t,side,depth,act,before)
    events=[];changes=[]
    if c.factory:events.extend([(ALLOC,n,4),(ENTER,depth),(NEW,n),(LEAVE,depth+1)])
    if a==OWNER or c.factory:
        post[16:-16]=bytes(n);put(post,16,c.addr[t]);put(post,16+0x70,p+0x60)
        events.extend([(OWNER,p),(MOVE,p+24),(QUEUE,p+96,0),(QUEUE,p+96,0)])
        if c.factory:defaults(a,post)
    if act:
        events.extend([(act,side),(START,side)])
        start_timer(post,4,0);start_timer(post,0x88,-1)
        for k,u in [(0xb0,0),(0xb4,1),(0xc0,-1),(0xcc,side),(0xd0,c.addr[SIDES]+60*side)]:put(post,16+k,u)
        if act==0x42b670:put(post,16+0xdc,0)
    if c.params:
        if c.tuned:
            level=min(99999,max(0,level));check(level<4,'only four initialized table values')
            row,duration=TIER[act];value=row[level]
            changes.append((LEVEL,level))
        else:value,duration=args
        events.append((ADJUST,c.params,value&MASK,duration&MASK))
        if c.tuned:events.append((CHECK,))
        mode=min(3,max(0,mode));changes.append((MODE,mode))
        if mode==0:
            bonus=max(0,min(999,bonus));changes.append((BONUS,bonus))
            value+=2*bonus
        for off,xv in ((0x38,value),(0x40,duration)):
            put(people,STEP*side+off,xv);changes.append((off,xv&MASK))
    if a==ADJUST:
        c.extent=0
        c.call(a,c.params,args=args,clobber=clobber)
        ret=0
    elif a==OWNER:
        ret=c.call(a,p,clobber=clobber)
    elif a in BIND:
        check(get(before,16)==c.addr[t],'binding on foreign table')
        ret=c.call(table(c,t,1,act),p,args=(side,),clobber=clobber)
    else:ret=c.call(a,ecx=0x66778899,edx=0x55a12233,args=(side,),pop=0,clobber=clobber)
    check(ret==(p if a==OWNER or c.factory else 0)and not c.bad,'return or stray write '+str((ret,c.bad[:3])))
    if c.factory:
        check(c.lock_checks==int(c.mode=='R') and c.allocations==1 and c.read(c.lock,48)==c.locked and c.held==bool(depth) and c.read(0,4)==word(MASK),'lock or exception chain')
        if c.heap:check(c.read(c.heap,16)==word(p)+word(c.room)*2+word(1),'allocation cursor')
    check(c.events==events and changes==c.updates,'sequence '+str((c.events,events,c.updates,changes)))
    check(c.read(c.addr[SIDES],120)==c.actors and c.read(PLAYERS,2*STEP)==people,'wrong player memory')
    check(globals_read(c)==(level,mode,bonus),'bound correction mismatch')
    buf=bytearray(c.read(p-16,n+32));i=mismatch(buf,post)
    check(buf==post,'object offset '+str((i,buf[i:i+8].hex(),post[i:i+8].hex())) if i is not None else 'length')
    if a!=ADJUST:put(buf,16,t)
    if act:put(buf,16+0xd0,SIDES+60*side)
    return bytes(buf+people)+word(ret)+word(level)+word(mode)+word(bonus)+repr((events,changes)).encode()
