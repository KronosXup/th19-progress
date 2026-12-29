"""Check the original event routines in live and spare queues. Each image owns its world and lock state."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_BLOCK
STATES={0x54ccf0:1,0x54d960:4,0x54d9e0:1}
FADE,READ,LOOK,RELEASE=0x54fba0,0x54c7c0,0x520240,0x520320
NOTICE,ENQUEUE,TIME=0x625440,0x4bb8d0,0x5c4e0a
SIDES,ANIMATION,SPEED,VALUE=0x5d1a60,0x5d19bc,0x596da0,0x5c6418
VM_LOOK,BROADCAST,CALLBACK,ACTIONS=0x4cb8b0,0x4cb830,0x4da890,0x596420
LOCK,ENTER,LEAVE,FREE,ERROR=0x62ad48,0x46230c,0x46231d,0x4633ed,0x4627e2
OWNER=DATA+0x300;PLAYERS=(DATA+0x600,DATA+0x1000)
POOLS=(DATA+0x10000,DATA+0x20000)
ACTORS=DATA+0x30000;ANM=DATA+0x40000;CHILD=DATA+0x48000;PANEL=DATA+0x4a000
PORT=0x3500000
REGIONS=((OWNER,0x130),(SIDES,120),(PLAYERS[0],0x6a0),(PLAYERS[1],0x6a0),
   (POOLS[0]+0x6410,0x50),(POOLS[1]+0x6410,0x50),(ACTORS,0x1000),
   (ANM,0x2e00),(CHILD,0x100),(PANEL,0x1a00),(NOTICE,0x22f4))
def actor(side,i):return ACTORS+side*0x800+0x100*i
def sprite(i):return ANM+0x754+i*0x64c
def loc(p,n=4):
    for base,sz in REGIONS:
        if base<=p and p+n<=base+sz:return base,p-base
    raise ValueError('unknown state '+hex(p))
def read(v,p):
    base,x0=loc(p);return get(v[base],x0)
def wr(v,p,value):
    base,x0=loc(p);put(v[base],x0,value)
def data_bytes(v):return b''.join(bytes(v[base])for base,_ in REGIONS)
def immutable(v):return {a:bytes(b)for a,b in v.items()}
def fixture(r,j,h,live=False):
    v={a:bytearray(r.randbytes(n))for a,n in REGIONS}
    side=j%2;view=(j//2)%2
    variant=(j//2)%8;depth=(j//16)%4;busy=(j//64)%2
    limit=1+(j//8)%4
    if not live and h in (*STATES,LOOK,READ)and variant==3:limit=0
    index=(j//4)%max(limit,1)
    token=(0x200000 if not side else 1<<(16+j//2%4))|(0x101+j%2141)
    source=token
    if h not in (FADE,RELEASE) and not live:
        if variant==0:token=0
        elif variant==1:token^=0x8000
    if h==RELEASE and not live and j%13==0:source=token=0
    orphan=h==RELEASE and j%11==0 and not live
    if orphan:index=7
    focus=actor(side,index)
    dynamic=int(bool((j//3)%2 and source))
    def w(p,y):wr(v,p,y)
    for s,pool in enumerate(POOLS):
        w(SIDES+60*s+4,PLAYERS[s]);w(SIDES+60*s+48,pool)
        pos=[-192.,192.,-.192,.192,0.,-0.,-191.999,191.999,r.uniform(-420.,420.)][(j//7+s)%9]
        w(PLAYERS[s]+0x68c,fbits(pos))
        first=pool+0x6414;spare=pool+0x643c
        count=limit if side==s else 2+(j//8)%3
        recycled=(j//5+s)%3
        for i in range(8):
            a=actor(s,i)
            for k,value in ((0,0),(4,a),(8,0),(12,0),(16,0),(0x90,0),(0xc4,SIDES+60*s)):w(a+k,value)
        for head,lst in [(first,list(range(count))),(spare,list(range(5,5+recycled)))]:
            nodes=[actor(s,i)+4 for i in lst]
            w(head+4,nodes[0]if nodes else 0);w(head+8,0);w(head+12,head if nodes or head==first else 0)
            w(head+16,nodes[-1] if nodes else head)
            for z,node in enumerate(nodes):
                w(node+4,nodes[z+1]if z+1<len(nodes)else 0)
                w(node+8,nodes[z-1]if z else head);w(node+12,first if head==first else 0)
                if head==first:w(node+0x8c,0x40000000+32*s+z)
        w(pool+0x6438,depth)
        for d in range(4):w(pool+0x6428+4*d,actor(s,d%max(1,count))+4 if busy or d!=depth else 0)
        if s!=side and token:w(actor(s,0)+0x90,token)
    if orphan and j%2:
        # A non-owning chain between two detached hooks, with no queue object to update.
        before=actor(side,4)+0x30;after=before+16
        w(focus+8,after);w(focus+12,before)
        w(before+4,focus+4);w(after+8,focus+4)
    if live:w(focus+0x98,0x41410001+j)
    w(focus+0x90,source);w(focus,source if dynamic else 0)
    w(focus+0x14,read(v,focus+0x14)|1);w(focus+0x2c,j+17);w(focus+0xa4,9)
    if not live and h in STATES and variant==7 and limit>1:w(actor(side,limit-1)+0x90,token)
    w(OWNER+0x124,SIDES+60*view);w(OWNER+0xdc,token)
    w(OWNER+0xb0,j+1);w(OWNER+0x40,read(v,OWNER+0x40)|1)
    w(OWNER+0x18,j);w(OWNER+0x1c,j+int(live or j%5!=0))
    w(OWNER+0xa8,0 if live else int(j%3==0));w(OWNER+0xa4,5)
    for i in range(3):w(OWNER+0x54+4*i,fbits(r.uniform(-512.,512.)))
    w(OWNER+0x6c,[0,0x80000000,1,0x00800000,fbits(-16.25),fbits(r.uniform(-50,58))][j%6])
    v[OWNER][0x114]=int(not live and h==FADE and j%7==0)
    for i in range(12):
        off=NOTICE+28+520*i
        style=2 if live else j//2%6
        key=31+i if style==5 or i<2 else -1
        if i==2 and 1<=style<=3:key=20
        if style==4 and i==1:key=-1
        w(off,key);w(off+4,([1,0,59,60,0,1][style] if not live else 0))
    handle=0x13400000
    w(OWNER+0x14,handle^0x20000 if not live and h==READ and j%7==0 else handle)
    children=j//2%4
    for i in range(4):
        obj=sprite(i);w(obj+0x4d8,handle+i);v[ANM][obj+0x644-ANM]=1
        w(obj+0x604,2 if (i+j)%2 or live else 0);w(obj+0x570,PANEL)
        w(obj+0x540,CHILD if not i and children else 0)
        if i<children:w(CHILD+16*i,sprite(i+1));w(CHILD+16*i+4,CHILD+16*(i+1)if i+1<children else 0)
    t=PANEL+0x1928;w(t+4,j-3);w(t+8,fbits(r.uniform(-80.,80.)));w(t+12,j%3)
    speed=[None,0.,0.5,1.,.99,1.01,2.,1.005][j//2%8]
    # The release ticket follows the live record. It is not selected from an execution result.
    return immutable(v),(focus,dynamic,0,(0,1,3)[j//5%3],speed)
def oracle(before,h,env,stats):
    focus,live,frees,level,speed=env;v={k:bytearray(d)for k,d in before.items()};events=[]
    def value(p):return read(v,p)
    def w(p,x0):wr(v,p,x0)
    def find(token,which=None):
        which=bool(token&0xf0000)if which is None else which
        pool=POOLS[which];events.append(('lookup',pool,token))
        stats['right'if which else'left']+=1
        if not token:stats['zero']+=1;return 0
        depth=value(pool+0x6438);stats['depth'+str(depth)]+=1
        slot=pool+0x6428
        if value(slot+4*depth):
            stats['nested']+=1
            if depth==3:stats['saturated']+=1
            depth=min(3,depth+1)
        hit=0;node=value(pool+0x6418)
        if not node:stats['empty']+=1
        while node:
            a=value(node)
            if value(a+0x90)==token:hit=a;break
            node=value(node+4)
        w(slot+4*depth,0);w(pool+0x6438,max(0,depth-1))
        stats['found'if hit else'missing']+=1
        return hit
    def retire(a):
        nonlocal live,frees
        events.append(('release',a));token=value(a+0x90)
        if not token:stats['inactive']+=1;return
        node=a+4;owner=value(node+12);left=value(node+8);right=value(node+4)
        if owner and value(owner+16)==node:w(owner+16,left);stats['last']+=1
        if right:w(right+8,left)
        if left:w(left+4,right)
        for off in (4,8,12):w(node+off,0)
        external=bool(value(a)&token)
        if not external:
            pool=value(value(a+0xc4)+48);head=pool+0x643c;front=value(head+4)
            if front:w(node+4,front);w(front+8,node)
            w(head+4,node);w(node+8,head);w(head+12,head)
            if value(head+16)==head:w(head+16,node)
            stats['recycle']+=1
        w(a+0x14,value(a+0x14)&~1);w(a+0x90,0)
        if external:
            check(live and a==focus and not frees,'release ticket')
            events.extend((('enter',level),('free',a),('leave',level+1)))
            stats['heap']+=1;stats['lock'+str(level)]+=1;live=0;frees+=1
    def animation():
        handle=value(OWNER+0x14);events.append(('animation',handle))
        obj=sprite(handle&65535)
        if value(obj+0x4d8)==handle and v[ANM][obj+0x644-ANM]:return obj
        stats['stale']+=1;return 0
    def signal(obj,code):
        if value(obj+0x604):
            events.append(('action',obj,code,value(obj+0x454)));stats['callback']+=1
            if code==1:
                clock=PANEL+0x1928
                if value(clock+12)>=1:w(clock+12,0)
                w(clock,value(clock+4))
                rate=single(fbits(speed))if speed is not None else 1.
                if single(fbits(.99))<rate<single(fbits(1.01)):rate=1.
                new=fbits(single(value(clock+8))+single(fbits(rate*300)))
                w(clock+8,new);w(clock+4,int(single(new)))
        w(obj+0x454,code)
    def notice():
        p=value(OWNER+0x124);x=single(value(value(p+4)+0x68c));value0=int(single(fbits(single(fbits(x*1000.))/192.)))&MASK
        events.append(('notice',20,value0))
        for i in range(12):
            base=NOTICE+28+520*i;key=signed(value(base));n=value(base+4)
            if key<0:
                w(base,20);w(base+8,value0);w(base+4,1);w(NOTICE+0x1a88+24*20,0);stats['new']+=1;return
            if key==20:
                if n>=60:stats['full']+=1;return
                stats['sixty'if n==59 else'existing']+=1
                w(base+8+4*n,value0);w(base+4,n+1);return
        stats['no_row']+=1
    token=value(OWNER+0xdc)
    if h in STATES:
        w(OWNER+0xb0,0);notice();a=find(token)
        if a:w(a+0xa4,STATES[h]);w(a+0x2c,0)
        w(OWNER+0x40,value(OWNER+0x40)&~1);ret=0
    elif h==LOOK:ret=find(token)
    elif h==RELEASE:retire(focus);ret=None
    elif h==READ:
        w(OWNER+0xa4,1)
        if not value(OWNER+0xa8):
            events.append(('broadcast',value(OWNER+0x14),2));obj=animation();stats['first']+=1
            if obj:
                signal(obj,2);p=value(obj+0x540)
                while p:signal(value(p),2);p=value(p+4);stats['child']+=1
            w(OWNER+0xa8,1)
        else:stats['repeat']+=1
        a=find(token) if value(OWNER+0x18)!=value(OWNER+0x1c)else 0
        ret=value(a+0x98)if a else 0
    else:
        check(h==FADE,'root')
        if not v[OWNER][0x114]:
            obj=animation();check(obj,'requires live animation');w(OWNER+0x5c,fbits(.1));signal(obj,1)
            w(OWNER+0x6c,fbits(single(value(OWNER+0x6c))/8));w(OWNER+0x9c,2)
            for d in (0,4,8):w(obj+0x614+d,value(OWNER+0x54+d))
            a=find(token);check(a,'requires live actor');retire(a);w(OWNER+0xdc,0)
        else:stats['finished']+=1
        ret=value(OWNER+0xac)
    return immutable(v),ret,tuple(events),(focus,live,frees,level,speed)
def prepare(c):
    v=c.v;v.hook_del(c.hook);v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.g=c.addr[SIDES+48]-48;c.lock=c.addr[LOCK]
    c.ticket=c.img.symbols.get('_actor_heap')if c.mode!='R'else None
    c.events=[];c.ops=[];c.os=Counter();c.regions=[]
    def protect(p,n):
        check(p>=c.img.code_end,'data section')
        v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    for a,n in REGIONS:
        p=c.g if a==SIDES else c.addr[NOTICE]if a==NOTICE else a
        c.regions.append((a,p,n))
        if a in (SIDES,NOTICE):protect(p,n)
    for p,n in ((c.addr[ANIMATION],4),(c.addr[SPEED],4),(c.addr[VALUE],4),(c.lock,48)):protect(p,n)
    if c.ticket:protect(c.ticket,12)
    check(c.addr[CALLBACK]==get(c.read(c.addr[ACTIONS]+8,4))and c.addr[ACTIONS]+8 in c.img.reloc,'callback table')
    check(get(c.read(c.addr[SPEED],4))==c.addr[VALUE]and c.addr[SPEED]in c.img.reloc,'speed pointer')
    check(c.read(c.addr[TIME]+400,2)==bytes(2),'channel lifetime')
    if c.mode!='R'and '_drop_sides'in c.img.symbols:
        check(c.g==c.img.symbols['_drop_sides'] and c.addr[0x5d1ac8]==c.g+104 and c.addr[0x5d1a88]==c.g+40,'shared side')
    def store(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if c.lock<=p and p+n<=c.lock+48 or c.ticket and c.ticket<=p and p+n<=c.ticket+12:return
        for base,start0,width in c.regions:
            if start0<=p and p+n<=start0+width:
                check(base not in (*PLAYERS,SIDES,CHILD),'immutable region')
                c.ops.append((base+p-start0,n,val&((1<<(n*8))-1)));return
        raise ValueError('outside owner: '+hex(p))
    v.hook_add(UC_HOOK_MEM_WRITE,store)
    def leave(sp,pop,ret):
        pc=get(c.read(sp,4));check(c.img.code(pc),'service return')
        v.reg_write(AX,ret);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,pc)
    def monitor(vm,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX);one=get(c.read(sp+4,4));two=get(c.read(sp+8,4))
        if k==LOOK:
            check(cx in POOLS,'lookup target');c.events.append(('lookup',cx,one))
        elif k==ENQUEUE:
            check(cx==c.addr[NOTICE],'queue owner');c.events.append(('notice',one,two))
        elif k==VM_LOOK:
            check(cx==ANM,'animation owner');c.events.append(('animation',one))
        elif k==BROADCAST:
            check(cx==OWNER and c.read(c.addr[ANIMATION],4)==word(ANM),'pre-broadcast owner and animation source');c.events.append(('broadcast',one,two))
        elif k==CALLBACK:
            c.events.append(('action',one,two,get(c.read(one+0x454,4))))
        elif k==RELEASE:c.events.append(('release',cx))
        elif k in (ENTER,LEAVE):
            check(one==c.lock,'unknown guard')
            c.events.append(('enter'if k==ENTER else'leave',get(c.read(c.lock+44,4))))
        elif k==FREE:
            check(c.live and one==c.focus and c.read(c.lock+40,8)==word(41)+word(c.depth+1),'free without ticket or lock')
            c.events.append(('free',one));c.live=0;c.frees+=1
            if c.mode=='R':leave(sp,0,0)
        else:raise ValueError('throw')
    for k in (LOOK,ENQUEUE,VM_LOOK,BROADCAST,CALLBACK,RELEASE,ENTER,LEAVE,FREE,ERROR):
        if k in c.addr:
            p=c.addr[k];v.hook_add(UC_HOOK_CODE,monitor,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os(vm,p,n,j):
            sp=v.reg_read(SP);c.os[j]+=1
            if not j:return leave(sp,0,41)
            check(get(c.read(sp+4,4))==c.lock+8 and c.held==(j==2),'native lock')
            c.held=j==1;leave(sp,1,0)
        for j,key in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            slot,=[q for q,x0 in c.img.imports.items()if x0==('kernel32.dll',key)]
            here=PORT+j*16;v.mem_write(slot,word(here));v.hook_add(UC_HOOK_CODE,os,j,begin=here,end=here)
def adjust(c,base,b,forward):
    if base not in (OWNER,ACTORS)or c.g==SIDES:return b
    a=bytearray(b)
    for off in ((0x124,)if base==OWNER else range(0xc4,0x1000,256)):
        src,dst=(SIDES,c.g)if forward else(c.g,SIDES)
        i=get(b,off)-src;check(i in (0,60),'side beyond 60-byte pair')
        put(a,off,dst+i)
    return bytes(a)
def restore(c,v,env):
    c.focus,c.live,c.frees,c.depth,c.speed=env;c.held=bool(c.depth)
    c.guard=word(0x101)+word(0)+word(41 if c.depth else 0)+bytes(28)+word(41 if c.depth else MASK)+word(c.depth)
    c.v.mem_write(c.lock,c.guard)
    if c.ticket:c.v.mem_write(c.ticket,word(c.focus)+word(c.live)+word(c.frees))
    c.v.mem_write(c.addr[ANIMATION],word(ANM))
    c.v.mem_write(c.addr[SPEED],word(0 if c.speed is None else c.addr[VALUE]))
    c.v.mem_write(c.addr[VALUE],word(fbits(1. if c.speed is None else c.speed)))
    for a,p,n in c.regions:
        check(len(v[a])==n,'snapshot size')
        c.v.mem_write(p,adjust(c,a,v[a],True))
def current(c):
    check(c.read(c.lock,48)==c.guard and c.held==bool(c.depth)and c.read(0,4)==word(MASK),'lock imbalance')
    if c.ticket:check(c.read(c.ticket,12)==word(c.focus)+word(c.live)+word(c.frees),'actor service')
    if c.mode=='R':check(c.os[1]==c.os[2]==int(not c.depth and any(x[0]=='free'for x in c.events)),'OS acquisition')
    check(c.read(c.addr[ANIMATION],4)==word(ANM)and c.read(c.addr[SPEED],4)==word(0 if c.speed is None else c.addr[VALUE]),'globals')
    v={a:adjust(c,a,c.read(p,n),False)for a,p,n in c.regions}
    return v,(c.focus,c.live,c.frees,c.depth,c.speed)
def invoke(c,h,j):
    c.ops.clear();c.os.clear();c.events.clear()
    ptr=OWNER
    if h==LOOK:
        token=get(c.read(OWNER+0xdc,4));ptr=POOLS[int(bool(token&0xf0000))];args=(token,)
    elif h==RELEASE:ptr=c.focus;args=()
    elif h==READ:args=(j,0,j^MASK,42)
    else:args=()if h==FADE else (j,)
    value=c.call(h,ecx=ptr,args=args,limit=70000,clobber=j)
    v,e=current(c)
    return v,None if h==RELEASE else value,tuple(c.events),e
def pack(z):return data_bytes(z[0])+repr(z[1:]).encode()
def difference(z,y,ops,baseline):
    i=next((i for i,(x,t)in enumerate(zip(ops,baseline))if x!=t),min(len(ops),len(baseline)))
    return dict(regions={hex(a):mismatch(y[0][a],b)for a,b in z[0].items()if y[0][a]!=b},events=z[2],want=y[2],ret=z[1],expected=y[1],
        store=i,actual=ops[i:i+3],original=baseline[i:i+3],final_equal=z==y)
def direct(seed,n,full=False):
    plan,cpus=start();obs={};bad={};helpers={};invalid={}
    for c in cpus.values():prepare(c)
    roots=(LOOK,RELEASE) if full=='support' else (LOOK,RELEASE,*STATES,READ,FADE) if full else (*STATES,READ,FADE)
    for root in roots:
        key=hex(root)
        if root not in cpus['R'].addr:continue
        support=root in (LOOK,RELEASE);stats=Counter();r=keyed(seed,'actor/'+key)
        truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};writes={m:hashlib.sha256()for m in cpus};sizes={}
        for m,c in cpus.items():
            expected_length=209 if root==LOOK else 300 if root==RELEASE else plan['procedures'][key]['length']
            p=c.addr[root]
            sizes[m]=expected_length if m=='R' else c.img.procs[p][0][1]
            if root==RELEASE and sizes[m]==301:sizes[m]=300
            c.hook=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+sizes[m]-1)
        for j in range(n):
            data,env=fixture(r,j,root);want=oracle(data,root,env,stats);truth.update(pack(want))
            for m,c in cpus.items():
                restore(c,data,env);z=invoke(c,root,j);hashes[m].update(pack(z));writes[m].update(repr(c.ops).encode())
                if m=='R':record=tuple(c.ops)
                if z!=want or tuple(c.ops)!=record:
                    problem=difference(z,want,tuple(c.ops),record)
                    check(m!='R','original case '+str((j,key,problem)))
                    q=(invalid if support else bad).setdefault(key,{}).setdefault(m,dict(n=0,only_order=0,case=j,first=problem))
                    q['n']+=1;q['only_order']+=z==want
        blocks={}
        for m,c in cpus.items():
            c.v.hook_del(c.hook);blocks[m]=c.seen(root,sizes[m])
        (helpers if support else obs)[key]=dict(cases=n,failures=len((invalid if support else bad).get(key,{})),paths=stats,
            models=['OS mutex and native release']if root in (FADE,RELEASE)else[],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            expected=truth.hexdigest(),hashes={m:k.hexdigest()for m,k in hashes.items()},writes={m:k.hexdigest()for m,k in writes.items()})
    return dict(summary=dict(roots=len(obs),cases=len(obs)*n,invocations=3*len(obs)*n,failures=len(bad)),differences=bad,
        observations=obs,support=helpers,other=invalid,total_calls=sum(c.calls for c in cpus.values()))
def support(seed,n):
    z=direct(seed,n,'support');checks=z['support']
    digests={m:hashlib.sha256()for m in 'RAB'};ref=hashlib.sha256()
    for h in sorted(checks):
        q=checks[h];ref.update(q['expected'].encode())
        for m,t in digests.items():t.update(q['hashes'][m].encode())
    return dict(summary=dict(roots=len(checks),cases=n*len(checks),invocations=z['total_calls'],failures=len(z['other'])),
        details=checks,differences=z['other'],hashes={m:t.hexdigest()for m,t in digests.items()},expected=ref.hexdigest(),additional_credit=0)
def history(seed,n):
    plan,cpus=start();r=keyed(seed,'continuous actor lifecycle')
    stats=Counter();history=Counter();ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():prepare(c)
    for j in range(n):
        data,env=fixture(r,j,FADE,True);step=tuple(STATES)[j%3];wrong=0x54d960 if STATES[step]==1 else 0x54ccf0
        order=(READ,step,FADE,READ)
        goal=[]
        for h in order:
            a,b=(goal[-1][0],goal[-1][3]) if goal else (data,env)
            z=oracle(a,h,b,stats);ref.update(pack(z));goal.append(z)
        check(goal[0][1]and not goal[-1][1]and goal[2][3][2]==env[1],'actor activity')
        for mode,c in cpus.items():
            restore(c,data,env)
            def perform(seq):
                out=[]
                for h in seq:
                    v=invoke(c,h,j)
                    out.append((v,tuple(c.ops)))
                return out
            normal=perform(order)
            for i,(q,w)in enumerate(normal):
                check(q==goal[i],'live actor sequence '+str((j,mode,i)))
                hashes[mode].update(pack(q))
            if mode=='R':original=normal
            else:check(normal==original,'continuous writes')
            middle=normal[0][0];restore(c,middle[0],middle[3])
            divergent=perform((wrong,FADE,READ))
            check(divergent[0][0][0][ACTORS]!=normal[1][0][0][ACTORS],'no state difference')
            restore(c,middle[0],middle[3]);check(perform(order[1:])==normal[1:],'middle correction');history['midpoint']+=1
            restore(c,data,env);check(perform(order)==normal,'full correction');history['corrected']+=1
            retired=divergent[-1][0]
            # Restore independently and test the first affected consumer, without attempting a second release.
            restore(c,data|{OWNER:paint(data[OWNER],0xa8,1)},env)
            check(invoke(c,READ,j)[2]!=middle[2],'broadcast marker');history['omitted_broadcast']+=1
            restore(c,middle[0]|{NOTICE:retired[0][NOTICE]},env)
            check(invoke(c,step,j)[0][NOTICE]!=normal[1][0][0][NOTICE],'notice state');history['omitted_notice']+=1
            stale={k:retired[0][k]for k in (ACTORS,POOLS[0]+0x6410,POOLS[1]+0x6410)}
            restore(c,data|stale,retired[3])
            check(invoke(c,READ,j)[1]!=middle[1],'restored token visibility');history['omitted_membership']+=1
    return dict(summary=dict(roots=5,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),paths=stats,history=history,
        differences={},hashes={m:t.hexdigest()for m,t in hashes.items()},expected=ref.hexdigest())
if __name__=='__main__':print(json.dumps({'history':history,'support':support,'direct':direct}[sys.argv[3]](sys.argv[1],int(sys.argv[2]))))
