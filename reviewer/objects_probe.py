"""Compare the interrupt vector, output stores, speed transitions and sub-entry order.
No substituted function or return value. Only script states inside the explicitly tested domain are supplied."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
ORIGIN=DATA+0x80
POOL=0x100
PANEL=0x3800
BANK=0x6000
OWNER=0x6400
TEMPL=0x6800
SIZE=0xb000
STAMP=0x5c6418
SLOT=0x596da0
ACT=0x596420
CLOCK=0x4da890
MENU=0x4dbe90
ADV=0x4bd660
COPY=0x403d90
LOOK=0x4cb8b0
DELAY=0x4049d0
LEAVES=(0x4dafc0,0x4dc500,0x4db530)
CALLBACKS=(0,MENU,CLOCK,*LEAVES)
def slot(i):return POOL+0x754+i*0x64c
def fl(y):return single(fbits(y))
def prepare(c,plan):
    proof={}
    for h,v in plan['anchors'].items():
        start=int(h,16);p=c.addr[start]
        if 'pointers' in v:
            for j,t in enumerate(v['pointers']):
                dst=int(t,16)
                check(get(c.read(p+4*j,4))==(c.addr[dst] if dst else 0),'callback or speed vector')
                check((p+4*j in c.img.reloc)==bool(dst),'indirect operand not relocatable')
            proof[h]=v['pointers']
        if 'required_digest' in v:
            check(sha(c.read(p,v['width']))==v['required_digest'],'different helper '+h)
            if c.mode!='R':
                check([z[1]for z in c.img.procs[p]]==[v['body']],'helper size '+h)
                check(min(t-p for t in c.img.starts if t>p)==v['width'],'helper span '+h)
            proof[h]=v['required_digest']
        if 'value_sha256'in v:check(sha(c.read(p,v['width']))==v['value_sha256'],'wrong data')
    c.v.mem_protect(c.addr[STAMP]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[0x5d19bc],word(ORIGIN+POOL))
    c.v.mem_write(c.addr[0x5d1a88],word(ORIGIN+OWNER))
    monitor={c.addr[a]:a for a in (LOOK,COPY,MENU,CLOCK,ADV,*LEAVES)}
    c.events=[]
    def record(vm,addr,n,extra):
        if addr in monitor:
            target=monitor[addr]
            if target==LOOK:c.events.append(('lookup',))
            elif target==ADV:c.events.append(('advance',vm.reg_read(CX)-ORIGIN))
            else:
                sp=vm.reg_read(SP)
                who,code=struct.unpack('<II',c.read(sp+4,8))
                if target==COPY:c.events.append(('copy',who-ORIGIN,code))
                else:c.events.append(('action',CALLBACKS.index(target),who-ORIGIN,code,get(c.read(who+0x454,4))))
    def speed(vm,access,addr,n,value,extra):
        check(addr==c.addr[STAMP] and n==4,'invalid speed write')
        c.events.append(('speed',value&MASK))
    c.v.hook_add(UC_HOOK_BLOCK,record)
    c.v.hook_add(UC_HOOK_MEM_WRITE,speed,begin=c.addr[STAMP],end=c.addr[STAMP]+3)
    return proof
def init_time(y,i):
    put(y,i,-1);put(y,i+4,0);put(y,i+8,0)
    flags=get(y,i+16)
    if not flags&1:put(y,i+12,0);put(y,i+16,flags|1)

RESOURCE_TABLE=ORIGIN+POOL+0x64c0780
def pose_fields(k,j,r,b,out):
    obj=slot(0);id=j%11
    index=(j//5)%256
    put(b,obj+0x1c,index);put(out,obj+0x1c,index)
    put(b,BANK+0x20c,11 if j%7 else 0);put(b,BANK+0x220,ORIGIN+TEMPL)
    entry=TEMPL+id*88
    for n in (28,32,72,76,80,84):put(b,entry+n,fbits(r.uniform(.25,1000)))
    out[BANK:BANK+0x230]=b[BANK:BANK+0x230]
    out[TEMPL:TEMPL+11*88]=b[TEMPL:TEMPL+11*88]
    available=(k!='owner_pose' or j%9!=0)
    ret=None
    if k=='pose':
        call=dict(ecx=ORIGIN+BANK,args=(ORIGIN+obj,id));ret=0 if get(b,BANK+0x20c)else MASK
    elif k=='direct_pose':
        call=dict(ecx=ORIGIN+obj,args=(ORIGIN+BANK,id));put(out,obj+0x20,get(b,BANK))
    elif k=='owner_pose':call=dict(ecx=ORIGIN+obj,args=(id,))
    else:raise ValueError('unknown pose request')
    if available and get(b,BANK+0x20c):
        put(out,obj+0x24,id)
        for i,src in enumerate((56,60,64,60,56,68,64,68)):put(out,obj+0x3ac+4*i,get(b,entry+src))
        eye=struct.pack('<16f',*[float(i%5==0) for i in range(16)])
        out[obj+0x3d4:obj+0x454]=eye*2
        for i,sz,den,scale in ((0,76,32,80),(1,72,28,84)):
            v=single(get(b,entry+sz))
            put(out,obj+0x74+4*i,fbits(v))
            put(out,obj+0x3d4+20*i,fbits(v/256))
            put(out,obj+0x414+20*i,fbits(fl(v/single(get(b,entry+den)))*single(get(b,entry+scale))))
        out[obj+0x5b4:obj+0x5f4]=out[obj+0x3d4:obj+0x414]
    return call,ret

def state(seed,j,k):
    r=seed
    data=bytearray(r.randbytes(SIZE))
    def addr(d):return ORIGIN+d if d else 0
    def w(i,t):put(data,i,t)
    code=[0,1,2,3,4,5,6,7,8,9,10,11,0x7fffffff,0xffffffff,0x80000000,r.getrandbits(32)][j%16]
    speedbits=[0,0x80000000,fbits(1),fbits(-1),fbits(.25),fbits(.99)-1,fbits(.99),fbits(.99)+1,fbits(1.01)-1,fbits(1.01),fbits(1.01)+1,fbits(12.5),fbits(r.uniform(-4,4))][(j//16)%13]
    rate=single(speedbits);connected=(j//9)%7!=3
    count=(j//3)%5
    ids=[(i+20)*65536+i for i in range(6)]
    choice=(j//7)%11
    if choice==4:ids[0]=0x30ffff
    if choice==5:ids[0]=0x31ffff
    for n in range(2):
        for side in range(2):w(POOL+0x714+32*n+8*side,0)
    root=slot(0)
    for i in range(6):
        d=slot(i)
        w(d+0x4d8,ids[i])
        data[d+0x644]=int(i!=0 or choice!=6)
        w(d+0x540,addr(0x3200) if i==0 and count else 0)
        w(d+0x564,addr(root) if i and ((j+i)&1) else 0)
        w(d+0x570,addr(PANEL))
        w(d+0x4bc,(get(data,d+0x4bc)&~0x200000)|((j+i)%2)*0x200000)
        w(d+0x2c,-1 if (j+i)%2==0 else 12)
        w(d+0x56c,fbits([-.25,0,.25,.5,1.,1.5][(j+i)%6]))
        w(d+0x5f8,0)
        w(d+0x604,(j//16+i)%6)
        if i<count:
            n=0x3200+16*i
            w(n,addr(slot(i+1)));w(n+4,addr(n+16) if i+1<count else 0)
    if choice in (4,5):
        n=0x32d0
        w(POOL+0x714+32*((j//11)&1)+8*((j//22)&1),addr(n))
        w(n,addr(slot(2)));w(n+4,addr(n+16));w(n+16,addr(root));w(n+20,0)
    handle=ids[0]
    if choice==5:handle+=65536
    elif choice==7:handle^=0x10000
    elif choice==8:handle=0
    valid=choice not in (5,6,7,8)
    w(OWNER+0x18,addr(BANK));w(BANK+0x210,addr(TEMPL))
    for i in range(11):
        entry=TEMPL+0x634*i
        w(entry+0x2c,-1 if (j+i)%2 else 12)
        w(entry+0x4bc,get(data,entry+0x4bc)|0x200000)
    for i in range(4):w(PANEL+0x634*i+0x56c,fbits(r.uniform(-.4,1.2)))
    t=PANEL+0x1928
    w(t+12,[0,1,2,0xffffffff][(j//13)%4])
    w(t+8,fbits(r.choice([0.0,-.75,1.25,r.uniform(-100000,100000),float(1<<24)])))
    y=bytearray(data);events=[]
    def execute(d):
        events.append(('advance',d))
        if get(y,d+0x4bc)&16:events.append(('speed',fbits(1)))
        q=d
        while get(y,q+0x564) and not get(y,q+0x4bc)&256:q=get(y,q+0x564)-ORIGIN
        f=single(get(y,q+0x56c))
        if f>0:
            adjusted=fl(rate-fl(f*rate))
            events.append(('speed',fbits(adjusted)))
            if adjusted<0:events.append(('speed',0))
        events.append(('speed',speedbits))
    def install(d,index):
        events.append(('copy',d,index))
        item=TEMPL+index*0x634
        y[d:d+0x4d8]=y[item:item+0x4d8]
        y[d+0x5f4:d+0x614]=bytes(32)
        put(y,d+0x578,0)
        for i in range(5):
            p=d+0x50c+16*i
            y[p:p+16]=word(addr(d))+bytes(12)
        for b in (d+0x4e0,d+0x4f4):init_time(y,b)
        put(y,d+0x564,0);put(y,d+0x568,0)
        execute(d)
    def action(d,id):
        if not id:return
        events.append(('action',id,d,code,get(y,d+0x454)))
        if id==2 and code==1:
            put(y,t+12,0)
            put(y,t,get(y,t+4))
            value=300.
            if connected and not fl(.99)<rate<fl(1.01):value=fl(value*rate)
            value=fl(single(get(y,t+8))+value)
            put(y,t+8,fbits(value));put(y,t+4,int(value))
        elif id==1 and code==1:
            for n in range(4):install(PANEL+0x634*n,n+7)
            put(y,PANEL+0x1f0c,1);put(y,PANEL+0x1f08,0)
        elif id==1 and code in (7,8,9,10):
            put(y,PANEL+0x1f04,(0,1,0,3)[code-7]);put(y,d+0x18,(35,23,43,35)[code-7])
            y[d+0x4cd]=2 if code==8 else 0
            if not get(y,d+0x4bc)&0x80000:y[d+0x4ce]=1
            for n in range(4):
                p=PANEL+0x634*n+0x614
                y[p:p+12]=struct.pack('<3f',320,240,0)
    ret=None
    if k in ('pose','direct_pose','owner_pose'):
        call,ret=pose_fields(k,j,r,data,y)
    elif k=='install':
        index=j%11;install(root,index)
        call=dict(ecx=addr(BANK),args=(addr(root),index))
    elif k in ('panel_event','time_event'):
        action(root,1 if k=='panel_event'else 2)
        call=dict(ecx=r.getrandbits(32),args=(addr(root),code),pop=0);ret=0
    else:
        if k=='signal':
            call=dict(ecx=addr(root),args=(code,));objects=[root]
        else:
            if k=='immediate_handle':
                put(data,0x3280,handle);put(y,0x3280,handle)
                call=dict(ecx=addr(0x3280),args=(code,))
            else:call=dict(ecx=addr(POOL),args=(handle,code))
            events.append(('lookup',))
            objects=[slot(i)for i in range(count+1)] if valid else []
        for d in objects:
            action(d,get(y,d+0x604))
            put(y,d+0x454,code)
            if k in ('immediate','immediate_handle'):execute(d)
    return bytes(data),bytes(y),events,call,ret,speedbits,connected
def run(seed,count):
    plan,cpus=start()
    verification={k:prepare(c,plan) for k,c in cpus.items()}
    for c in cpus.values():c.v.mem_map(RESOURCE_TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(verification['R']==verification['A']==verification['B'],'helper mismatches')
    results={};errors={};counts=Counter()
    for h,row in plan['procedures'].items():
        a=int(h,16);k=row['details']['kind'];r=keyed(seed,h)
        case_hash=hashlib.sha256();stats=Counter();failed=0
        for j in range(count):
            before,expected,order,args,ret,rate,connected=state(r,j,k)
            case_hash.update(expected);case_hash.update(repr(order).encode())
            for q in order:
                stats[q[0]]+=1
                if q[0]=='action':stats['callback_'+str(q[1])]+=1
            for m,c in cpus.items():
                c.write(ORIGIN,before)
                if k=='owner_pose':
                    resources=bytearray(1024)
                    if j%9:put(resources,4*((j//5)%256),ORIGIN+BANK)
                    c.v.mem_write(RESOURCE_TABLE,bytes(resources))
                c.v.mem_write(c.addr[STAMP],word(rate))
                c.v.mem_write(c.addr[SLOT],word(c.addr[STAMP] if connected else 0))
                c.events.clear()
                out=c.call(a,**args,clobber=j)
                after=c.read(ORIGIN,SIZE)
                if k=='owner_pose':check(c.read(RESOURCE_TABLE,1024)==resources,'modified resource table')
                if after!=expected or c.events!=order or c.read(c.addr[STAMP],4)!=word(rate)or (ret is not None and out!=ret):
                    failed+=1
                    errors.setdefault(h,dict(index=j,image=m,first_byte=mismatch(expected,after),expected_events=order[:30],actual_events=c.events[:30],rate=rate,observed=get(c.read(c.addr[STAMP],4)),wrong_return=ret is not None and out!=ret))
            counts[k]+=1
        marks={}
        for m,c in cpus.items():
            def size(t):
                if m=='R':
                    if t==ADV:return 14519
                    if t==0x462f2d:return 9
                    z=hex(t)
                    return plan['procedures'][z]['length'] if z in plan['procedures'] else plan['anchors'][z]['body']
                return c.img.procs[c.addr[t]][0][1]
            permit=[(t,size(t)) for t in (LOOK,COPY,DELAY,ADV,MENU,CLOCK,*LEAVES,0x4c1c20,0x4cb7a0)if t!=a]
            if m=='R':
                c.addr[0x462f2d]=0x462f2d;permit.append((0x462f2d,9))
            marks[m]=c.seen(a,size(a),permit)
        results[h]=dict(cases=count,failures=failed,operations=stats,digest=case_hash.hexdigest(),restriction=('bounded pose table' if 'pose'in k else 'finite timer domain' if k=='time_event'else 'valid action 0..5, no active animation VM or update callback'),models=[],image_blocks=marks,same_observed_blocks=all(marks['R']['blocks']==marks[m]['blocks']for m in 'AB'))
    return dict(summary=dict(roots=len(results),failures=sum(v['failures']for v in results.values()),cases=sum(counts.values()),invocations=sum(c.calls for c in cpus.values()),service_models=[],calls_by_kind=counts),differences=errors,observations=results,anchors=verification)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
