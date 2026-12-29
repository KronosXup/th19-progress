"""Observe both 64 and 72 byte screen owners, including task ownership and publication."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
from screen_tasks_probe import seed_lists,expected_node,unlink
from wk_screenflow_visual import report,note
from unicorn import UC_HOOK_MEM_READ
import screen_tasks_vm as shared
import wk_slot_tick as callbacks
COOP,SLOT,BYE=0x4ea560,0x4edb10,0x40cea0
STEP_FN,DRAW_FN=0x4edab0,0x4eda90
UPDATE2,DRAW2=0x4ba7f0,0x4ba790
SIDE,VMT,HOSTPTR=0x5d1a60,0x5a8400,0x5d1a38
EXTERNAL=DATA+0x5000
ESIZE=0x3650
INSTANCE=POOL+160
VT=DATA+0x1600
FINALIZE=PORT+0x720
MEMORY=DATA+0x9200

def protect(c,addr,n):
    p=addr&~4095
    check(p>=c.img.code_end,'expected data page')
    c.v.mem_protect(p,((addr+n+4095)&~4095)-p,UC_PROT_READ|UC_PROT_WRITE)
def observe_write(c,p,n,x):
    for a in (CHAIN,ALLOC):
        if c.addr[a]<=p and p+n<=c.addr[a]+48:return
    if c.mode!='R':
        for addr,size in [(c.store,132),(c.heap,144)]:
            if addr<=p and p+n<=addr+size:c.private.append((p-addr,n,x));return
    x&=(1<<(n*8))-1
    if c.context==COOP and EXTERNAL+0x360c<=p and p+n<=EXTERNAL+0x3624:
        c.external.append((p-EXTERNAL,n,x));return
    if p==MEMORY+0x710 and n==4 and c.context==STEP_FN:
        c.effects.append(('side',x));return
    if c.context in (SLOT,BYE) and c.addr[SIDE]<=p and p+n<=c.addr[SIDE]+120:
        c.effects.append(('record',p-c.addr[SIDE],n,x));return
    if POOL<=p and p+n<=POOL+CAP or MANAGER<=p and p+n<=MANAGER+MN:
        if n==4 and x:
            if p==POOL or any(p in (a+8,a+16)for a in c.tasks):
                check(x in c.reverse,'unknown typed pointer '+hex(x));x=c.reverse[x]
            elif c.context==SLOT and p==POOL+60:
                check(x in (c.addr[SIDE],c.addr[SIDE]+60),'bad side binding');x=SIDE+x-c.addr[SIDE]
        c.effects.append(('write',p,n,x));return
    c.bad.append((hex(p),n))

def intercept(c,k):
    v=c.v;sp=v.reg_read(SP)
    a=get(c.read(sp+4,4))
    if k==NATIVE_NEW and a==64:
        check(c.locks==[ALLOC]and c.read(c.addr[ALLOC]+40,8)==word(41)+word(1)and c.used==0 and not c.addresses,'unexpected owner allocation')
        c.used=64;c.new+=1;c.addresses.append(POOL);c.sizes.append(64)
        c.trace.append((k,64,POOL));value=POOL
    elif k==NATIVE_SIZED and c.context==BYE:
        check(a==POOL and get(c.read(sp+8,4))==64 and c.sizes[0]==64 and c.addresses[0]==a,'invalid owner release')
        c.addresses[0]=0;c.trace.append((k,a,64));value=0xc0ffee
    elif k==TICK and c.context==STEP_FN:
        check(v.reg_read(CX)==POOL+28,'script clock');c.trace.append(('clock',));return
    else:
        shared.hook(c,k);return
    if c.mode=='R':
        v.reg_write(AX,value);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))

def setup(c,plan):
    c.locks=[];c.task_mode=True;c.held_tasks=[];c.tasks=[];c.new=0;c.private=[];c.context=None
    c.reverse={c.addr[h]:h for h in (*MARKERS,VMT,STEP_FN,DRAW_FN) if h in c.addr}
    host.setup(c,intercept,observe_write)
    for a,n in ((CHAIN,48),(ALLOC,48),(SIDE,120),(HOSTPTR,4),(HOLDER,4),(SLOTS,4),(SPEED,4)):
        if a in c.addr:protect(c,c.addr[a],n)
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        protect(c,c.store,132);protect(c,c.heap,144)
    for h in (VMT,SCREEN_TABLE,BASE_TABLE):
        if h not in c.addr:continue
        for i,dest in enumerate(plan['anchors'][hex(h)]['pointers']):
            addr=c.addr[h]+4*i;fn=c.addr[int(dest,16)]
            check(addr in c.img.reloc and get(c.read(addr,4))==fn and c.img.code(fn),'real slots')
    addr=c.addr[0x5a7220]+4
    check(addr in c.img.reloc and get(c.read(addr,4))==c.addr[ALLOCATE],'real allocator method')
    def dispatch(v,ip,n,k):intercept(c,k)
    for k in (*BOUNDARY,*NESTED[:-2],INIT_OBJ,REGISTER,DELETE,REMOVE,EXIT):
        addr=c.addr[k];c.v.hook_add(UC_HOOK_CODE,dispatch,k,begin=addr,end=addr)
    def child(v,p,n,_):
        sp=v.reg_read(SP)
        check(v.reg_read(CX)==INSTANCE and get(c.read(sp+4,4))==0 and
            get(c.read(POOL,4))==c.addr[VMT] and get(c.read(POOL+20,4))==INSTANCE,'child finalization context')
        c.trace.append(('release',INSTANCE));v.reg_write(AX,0x5656);v.reg_write(CX,0xaaaa1111);v.reg_write(DX,0x4444aaaa)
        v.reg_write(SP,sp+8);v.reg_write(IP,get(c.read(sp,4)))
    c.v.hook_add(UC_HOOK_CODE,child,begin=FINALIZE,end=FINALIZE);c.write(VT,word(FINALIZE))
    def read(v,k,p,n,x,_):
        if c.context==SLOT and p==POOL+44:c.effects.append(('read-age-flags',n))
    c.v.hook_add(UC_HOOK_MEM_READ,read,begin=POOL+44,end=POOL+47)
    if HOSTPTR in c.addr:c.v.mem_write(c.addr[HOSTPTR],word(EXTERNAL))
    c.v.mem_write(c.addr[HOLDER],word(MEMORY))
    c.v.mem_write(c.addr[SLOTS],word(c.addr[SPEED]));c.v.mem_write(c.addr[SPEED],word(fbits(1.)))

def physical(c,state,typed,coop):
    raw,manager,special,index=state
    stage(c,index)
    c.typed=typed
    if typed:
        p=bytearray(raw);put(p,0,c.addr[get(p)])
        if not coop:put(p,60,c.addr[SIDE]+60*get(p,56))
        for addr in c.tasks:
            for d in (8,16):
                i=addr-POOL+d;target=get(p,i)
                if target:put(p,i,c.addr[target])
        raw=bytes(p)
    c.write(POOL,raw);c.write(MANAGER,manager)
    if coop:c.write(EXTERNAL,special)
    else:c.v.mem_write(c.addr[SIDE],special)
    check(observe(c,typed,coop)==state,'state mapping')
def observe(c,typed,coop):
    p=bytearray(c.read(POOL,CAP))
    if typed:
        put(p,0,c.reverse[get(p)])
        if not coop:
            side=get(p,56)
            check(side in (0,1) and get(p,60)==c.addr[SIDE]+side*60,'side record recipient')
            put(p,60,SIDE+side*60)
        for addr in c.tasks:
            for d in (8,16):
                i=addr-POOL+d;key=get(p,i)
                if key:put(p,i,c.reverse[key])
    extra=c.read(EXTERNAL,ESIZE) if coop else c.read(c.addr[SIDE],120)
    return bytes(p),c.read(MANAGER,MN),extra,book(c)
def dispatch(c,h,j,**params):
    c.context=h;c.trace=[];c.bad=[];c.external=[];c.private=[];c.os.clear();c.effects=[]
    ret=c.call(h,clobber=j,**params)
    validate(c)
    if h==COOP:check(get(c.read(c.addr[HOSTPTR],4))==EXTERNAL,'global host changed');ret=None
    return observe(c,True,h==COOP),ret,c.trace,c.external,c.effects

def create(r,j,coop,paths):
    p=bytearray(r.randbytes(CAP));manager=seed_lists(r,j)
    # Exercise equal priorities using otherwise unchanged sorted lists.
    for kind,rank in enumerate((24,10) if coop else (32,44)):
        current=get(manager,kind*40+24)
        if current and j%7==1:
            while current:
                cell=get(manager,current-MANAGER);put(manager,cell-MANAGER,rank)
                current=get(manager,current-MANAGER+4)
    extra=bytearray(r.randbytes(ESIZE if coop else 120));side=j%2
    if coop:put(extra,0x3620,(get(extra,0x3620)&~1)|side)
    initial=(bytes(p),bytes(manager),bytes(extra),((),(),(),0,0))
    size=72 if coop else 64
    tags=[];ptrs=[POOL];levels=[size];tasks=[];used=aligned(size)
    calls=[(ALLOCATE,size,4),(ENTER,ALLOC),(NATIVE_NEW,size,POOL),(LEAVE,ALLOC)]
    if coop:calls.append((INIT_OBJ,))
    p[:size]=word(SCREEN_TABLE if coop else VMT)+word(2)+bytes(size-8)
    for step,(method,priority) in enumerate(((UPDATE2,24),(DRAW2,10))if coop else((STEP_FN,32),(DRAW_FN,44))):
        slot=POOL+used;tasks.append(slot);ptrs.append(slot);levels.append(40);used+=aligned(40)
        calls.extend([(TASK_NEW,method),(ALLOCATE,40,4),(ENTER,ALLOC),(NATIVE_NEW,40,slot),(LEAVE,ALLOC),
              (ADD_DRAW if step else ADD_STEP,slot,priority),(ENTER,CHAIN),(LEAVE,CHAIN)])
        expected_node(p,manager,slot,method,priority,step,tags)
    paths.update(tags);stores=[]
    if coop:
        put(p,tasks[0]-POOL+16,EXIT)
        for k,x in ((16,2),(28,30),(48,MASK),(64,1),(68,2)):put(p,k,x)
        flags=get(extra,0x3620)
        if not flags&1:
            stores.extend([(0x3614,4,0),(0x3618,4,0),(0x361c,4,0),(0x3620,4,flags|1)])
        paths['host'+str(flags&1)]+=1
        stores.extend([(0x3614,4,30),(0x3618,4,fbits(30.)),(0x3610,4,29),(0x360c,4,get(extra,0x360c)|2)])
        for k,_,x in stores:put(extra,k,x)
    else:
        for off,x in ((28,MASK),(44,1),(56,side),(60,SIDE+60*side)):put(p,off,x)
        put(extra,60*side+28,POOL);paths['side'+str(side)]+=1
    goal=(bytes(p),bytes(manager),bytes(extra),(tuple(ptrs),tuple(levels),tuple(tasks),used,3))
    return initial,goal,calls,stores,({}if coop else {'ecx':side}),None if coop else POOL
def teardown(s,j,stats):
    raw,mgr,extra,(ids0,sizes0,nodes,used,count)=s
    ids=list(ids0);sizes=list(sizes0);p=bytearray(raw);m=bytearray(mgr);mode=(j//2)%4
    if j%2:
        ids.append(INSTANCE);sizes.append(32);used+=32
        put(p,20,INSTANCE);put(p,INSTANCE-POOL,VT)
    for k,addr in enumerate(nodes):
        if j%(3+2*k)==0:put(p,addr-POOL+4,2)
        if j%(7+4*k)==0:put(p,8+4*k,0)
    if j%4==0:put(m,80,nodes[(j//4)%2]+20)
    before=(bytes(p),bytes(m),extra,(tuple(ids),tuple(sizes),nodes,used,count))
    calls=[];tags=[]
    if get(p,20):
        calls.extend([('release',INSTANCE),(ENTER,ALLOC),(NATIVE_FREE,INSTANCE,32),(LEAVE,ALLOC)])
        ids[-1]=0;stats['child']+=1
    put(p,20,0)
    for offset in (8,12):
        task=get(p,offset)
        if not task:stats['absent']+=1;continue
        calls.extend([(ENTER,CHAIN),(TASK_KILL,task),(UNLINK,task+20)])
        if get(p,task-POOL+4)&1:calls.extend([(ENTER,ALLOC),(NATIVE_FREE,task,40),(LEAVE,ALLOC)])
        calls.append((LEAVE,CHAIN));unlink(p,m,task,ids,tags)
    put(p,0,BASE_TABLE)
    if mode&1:ids[0]=0;calls.append((NATIVE_SIZED,POOL,64));stats['sized']+=1
    stats.update(tags)
    target=(bytes(p),bytes(m),extra,(tuple(ids),tuple(sizes),nodes,used,count))
    return before,target,calls,[],dict(ecx=POOL,args=(mode,)),POOL

def encode(z):
    state,ret,calls,stores,writes=z
    p,m,rec,ledger=state
    return p+m+rec+repr((ledger,ret,calls,stores,writes)).encode()
def run(seed,n):
    plan,cs=start();bad={};obs={}
    for c in cs.values():setup(c,plan)
    for h in (SLOT,BYE,COOP):
        if hex(h)not in plan['procedures']:continue
        stats=Counter();r=keyed(seed,'owner/'+hex(h));truth=hashlib.sha256();sums={m:hashlib.sha256()for m in cs}
        for j in range(n):
            coop=h==COOP
            before,goal,calls,stores,params,ret=create(r,j,coop,stats if h!=BYE else Counter())
            if h==BYE:before,goal,calls,stores,params,ret=teardown(goal,j,stats)
            for m,c in cs.items():
                physical(c,before,h==BYE,coop)
                actual=dispatch(c,h,j,**params)
                if m=='R':
                    observed=actual[4]
                    if h==SLOT:
                        times=[i for i,v in enumerate(observed)if v[0]=='read-age-flags']
                        indices=[i for i,v in enumerate(observed)if v[:3]==('write',POOL+12,4)and v[-1]==POOL+112]
                        check(len(indices)==1 and times and indices[0]<max(times),'draw must be published before timer read')
                        stats['published']+=1
                    truth.update(encode((goal,ret,calls,stores,observed)))
                expected=(goal,ret,calls,stores,observed)
                sums[m].update(encode(actual))
                if actual!=expected:
                    state,got,trace,host_stores,writes=actual
                    mismatch_at=next((i for i,(x,y)in enumerate(zip(writes,observed))if x!=y),min(len(writes),len(observed)))
                    note(bad,h,m,j,dict(offsets=[mismatch(u,v)for u,v in zip(goal[:3],state[:3])],identities=goal[3]==state[3],
                      actual_calls=trace if trace!=calls else [],wanted_calls=calls if trace!=calls else [],ret=got,expected=ret,
                      stores=host_stores if stores!=host_stores else [],write_at=mismatch_at,
                      actual=writes[mismatch_at:mismatch_at+3],reference=observed[mismatch_at:mismatch_at+3]))
        obs[hex(h)]=report(cs,plan,h,stats,n,bad,truth,sums,['OS thread and locks, tracked heap boundary, dynamic child if present'])
    return obs,bad
if __name__=='__main__':
    obs,bad=run(sys.argv[1],int(sys.argv[2]))
    print(json.dumps(dict(summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),failures=len(bad)),observations=obs,differences=bad)))
