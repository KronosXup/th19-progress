"""Run the actual transfer factory, clock reset, overlay, queue insertion and active path.
Only the reference process allocator and three lock imports have service stand-ins. No script assets.
The two transfer senders, scripts and state are controlled inputs; page or block drift is retained."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
CREATE,LEAD,CLEAR,BUILD,DEFAULT,INSTALL,VM=0x51c650,0x51c250,0x405100,0x406f30,0x404cf0,0x4c19c0,0x4bd660
SIDES,STORE,ANIM,PAUSE,RNG,SPEED,SCALE,CAT=0x5d1a60,0x5d1bd8,0x5d19bc,0x5d1a54,0x5c6620,0x5c6418,0x62eeb0,0x5c6650
LOCKS=(0x62ad48,0x62aef8)
ENTER,LEAVE,DRAW,HALF,ALLOC,NEW,RESERVE,THROW,FILL=0x46230c,0x46231d,0x402540,0x401960,0x4d6b50,0x47a4d0,0x4633bd,0x4627e2,0x465370
THREAD,ACQ,UNLOCK='GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive'
MUTABLE={RNG:24,SPEED:4,SCALE:4,SIDES:120,STORE:4,ANIM:4,PAUSE:4,**{a:48 for a in LOCKS}}
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
OWNER=DATA+0x100;INBOX=DATA+0x300;FROZEN=DATA+0x500;OLD=DATA+0x800;HEAP=DATA+0x1000
ORIGIN=DATA+0x3000;SCRIPTS=DATA+0x4000;CODE=DATA+0x5000
MAN=0x10000000;BANKS=MAN+0x64c0780;VIEWS=(0x23000000,0x24000000)
PORT=0x3500000;WIDTH=0x6ec;BASE=DATA;SIZE=0x5400;NODE=HEAP+0x94;LAYER=HEAP+0xb0;HEAD=OWNER+0x60
def rd(c,p):return get(c.read(p,4))
def fp(v):return single(fbits(v))
def init(c,plan):
    vm=c.v;c.held=set();c.system=Counter();c.callsites=[];c.writes=[];c.selected=[]
    c.arena=None if c.mode=='R'else c.img.symbols['_arena']
    for loc,n in [(c.addr[a],s)for a,s in MUTABLE.items()]+([(c.arena,12)]if c.arena else[]):
        check(loc>=c.img.code_end,'mutable literal in code')
        vm.mem_protect(loc&~4095,((loc+n+4095)&~4095)-(loc&~4095),UC_PROT_READ|UC_PROT_WRITE)
    vm.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);vm.mem_write(0x24,word(41))
    vm.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    vm.mem_map(MAN,4096,UC_PROT_READ|UC_PROT_WRITE);vm.mem_map(BANKS&~4095,4096,UC_PROT_READ)
    for u in VIEWS:vm.mem_map((u+0x81570c)&~4095,4096,UC_PROT_READ)
    check(rd(c,c.addr[0x596da0])==c.addr[SPEED],'speed slot')
    table=plan['anchors'][hex(CAT)];c.catalog=[rd(c,c.addr[CAT]+i*344)for i in range(48)]
    check(c.catalog==table['entries']and len(set(c.catalog))==48,'typed table drift')
    def selected(v,typ,p,n,value,_):c.selected.append((p-c.addr[CAT],n))
    vm.hook_add(UC_HOOK_MEM_READ,selected,begin=c.addr[CAT],end=c.addr[CAT]+48*344-1)
    def finish(v,sp,value,count):
        ret=rd(c,sp);check(c.img.code(ret),'service return')
        v.reg_write(AX,value);v.reg_write(SP,sp+4+4*count);v.reg_write(IP,ret)
    def api(v,p,n,name):
        sp=v.reg_read(SP);c.system[name]+=1
        if name==THREAD:return finish(v,sp,41,0)
        lock=rd(c,sp+4)-8;check(lock in LOCKS,'wrong lock')
        if name==ACQ:check(lock not in c.held,'double lock');c.held.add(lock)
        else:check(lock in c.held,'not held');c.held.remove(lock)
        finish(v,sp,0,1)
    if c.mode=='R':
        for i,name in enumerate((THREAD,ACQ,UNLOCK)):
            (where,)=[x for x,y in c.img.imports.items()if y==('kernel32.dll',name)]
            addr=PORT+i*32;vm.mem_write(where,word(addr));vm.hook_add(UC_HOOK_CODE,api,name,begin=addr,end=addr)
    def entry(v,p,n,h):
        sp=v.reg_read(SP);this=v.reg_read(CX)
        def arg(i):return rd(c,sp+4+4*i)
        def push(*args):c.callsites.append((hex(h),*args))
        if h in (ENTER,LEAVE):
            (i,)=[i for i,a in enumerate(LOCKS)if arg(0)==c.addr[a]]
            push(i)
        elif h==THROW:raise AssertionError('unexpected throw')
        elif h==ALLOC:push(arg(0),arg(1))
        elif h==NEW:
            check(not c.used and arg(0)==WIDTH and c.read(c.addr[LOCKS[0]]+40,8)==word(41)+word(1),'unexpected allocation')
            c.used=arg(0);push(c.used)
            if c.mode=='R':finish(v,sp,HEAP,0)
        elif h in (DRAW,HALF):check(this==c.addr[RNG],'rng owner');push(rd(c,this+4))
        elif h==CREATE:push(*[arg(i)for i in range(6)])
        elif h==LEAD:push(this,*[arg(i)for i in range(6)])
        elif h==INSTALL:push(this,arg(0),arg(1))
        elif h==FILL:push(arg(0),arg(1),arg(2))
        else:push(this)
    for h in (ENTER,LEAVE,ALLOC,NEW,DRAW,HALF,CREATE,LEAD,CLEAR,BUILD,DEFAULT,INSTALL,VM,THROW,FILL):
        p=c.addr[RESERVE if h==NEW and c.mode!='R'else h]
        vm.hook_add(UC_HOOK_CODE,entry,h,begin=p,end=p)
    def writing(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if not p and n==4:return
        value&=(1<<(n*8))-1
        if c.arena and p==c.arena+8:
            check(n==4 and value==c.used and not c.reserved,'allocator state')
            c.reserved=value;return
        if p==HEAP+0x6e8:
            check(n==4 and value==c.addr[SIDES]+60*c.side,'bound side')
            value=SIDES+60*c.side
        if not BASE<=p<=BASE+SIZE-n and not MAN<=p<=MAN+4096-n:
            opt=[a+(p-c.addr[a])for a,z in MUTABLE.items()if c.addr[a]<=p<=c.addr[a]+z-n]
            check(len(opt)==1,'unknown write '+hex(p));p=opt[0]
        c.writes.append((p,n,value))
    vm.hook_add(UC_HOOK_MEM_WRITE,writing)
    c.v.hook_del(c.hook)
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[CREATE],end=c.addr[CREATE]+415)
def fixture(c,seed,j):
    r=keyed(seed,'transfer/'+str(j));b=bytearray(r.randbytes(SIZE))
    def w(p,*xs):
        for i,val in enumerate(xs):put(b,p-BASE+4*i,val)
    side=(j+j//48)%2;choice=j%48;script=c.catalog[choice];file=(j%29)+1;reason=(j//11+j//48)%5
    live=not j%3==1;paused=j%13==12
    w(FROZEN+0x140,0x80000 if paused else 0)
    w(HEAD,0,OLD if live else 0,0,HEAD,OLD if live else HEAD)
    w(OLD,OLD-0x94,0,HEAD,0)
    w(ORIGIN,file);w(ORIGIN+0x224,SCRIPTS);w(ORIGIN+0x22c,int(reason==2))
    w(SCRIPTS+4*script,0 if reason==1 else CODE)
    first=struct.pack('<hHhH',-1,8,2,0)
    if reason==3:first=struct.pack('<hHhHii',100,16,0,1,10001,-8)+first
    if reason==4:first=struct.pack('<hHhHi',6,12,0,0,1)+first
    b[CODE-BASE:CODE-BASE+len(first)]=first
    w(INBOX,*map(fbits,(r.uniform(-191,191),r.uniform(-32,416),r.uniform(-3,4),r.uniform(-175,175),r.uniform(0,420),r.uniform(-2,3))))
    scale=fbits([-1.,0.,.2,5.99,6.,6.000001,10.,r.uniform(0,30)][j%8]);color=r.getrandbits(32)
    sides=bytearray(r.randbytes(120))
    for i in range(2):put(sides,60*i,VIEWS[i])
    rng=bytearray(r.randbytes(24));put(rng,4,r.randint(1,2147483646));put(rng,16,(0x10000,0xff01,0x80000001,0x12300)[j%4])
    g={RNG:bytes(rng),SPEED:word(fbits((0.,.5,.99,1.,1.01,1.5,2.)[(j//7)%7])),SCALE:word(fbits((1.,.5,1.25,2.)[(j//4)%4])),
       SIDES:bytes(sides),STORE:word(OWNER),ANIM:word(MAN),PAUSE:word(FROZEN),**{a:LOCK_INIT for a in LOCKS}}
    return bytes(b),g,dict(j=j,side=side,old=live,file=file,choice=choice,script=script,paused=paused,reason=reason,clear=reason in(1,2),args=(side,INBOX,INBOX+12,choice,color,scale))
def run(c,b,g,meta):
    vm=c.v;c.side=meta['side'];c.write(BASE,b)
    for h,v in g.items():vm.mem_write(c.addr[h],v)
    for i in range(2):vm.mem_write(VIEWS[i]+0x81570c,word(ORIGIN if c.side==i else 0))
    vm.mem_write(MAN,bytes(4096));vm.mem_write(BANKS,bytes(1024));vm.mem_write(BANKS+4*meta['file'],word(ORIGIN))
    if c.arena:vm.mem_write(c.arena,word(HEAP)+word(WIDTH)+word(0))
    vm.mem_write(0,word(MASK));c.used=0;c.reserved=0;c.callsites=[];c.writes=[];c.system.clear();c.selected=[]
    val=c.call(CREATE,ecx=0xfedafeaf,args=meta['args'],clobber=meta['j'],limit=350000)
    check(rd(c,0)==MASK and not c.held and all(c.read(c.addr[h],48)==LOCK_INIT for h in LOCKS),'SEH or lock')
    check(c.used==WIDTH and (not c.arena or c.used==c.reserved),'arena')
    out=bytearray(c.read(BASE,SIZE))
    check(get(out,HEAP+0x6e8-BASE)==c.addr[SIDES]+60*c.side,'owner')
    put(out,HEAP+0x6e8-BASE,SIDES+60*c.side)
    return bytes(out),{h:c.read(c.addr[h],n)for h,n in MUTABLE.items()},val,c.callsites,c.writes,dict(c.system),c.read(MAN,4096),c.selected
def projected(z):
    wanted=[];held=set();count=0
    for event in z[4]:
        p,n,v=event
        if p-40 in LOCKS:
            check(n==4 and v in (41,MASK),'mutex owner')
            if v==41:
                check(p not in held,'reenter');held.add(p);count+=1;wanted.append((p-32,4,41))
            else:held.remove(p)
        wanted.append(event)
        if p-40 in LOCKS and v==MASK:wanted.append((p-32,4,0))
    check(not held and count==z[5].get(ACQ,0)==z[5].get(UNLOCK,0),'OS locks')
    return wanted
def mismatch(a,b):
    i=next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
    return [i,list(a[i:i+4]),list(b[i:i+4])]
def validate(b,g,d,z,stats):
    state,glob,ret,trace,ops,_,manager,selected=z
    read=lambda p:get(state,p-BASE);side=d['side']
    def events(h):return [e[1:]for e in trace if e[0]==hex(h)]
    stats.update(e[0]for e in trace)
    check(ret==0 and events(CREATE)==[d['args']]and events(LEAD)==[(HEAP,*d['args'])],'argument forwarding')
    check(events(ALLOC)==[(WIDTH,4)]and events(NEW)==[(WIDTH,)]and events(BUILD)==[(LAYER,)]and events(CLEAR)==[(HEAP+0x3c,),*((LAYER+u,)for u in (0x90,0xe8,0x170,0x2c4))],'construct transfer '+str(trace)[:650])
    check(read(HEAD+4)==NODE and read(HEAD+16)==(OLD if d['old']else NODE),'queued transfer')
    check(read(NODE)==HEAP and read(NODE+4)==(OLD if d['old']else 0)and read(NODE+8)==HEAD and read(NODE+12)==0,'node')
    if d['old']:check(read(OLD+8)==NODE,'previous head link')
    check(read(HEAP+0x6e4)==side and read(HEAP+0x6e8)==SIDES+side*60,'indexed owner')
    check(state[:OWNER-BASE]==b[:OWNER-BASE]and state[HEAP-BASE+WIDTH:]==b[HEAP-BASE+WIDTH:],'escaped allocation')
    if d['paused']:
        check(not events(INSTALL)and not selected and g[RNG]==glob[RNG]and not any(state[HEAP-BASE:HEAP-BASE+0x94]),'paused init')
        stats['paused']+=1;return
    check(selected==[(344*d['choice'],4)]and events(INSTALL)==[(ORIGIN,LAYER,d['script'])],'installed selector')
    check(len(events(HALF))==1 and len(events(DRAW))==2,'trajectory draws')
    rng=bytearray(g[RNG]);ratio=single(get(g[SCALE]))
    def draw():
        value=get(rng,4)*48271%2147483647
        put(rng,4,value);put(rng,20,value);return value
    duration=(draw()&65535)%100+60
    check(read(HEAP+0x14)==duration and read(HEAP+0x8c)==duration and read(HEAP+0x90)==8,'duration and method')
    for i in (0,1):
        x0,y0,z0=struct.unpack_from('<3f',b,INBOX-BASE+i*12)
        xy=struct.pack('<3f',fp(fp(fp(x0+320.)+(-156. if (i^side)==0 else 156.))*ratio),fp(fp(y0+16.)*ratio),0.)
        for pos in (0x18,0x3c):check(state[HEAP-BASE+pos+12*i:HEAP-BASE+pos+12*i+12]==xy,'projected point')
        span=get(rng,16);value=draw()%span
        diff=fp(fp(fp(value)/fp(fp(fp(span)/2.)-1.))-1.)
        offset=HEAP-BASE+0x54+12*i
        check(state[offset:offset+12]==struct.pack('<3f',fp(diff*100.),(-400.,100.)[i],0.),'tangent')
    check(glob[RNG]==rng and read(HEAP+0xa4)==d['choice']and read(HEAP+0xa8)==d['args'][4],'state or selection')
    check(read(HEAP+0xac)==fbits(min(6.,single(d['args'][5]))),'size')
    check(len(events(VM))==int(not d['clear'])==get(manager,0xb4),'animation script')
    if not d['clear']:check(read(LAYER+0x620)==HEAP and read(LAYER+0x610)==4,'active callback')
    stats['closed'if d['clear']else'active']+=1
def direct(seed,n):
    plan,cs=start();counts=Counter();bad=Counter();first={};digests={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs}
    for c in cs.values():init(c,plan)
    for j in range(n):
        b,g,d=fixture(cs['R'],seed,j)
        outputs={m:run(c,b,g,d)for m,c in cs.items()}
        orig=outputs['R'];validate(b,g,d,orig,counts);expected=projected(orig)
        for m,z in outputs.items():
            digests[m].update(z[0]+b''.join(z[1].values())+z[6]+repr((z[2:4],z[7])).encode())
            writes[m].update(repr(z[4]).encode())
            if m=='R':continue
            for key,i in [('state',0),('globals',1),('return',2),('calls',3),('order',4),('manager',6),('selected',7)]:
                other=expected if i==4 else orig[i]
                if z[i]!=other:
                    bad[m+key]+=1
                    if m+key not in first:
                        if i==1:first[m+key]=[j,[hex(k)for k in z[i]if z[i][k]!=other[k]]]
                        elif i==2:first[m+key]=[j,other,z[i]]
                        else:first[m+key]=[j,mismatch(other,z[i])]
    blocks={m:c.seen(CREATE,416)for m,c in cs.items()}
    return dict(cases=n,counts=counts,wrong=bad,first=first,digest={m:d.hexdigest()for m,d in digests.items()},stores={m:d.hexdigest()for m,d in writes.items()},blocks=blocks,credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
