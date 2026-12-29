"""Task registration on the existing chain, observing the actual nodes and the graphics object.
Reference OS locks and native heap, the initialization callback and device method are modeled."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
from screen_tasks_probe import seed_lists
import screen_tasks_vm as chain
from unicorn import UC_HOOK_BLOCK
from collections import Counter
ROOT=0x534fc0
UPDATE=0x534490
STARTUP=0x533c30
PASSES=((UPDATE,1),(0x532bc0,1),(0x532760,14),(0x532650,15),(0x5325b0,25),(0x5324e0,26),
        (0x532440,47),(0x532380,48),(0x532330,64),(0x5321a0,65),(0x532090,104))
LIMIT_BYTES=32*48
STORAGE=((),(),(),0,0)
GET=PORT+18*8
DATA_OUT=0x1a4
SURFACE=DATA+0x2300
def arena(reg):
    ids,sizes,tasks,used,num=reg
    check(len(ids)==len(sizes)==len(tasks)==num<=32 and 0<=used<=LIMIT_BYTES,'arena')
    return word(num)+b''.join(map(word,ids))+bytes(128-num*4),word(POOL)+word(LIMIT_BYTES)+word(used)+word(num)+b''.join(map(word,sizes))+bytes(128-num*4)
def setup(c,plan):
    c.task_mode=True;c.held_tasks=[];c.locks=[];c.tasks=[];c.new=0;c.private=[]
    c.reverse={c.addr[k]:k for k in [STARTUP,*(p for p,_ in PASSES)]}
    check(len(c.reverse)==12,'aliased service')
    c.reverse[c.addr[GRAPH]]=GRAPH
    def watch(q,p,n,value):
        for k in (CHAIN,ALLOC):
            if q.addr[k]<=p and p+n<=q.addr[k]+48:return
        if q.mode!='R' and (q.store<=p and p+n<=q.store+132 or q.heap<=p and p+n<=q.heap+144):return
        check(n==4,'unexpected write width '+str(n))
        v=value&MASK
        if POOL<=p and p+n<=POOL+LIMIT_BYTES:
            check(any(base<=p and p+n<=base+40 for base in q.tasks),'unowned node')
            if (p-POOL)%48 in (8,12,36) and v:v=q.reverse[v]
            q.trace.append(('pool',p-POOL,v))
        elif MANAGER<=p and p+n<=MANAGER+MN:q.trace.append(('list',p-MANAGER,v))
        elif q.addr[GRAPH]<=p and p+n<=q.addr[GRAPH]+G:q.trace.append(('graphics',p-q.addr[GRAPH],v))
        else:raise ValueError('outside regions '+hex(p))
    def intercept(q,k):
        if k!=NATIVE_NEW:return chain.hook(q,k)
        v=q.v;sp=v.reg_read(SP);size=get(q.read(sp+4,4));ptr=POOL+q.used
        check(q.locks==[ALLOC]and q.read(q.addr[ALLOC]+40,8)==word(41)+word(1),'heap lock')
        check(size==40 and ptr not in q.addresses and q.used+48<=LIMIT_BYTES and q.new<32,'task limits')
        q.addresses.append(ptr);q.sizes.append(size);q.tasks.append(ptr);q.used+=48;q.new+=1
        q.trace.append((k,size,ptr))
        if q.mode=='R':
            v.reg_write(AX,ptr);v.reg_write(SP,sp+4);v.reg_write(IP,get(q.read(sp,4)))
    host.setup(c,intercept,watch)
    def writable(p,n):
        check(p>=c.img.code_end,'data writing')
        c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    for k in (CHAIN,ALLOC):writable(c.addr[k],48)
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        writable(c.store,132);writable(c.heap,144)
    check(c.addr[GRAPH]+DATA_OUT==c.addr[0x62bce4] and c.img.ptr(c.addr[0x5a7220]+4)==c.addr[ALLOCATE]and
          c.addr[0x5a7220]+4 in c.img.reloc,'allocation or graphics layout')
    for k in (TASK_NEW,ADD_STEP,ADD_DRAW,NATIVE_NEW,ALLOCATE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,k:intercept(c,k),k,begin=p,end=p)
    def service(v,p,n,k):
        sp=v.reg_read(SP)
        check(not c.locks and not c.held_tasks,'service called under lock')
        if k==STARTUP:
            slot=c.tasks[-1]
            check(get(c.read(sp+4,4))==c.addr[GRAPH]and c.read(slot,20)==b''.join(word(i)for i in (0,3,c.addr[UPDATE],c.addr[STARTUP],0))
                  and get(c.read(slot+36,4))==c.addr[GRAPH],'unpublished startup')
            c.trace.append(('startup',slot,c.reply));ret=c.reply;pop=0
        else:
            check(c.reply==0 and struct.unpack('<5I',c.read(sp+4,20))==(DEV,0,0,0,c.addr[GRAPH]+DATA_OUT),'device ABI')
            ret=c.device_reply;pop=20
            c.trace.append(('device',18,ret,get(c.read(c.addr[GRAPH]+DATA_OUT,4))))
            if ret<0x80000000:v.mem_write(c.addr[GRAPH]+DATA_OUT,word(SURFACE))
        v.reg_write(AX,ret);v.reg_write(CX,0xab125678);v.reg_write(DX,0xcd124578)
        v.reg_write(SP,sp+4+pop);v.reg_write(IP,get(c.read(sp,4)))
    for p,k in ((c.addr[STARTUP],STARTUP),(GET,GET)):c.v.hook_add(UC_HOOK_CODE,service,k,begin=p,end=p)
    c.write(DEV,word(TABLE));c.write(TABLE+18*4,word(GET))
    c.v.hook_del(c.hook);p=c.addr[ROOT];c.hook=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+plan['procedures'][hex(ROOT)]['length']-1)
def translate(c,source,forward):
    b=bytearray(source)
    for slot in c.tasks:
        for d in (8,36):
            i=slot-POOL+d;v=get(b,i)
            put(b,i,c.addr[v]if forward else c.reverse[v])
    return bytes(b)
def restore(c,state):
    pool,mgr,g,reg=state
    ids,sizes,tasks,c.used,c.new=reg
    c.addresses=list(ids);c.sizes=list(sizes);c.tasks=list(tasks)
    c.write(POOL,translate(c,pool,True));c.write(MANAGER,mgr);c.v.mem_write(c.addr[GRAPH],g)
    for k in (CHAIN,ALLOC):c.v.mem_write(c.addr[k],INIT)
    c.v.mem_write(c.addr[MM],word(MANAGER))
    if c.mode!='R':
        ids0,heap=arena(reg);c.v.mem_write(c.store,ids0);c.v.mem_write(c.heap,heap)
def collect(c):
    check(not c.bad and not c.held_tasks and not c.locks and c.read(0,4)==word(MASK),'unbalanced state')
    for k in (CHAIN,ALLOC):check(c.read(c.addr[k],48)==INIT,'lock leak')
    check(c.read(c.addr[MM],4)==word(MANAGER) and c.read(DEV,4)==word(TABLE)and c.read(TABLE+18*4,4)==word(GET),'foreign device')
    if c.mode=='R':check(c.os[1]==c.os[2]==sum(k[0]==ENTER for k in c.trace),'OS lock balance')
    else:check((c.read(c.store,132),c.read(c.heap,144))==arena(book(c)),'allocation trace')
    return translate(c,c.read(POOL,LIMIT_BYTES),False),c.read(MANAGER,MN),c.read(c.addr[GRAPH],G),book(c)
def run(c,pair):
    c.reply,c.device_reply=pair;c.trace.clear();c.os.clear();c.bad.clear();c.private=[]
    value=c.call(ROOT,ecx=0x8e5e26,edx=0x127816,clobber=c.reply,limit=48000)
    return collect(c),value,tuple(c.trace)
def fixture(r,j):
    g=bytearray(r.randbytes(G));put(g,8,DEV)
    m=seed_lists(r,j)
    # Replace a sorted sublist with sorted duplicates to test stable insertion before equal priorities.
    for side in (0,1):
        p=get(m,24+40*side)
        priorities=[1,1,14,64] if j%2 else [-1,0,18,104]
        while p:
            off=get(m,p-MANAGER)-MANAGER;put(m,off,priorities.pop(0));p=get(m,p-MANAGER+4)
    return r.randbytes(LIMIT_BYTES),bytes(m),bytes(g),STORAGE
def oracle(state,pair,stats):
    source,mgr,g,reg=state;reply,device=pair;pool=bytearray(source);chain0=bytearray(mgr);owner=bytearray(g)
    ids,sizes,tasks,used,num=reg;ops=[]
    def put_at(ptr,v):
        if POOL<=ptr<POOL+LIMIT_BYTES:put(pool,ptr-POOL,v);ops.append(('pool',ptr-POOL,v))
        else:put(chain0,ptr-MANAGER,v);ops.append(('list',ptr-MANAGER,v))
    def read(ptr):
        return get(pool,ptr-POOL)if POOL<=ptr<POOL+LIMIT_BYTES else get(chain0,ptr-MANAGER)
    for i,t in ((0x90c,MASK-1),(0x910,0),(0x918,0)):
        put(owner,i,t);ops.append(('graphics',i,t))
    for j,(method,rank)in enumerate(PASSES):
        p=POOL+used;link=p+20;draw=bool(j);used+=48;num+=1
        ids+=(p,);sizes+=(40,);tasks+=(p,)
        ops.extend(((TASK_NEW,method),(ALLOCATE,40,4),(ENTER,ALLOC),(NATIVE_NEW,40,p),(LEAVE,ALLOC)))
        for pos,val in ((0,0),(4,0),(36,0),(20,p),(28,0),(24,0),(32,0),(4,1),(8,method),(12,0),(16,0),(4,3),(36,GRAPH)):
            put_at(p+pos,val)
        if not draw:put_at(p+12,STARTUP)
        ops.append((ADD_DRAW if draw else ADD_STEP,p,rank))
        if not draw:
            ops.append(('startup',p,reply));put_at(p+12,0)
        ops.append((ENTER,CHAIN));put_at(p,rank)
        prev=head=MANAGER+20+40*draw
        while read(prev+4)and signed(read(read(read(prev+4))))<rank:prev=read(prev+4)
        nxt=read(prev+4)
        if nxt and signed(read(read(nxt)))==rank:stats['before_equal']+=1
        stats['head'if prev==head else 'middle'if nxt else 'tail']+=1
        if nxt:put_at(link+4,nxt);put_at(nxt+8,link)
        put_at(prev+4,link);put_at(link+8,prev);ops.append((LEAVE,CHAIN))
        if reply:break
    if not reply:
        ops.append(('device',18,device,get(owner,DATA_OUT)))
        if device<0x80000000:put(owner,DATA_OUT,SURFACE)
    stats['early'if reply else 'device_error' if device>=0x80000000 else 'surface']+=1
    return (bytes(pool),bytes(chain0),bytes(owner),(ids,sizes,tasks,used,num)),reply,tuple(ops)
def payload(z):
    return b''.join(z[0][:3])+repr((z[0][3],z[1],z[2])).encode()
def discrepancy(z,w):
    j=next((i for i,(a,b)in enumerate(zip(z[2],w[2]))if a!=b),min(len(z[2]),len(w[2])))
    return dict(offsets=[mismatch(a,b)for a,b in zip(z[0][:3],w[0][:3])],return_values=[z[1],w[1]],first=j,
        observed=z[2][j:j+2],expected=w[2][j:j+2],counts=[len(z[2]),len(w[2])])
def direct(seed,n):
    plan,cs=start();recorded={};stats=Counter();h=hex(ROOT);errors={}
    truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():setup(c,plan)
    r=keyed(seed,'drawlist/client')
    for j in range(n):
        state=fixture(r,j)
        pair=((0,0,0,0,1,0x80000000,MASK,r.randrange(1,MASK))[j%8],(0,0x8007000e,1,MASK)[j%4])
        want=oracle(state,pair,stats);truth.update(payload(want))
        for m,c in cs.items():
            restore(c,state);z=run(c,pair);hashes[m].update(payload(z))
            if z!=want:
                q=discrepancy(z,want)
                check(m!='R','original operations '+str(q))
                err=errors.setdefault(h,{}).setdefault(m,dict(n=0,first=q));err['n']+=1
    blocks={m:c.seen(ROOT,plan['procedures'][h]['length'])for m,c in cs.items()}
    recorded[h]=dict(cases=n,failures=len(errors),models=plan['procedures'][h]['details']['models'],expected=truth.hexdigest(),
       hashes={m:t.hexdigest()for m,t in hashes.items()},paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(errors)),differences=errors,observations=recorded)
CALL=0x4b7567;RETURN=CALL+5;TOP=STACK-0x4000;FRAME=TOP+0x2600
def client_pages(c,ref):
    if c.mode!='R':
        for page in (CALL&~4095,ROOT&~4095):
            c.v.mem_map(page,4096,UC_PROT_READ|UC_PROT_EXEC);c.v.mem_write(page,ref.read(page,4096))
    check(c.read(CALL,20)==ref.read(CALL,20)and(get(c.read(CALL+1,4))+RETURN)&MASK==ROOT,'unrelated client')
    def event(v,p,n,_):
        if p in c.stop:v.emu_stop()
    c.stop=()
    for p in (ROOT,RETURN,0x4b7578,0x4b7590):c.v.hook_add(UC_HOOK_CODE,event,begin=p,end=p)
def client(c,pair):
    c.reply,c.device_reply=pair;c.trace.clear();c.os.clear();c.bad.clear();c.private=[]
    v=c.v;regs=(0x91070f,0x720c34,0x47b251,FRAME)
    for k,q in zip(SAVED,regs):v.reg_write(k,q)
    for k,q in ((AX,0x75fc6462),(CX,0xa11006),(DX,0x24455),(SP,TOP),(x.UC_X86_REG_EFLAGS,2)):v.reg_write(k,q)
    v.mem_write(TOP,word(0xcee132b6));v.mem_write(FRAME-0x227c,word(0x328f01ca)*3)
    c.stop=(ROOT,);v.emu_start(CALL,STOP,count=4)
    check(v.reg_read(IP)==ROOT and v.reg_read(SP)==TOP-4 and get(c.read(TOP-4,4))==RETURN,'client frame')
    c.stop=(RETURN,);v.emu_start(c.addr[ROOT],STOP,count=48000);c.calls+=1
    value=v.reg_read(AX)
    check(v.reg_read(IP)==RETURN and v.reg_read(SP)==TOP and c.read(TOP,4)==word(0xcee132b6) and
          tuple(v.reg_read(k)for k in SAVED)==regs,'client return')
    c.stop=(0x4b7578,0x4b7590);v.emu_start(RETURN,STOP,count=12);c.stop=()
    check(v.reg_read(IP)==(0x4b7578 if value else 0x4b7590)and v.reg_read(CX)==value and
          c.read(FRAME-0x227c,12)==word(0x328f01ca)+word(value)+word(0x328f01ca),'wrong result branch')
    return collect(c),value,tuple(c.trace)
def history(seed,n):
    plan,cs=start();r=keyed(seed,'drawlist/live');hashes={m:hashlib.sha256()for m in cs}
    truth=hashlib.sha256();counts=Counter();history=Counter()
    for c in cs.values():setup(c,plan);client_pages(c,cs['R'].img)
    for j in range(n):
        origin=fixture(r,j);normal=(0,0);mistake=(0x80004005,0)
        follow=((0 if j%2 else MASK),0x8007000e)
        a=oracle(origin,normal,counts);b=oracle(a[0],follow,counts);z=oracle(origin,mistake,Counter())
        truth.update(payload(a)+payload(b))
        for m,c in cs.items():
            restore(c,origin);first=client(c,normal);second=client(c,follow)
            check(first==a and second==b,'live task list '+m)
            hashes[m].update(payload(first)+payload(second))
            restore(c,origin);wrong=client(c,mistake);check(wrong==z and wrong!=first,'prediction')
            restore(c,origin);check(client(c,normal)==first and client(c,follow)==second,'recovery');history['corrected']+=1
            saved=first[0];restore(c,saved)
            check(client(c,follow)==second,'middle');history['midpoint']+=1
            restore(c,(saved[0],origin[1],saved[2],saved[3]))
            check(client(c,follow)[0][1]!=second[0][1],'lost membership');history['omitted_membership']+=1
            restore(c,(saved[0],saved[1],origin[2],saved[3]))
            check(client(c,follow)[0][2]!=second[0][2],'lost surface');history['omitted_surface']+=1
            # Valid pre-existing allocation with no list membership. Ownership position changes the next return.
            restore(c,(saved[0],origin[1],origin[2],STORAGE))
            check(client(c,normal)==first,'pool bytes alone unexpectedly changed a fresh allocation')
            restore(c,(saved[0],origin[1],origin[2],saved[3]))
            check(client(c,normal)[0][3]!=first[0][3],'stale allocation');history['omitted_allocations']+=1
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),history=history,
        paths=counts,hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),differences={})
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
