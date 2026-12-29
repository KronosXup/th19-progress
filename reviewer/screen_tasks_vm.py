"""Screen owner memory and task consumers. Allocations in each image have private storage.
Reference OS and heap edges alone are redirected. All manager and callback code remains executable."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_ieee import *
import screen_tasks_host as host
from shifts_rewind import PAIRS,verified_pairs
BASE_TABLE=0x5a7290
SCREEN_TABLE=0x5a72b8
MM=0x5d1a24
CHAIN=0x62ad18
ALLOC=0x62ad48
MANAGER=DATA+0x3000
MN=0x600
POOL=OBJ
CAP=0x200
FRESH=(0x402480,0x402510,0x4b9c50,0x4b9d40,0x4b9f00)
INIT_OBJ,DELETE,REMOVE,REGISTER,CREATE=FRESH
EXIT=0x4b9fa0
NATIVE_NEW=0x4633bd
NATIVE_SIZED=0x46338c
NATIVE_FREE=0x4633ed
ALLOCATE=0x4d6b50
TASK_NEW=0x4d5a60
TASK_KILL=0x4d5990
ADD_DRAW=0x4d5bb0
ADD_STEP=0x4d5c70
UNLINK=0x4057a0
BOUNDARY=(NATIVE_NEW,NATIVE_SIZED,NATIVE_FREE)
NESTED=(ALLOCATE,TASK_NEW,TASK_KILL,ADD_DRAW,ADD_STEP,UNLINK,ENTER,LEAVE)
MARKERS=(BASE_TABLE,SCREEN_TABLE,EXIT,*TIMED,*EMIT)
def statement(c,p):
    return c.reverse[p]if p else 0
def aligned(n):return (n+15)&~15
def write(c,p,n,value):
    for a in (CHAIN,ALLOC):
        if c.addr[a]<=p and p+n<=c.addr[a]+48:return
    if c.mode!='R':
        for a,k in ((c.store,132),(c.heap,144)):
            if a<=p and p+n<=a+k:
                c.private.append((p-a,n,value));return
    if POOL<=p and p+n<=POOL+CAP or MANAGER<=p and p+n<=MANAGER+MN:
        value&=(1<<(n*8))-1
        if p==POOL or any(n==4 and p in (b+8,b+16)for b in c.tasks):
            value=statement(c,value)
        c.trace.append(('write',p,n,value));return
    c.bad.append((hex(p),n))
def hook(c,k):
    v=c.v;sp=v.reg_read(SP);cx=v.reg_read(CX)
    arg=lambda j:get(c.read(sp+4+j*4,4))
    if k in (ENTER,LEAVE):
        token=arg(0)
        key=next((a for a in (CHAIN,ALLOC)if c.addr[a]==token),None)
        check(key is not None,'unknown storage lock')
        if k==ENTER:
            check(key not in c.locks,'unexpected recursive lock');c.locks.append(key)
        else:check(c.locks and c.locks.pop()==key,'unlock mismatch')
        c.trace.append((k,key));return
    if k in BOUNDARY:
        if k!=NATIVE_SIZED:check(c.locks and c.locks[-1]==ALLOC and c.read(c.addr[ALLOC]+40,8)==word(41)+word(1),'unlocked heap')
        if k==NATIVE_NEW:
            n=arg(0);p=POOL+c.used
            check(n in (0x28,0x48)and c.used+aligned(n)<=CAP and p not in c.addresses,'invalid allocation')
            c.used+=aligned(n);c.new+=1;c.addresses.append(p);c.sizes.append(n)
            if n==40:c.tasks.append(p)
            c.trace.append((k,n,p))
        else:
            p=arg(0)
            check(p and p in c.addresses,'invalid release '+hex(p))
            slot=c.addresses.index(p)
            if k==NATIVE_SIZED:check(arg(1)==c.sizes[slot]==0x48,'wrong free size')
            c.trace.append((k,p,c.sizes[slot]));c.addresses[slot]=0
        if c.mode=='R':
            v.reg_write(AX,p if k==NATIVE_NEW else 0xbaab77)
            v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
        return
    if k==ALLOCATE:
        check(get(c.read(cx,4))==c.addr[0x5a7220]and arg(1)==4,'allocator or alignment')
        c.trace.append((k,arg(0),arg(1)))
    elif k==TASK_NEW:c.trace.append((k,statement(c,arg(0))))
    elif k in (ADD_DRAW,ADD_STEP):c.trace.append((k,arg(0),signed(arg(1))))
    elif k==TASK_KILL:
        check(cx==MANAGER and c.locks==[CHAIN],'unprotected remove')
        c.trace.append((k,arg(0)))
    elif k==UNLINK:c.trace.append((k,cx))
    elif k in (INIT_OBJ,REGISTER,DELETE,REMOVE):
        check(cx==POOL,'wrong owner '+hex(cx))
        if k==REGISTER:c.trace.append((k,arg(0),arg(1),arg(2),arg(3),arg(5)))
        elif k==DELETE:c.trace.append((k,arg(0)))
        else:c.trace.append((k,))
    elif k==EXIT:
        check(arg(0)==POOL,'foreign event');c.trace.append((k,arg(0)))
    else:raise ValueError('unexpected site '+hex(k))
def init(c,plan):
    c.task_mode=True;c.held_tasks=[];c.locks=[];c.private=[];c.new=0;c.tasks=[]
    host.setup(c,hook,write)
    v=c.v
    for k in (CHAIN,ALLOC):
        p=c.addr[k];check(p>=c.img.code_end,'lock section')
        v.mem_protect(p&~4095,((p+4095+48)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.reverse={c.addr[k]:k for k in MARKERS}
    check(len(c.reverse)==len(set(MARKERS)),'repeated binding')
    for key in (BASE_TABLE,SCREEN_TABLE):
        row=plan['anchors'][hex(key)]
        for j,who in enumerate(row['pointers']):
            p=c.addr[key]+4*j;fn=c.addr[int(who,16)]
            check(get(c.read(p,4))==fn and p in c.img.reloc and c.img.code(fn),'wrong bound method')
    p=c.addr[0x5a7220]+4
    check(get(c.read(p,4))==c.addr[ALLOCATE] and p in c.img.reloc,'allocation method')
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        for p,n in [(c.store,132),(c.heap,144)]:v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    def visit(v,p,n,k):hook(c,k)
    for k in (*BOUNDARY,*NESTED[:-2],INIT_OBJ,REGISTER,DELETE,REMOVE,EXIT):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,visit,k,begin=p,end=p)
    if c.mode=='R':verified_pairs(c.img)
def storage(c):
    return (word(len(c.addresses))+b''.join(map(word,c.addresses))+bytes(128-4*len(c.addresses)),
        word(POOL)+word(CAP)+word(c.used)+word(c.new)+b''.join(map(word,c.sizes))+bytes(128-4*len(c.sizes)))
def validate(c):
    check(not c.bad and not c.held_tasks and not c.locks,'access or lock '+repr(c.bad[:3]))
    for g in (CHAIN,ALLOC):check(c.read(c.addr[g],48)==INIT,'lock incomplete')
    check(get(c.read(c.addr[MM],4))==MANAGER,'manager changed')
    if c.mode!='R':check((c.read(c.store,132),c.read(c.heap,144))==storage(c),'ownership record changed')
    else:check(c.os[1]==c.os[2]==sum(t[0]==ENTER for t in c.trace),'incomplete OS calls')
def book(c):
    return (tuple(c.addresses),tuple(c.sizes),tuple(c.tasks),c.used,c.new)
def stage(c,registry):
    ids,sizes,tasks,c.used,c.new=registry
    c.addresses=list(ids);c.sizes=list(sizes);c.tasks=list(tasks)
    for k in (CHAIN,ALLOC):c.v.mem_write(c.addr[k],INIT)
    c.v.mem_write(c.addr[MM],word(MANAGER))
    if c.mode!='R':
        owners,heap=storage(c);c.v.mem_write(c.store,owners);c.v.mem_write(c.heap,heap)
def translated(c,b,callbacks,reverse):
    q=bytearray(b)
    for j in callbacks:
        key=get(q,j)
        if key:put(q,j,statement(c,key)if reverse else c.addr[key])
    return bytes(q)
def readstate(c):
    callbacks=[p-POOL+off for p in c.tasks for off in (8,16)]
    if c.typed:callbacks.append(0)
    return translated(c,c.read(POOL,CAP),callbacks,True),c.read(MANAGER,MN),book(c)
def install(c,state):
    pool,manager,records,typed=state
    c.typed=typed;stage(c,records)
    positions=[p-POOL+off for p in c.tasks for off in (8,16)]
    if typed:positions.append(0)
    c.write(POOL,translated(c,pool,positions,False));c.write(MANAGER,manager)
    check(readstate(c)==state[:3],'initial state drift')
def invoke_owner(c,a,args,j):
    c.trace.clear();c.private.clear();c.os.clear();c.task_mode=True
    r=c.call(a,**args,clobber=j)
    c.typed=True;validate(c)
    if a not in (INIT_OBJ,DELETE,CREATE,EXIT):r=None
    return readstate(c),r,list(c.trace)
def coverage_owner(c,plan,a):
    def length(k):
        if c.mode!='R':return c.img.procs[c.addr[k]][0][1]
        if hex(k) in plan['procedures']:return plan['procedures'][hex(k)]['length']
        if k in NESTED[:-2]:return plan['anchors'][hex(k)]['body']
        return {ENTER:17,LEAVE:30,NATIVE_NEW:5,NATIVE_SIZED:13,NATIVE_FREE:5,COOKIE:9}[k]
    related={CREATE:[ALLOCATE,NATIVE_NEW,INIT_OBJ,REGISTER,TASK_NEW,ADD_STEP,ADD_DRAW],
             REGISTER:[ALLOCATE,NATIVE_NEW,TASK_NEW,ADD_STEP,ADD_DRAW],
             INIT_OBJ:[],REMOVE:[TASK_KILL,UNLINK,NATIVE_FREE],DELETE:[REMOVE,TASK_KILL,UNLINK,NATIVE_SIZED,NATIVE_FREE]}[a]
    if a!=INIT_OBJ:related.extend((ENTER,LEAVE))
    more=[(k,length(k))for k in related]
    if c.mode=='R'and a!=INIT_OBJ:
        more.append((COOKIE,length(COOKIE)))
        for k,n in [(0x46233b,300),(NATIVE,4096)]:c.addr[k]=k;more.append((k,n))
    row=plan['procedures'][hex(a)]
    if a==REGISTER:
        check(length(a)==(401 if c.mode=='R'else 444)and row['details']['table']==[404,10,0],'schedule boundaries')
        return c.seen(a,row['length'],more)
    return c.seen(a,length(a),more)
