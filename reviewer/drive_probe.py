"""Exercise the movement controller as a whole. The three images have disjoint CPUs.
All get identical character settings, numeric programs and keys; no per-tick player writes.
The independent model predicts core coordinates and controller choices before a guest runs."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
import spawn_check as spawn
from collections import Counter
ROOT=0x546ed0
A=DATA+0x20000
SIZE=0x14c48
ROUTES=DATA+0x40000
PADS=DATA+0x43000
SIDE_MEMORY=DATA+0x45000
TEAM=SIDE_MEMORY+0x100
FOCUS=SIDE_MEMORY+0x300
GATE=FOCUS+0x4b78
EXTENT=GATE+4-ROUTES
INPUT_MAP=0x5d19b0
DEVICES=0x5d19a0
LEVELS=0x5a9948
SIDE_FX=ORIGINALS+19*WIDTH
WALK=0x42fce0;SAT=0x546d10;SIGNAL=0x4cb830
SLOTS_22=tuple(0x700+0x128*i for i in range(22))
DIR=((0,0),(0,-1),(0,1),(-1,0),(1,0),(-1,-1),(1,-1),(-1,1),(1,1))
RIGHT=0x80;LEFT=0x40;UP=0x10;DOWN=0x20
def fv(n):return single(fbits(n))
def read_int(b,k):return signed(get(b,k))
def direction(mask):
    for key,n in ((0x50,5),(0x60,7),(0x90,6),(0xa0,8),(0x20,2),(0x10,1),(0x40,3),(0x80,4)):
        if mask&key==key:return n
    return 0
def setup(c,trace=True):
    spawn.setup(c);v=c.v
    raw=struct.pack('<18i',*(x for row in DIR for x in row))
    check(c.read(c.addr[LEVELS],72)==raw and c.addr[LEVELS+4]==c.addr[LEVELS]+4,'incorrect direction table')
    v.mem_write(c.addr[INPUT_MAP],word(ROUTES))
    p=c.addr[NOTE];v.mem_protect(p&~4095,((p+0x22f4+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(A,SIZE),(ROUTES,EXTENT),(p,0x22f4),(SIDE_FX,WIDTH)])
    c.path=[];c.traversed=[];c.delta=[];c.active_trace=trace
    def visit(vm,p,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        if k==SAT:
            check(cx==A,'wrong satellite owner');c.traversed.append(get(c.read(sp+4,4))-A)
        elif k==WALK:
            check(cx==A,'wrong player slot');c.delta.append(struct.unpack('<2i',c.read(sp+4,8)))
        elif k==SIGNAL:c.callsites.append(('signal',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==0x4bb8d0:
            check(cx==c.addr[NOTE],'wrong notice buffer')
            c.callsites.append(('notice',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k in (0x42fe30,0x42fef0,0x42fe80,0x412b30):
            check(cx==A,'wrong reset receiver');c.callsites.append(('satellite_state',hex(k)))
    for k in (SAT,WALK,SIGNAL,0x4bb8d0,0x42fe30,0x42fef0,0x42fe80,0x412b30):
        if not trace and k==SAT:continue
        q=c.addr[k];v.hook_add(UC_HOOK_CODE,visit,k,begin=q,end=q)
    if trace:
        q=c.addr[ROOT];length=2035 if c.mode=='R'else c.img.procs[q][0][1]
        c.head_hook=v.hook_add(UC_HOOK_BLOCK,c._block,begin=q,end=q+length-1)
    return c
def build(seed,j,paired=False):
    # Start with the same tested VM initialization as physical allocation.
    # Each pose uses the chosen numeric template but has its own script index.
    initial,glob,params,_,info=spawn.seed_state(seed,j,CREATE);buf=list(initial)
    r=keyed(seed,'movement-fixture-'+str(j));ob=bytearray(buf[0]);bank=bytearray(buf[3]);n=info['chosen']
    source=bank[ORIGINALS-ORIGIN+n*WIDTH:ORIGINALS-ORIGIN+(n+1)*WIDTH]
    for i in (0,1,2,3,19):
        template=bytearray(source);put(template,0x28,i)
        put(bank,SCRIPTS-ORIGIN+i*4,CODE)
        if i!=19:bank[ORIGINALS-ORIGIN+i*WIDTH:ORIGINALS-ORIGIN+(i+1)*WIDTH]=template
        else:effect_template=bytes(template)
    for i in range(N):
        p=mark(i)
        put(ob,p+0x540,0);put(ob,p+0x604,0)
    active=0x87650005
    buf[0]=bytes(ob);buf[3]=bytes(bank);buf[6]=word(fbits(1 if paired else [1.,0.,.5,1.,1.5,1.,.25,1.][j%8]))
    data=bytearray(r.randbytes(SIZE));ctl=bytearray(r.randbytes(EXTENT))
    seat=j%2;route=j%4;mask=(j*37)%256
    put(data,0x14c40,seat);put(data,0x14c44,SIDE_MEMORY);put(data,0x44,ORIGIN)
    data[0x50:0x684]=ob[mark(4):mark(4)+WIDTH]
    put(data,0x590,0);put(data,0x654,0)
    for i in (0,1):put(ctl,0x2e30+4*i,route if i==seat else (route+1)%4)
    pointers=[PADS+0x400*i for i in range(4)]
    if not paired and j%23==3:put(ctl,0x2e30+seat*4,-1)
    if not paired and j%23==4:pointers[route]=0
    for i in range(4):put(ctl,PADS-ROUTES+i*0x400+0x29c,mask if i==route else mask^255)
    put(ctl,SIDE_MEMORY-ROUTES+8,FOCUS if paired or j%17 else 0)
    put(ctl,GATE-ROUTES,int(paired or j%13!=0));put(ctl,SIDE_MEMORY-ROUTES+0x28,TEAM);put(ctl,TEAM-ROUTES+0x10,ORIGIN)
    put(data,0x6cc,6 if paired else r.choice([1,3,4,5,500]))
    x=r.randint(-17000,17000);y=r.randint(4200,54000)
    remembered=r.choice([0,2,6,7])
    cross=(0x40 if j%2 else 0x80) if j%16<6 else 0
    flags=(r.getrandbits(32)&~0xc2)|cross|(2 if j%4==3 else 0)
    if paired:x=0;y=128*332;flags=0;remembered=0
    put(data,0x14,flags);put(data,0x684,0 if paired else r.choice([0,0,active,active^65536,0x9ffff]))
    put(data,0x698,x);put(data,0x69c,y)
    struct.pack_into('<3f',data,0x68c,x/128,y/128,0.)
    put(data,0x6f0,0 if paired else r.choice([-15,0,16]));put(data,0x6f4,0);put(data,0x6f8,remembered)
    put(data,0x2114,50 if paired else r.choice([0,27,30,46,88,100]))
    put(data,0x2118,0 if paired else r.choice([0,1,29,30,31]))
    put(data,0x2070,0);put(data,0x226c,fbits(r.uniform(.25,2.)))
    for i in range(4):put(data,0x22e8+4*i,i)
    now=0 if paired else [0,1,7,8,14,15,16][(j//8)%7]
    struct.pack_into('<iifII',data,0x209c,now-1,now,float(now),0,1)
    struct.pack_into('<4i',data,0x20e4,512,256,362,181)
    factor=1. if paired else r.choice([0.,.5,1.,1.25,2.])
    struct.pack_into('<4f',data,0x211c,factor,0. if paired else r.uniform(-2.,2.),0. if paired else r.uniform(-1.,1.),0.)
    for i,s in enumerate(SLOTS_22):
        put(data,s,int(i<3 if paired else (j+i)%5<2))
        for p in range(0x70,0x90,4):put(data,s+p,r.randint(-3000,3000))
        for p in (0xdc,0xe0):put(data,s+p,0 if paired else r.choice([0,0,active,active^65536]))
        put(data,s+0x11c,0);put(data,s+0x100,r.choice([0,1,2]));put(data,s+0x104,r.choice([0,2]))
    queue=bytearray(0x22f4)
    for i in range(12):put(queue,28+520*i,-1)
    if paired:
        # This profile exercises input routing and motion while the gate is closed.
        # The finite controlled pool is not a full game allocator.
        put(ctl,SIDE_MEMORY-ROUTES+8,0)
    buf.extend([bytes(data),bytes(ctl),bytes(queue),effect_template])
    choice=read_int(ctl,0x2e30+4*seat)
    return tuple(buf),glob,pointers,mask if choice>=0 and pointers[choice] else 0
def load_state(c,case):
    buf,glob,ptrs,_=case
    start_frame(c,buf,glob)
    c.v.mem_write(c.addr[DEVICES],b''.join(word(p)for p in ptrs))
def advance(c,j):
    c.delta.clear();c.traversed.clear();c.callsites.clear();c.draws.clear();c.bad.clear()
    c.call(ROOT,A,clobber=j,limit=320000)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'escaped movement fixture '+str(c.bad[:2]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'dirty locks')
    check(not c.active_trace or tuple(c.traversed)==SLOTS_22,'two array order changed '+str(c.traversed)[:85])
    check(len(c.delta)==1,'missing movement call')
    return c.delta[0]
def predicted(case):
    buf,glob,ptrs,mask=case;d=buf[9];ctl=buf[10];speed=single(get(buf[6]))
    flags=get(d,20);status=flags&0xc0;clock=read_int(d,0x20a0)
    orientation=get(d,0x6f8);focus=get(d,0x2070);age=read_int(d,0x2118)
    if status:
        if not clock:flags|=2;age=0
        clock=int(single(get(d,0x20a4))+speed)
        if clock>=16:flags &= ~0xc2;age=0;status=0;clock=0
    if status:
        x=(-256 if clock!=8 else 37888)*(1 if status==0x40 else -1);y=0
    else:
        orientation=direction(mask);dx,dy=DIR[orientation]
        enabled=get(ctl,SIDE_MEMORY-ROUTES+8)!=0 and get(ctl,GATE-ROUTES) and read_int(d,0x6cc)>=4
        focus=int(bool(enabled and mask&8))
        rate=read_int(d,0x20e4+(8 if orientation>=5 else 0)+4*focus)
        def movement(axis,p):
            drift=int(fv(single(get(d,p))*128))
            return int(fv(fv(axis*rate+drift)*single(get(d,0x211c))))
        x,y=movement(dx,0x2120),movement(dy,0x2124)
    gx=read_int(d,0x698)+int(fv(x*speed));gy=read_int(d,0x69c)+int(fv(y*speed))
    if not status:gx=min(17920,max(gx,-17920));gy=min(55296,max(gy,4096))
    age+=bool(flags&2)
    trail=d[0x212c:0x2234]
    if x or y:trail=struct.pack('<2i',gx,gy)+trail[:-8]
    expected={0x6f0:x,0x6f4:y,0x6f8:orientation,0x2070:focus,0x2118:age,0x698:gx,0x69c:gy,0x68c:fbits(gx/128),0x690:fbits(gy/128),0x20a0:clock}
    return expected,trail
def run(seed,n):
    plan,cpus=start();h=hex(ROOT);row=plan['procedures'][h];paths=Counter();errors={};bad=0
    for c in cpus.values():setup(c)
    digests={m:hashlib.sha256()for m in cpus}
    for j in range(n):
        case=build(seed,j);expected,trail=predicted(case)
        known=None
        for m,c in cpus.items():
            load_state(c,case)
            try:vector=advance(c,j)
            except Exception as e:raise ValueError('index '+str(j)+' '+m+': '+str(e)+' '+str(c.callsites[-6:]))from e
            whole=tuple(c.read(p,w)for p,w in c.regions)
            actor=whole[9];issues={hex(k):[v,get(actor,k)]for k,v in expected.items() if get(actor,k)!=(v&MASK)}
            if actor[0x212c:0x2234]!=trail:issues['history']='order'
            if vector!=(expected[0x6f0],expected[0x6f4]):issues['delta']=vector
            trace=tuple(c.callsites);dat=b''.join(whole)+repr(trace).encode();digests[m].update(dat)
            if m=='R':
                known=(dat,trace)
                paths.update(q[0] for q in trace)
                paths['direction_'+str(expected[0x6f8])]+=1
                paths['focus'if expected[0x2070]else'other']+=1
                if get(case[0][9],0x14)&0xc0:paths['crossing']+=1
                paths['satellites']+=len(c.traversed)
            if issues or dat!=known[0]:
                bad+=1;offset=mismatch(dat,known[0])
                errors.setdefault(h,{}).setdefault(m,dict(index=j,issues=issues,offset=offset,trace_size=[len(known[1]),len(trace)],
                     trace=next(([a,b]for a,b in zip(known[1],trace)if a!=b),None),observed=dat[offset:offset+16].hex()if offset!=None else None,
                     expected=known[0][offset:offset+16].hex()if offset!=None else None))
    seen={}
    for m,c in cpus.items():
        addr=c.addr[ROOT];body=row['length']if m=='R'else c.img.procs[addr][0][1]
        seen[m]=c.seen(ROOT,body)
    hashes={m:d.hexdigest()for m,d in digests.items()}
    result=dict(cases=n,failures=bad,paths=paths,models=row['details']['models'],expected=hashes['R'],hashes=hashes,blocks=seen,
        same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=bad),observations={h:result},differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
