"""Observe the complete strip and ribbon callbacks without a display.
Original D3DX imports receive an independent finite Python matrix model.
Candidates execute their own numerical C++ backends. Compare matrix arguments
and results, all device calls and payloads, and ordered game-side stores.
Internal writes of the two different external matrix implementations and
lock implementations are reported separately from game-side writes."""
import sys
sys.path[:0]=['/judge','/libpy']
from materials_probe import *
import materials_probe as M
import math
FAR=DATA+0x6000
TRAIL=0x4db170;DRAW=0x4db450;STRIP=0x4c6480
RELEASE=0x4db520;SIGNAL=0x4db530
ACTOR=0x4c50f0
RECLAIM=0x4cbbd0;PURGE=0x4d05a0;NOTIFY=0x403fa0
RNG=0x5c6638;LOCK=0x62aef8;TICK=0x4026c0;NEXT=0x402540
DEPTH=0x62c70c;LEFT=0x62ce10;SPEED=0x5c6418;TIMES=0x596da0
API={0x57b3b0:0,0x57b3c4:1,0x57b3a4:2,0x57b3ac:3}
NAMES=('D3DXMatrixRotationX','D3DXMatrixRotationY','D3DXMatrixRotationZ','D3DXMatrixMultiply')
SIZES={**M.SLOTS,44:3}
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
SYSTEM=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
FREES=ANM+0x64c076c;POOL_ITEM=ANM+0x754;GROUP=ANM+0x714
DIRECT=(TRAIL,DRAW,STRIP)
def f32(v):return single(fbits(v))
def rotation(axis,angle):
    s,c=f32(math.sin(angle)),f32(math.cos(angle))
    t=[0.]*16;t[0]=t[5]=t[10]=t[15]=1.
    if axis==0:t[5],t[6],t[9],t[10]=c,s,-s,c
    elif axis==1:t[0],t[2],t[8],t[10]=c,-s,s,c
    elif axis==2:t[0],t[1],t[4],t[5]=c,s,-s,c
    return struct.pack('<16f',*t)
def multiply(a,b):
    rows=struct.unpack('<16f',a);cols=struct.unpack('<16f',b);out=[]
    for i in range(4):
        for j in range(4):
            products=[f32(rows[i*4+k]*cols[k*4+j])for k in range(4)]
            out.append(f32(f32(f32(products[0]+products[1])+products[2])+products[3]))
    return struct.pack('<16f',*out)
def set_up(c,plan):
    v=c.v
    for p,n in ((0,4096),(RES&~4095,8192),(RING&~4095,4096),(COLORED&~4095,4096)):
        v.mem_map(p,n,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,8192,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_write(c.addr[GLOBAL],word(ANM));v.mem_write(c.addr[DEVICE],word(DEV))
    check(get(c.read(c.addr[TIMES],4))==c.addr[SPEED],'external speed slot')
    for h,n in ((DEPTH,8),(RNG,24),(LOCK,48)):
        p=c.addr[h];check(p>=c.img.code_end,'global in code')
        v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.import_state=None;c.events=[];c.writes=[];c.bad=[];c.services=Counter();c.held=False;c.visits=[];c.allowed=[]
    def ret(vm,value,pop):
        sp=vm.reg_read(SP);target=get(c.read(sp,4));check(c.img.code(target),'external continuation')
        vm.reg_write(AX,value);vm.reg_write(SP,sp+4+pop*4);vm.reg_write(IP,target)
    def writes(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.import_state:
            check(ITEM+0x5b4<=p and p+n<=ITEM+0x5f4,'external product write escaped')
            c.services['matrix_backend_store_bytes']+=n;return
        if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:
            c.services['lock_store_bytes']+=n;return
        for key,sz in ((DEPTH,8),(RNG,24)):
            if c.addr[key]<=p and p+n<=c.addr[key]+sz:p=key+p-c.addr[key];break
        if not any(lo<=p and p+n<=lo+size for lo,size in c.allowed):c.bad.append((hex(p),n))
        c.writes.append((p,n,val&((1<<(8*n))-1)))
    v.hook_add(UC_HOOK_MEM_WRITE,writes)
    def device(vm,pc,n,slot):
        args=struct.unpack('<'+'I'*SIZES[slot],c.read(vm.reg_read(SP)+4,4*SIZES[slot]));check(args[0]==DEV,'device')
        value=''
        if slot==44:
            check(args[1]in (16,256)and STACK-65536<=args[2]<=STACK-64,'matrix arguments')
            value=c.read(args[2],64).hex();args=args[:2]
        if slot==83 and args[1]==5:
            check(args[4]==24 and args[3]==FAR and args[2]+2==c.n,'strip buffer')
            value=sha(c.read(args[3],24*c.n))
        state=(c.read(c.addr[DEPTH],8).hex(),c.read(CACHE,20).hex(),c.read(PENDING,4).hex(),c.read(RING,12).hex())
        c.events.append(('device',slot,args,state,value));ret(vm,c.answer,len(args)if slot!=44 else 3)
    for h in SIZES:
        p=PORT+8*h;v.hook_add(UC_HOOK_CODE,device,h,begin=p,end=p)
    def matrix(vm,pc,sz,axis):
        sp=vm.reg_read(SP);after=get(c.read(sp,4));dest=get(c.read(sp+4,4))
        check(not c.import_state and c.img.code(after),'invalid matrix return')
        if axis<3:
            check(STACK-65536<=dest<=STACK-64,'rotation output')
            angle=get(c.read(sp+8,4));expected=rotation(axis,single(angle));args=(angle,);argc=2
        else:
            x,y=struct.unpack('<2I',c.read(sp+8,8))
            check(x==dest==ITEM+0x5b4 and STACK-65536<=y<=STACK-64,'matrix multiplication arguments')
            a,b=c.read(x,64),c.read(y,64)
            expected=multiply(a,b);args=(a.hex(),b.hex());argc=3
        c.import_state=(after,axis,dest,expected,args)
        if c.mode=='R':
            vm.mem_write(dest,expected);ret(vm,dest,argc);c.services['D3DX_modeled']+=1
        else:c.services['matrix_backend_calls']+=1
    def returned(vm,pc,sz,_):
        if not c.import_state or pc!=c.import_state[0]:return
        after,axis,dest,expected,args=c.import_state
        result=c.read(dest,64)
        check(vm.reg_read(AX)==dest and result==expected,'matrix numerical result '+str(axis))
        c.events.append(('D3DX',axis,args,result.hex()));c.import_state=None
    address=c.addr[STRIP];length=plan['anchors'][hex(STRIP)]['body']if c.mode=='R'else c.img.procs[address][0][1]
    v.hook_add(UC_HOOK_CODE,returned,begin=address,end=address+length-1)
    for h,axis in API.items():
        slot=c.addr[h]
        if c.mode=='R':
            check(c.img.imports[h]==('d3dx9_43.dll',NAMES[axis]),'D3DX identity')
            p=PORT+0x1200+16*axis;v.mem_write(slot,word(p))
        else:
            p=get(c.read(slot,4));check(c.img.code(p)and p in c.img.starts and slot in c.img.reloc,'compiled matrix backend')
        v.hook_add(UC_HOOK_CODE,matrix,axis,begin=p,end=p)
    def note(vm,pc,size,h):
        sp=vm.reg_read(SP)
        if h==STRIP:q=struct.unpack('<3I',c.read(sp+4,12));check(vm.reg_read(CX)==ANM,'manager')
        elif h in (DRAW,TRAIL,RELEASE):q=(get(c.read(sp+4,4)),)
        elif h==SIGNAL:q=struct.unpack('<2I',c.read(sp+4,8))
        elif h==TICK:q=(vm.reg_read(CX),)
        elif h==NEXT:check(vm.reg_read(CX)==c.addr[RNG],'wrong random stream');q=()
        else:q=()
        c.visits.append((h,*q))
    for h in (*DIRECT,RELEASE,SIGNAL,BLEND,STAGE,TICK,NEXT,FLUSH):
        p=c.addr[h];v.hook_add(UC_HOOK_CODE,note,h,begin=p,end=p)
    if c.mode=='R':
        check([get(c.read(h,4))for h in (0x59646c,0x596494,0x5964b0,0x596434)]==[TRAIL,DRAW,RELEASE,SIGNAL],'retail slots')
        for h in (ACTOR,RECLAIM,PURGE,NOTIFY):c.addr[h]=h
        def system(vm,pc,size,key):
            if key:
                check(get(c.read(vm.reg_read(SP)+4,4))==LOCK+8 and c.held==(key==2),'mutex')
                c.held=key==1
            c.services[SYSTEM[key]]+=1;ret(vm,0 if key else 41,int(bool(key)))
        for i,name in enumerate(SYSTEM):
            slots=[p for p,label in c.img.imports.items()if label==('kernel32.dll',name)];check(len(slots)==1,'OS dependency')
            p=PORT+0x1000+i*16;v.mem_write(slots[0],word(p));v.hook_add(UC_HOOK_CODE,system,i,begin=p,end=p)
    else:
        profile=c.img.symbols['_ribbon_handlers']
        for i,h in enumerate((TRAIL,DRAW,RELEASE)):
            check(profile+4*i in c.img.reloc and get(c.read(profile+4*i,4))==c.addr[h],'wrong trail role')
        check(c.addr[SIGNAL]==c.img.symbols['_idle_action_5'],'wrong burst signal')
def fixture(seed,j):
    r=keyed(seed,'strip/v2/'+str(j));state,q=M.new(r,j,BLEND)
    data=bytearray(state[0]);cache=bytearray(state[2]);o=ITEM-DATA
    put(data,VT-DATA+4*44,PORT+8*44)
    data[o+0x4b4]=int(j%17!=0);data[o+0x4b5]=int(j%17!=1)
    put(data,o+0x570,FAR);put(data,o+0x574,0x418);put(data,o+0x578,1)
    put(data,o+0x5f8,7);put(data,o+0x5fc,9);put(data,o+0x600,6);put(data,o+0x604,6)
    for k in (0x30,0x34,0x38,0x614,0x618,0x61c,0x4a0,0x4a4,0x4a8,0x3ac,0x3b0):
        put(data,o+k,fbits(r.uniform(-160,160)))
    for k in (0x54,0x58,0x5c,0x60):put(data,o+k,fbits(r.choice([-1.,.5,1.,1.25,2.])))
    for a in range(3):
        theta=r.uniform(-6.29,6.29)if(j>>a)&1 else 0.
        put(data,o+0x3c+4*a,fbits(theta))
    for i in range(16):put(data,o+0x414+4*i,fbits(1. if i%5==0 else 0.))
    for k in (0x6c,0x70,0x7c,0x80):
        start=1. if k<0x7c else 0.
        change=(j//3)%5==(0x6c,0x70,0x7c,0x80).index(k)
        put(data,o+k,fbits(start+(r.uniform(.1,1.)if change else 0.)))
    data[o+0x4cd]=(j//4)%3;put(data,o+0x568,ITEM+WIDTH if j%3==1 else 0)
    put(data,o+0x4bc,r.getrandbits(31));cache[6]=5 if j%3==2 else 1
    entry=META+get(data,o+0x24)*88
    put(cache,16,entry if j%5 else 0)
    state=(bytes(data),state[1],bytes(cache),*state[3:])
    buf=bytearray(r.randbytes(0x418))
    for i in range(32):
        for k in (0,4,8,16,20):put(buf,i*24+k,fbits(r.uniform(-20,20)))
    for i in range(48):put(buf,0x300+4*i,fbits(r.uniform(-4,4)))
    put(buf,0x300,fbits((-3.,0.,1.,2.99,3.,4.)[(j//4)%6]))
    ticks=-4 if j%29==4 else j%12
    struct.pack_into('<ii fII',buf,0x404,ticks-1,ticks,float(ticks),0,1)
    rng=struct.pack('<6I',0,r.randint(1,0x7ffffffe),0,0,0xffff00,0)
    q.update(left=r.choice([-64,0,23,321]),depth=j%3,speed=r.choice([.5,1.,1.25]),n=r.randrange(3,33))
    return state,bytes(buf),rng,q
WIDTH=0x634
def reset(c,t):
    state,buf,rng,q=t
    M.load_state(c,state);c.write(FAR,buf)
    for h,d in ((DEPTH,word(q['depth'])),(LEFT,word(q['left'])),(RNG,rng),(SPEED,word(fbits(q['speed']))),(LOCK,LOCK_INIT)):
        c.v.mem_write(c.addr[h],d)
    c.answer=q['reply'];c.events.clear();c.visits.clear();c.writes.clear();c.bad.clear()
    c.allowed=[(ANM,1),(ANM+0xbc,8),(CACHE,20),(PENDING,4),(RING,12),(DEPTH,8),(RNG,24),(ITEM+0x3d4,64),(ITEM+0x4b8,2),(ITEM+0x5b4,64),(FAR,0x418)]
def outcome(c):
    check(not c.bad and not c.held and not c.import_state,'unsupported operation '+str(c.bad[:3]))
    check(c.read(c.addr[LOCK],48)==LOCK_INIT,'unreleased lock')
    val=(*M.current(c),c.read(c.addr[DEPTH],4),c.read(c.addr[RNG],24),c.read(FAR,0x418))
    return tuple(sha(x)for x in val),tuple(c.events),tuple(c.writes),tuple(c.visits)
def act(c,t,j,root,via=False):
    reset(c,t);c.n=t[-1]['n']if root==STRIP else 32
    available=bool(t[0][0][ITEM-DATA+0x4b4] and t[0][0][ITEM-DATA+0x4b5])
    if root in (TRAIL,0):
        check(c.call(TRAIL,args=(ITEM,),pop=0,clobber=j)==0,'update callback')
    if root==STRIP:
        result=c.call(STRIP,ANM,args=(ITEM,FAR,c.n),clobber=j,limit=130000)
        check(result==(0 if available else MASK),'strip status')
    elif root in (DRAW,0):
        result=c.call(ACTOR if via else DRAW,args=(ITEM,),pop=1 if via else 0,clobber=j,limit=130000)
        check(result==(MASK if via else 0),'draw callback')
    if root!=TRAIL:
        check((STRIP,ITEM,FAR,c.n)in c.visits,'missing strip')
        submitted=[row for row in c.events if row[:2]==('device',83)and row[2][1]==5]
        check(len(submitted)==int(available),'unexpected submission')
    return outcome(c)
def tails(c,t,j):
    reset(c,t);code=(j*8263+3)&MASK
    check(c.call(RELEASE,args=(ITEM,),pop=0)==0,'release')
    check(c.visits==[(RELEASE,ITEM)] and not c.writes and not c.events,'nonempty release')
    # Independent burst fixture: type 5 has indices 6, 8, 5, 5. The
    # neighboring signal is never called from a type 6 trail.
    state=bytearray(t[0][0])
    struct.pack_into('<4I',state,ITEM-DATA+0x5f8,6,8,5,5)
    reset(c,((bytes(state),*t[0][1:]),*t[1:]))
    check(c.call(SIGNAL,args=(ITEM,code),pop=0)==0,'signal')
    check(c.visits==[(SIGNAL,ITEM,code)] and not c.writes and not c.events,'nonempty signal')
    if c.mode!='R':return
    c.allowed=[(ITEM+0x454,4)];c.visits.clear();c.call(NOTIFY,ITEM,args=(code,))
    check(c.visits==[(SIGNAL,ITEM,code)] and c.writes==[(ITEM+0x454,4,code)]and not c.bad,'notify dispatcher')
    for root in (PURGE,RECLAIM):
        c.allowed=[(ANM,0x1100),(FREES,20)];c.visits.clear();c.writes.clear()
        c.write(ANM,bytes(0x1100));c.v.mem_write(FREES,bytes(20))
        c.write(GROUP,word(POOL_ITEM+0x50c)*2);c.write(POOL_ITEM+0x508,word(GROUP)+word(POOL_ITEM))
        c.write(POOL_ITEM+0x4d8,word(65536)+word(0));c.write(POOL_ITEM+0x600,word(6));c.write(POOL_ITEM+0x644,b'\1')
        if root==PURGE:c.call(PURGE,GROUP)
        else:c.call(RECLAIM,args=(POOL_ITEM,))
        check(c.visits==[(RELEASE,POOL_ITEM)]and not c.bad and c.read(POOL_ITEM+0x644,1)==b'\0','release dispatcher')
def run(seed,n):
    plan,cpus=start();stats=Counter();digests={m:hashlib.sha256()for m in cpus};first={}
    for c in cpus.values():set_up(c,plan)
    for j in range(n):
        t=fixture(seed,j)
        for root in (*DIRECT,0):
            for m,c in cpus.items():
                try:
                    record=act(c,t,j,root)
                    if root==0 and j%5==0:
                        check(act(c,t,j+1000,root)==record,'rollback drift')
                        if m=='R':check(act(c,t,j,root,True)==record,'original callback path')
                        tails(c,t,j)
                except Exception as exc:raise ValueError(f'{m} case {j} entry {root:x}: {exc}')from exc
                if m=='R':
                    ref=record
                    if root==0 and j%5==0:stats['rollback']+=1
                    for row in record[1]:
                        if row[0]=='D3DX':stats[NAMES[row[1]]]+=1
                        elif row[1]==44:stats['matrix_'+str(row[2][1])]+=1
                        elif row[1]==83 and row[2][1]==5:stats['strips']+=1
                elif ref!=record:
                    for i,what in enumerate(('state','calls','stores','entries')):
                        if ref[i]==record[i]:continue
                        index=next((k for k,(x,y)in enumerate(zip(ref[i],record[i]))if x!=y),min(len(ref[i]),len(record[i])))
                        first.setdefault(m+'_'+what,dict(case=j,root=hex(root),at=index,expected=str(ref[i][index:index+1])[:110],actual=str(record[i][index:index+1])[:110]))
                digests[m].update(repr(record).encode())
    coverage={}
    for m,c in cpus.items():
        coverage[m]={}
        for a in (*DIRECT,RELEASE,SIGNAL):
            p=c.addr[a];length=(plan['procedures'][hex(a)]['length'] if hex(a) in plan['procedures'] else plan['anchors'][hex(a)]['body'])if m=='R'else c.img.procs[p][0][1]
            hit={i for x,sz in c.blocks if p<=x<p+length for i in range(x-p,x-p+sz)}
            check(all(0<=i<length for i in hit),'block extent')
            coverage[m][hex(a)]=dict(covered=len(hit),body=length,missing=sorted(set(range(length))-hit))
    return dict(summary=dict(cases=4*n,invocations=sum(c.calls for c in cpus.values()),failures=len(first)),counts=stats,coverage=coverage,
        services={m:dict(c.services)for m,c in cpus.items()},hashes={m:d.hexdigest()for m,d in digests.items()},differences=first,credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
