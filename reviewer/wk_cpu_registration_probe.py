"""Exercise CPU allocation, tracking banks, task insertion and optional stage creation.
No frame loop, CPU choice or destruction is performed. Each guest fills and constructs
its own 3.6 MB tracker. Only reference OS and heap edges are modeled externally."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
CREATE,INIT=0x4fb430,0x4fb6f0
MM,SCREEN,SIDES,SLOTS=0x5d1a24,0x5d19bc,0x5d1a60,0x6240fc
RANK,MODE,STAGE=0x62b250,0x62b254,0x62ba80
LOCK,CHAIN,ENTER,LEAVE=0x62ad48,0x62ad18,0x46230c,0x46231d
ALLOC,TASK,DRAW,UPDATE=0x4d6b50,0x4d5a60,0x4d5bb0,0x4d5c70
TRACK,BANK,FILL,NEW,ALLOCATOR=0x40e700,0x40e640,0x465370,0x4633bd,0x47a4d0
DRAW_FN,TICK_FN=0x4fa280,0x4fa2a0
VT_CPU,VT_BASE,VT_BLUE,VT_RED=0x5a84c0,0x5a8458,0x5a8430,0x5a8444
TABLES=(0x5a84a8,0x5a849c,0x5a8490,0x5a8484,0x5a8478,0x5a846c)
PORT=0x3500000;POOL=0x3800000;CAP=0x370000
CONTROLLER=POOL;NAV=POOL+80;WIDTH=0x36eecc;NODE=NAV+((WIDTH+15)&~15);SECOND=NODE+48;STORY=SECOND+48
MANAGER=DATA+0x1000;PLAYERS=(DATA+0x2000,DATA+0x2200);ANIM=DATA+0x3000
THREAD,ACQUIRE,RELEASE='GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive'
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
def rd(c,p):return get(c.read(p,4))
def aw(v,p,n):v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def align(n):return (n+15)&~15
def setup(c,p):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0x24,word(41))
    v.mem_map(POOL,CAP,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.back={c.addr[k]:k for k in (VT_CPU,VT_BASE,VT_BLUE,VT_RED,DRAW_FN,TICK_FN,*TABLES)}
    c.back.update({c.addr[SIDES]+i*60:SIDES+i*60 for i in (0,1)})
    c.runtime={c.addr[k]:k for k in (LOCK,CHAIN)}
    ranges=[(c.addr[k],n)for k,n in [(MM,4),(SCREEN,4),(SIDES,120),(SLOTS,0x580),(RANK,8),(STAGE,4),(LOCK,48),(CHAIN,48)]]
    if c.mode!='R':
        c.heap=c.img.symbols['_screen_heap'];c.store=c.img.symbols['_ownership']
        ranges.extend([(c.heap,144),(c.store,132)])
    for loc,n in ranges:aw(v,loc,n)
    for address in (CREATE,INIT):
        n=p['procedures'][hex(address)]['length']if c.mode=='R' else c.img.procs[c.addr[address]][0][1]
        v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[address],end=c.addr[address]+n-1)
    def protect_writes(v,k,addr,n,x,_):
        if DATA<=addr and addr+n<=DATA+LIMIT:
            check((MANAGER<=addr and addr+n<=MANAGER+0x600)or(PLAYERS[0]<=addr and addr+n<=PLAYERS[0]+0x400),'unexpected object write')
        else:
            check(any(base<=addr and addr+n<=base+size for base,size in ranges),'unexpected global '+hex(addr))
    v.hook_add(UC_HOOK_MEM_WRITE,protect_writes,begin=DATA,end=DATA+LIMIT-1)
    v.hook_add(UC_HOOK_MEM_WRITE,protect_writes,begin=c.img.base,end=c.img.base+len(c.img.data)-1)
    def finish(v,sp,answer,pop):
        pc=rd(c,sp);check(c.img.code(pc),'external return')
        v.reg_write(AX,answer&MASK);v.reg_write(SP,sp+4+pop*4);v.reg_write(IP,pc)
    def system(vm,a,n,key):
        sp=v.reg_read(SP);c.os[key]+=1
        if key==THREAD:return finish(vm,sp,41,0)
        lock=rd(c,sp+4)-8;check(lock in c.runtime,'wrong system lock')
        if key==ACQUIRE:
            check(lock not in c.held,'recursive acquisition');c.held.add(lock)
        else:
            check(lock in c.held,'unheld release');c.held.remove(lock)
        finish(vm,sp,0,1)
    if c.mode=='R':
        for i,name in enumerate([THREAD,ACQUIRE,RELEASE]):
            (address,)=[a for a,label in c.img.imports.items()if label==('kernel32.dll',name)]
            pos=PORT+i*16;v.mem_write(address,word(pos));v.hook_add(UC_HOOK_CODE,system,name,begin=pos,end=pos)
    def reaches(vm,p,n,k):
        sp=v.reg_read(SP);this=v.reg_read(CX)
        arg=lambda x:rd(c,sp+4+4*x)
        if k==INIT:
            c.events.append(('init',this,arg(0)))
            check(this==CONTROLLER,'wrong controller')
        elif k==ALLOC:c.events.append(('request',arg(0),arg(1)))
        elif k in (ENTER,LEAVE):
            lock=c.runtime[arg(0)]
            if k==ENTER:c.locks.append(lock)
            else:check(c.locks.pop()==lock,'lock order')
            c.events.append(('enter'if k==ENTER else'leave',lock))
        elif k==NEW:
            check(c.locks==[LOCK]and c.read(c.addr[LOCK]+40,8)==word(41)+word(1),'unlocked allocation')
            size=arg(0);addr=POOL+c.used
            check(size in (72,WIDTH,40,12)and addr+align(size)<=POOL+CAP,'arena bound')
            c.sizes.append(size);c.addresses.append(addr);c.used+=align(size);c.events.append(('allocate',size,addr))
        elif k==ALLOCATOR:
            check(c.locks==[LOCK]and c.sizes[-1]==arg(0),'process allocator')
            finish(vm,sp,c.addresses[-1],0)
        elif k==FILL:c.events.append(('clear',arg(0),arg(1),arg(2)))
        elif k==TRACK:
            check(this==NAV and c.read(NAV,WIDTH)==bytes(WIDTH),'tracking initialization without full clear')
            c.events.append(('tracking',this))
        elif k==BANK:c.events.append(('bank',this))
        elif k==TASK:c.events.append(('task',c.back[arg(0)]))
        elif k in (UPDATE,DRAW):c.events.append(('bind',k,arg(0),arg(1)))
        else:raise ValueError('unexpected CPU boundary '+hex(k))
    for h in (INIT,ALLOC,ENTER,LEAVE,NEW,FILL,TRACK,BANK,TASK,UPDATE,DRAW,0x4627e2,0x402860,TICK_FN):
        addr=c.addr[h];v.hook_add(UC_HOOK_CODE,reaches,h,begin=addr,end=addr)
    if c.mode=='R':v.hook_add(UC_HOOK_CODE,reaches,ALLOCATOR,begin=ALLOCATOR,end=ALLOCATOR)
    def written(v,k,location,n,value,region):
        a,b=region;val=value&((1<<(8*n))-1);key=location-a+b
        if n==4 and key in (CONTROLLER,CONTROLLER+0x44,NAV,NAV+WIDTH-4,NODE+8,SECOND+8,STORY):
            val=c.back.get(val,val)
        if NAV<=key<NAV+WIDTH and not c.tracking:return
        c.order.append((key,n,val))
    def begin_tracking(v,p,n,_):c.tracking=True
    v.hook_add(UC_HOOK_CODE,begin_tracking,begin=c.addr[TRACK],end=c.addr[TRACK])
    for a,b,n in [(CONTROLLER,CONTROLLER,80),(NAV,NAV,4),(NAV+0x36ee84,NAV+0x36ee84,WIDTH-0x36ee84),
                  (NODE,NODE,128),(MANAGER,MANAGER,0x600),(PLAYERS[0],PLAYERS[0],0x400),
                  *((c.addr[k],k,n)for k,n in [(SIDES,120),(SLOTS,0x580),(RANK,8),(STAGE,4)])]:
        v.hook_add(UC_HOOK_MEM_WRITE,written,(a,b),begin=a,end=a+n-1)
def seed_lists(r,j):
    b=bytearray(r.randbytes(0x600))
    for draw in (0,1):
        start=40*draw;last=start+20
        for off,val in enumerate((MANAGER+start,0,0,0)):put(b,last+off*4,val)
        levels=sorted(r.choices([-10,0,15,20,25,29,32,72],k=(j+draw)%5))
        for i,level in enumerate(levels):
            cell=0x100+0x200*draw+0x40*i
            put(b,cell,level)
            for off,val in enumerate((MANAGER+cell,0,MANAGER+last,0)):put(b,cell+20+off*4,val)
            put(b,last+4,MANAGER+cell+20);last=cell+20
    put(b,0x50,0);put(b,0x54,0)
    return bytes(b)
def test_state(seed,j,entry):
    r=keyed(seed,'cpu-owner/'+hex(entry)+'/'+str(j));side=(j+j//10)&1
    mode=(0,-1,0,0,0,0,0,2,3,10)[j%10]
    stage=(j%10)+1 if j%10<6 else (0,8,-1,0x500)[j%4]
    if j%10==6:stage=(0,7,-1,1000)[(j//10)%4]
    if j%10==8 and j//10%2:mode=1
    rank=(j//10)%4
    if j%10==2 and j//10%4==0:rank=-1
    if j%10==4 and j//10%4==3:rank=100000
    if 40<=j<46:rank=3
    sides=bytearray(r.randbytes(120));people=bytearray(r.randbytes(0x400))
    for i in (0,1):put(sides,i*60+44,PLAYERS[i])
    put(people,side*0x200+12,(0,1,1,20,-1,5,15,1)[j%8])
    base=bytes([0x54+j%89]);owner=bytearray(base*80)
    if entry==INIT:
        owner[:72]=bytes(72);put(owner,0,VT_CPU);put(owner,4,2);put(owner,0x20,j%4)
    return dict(side=side,mode=mode,stage=stage,rank=rank,people=bytes(people),sides=bytes(sides),
                slots=r.randbytes(0x580),owner=bytes(owner),mgr=seed_lists(r,j),fill=base)
def storage(addresses,sizes,used):
    return (word(len(sizes))+b''.join(word(x)for x in addresses)+bytes(128-4*len(sizes)),
            word(POOL)+word(CAP)+word(used)+word(len(sizes))+b''.join(word(n)for n in sizes)+bytes(128-4*len(sizes)))
def restore(c,entry,s):
    v=c.v;c.events=[];c.order=[];c.os=Counter();c.locks=[];c.held=set();c.tracking=False
    c.sizes=[72]if entry==INIT else[];c.addresses=[POOL]if entry==INIT else[];c.used=80 if entry==INIT else 0
    owner=bytearray(s['owner'])
    if entry==INIT:put(owner,0,c.addr[VT_CPU])
    v.mem_write(POOL,bytes(owner)+s['fill']*(CAP-80))
    v.mem_write(0,word(MASK));v.mem_write(MANAGER,s['mgr']);v.mem_write(PLAYERS[0],s['people'])
    for k,data in ((LOCK,LOCK_INIT),(CHAIN,LOCK_INIT),(MM,word(MANAGER)),(SCREEN,word(ANIM)),(SIDES,s['sides']),
            (SLOTS,s['slots']),(RANK,word(s['rank'])),(MODE,word(s['mode'])),(STAGE,word(s['stage']))):
        v.mem_write(c.addr[k],data)
    if c.mode!='R':
        a,b=storage(c.addresses,c.sizes,c.used);v.mem_write(c.store,a);v.mem_write(c.heap,b)
def execute(c,entry,s):
    restore(c,entry,s)
    args=dict(ecx=s['side'])if entry==CREATE else dict(ecx=CONTROLLER,args=(s['side'],))
    try:answer=c.call(entry,**args,limit=22000000)
    except Exception as ex:raise ValueError(str(ex)+' '+str(c.events[-6:]))from ex
    check(rd(c,0)==MASK and not c.locks and not c.held and all(c.read(c.addr[x],48)==LOCK_INIT for x in (LOCK,CHAIN)),'unfinished locks')
    if c.mode!='R':check(storage(c.addresses,c.sizes,c.used)==(c.read(c.store,132),c.read(c.heap,144)),'heap bookkeeping')
    else:check(c.os[ACQUIRE]==c.os[RELEASE]==sum(t[0]=='enter'for t in c.events),'OS service calls')
    pool=bytearray(c.read(POOL,CAP))
    for p in [CONTROLLER,CONTROLLER+0x44,NAV,NAV+WIDTH-4,NODE+8,SECOND+8,*([STORY]if 12 in c.sizes else[])]:
        value=get(pool,p-POOL);check(value in c.back,'unbound code or data at '+hex(p))
        put(pool,p-POOL,c.back[value])
    result=(bytes(pool),c.read(MANAGER,0x600),c.read(PLAYERS[0],0x400),c.read(c.addr[SIDES],120),c.read(c.addr[SLOTS],0x580),
            *(signed(rd(c,c.addr[k]))for k in (MODE,STAGE,RANK)),tuple(c.sizes),answer)
    return result,tuple(c.events),tuple(c.order)
def model(entry,s,paths):
    side=s['side'];mode=min(max(s['mode'],0),3);stage=s['stage'];rank=s['rank']
    player=side*0x200;context=side*60
    profile=bytearray(s['people']);mgr=bytearray(s['mgr']);sides=bytearray(s['sides']);slots=bytearray(s['slots'])
    storage=bytearray(s['fill']*CAP);storage[:80]=s['owner']
    char=min(max(signed(get(profile,player+12)),0),19);put(profile,player+12,char)
    events=[];sizes=[]
    def own(addr,n):
        events.extend([('request',n,4),('enter',LOCK),('allocate',n,addr),('leave',LOCK)])
        sizes.append(n)
    def link(addr,priority,callback,draw):
        events.append(('task',callback));own(addr,40)
        events.extend([('bind',DRAW if draw else UPDATE,addr,priority),('enter',CHAIN),('leave',CHAIN)])
        parent=draw*40+20
        while get(mgr,parent+4) and signed(get(mgr,get(mgr,get(mgr,parent+4)-MANAGER)-MANAGER))<priority:
            parent=get(mgr,parent+4)-MANAGER
        following=get(mgr,parent+4)
        if following and signed(get(mgr,get(mgr,following-MANAGER)-MANAGER))==priority:paths['before_equal']+=1
        paths['middle' if following and parent!=draw*40+20 else 'first' if following else 'tail']+=1
        for idx,value in enumerate([priority,1,callback,0,0,addr,following,MANAGER+parent,0,POOL]):put(storage,addr-POOL+4*idx,value)
        if following:put(mgr,following+8-MANAGER,addr+20)
        put(mgr,parent+4,addr+20);put(storage,8+4*draw,addr)
    if entry==CREATE:
        own(POOL,72);storage[:72]=bytes(72);put(storage,0,VT_CPU);put(storage,4,2)
    else:sizes.append(72)
    events.append(('init',CONTROLLER,side));own(NAV,WIDTH)
    events.extend([('clear',NAV,0,WIDTH),('tracking',NAV),('bank',NAV+4),('bank',NAV+4+1800000)])
    raw=bytearray(WIDTH)
    put(raw,0,VT_BLUE if char==1 else VT_RED);put(raw,0x36eeb0,2)
    put(raw,WIDTH-8,side);put(raw,WIDTH-4,SIDES+context)
    storage[80:80+WIDTH]=raw
    put(storage,0x30,NAV);put(storage,0x40,side);put(storage,0x44,SIDES+context)
    put(sides,context+0x34,POOL);put(slots,0x2c0*side,1)
    link(NODE,20,TICK_FN,0);link(SECOND,29,DRAW_FN,1)
    put(storage,16,-1);put(storage,20,0);put(storage,24,0);put(storage,32,get(storage,32)|1)
    paths['side_'+str(side)]+=1;paths['marisa'if char==1 else'reimu']+=1;paths['mode_'+str(mode)]+=1
    bias=0
    if mode==0:
        stage=min(max(stage,0),999)
        if 1<=stage<=6:
            paths['stage_'+str(stage)]+=1
            own(STORY,12);put(storage,0x34,STORY);pos=STORY-POOL
            put(storage,pos,TABLES[stage-1]);put(storage,pos+4,0);put(storage,pos+8,0)
            rank=min(max(rank,0),99999)
            if rank<=3:put(profile,0x200+0x98,(10,15,50,100)[rank])
            else:paths['no_limit']+=1
        else:paths['outside']+=1
    if mode==2:
        rank=min(max(rank,0),99999);check(rank<4,'invalid fixture')
        bias=(40,10,0,0)[rank]
    put(storage,0x38,bias)
    return (bytes(storage),bytes(mgr),bytes(profile),bytes(sides),bytes(slots),mode,stage,rank,tuple(sizes),POOL if entry==CREATE else 0),tuple(events)
def digest(state,events):
    h=hashlib.sha256()
    for x in state[:5]:h.update(x)
    h.update(repr((state[5:],events)).encode())
    return h.digest()
def diff(left,right):
    pos=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))
    return pos,left[pos:pos+2],right[pos:pos+2]
def direct(seed,n):
    p,cs=start();old=p['procedures'];obs={};bad={}
    for c in cs.values():setup(c,p)
    for entry in (CREATE,INIT):
        h=hex(entry);truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs}
        fail=0;paths=Counter()
        for j in range(n):
            s=test_state(seed,j,entry);want,events=model(entry,s,paths);truth.update(digest(want,events))
            for m,c in cs.items():
                state,log,order=execute(c,entry,s);delta={}
                if m=='R':expected_order=order
                if state!=want:delta['state']=[(i,mismatch(a,b)if i<5 else (a,b))for i,(a,b)in enumerate(zip(want,state))if a!=b]
                if log!=events:delta['events']=diff(events,log)
                if order!=expected_order:delta['writes']=diff(expected_order,order)
                hashes[m].update(digest(state,log));writes[m].update(repr(order).encode())
                if delta:
                    fail+=1;x=bad.setdefault(h,{}).setdefault(m,dict(first=j,delta=delta,count=0));x['count']+=1
        blocks={}
        for m,c in cs.items():
            size=old[h]['length']if m=='R'else c.img.procs[c.addr[entry]][0][1]
            other=old[hex(INIT)]['length']if m=='R'else c.img.procs[c.addr[INIT]][0][1]
            blocks[m]=c.seen(entry,size,[(INIT,other)]if entry==CREATE else [])
        obs[h]=dict(cases=n,paths=paths,expected=truth.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},
            writes={m:t.hexdigest()for m,t in writes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            models=old[h]['details']['models'],failures=fail)
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in obs.values())),observations=obs,differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
