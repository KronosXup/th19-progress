"""Check live operational slots and independent allocations. No native Win32 APIs or native allocators."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import tween_probe
PAIRS=((0x53c140,0x416e80,0x5a8af0),(0x53d660,0x417980,0x5a8bf8),(0x53e480,0x418600,0x5a8c70),
       (0x53e850,0x4194d0,0x5a8d2c),(0x541840,0x41ba80,0x5a8f60))
FACTORIES={f:(t,k)for f,t,k in PAIRS}
UPDATES={t:k for f,t,k in PAIRS}
SIDES=0x5d1a60
BIND=0x4177d0
SLOT=0x596da0
SPEED=0x5c6418
ANIMATION=0x5d19bc
ALLOC,NEW,CLEAR,RESET,ENTER,LEAVE,LOCK,RESOURCE=0x4d6b50,0x4633bd,0x465370,0x4111e0,0x46230c,0x46231d,0x62ad48,0x5a7220
PORT=0x3500000
SIZE=0xa0
CACHE=DATA+0x10000
PLAYER=DATA+0x30000
POINT=0x68c
LOOK=0x4cb8b0
SCALAR=0x402c30
STEP=0x4026c0
ALL=[k for f,t,_ in PAIRS for k in (f,t)]
def verify_tables(c,plan):
    for f,t,k in PAIRS:
        slots={0:0x417090,1:BIND,2:[4287824, 4290624, 4293792, 4297568, 4307232][PAIRS.index((f,t,k))],3:t,4:0x409900,5:0x409900,6:0x416fc0,9:0x401f20,10:0x416fc0}
        q=plan['anchors'][hex(k)]
        check(q['slots']=={str(i):hex(a)for i,a in slots.items()}and q['omitted_slots']==[7,8],'incorrect declarations')
        for i in range(11):
            p=c.addr[k]+4*i;to=get(c.read(p,4))
            if i in slots:check(p in c.img.reloc and to==c.addr[slots[i]]and c.img.code(to),'method target '+str((hex(t),i)))
            elif c.mode=='R':check(p in c.img.reloc and c.img.code(to),'expected original method')
            else:check(not to and p not in c.img.reloc,'undisclosed slot')
        check(plan['procedures'][hex(t)]['details']['table']==plan['procedures'][hex(f)]['details']['table']==hex(k),'pair mismatch')
    p=c.addr[RESOURCE]+4
    check(p in c.img.reloc and get(c.read(p,4))==c.addr[ALLOC],'allocator table')
    check(get(c.read(c.addr[SLOT],4))==c.addr[SPEED],'speed source')
def write_pages(c,p,n):
    check(p>=c.img.code_end and not c.img.code(p),'data in code')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def setup(c,plan):
    verify_tables(c,plan)
    v=c.v;v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.lock=c.addr[LOCK];c.heap=None if c.mode=='R'else c.img.symbols['_factory_heap']
    c.actors=bytearray(120)
    for i in range(2):
        put(c.actors,60*i,i);put(c.actors,60*i+4,PLAYER+0x10000*i)
    v.mem_write(c.addr[SIDES],bytes(c.actors));v.mem_write(c.addr[ANIMATION],word(CACHE))
    write_pages(c,c.lock,48)
    if c.heap:write_pages(c,c.heap,16)
    c.events=[];c.bad=[];c.target=0;c.world=0;c.service=Counter();c.held=False;c.phase='none';c.allocations=0
    def write(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.phase=='factory':
            if p==0 and n==4:return
            if c.lock<=p and p+n<=c.lock+48:return
            if c.heap and c.heap+8<=p and p+n<=c.heap+16:return
            if c.target<=p and p+n<=c.target+SIZE and c.allocations==1:return
        if c.phase=='tick':
            if c.target<=p and p+n<=c.target+SIZE:return
            if c.world and (c.world+0x54<=p and p+n<=c.world+0x5c or c.world+0x614<=p and p+n<=c.world+0x620):return
        c.bad.append((hex(p),n))
    def ret(v,sp,pop,value=0):
        pc=get(c.read(sp,4));check(c.img.code(pc),'return outside image')
        v.reg_write(AX,value);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,pc)
    def mark(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX);arg=get(c.read(sp+4,4))
        if k in (ENTER,LEAVE):
            check(arg==c.lock,'wrong lock')
            c.events.append(('enter'if k==ENTER else'leave',get(c.read(c.lock+44,4))))
        elif k==ALLOC:
            check(get(c.read(cx,4))==c.addr[RESOURCE]and arg==SIZE and get(c.read(sp+8,4))==4,'resource contract')
            c.events.append(('resource',arg,4))
        elif k==NEW:
            check(arg==SIZE and not c.allocations,'allocation size')
            check(c.read(c.lock+40,8)==word(41)+word(c.depth+1),'unguarded allocation')
            c.events.append(('allocate',arg));c.allocations+=1
            if c.mode=='R':ret(v,sp,0,c.target)
        elif k==CLEAR:
            check(arg==c.target and c.read(sp+8,8)==word(0)+word(SIZE)and c.read(arg,SIZE)==c.input,'wrong clear')
            c.events.append(('clear',0,SIZE))
        elif k==RESET:
            check(cx==c.target+0x18 and c.read(c.target,SIZE)==bytes(SIZE),'wrong reset')
            c.events.append(('motion',0x18))
        elif k==BIND:
            check(cx==c.target and get(c.read(cx,4))==c.addr[c.table]and get(c.read(cx+0x68,4))==c.addr[SIDES],'wrong binding')
            c.events.append(('bind',arg))
        elif k==LOOK:c.events.append(('lookup',arg,cx))
        elif k==SCALAR:c.events.append(('scale',cx-c.target))
        elif k==STEP:c.events.append(('tick',cx-c.target))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for k in (ENTER,LEAVE,ALLOC,NEW,CLEAR,RESET,BIND,LOOK,SCALAR,STEP):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,mark,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def service(v,p,n,code):
            sp=v.reg_read(SP);c.service[code]+=1
            if code=='GetCurrentThreadId':ret(v,sp,0,41);return
            check(get(c.read(sp+4,4))==c.lock+8,'wrong OS lock')
            if code.startswith('Acquire'):
                check(not c.held,'lock contention');c.held=True
            else:check(c.held,'unowned unlock');c.held=False
            ret(v,sp,1)
        for i,code in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            slots=[k for k,w in c.img.imports.items()if w==('kernel32.dll',code)]
            check(len(slots)==1,'unrecognized OS primitive')
            p=PORT+16*i;v.mem_write(slots[0],word(p));v.hook_add(UC_HOOK_CODE,service,code,begin=p,end=p)
def begin(c,phase,p,table):
    c.phase=phase;c.target=p;c.table=table;c.world=0;c.allocations=0;c.bad.clear();c.events.clear()
def factory(c,f,p,b,depth,side,clobber):
    t,table=FACTORIES[f];begin(c,'factory',p,table)
    lock=bytearray(word(0x101)+bytes(36)+word(41 if depth else MASK)+word(depth))
    if depth:put(lock,8,41)
    c.depth=depth;c.held=bool(depth);c.v.mem_write(c.lock,bytes(lock))
    c.input=b[16:16+SIZE]
    if c.heap:c.v.mem_write(c.heap,word(p)+word(SIZE)+bytes(8))
    c.write(p-16,b)
    out=c.call(f,ecx=0x55115511,edx=0x22334455,args=(side,),pop=0,clobber=clobber)
    check(out==p and not c.bad and c.allocations==1,'return or write '+str(c.bad[:3]))
    check(c.read(c.lock,48)==lock and c.held==bool(depth)and c.read(0,4)==word(MASK),'lock/handler not restored')
    if c.heap:check(c.read(c.heap,16)==word(p)+word(SIZE)*2+word(1),'guest allocation count')
    check(c.read(c.addr[SIDES],120)==c.actors,'side table modified')
    check(c.events==[('resource',SIZE,4),('enter',depth),('allocate',SIZE),('leave',depth+1),('clear',0,SIZE),('motion',0x18),('bind',side)],'creation order '+str(c.events))
    buf=bytearray(c.read(p-16,SIZE+32));post=bytearray(b[:16]+bytes(SIZE)+b[-16:])
    for off,xv in ((0,c.addr[table]),(4,MASK),(0x14,1),(0x64,side),(0x68,c.addr[SIDES]+60*side)):put(post,16+off,xv)
    check(post==buf,'post-init offset '+str(mismatch(post,buf)))
    put(buf,16,table);put(buf,16+0x68,SIDES+60*side)
    return bytes(buf)+word(out)+repr(c.events).encode()
def scene(r,j):
    # index zero, active slot, stale generation, inactive, then both linked lists in both pools and an all-list miss
    choice=j%10;index=(j//10)%3+1;tag=(r.randrange(1,0x7ffe)<<16)|(index if choice<4 else 65535)
    if not choice:tag=0
    good=choice in (1,4,5,6,7,8)
    b=bytearray(r.randbytes(0x2800));b[0x714:0x754]=bytes(64)
    root=0x754+0x64c*index
    put(b,root+0x4d8,tag if choice!=2 else tag^0x10000);b[root+0x644]=int(choice!=3)
    if choice>=4:
        field=0x714+((choice-4)%4//2)*32+8*(choice%2)
        obj=0x754;head=0x2300
        put(b,field,CACHE+head);put(b,head,CACHE+obj);put(b,head+4,CACHE+head+8 if choice!=9 else 0)
        put(b,obj+0x4d8,tag^0x10000)
        put(b,head+8,CACHE+root);put(b,head+12,0)
        if choice==8:put(b,field,CACHE+head+8)
    return tag,bytes(b),CACHE+root if good else 0,choice
def populate(r,j):
    body=bytearray(r.randbytes(SIZE+32));slot=r.choice((0,1,0xffff,MASK));tick=r.randint(-400,1300)
    for off,val in ((4,tick-1),(8,tick),(12,fbits(tick+.25)),(16,slot)):put(body,16+off,val)
    tween_probe.populate(body,16+0x6c,r,'scalar',j%34-1,j)
    tag,graph,world,choice=scene(r,j)
    put(body,16+0x60,tag)
    positions=[struct.pack('<3f',r.uniform(-176,176),r.uniform(-24,448),r.uniform(-1,1))for _ in range(2)]
    speed=fbits(r.choice([0.,.25,.99,1.,1.01,1.25,2.]))
    return body,positions,speed,tag,graph,world,choice
def run_tick(c,t,p,side,sample,j):
    body,positions,speed,tag,graph,world,choice=sample
    tab=UPDATES[t];begin(c,'tick',p,tab)
    b=bytearray(body);put(b,16,c.addr[tab]);put(b,16+0x64,side);put(b,16+0x68,c.addr[SIDES]+60*side)
    c.write(p-16,b);c.write(CACHE,graph);c.v.mem_write(c.addr[SPEED],word(speed));c.world=world
    for idx,vec in enumerate(positions):c.write(PLAYER+idx*0x10000+POINT,vec)
    code=get(c.read(get(c.read(p,4))+12,4));check(code==c.addr[t],'wrong update route')
    result=c.call(t,p,edx=j^0x55aa,clobber=j,limit=160000)
    check(result==0 and not c.bad,'update result or writes '+repr(c.bad[:3]))
    check(c.read(c.addr[SIDES],120)==c.actors and get(c.read(c.addr[SPEED],4))==speed,'global changed')
    for idx,vec in enumerate(positions):check(c.read(PLAYER+idx*0x10000+POINT,12)==vec,'input mutation')
    out=bytearray(c.read(p-16,SIZE+32));slot=c.read(CACHE,len(graph));want_graph=bytearray(graph)
    pos=positions[side]
    if t==0x417980:pos=paint(pos,4,0)
    if t==0x41ba80:pos=paint(pos,4,fbits(single(get(pos,4))-160.0))
    check(out[16+0x18:16+0x24]==pos,'actor position')
    # Changes to the clock and interpolation data are checked differentially across the CPUs.
    expect=bytearray(b)
    expect[16+0x18:16+0x24]=pos
    for lo,hi in ((4,20),(0x6c,0xa0)):expect[16+lo:16+hi]=out[16+lo:16+hi]
    check(expect==out,'write to stable field '+str(mismatch(expect,out)))
    if world:
        v=get(out,16+0x9c)
        put(want_graph,world-CACHE+0x54,v)
        put(want_graph,world-CACHE+0x58,v if t in (0x416e80,0x4194d0) else fbits(1.0))
        want_graph[world-CACHE+0x614:world-CACHE+0x620]=pos
    check(slot==want_graph,'sprite change at '+str(mismatch(want_graph,slot)))
    calls=[('scale',0x6c)]
    if signed(get(b,16+0x94))>0:calls.append(('tick',0x80))
    calls += [('lookup',tag,CACHE)]*2+[('tick',4)]
    check(c.events==calls,'update order '+str(c.events))
    put(out,16,tab);put(out,16+0x68,SIDES+60*side)
    return bytes(out)+slot+word(result)+repr(c.events).encode()
def run(seed,n,selected=()):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c,plan)
    for a in ALL:
        if selected and a not in selected:continue
        h=hex(a);r=keyed(seed,h);stats=Counter();row=plan['procedures'][h]
        hashes={m:hashlib.sha256()for m in cpus};bad=0;hooks={}
        for m,c in cpus.items():
            p=c.addr[a];length=row['length'] if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1),length)
        for j in range(n):
            side=(j//3)%2;p=DATA+0x200+16*r.randrange(128)
            stats['side_'+str(side)]+=1
            if a in FACTORIES:
                depth=(0,1,3,0)[j%4];b=r.randbytes(SIZE+32)
                stats['depth_'+str(depth)]+=1
            else:
                sample=populate(r,j);stats['scene_'+str(sample[-1])]+=1
            for m,c in cpus.items():
                try:
                    got=factory(c,a,p,b,depth,side,j)if a in FACTORIES else run_tick(c,a,p,side,sample,j)
                except Exception as ex:raise ValueError((m,h,j,c.events,c.bad[:3],str(ex)))from ex
                if m=='R':want=got
                hashes[m].update(got)
                if got!=want:
                    bad+=1;i=mismatch(want,got)
                    errors.setdefault(h,{}).setdefault(m,dict(j=j,first=i,expected=want[i:i+12].hex(),observed=got[i:i+12].hex()))
        marks={}
        for m,c in cpus.items():
            k,length=hooks[m];c.v.hook_del(k);marks[m]=c.seen(a,length)
        d={m:v.hexdigest()for m,v in hashes.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details'].get('models',[]),paths=stats,expected=d['R'],hashes=d,
                    blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),
                     failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors,system=cpus['R'].service)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),tuple(map(lambda s:int(s,16),sys.argv[3:])))))
