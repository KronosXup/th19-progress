"""Use the locked stream and real full/empty reward paths. Check all 21 cleared cells,
live list owners, all RNG words, arguments, call ordering, timers and guards."""
import sys
sys.path[:0]=['/judge','/libpy']
from credit_probe import *
from unicorn import UC_HOOK_MEM_WRITE
RELOAD=0x40f9d0
SPREAD=0x50c6d0
ALL=0x40f880
ROOTS={0x40f840,0x40f860,0x40f870,ALL,0x40f900,0x40f920,0x40f990,0x40f9b0,RELOAD,SPREAD}
HEAVY={SPREAD,ALL}
METER=0x62b0c0
SIDES=0x5d1a60
ACTOR=DATA+0x1000
SIZE=0xd0
AT=DATA+0x1400
WATCH=DATA+0x1600
VT=DATA+0x1c00
OBS_PORT=0x3600000
BAG_HEAD=BAG+0xff850
POOL=DATA+0x18000
STRIDE=0xcf0
SLOTS=[POOL+STRIDE*j for j in range(6)]
ACTIVE=8
COMMON=0x30
SPECIAL=0x58
POOL_SIZE=len(SLOTS)*STRIDE
CAPTURE=0x465370
DROP_LIMIT=0x40e4d0
REMOVE=0x4057a0
def encode(record,fields,heap,stream,count,trace):
    h=hashlib.sha256(bytes(record))
    for obj in [fields,heap,stream,word(count),repr(trace).encode()]:h.update(obj)
    return h.digest()
def make_watch(n):
    b=bytearray(0x700)
    put(b,0x20,WATCH+0x80 if n else 0)
    for i in range(n):
        put(b,0x80+16*i,WATCH+0x180+0x20*i)
        put(b,0x84+16*i,WATCH+0x80+16*(i+1) if i+1<n else 0)
        put(b,0x180+0x20*i,VT)
    put(b,VT-WATCH+52,OBS_PORT)
    return b
def initialize(r,j):
    meta=bytearray(r.randbytes(0xc0));data=bytearray(r.randbytes(POOL_SIZE))
    count=r.randrange(6);prior=int(j%3==0)
    for off,slots in ((ACTIVE,SLOTS[-1:]if prior else []),(COMMON,[]),(SPECIAL,SLOTS[:count])):
        root=BAG_HEAD+off
        put(meta,off+4,slots[0]if slots else 0);put(meta,off+16,slots[-1]if slots else root);put(meta,off+12,root)
        for i,p in enumerate(slots):
            q=p-POOL;put(data,q,p);put(data,q+4,slots[i+1]if i+1<len(slots)else 0)
            put(data,q+8,slots[i-1]if i else root);put(data,q+12,root)
    for p,val in [(0x88,r.randint(0,1025)),(0x8c,r.randrange(10)),(0x90,r.choice([0,255,256,511,512,1023,1024,1400])),(0xb0,j%2)]:put(meta,p,val)
    return meta,data
def clock(b,t):
    flags=get(b,t+16)
    if not flags&1:put(b,t+12,0);put(b,t+16,flags|1)
    put(b,t,MASK);put(b,t+4,0);put(b,t+8,0)
def vector(buf,p):return struct.unpack_from('<3I',buf,p)
def model_slot(heap,meta,p,kind,xyz,angle,speed,extra,last,stats):
    q=p-POOL;stats['live_special']+=1
    check(p in SLOTS,'expected free node')
    put(heap,q+0xcdc,get(meta,0x94))
    nxt=get(heap,q+4);head=BAG_HEAD+SPECIAL
    check(get(heap,q+8)==head and get(heap,q+12)==head,'free chain')
    if get(meta,SPECIAL+16)==p:put(meta,SPECIAL+16,head)
    if nxt:put(heap,nxt-POOL+8,head)
    put(meta,SPECIAL+4,nxt)
    first=get(meta,ACTIVE+4);root=BAG_HEAD+ACTIVE
    if first:put(heap,first-POOL+8,p)
    put(heap,q+4,first);put(heap,q+8,root);put(heap,q+12,0)
    put(meta,ACTIVE+4,p);put(meta,ACTIVE+12,root)
    if get(meta,ACTIVE+16)==root:put(meta,ACTIVE+16,p)
    rank=signed(get(meta,0x90));req=get(meta,0x88)
    modulus=4 if rank<256 else 8 if rank<512 else 16 if rank<1024 else 32
    flags=req%modulus+(0 if modulus==4 else modulus//2);stats['band'+str(modulus)]+=1
    for off,val in [(0xcc8,5),(0xccc,kind),(0xcd0,kind),(0xcd8,flags),(0xc80,xyz[0]),(0xc84,xyz[1]),(0xc88,0),
        (0xc8c,fbits(math.cos(single(angle))*single(speed))),(0xc90,fbits(math.sin(single(angle))*single(speed))),
        (0xc94,0),(0xc98,speed),(0xc9c,angle),(0xce0,extra),(0xce4,last),(0xce8,get(meta,0xb0)),(0xcec,SIDES+60*get(meta,0xb0))]:put(heap,q+off,val)
    clock(heap,q+0xca0)
def setup(c,plan):
    cpu_setup(c,plan);v=c.v;c.outside=[];c.issue_log=[];c.created=[]
    base=c.addr[SIDES]
    check(all(c.addr[p]==base+p-SIDES for p in (0x5d1a6c,0x5d1a80,0x5d1a88,0x5d1ac8)),'separated player tables')
    page=(c.addr[METER]+0x190)&~4095
    v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(OBS_PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(OBS_PORT,b'\xcc'*4096);c.addr[OBS_PORT]=OBS_PORT
    def safe(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if not any(low<=p and p+n<=low+size for low,size in [(ACTOR,SIZE),(POOL,POOL_SIZE),(BAG_HEAD,0xc0),
           (c.addr[RNG1],24),(c.addr[LOCK],48),(c.addr[METER]+0x190,4)]):c.outside.append([hex(p),n])
    def capture(vm,p,n,tag):
        esp=vm.reg_read(SP)
        if tag==OBS_PORT:
            a,b=struct.unpack('<2I',c.read(esp+4,8))
            check(a==AT and b==ACTOR+8,'invalid notification addresses')
            c.ops.append(('notify',vm.reg_read(CX),a,b,sha(c.read(ACTOR,SIZE))))
            vm.reg_write(AX,0x77881122);vm.reg_write(CX,0x55771122);vm.reg_write(DX,0xbbaacc77)
            for i in range(4):vm.reg_write(X0+i,0x7fa10022)
            vm.reg_write(SP,esp+12);vm.reg_write(IP,get(c.read(esp,4)))
        elif tag==ISSUE:
            words=struct.unpack('<8I',c.read(esp+4,32));pos=words[1]
            check(pos==AT or esp+36<=pos<=STACK-12,'position not owned by caller')
            c.issue_log.append((pos,vector(c.read(pos,12),0)))
        elif tag==REMOVE:
            addr=vm.reg_read(CX);check(addr in SLOTS,'foreign reward')
            c.created.append(addr)
    for t in (REMOVE,ISSUE,OBS_PORT):
        p=c.addr[t];v.hook_add(UC_HOOK_CODE,capture,t,begin=p,end=p)
    v.hook_add(UC_HOOK_MEM_WRITE,safe)
def make(r,j,a):
    record=bytearray(r.randbytes(SIZE));meta,heap=initialize(r,j)
    stream=bytearray(struct.pack('<6I',r.getrandbits(32),r.choice([0,1,MASK,2147483646,r.getrandbits(32)]),r.getrandbits(32),r.getrandbits(32),
               r.choice([256,65535,0xffff00,2147483647,MASK]),r.getrandbits(32)))
    meter=r.choice([0,1,9,10,50000,99999,100001,MASK])
    point=tuple(fbits(r.uniform(-300,300))for _ in range(3));watch_n=j%4
    args=();fp=();x=r.getrandbits(32);y=r.getrandbits(32);index=j%21
    put(record,0,j%2)
    if a in HEAVY:
        for k in range(42):put(record,4+k*4,0)
        put(record,4,r.choice([0,0,1,4,9,11,13,14,19,20,21]))
        for k in r.sample(range(1,21),j%5):put(record,4+k*4,r.choice([-1,0,1,2,3]))
        if j%5==0 and j%10:put(record,4+4*(9+j%6),3)
        for k in r.sample(range(1,21),j%3):put(record,4+4*(21+k),r.choice([-1,1,2,4]))
        put(record,0x58,r.getrandbits(32));put(record,0xb0,r.choice([0,1,8,22,40]))
        put(record,0xb8,r.choice([0,1,3,7,8,12,60]))
        for k in [0xc8,0xcc]:put(record,k,fbits(r.choice([0,8,-2,24,r.uniform(-50,90)])))
    origin=(record,meta,heap,stream,meter)
    out=record.copy();result=meta.copy();pool=heap.copy();rng=stream.copy()
    stats=Counter();events=[];live=[]
    def issue(kind,pos,primary):
        nonlocal meter
        angle=fbits(-PI/2);speed=fbits(2.2)
        events.append(('issue',kind,'input'if primary else'local',pos,MASK,angle,speed,0,0,MASK))
        stats['kind_'+str(kind)]+=1
        if kind>20:return
        put(result,0x88,get(result,0x88)+1)
        if 9<=kind<=14:
            p=get(result,SPECIAL+4)
            if p:
                live.append(p);model_slot(pool,result,p,kind,pos,angle,speed,0,MASK,stats)
            else:stats['no_special']+=1
        elif kind==20:
            meter=min(99999,max(0,signed(meter)))
            z=get(result,0x8c)+1+meter;put(result,0x8c,z if z<10 else 0)
            stats['kind20_below'if z<10 else'kind20_to_2']+=1
        else:stats['no_normal']+=1
    def random_float(symmetric):
        seed=get(rng,4);events.extend([('next',1,seed),('enter',),('leave',)])
        after=seed*48271%2147483647;put(rng,4,after);put(rng,20,after)
        scale=get(rng,16);u=rnd(after%scale);denom=rnd(rnd(scale)/2)if symmetric else rnd(scale)
        v=rnd(u/rnd(denom-1.))
        stats['RNG1']+=1
        return rnd(rnd(v-1)*PI)if symmetric else v
    if a in HEAVY:
        args=(AT,)
        if a==ALL and get(record,4):issue(get(record,4),point,True)
        direction=random_float(True)
        duration=signed(get(record,0xb0));age=signed(get(record,0xb8))
        for k in range(1,21):
            num=signed(get(record,4+k*4));bonus=signed(get(record,4+(k+21)*4))
            if duration and age<duration and bonus>0:
                num+=bonus-int(bonus*age/duration);stats['timed_bonus']+=1
            for _ in range(max(0,num)):
                offset=[rnd(math.cos(direction)*single(get(record,0xc8))),rnd(math.sin(direction)*single(get(record,0xcc)))]
                f=rnd(rnd(random_float(False)*.5)+.5)
                xyz=tuple(fbits(rnd(offset[i]*f)+single(point[i]))for i in range(2))+(fbits(single(point[2])+0.),)
                issue(k,xyz,False)
                delta=rnd(random_float(True)/4)
                direction=wrap(rnd(delta+rnd(rnd(PI/2)+direction)))
                stats['scattered']+=1
        for k in range(watch_n):
            events.append(('notify',WATCH+0x180+0x20*k,AT,ACTOR+8,sha(bytes(out))))
        out[8:0x5c]=bytes(84)
        if a==ALL:put(out,4,0)
        check(stats['RNG1']==1+2*stats['scattered'],'incorrect draw model')
    elif a==0x40f900:
        fp=(r.getrandbits(32),x,y);put(out,0xc8,x);put(out,0xcc,y)
    elif a in [0x40f990,0x40f9b0]:
        args=(index,x);put(out,(0x58 if a==0x40f990 else 4)+4*index,x)
    elif a==RELOAD:out[8:0x5c]=bytes(84);put(out,0xb0,0);clock(out,0xb4)
    else:
        args=(x,)
        if a==0x40f920:put(out,0xb0,x);clock(out,0xb4)
        else:put(out,{0x40f840:12,0x40f860:8,0x40f870:4}[a],x*7 if a==0x40f840 else x)
    post=encode(out,result,pool,rng,meter,events)
    return origin,point,make_watch(watch_n),args,fp,post,live,stats,events,(out,result,pool,rng,meter)
def prepare(c,origin,point,watch,edge):
    rec,fields,pool,stream,meter=origin
    c.write(ACTOR-16,edge+rec+edge);c.write(POOL-16,edge+pool+edge);c.write(WATCH,watch)
    c.write(AT,struct.pack('<III',*point))
    c.v.mem_write(BAG_HEAD-16,edge+fields+edge);c.v.mem_write(c.addr[RNG1],bytes(stream))
    c.v.mem_write(c.addr[METER]+0x190,word(meter));c.v.mem_write(c.addr[RNG4],bytes(24))
    for i in range(2):
        chosen=i==get(rec)
        c.v.mem_write(c.addr[SIDES]+60*i+12,word(BAG if chosen else 0))
        c.v.mem_write(c.addr[SIDES]+60*i+32,word(WATCH if chosen else 0))
def observe(c,edge):
    records=c.read(ACTOR,SIZE);fields=c.read(BAG_HEAD,0xc0);pool=bytearray(c.read(POOL,POOL_SIZE))
    for p in c.created:
        q=p-POOL;which=get(fields,0xb0)
        check(get(pool,q+0xcec)==c.addr[SIDES]+60*which,'live side pointer')
        put(pool,q+0xcec,SIDES+60*which)
    for p,size in [(ACTOR,SIZE),(BAG_HEAD,0xc0),(POOL,POOL_SIZE)]:check(c.read(p-16,16)==edge==c.read(p+size,16),'boundary write')
    check(not c.held and c.read(c.addr[LOCK],48)==LOCK_INIT and c.read(c.addr[RNG4],24)==bytes(24),'lock or second stream mutation')
    order=[];issued=iter(c.issue_log)
    for v in c.ops:
        if v[0]=='issue':
            where,pos=next(issued)
            check(where==v[2],'changed position')
            order.append((v[0],v[1],'input'if where==AT else'local',pos,*v[3:]))
        else:order.append(v)
    check(next(issued,None)is None,'unexpected issue event')
    return records,fields,pool,c.read(c.addr[RNG1],24),get(c.read(c.addr[METER]+0x190,4)),order
def measure(c,plan,a):
    m=c.mode;allow=[]
    def size(p):
        if m!='R':return c.img.procs[c.addr[p]][0][1]
        if hex(p)in plan['procedures']:return plan['procedures'][hex(p)]['length']
        q=plan['anchors'][hex(p)]
        if 'body'in q:return q['body']
        return {0x46230c:17,0x46231d:30,ISSUE:1018,CAPTURE:346}[p]
    if a in HEAVY:
        for p in [NEXT,ISSUE,REMOVE,DROP_LIMIT,0x46230c,0x46231d]:allow.append((p,size(p)))
        allow.append((OBS_PORT,1))
        if a==ALL:allow.append((SPREAD,size(SPREAD)))
        if m=='R':
            for p,n in ((0x46233b,300),(0x462f2d,9),(OS_BOUNDARY,0x2000)):
                c.addr[p]=p;allow.append((p,n))
        else:
            for symbol,p in c.img.symbols.items():
                if c.img.code(p) and (symbol in ['_runtime_cos','_runtime_sin']or '@scalar_math@@'in symbol):
                    check(c.img.units[symbol]=='services.obj','wrong numeric helper')
                    c.addr[p]=p;allow.append((p,c.img.procs[p][0][1]))
    if a in HEAVY or a==RELOAD:allow.append((CAPTURE,size(CAPTURE)))
    return c.seen(a,size(a),allow)
def run(seed,n):
    plan,cpus=start();obs={};errors={};total=0
    for c in cpus.values():setup(c,plan)
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h)
        sums={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();fail=0;counts=Counter()
        for j in range(n):
            origin,point,watch,args,fp,want,live,stats,events,parts=make(r,j,a)
            edge=r.randbytes(16);ref.update(want);total+=1;counts.update(stats)
            for m,c in cpus.items():
                prepare(c,origin,point,watch,edge);c.outside.clear();c.issue_log.clear();c.ops.clear();c.created.clear()
                c.call(a,ACTOR,args=args,fp=fp,limit=300000,clobber=j)
                seen=observe(c,edge);digest=encode(*seen);sums[m].update(digest)
                if want!=digest or c.outside or live!=c.created:
                    fail+=1
                    i=next((k for k,(x,y)in enumerate(zip(events,seen[-1]))if x!=y),min(len(events),len(seen[-1])))
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,outside=c.outside[:3],slots=[live,c.created[:]],first_call=i,expected=events[i:i+1],actual=seen[-1][i:i+1],
                       fields=[mismatch(bytes(p),bytes(t))for p,t in zip(parts[:-1],seen[:4])],meter=[parts[-1],seen[-2]]))
        blocks={m:measure(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=n,paths=counts,failures=fail,models=row['details'].get('models',[]),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in sums.items()})
    return dict(summary=dict(roots=len(obs),cases=total,invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors,
        os=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
