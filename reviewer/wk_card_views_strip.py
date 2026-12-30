"""Animate numeric card icons and real children. Script 6 reaches command 500
on the second tick, so the parent is already attached when child 7 is allocated."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *

STRIP=0x4dcf60
POSE=0x4c1c20
CHILD=0x4caed0
NOTIFY=0x407b30
SIGNAL=0x4cb830
WATCH=DATA+0x10000
OWNER_BYTES=0x6800
TEMPL=DATA+0x18000
TABLE=DATA+0x1d000
TRACKS=0x1800
RECORDS=0x2800
ENTRIES=0x3000
SLOT_COUNT=43
MEM=mark(SLOT_COUNT)
GUARDS=('OS thread and lock',)
def setup_case(c):
    setup(c)
    c.v.mem_map(POOL+0x6000,((MEM+4095)&~4095)-0x6000,UC_PROT_READ|UC_PROT_WRITE)
    c.regions[0]=(POOL,MEM)
    c.v.mem_protect(c.addr[PAUSE]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(WATCH,OWNER_BYTES),(TEMPL,8*WIDTH),(c.addr[PAUSE],4)])
    c.write(TABLE+18*4,word(c.addr[NOTIFY]))
    if c.mode=='R':
        check(all(get(c.read(0x5a739c+0x60*k+18*4,4))==NOTIFY for k in range(41)),'changed card icon slots')
    check(sha(c.read(c.addr[NOTIFY],16))==load('plan')['anchors'][hex(NOTIFY)]['required_digest'],'unbound notification callback')
    c.flow=[]
    def record(v,p,n,key):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if key==CREATE:
            out,file,script,point,angle,layer,opts,direct=struct.unpack('<8I',c.read(sp+4,32))
            check(STACK-65536<=point<=STACK-12,'unexpected point location')
            c.flow.append(('create',cx,script,*struct.unpack('<3I',c.read(point,12)),angle,layer,opts,direct))
        if key==CHILD:c.flow.append(('child',cx,*struct.unpack('<2I',c.read(sp+4,8))))
        if key==POSE:c.flow.append(('pose',cx,*struct.unpack('<2I',c.read(sp+4,8))))
        if key==NOTIFY:c.flow.append(('notify',cx,get(c.read(sp+4,4))))
        if key==SIGNAL:c.flow.append(('signal',*struct.unpack('<2I',c.read(sp+4,8))))
    for key in (CREATE,CHILD,POSE,NOTIFY,SIGNAL):
        p=c.addr[key];c.v.hook_add(UC_HOOK_CODE,record,key,begin=p,end=p)
    h=hex(STRIP);p=c.addr[STRIP]
    c.n=load('plan')['procedures'][h]['length'] if c.mode=='R'else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)

def fixture(seed,j):
    state,gl,params,ret,info=seed_state(seed,j,CREATE)
    r=keyed(seed,'strip/'+str(j));q=list(state)
    count=(0,1,2,3,5,7,12,16)[j%8];present=j%9!=0
    silent=(j//2)%2
    side=(j//3)%2
    ob=bytearray(state[0]);table=bytearray(state[1]);bank=bytearray(state[3]);owner=bytearray(r.randbytes(OWNER_BYTES))
    initial=ob[mark(4):mark(5)];ob.extend(initial*(SLOT_COUNT-N))
    free=[4,*range(6,SLOT_COUNT)]
    put(table,4,ptr(free[0])+0x634);put(table,16,ptr(free[-1])+0x634)
    for k,slotno in enumerate(free):
        p=mark(slotno);prior=ptr(free[k-1])+0x634 if k else FREES
        following=ptr(free[k+1])+0x634 if k+1<len(free)else 0
        struct.pack_into('<4I',ob,p+0x634,ptr(slotno),following,prior,FREES)
        ob[p+0x644]=0;put(ob,p+0x648,slotno);put(ob,p+0x56c,0)
    for k in (0,1,5):put(ob,mark(k)+0x578,0);put(ob,mark(k)+0x540,0)
    for par,k in ((5,0),(0,1)):
        put(ob,mark(par)+0x540,ptr(k)+0x54c)
        struct.pack_into('<4I',ob,mark(k)+0x54c,ptr(k),0,ptr(par)+0x53c,0)
    put(owner,0x14,ORIGIN);put(owner,0x2c,count);put(owner,0x1000,side)
    for k in range(256):put(owner,0x2a0+4*k,(0,0x87650005,0x87660005)[(j+k)%3])
    data=bytearray(6*WIDTH)
    start=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    for script in (6,7):
        b=bytearray(bank[start:start+WIDTH])
        put(b,0x28,script);put(b,0x2c,0)
        struct.pack_into('<h',b,0x45c,script)
        put(b,0x4bc,0);put(b,0x56c,0);put(b,0x604,0);put(b,0x5f8,0)
        b[0x4c0]=0
        data.extend(b)
    put(bank,0x210,TEMPL)
    put(bank,0x20c,64 if j%11 else 0);put(bank,0x220,WATCH+ENTRIES)
    main=Script();main.emit(500,1,0,7);main.emit(2,1)
    child=Script();child.emit(2)
    for kind,tape,where in ((6,main.finish(),CODE),(7,child.finish(),CODE+0x100)):
        put(bank,SCRIPTS-ORIGIN+4*kind,where)
        bank[where-ORIGIN:where-ORIGIN+len(tape)]=tape
    for i in range(64):
        for offset in [28,32,56,60,64,68,72,76,80,84]:
            put(owner,ENTRIES+88*i+offset,fbits(r.uniform(.25,300.)))
    put(owner,0x20,WATCH+TRACKS+12 if count else 0)
    for i in range(count):
        p=TRACKS+128*i
        put(owner,p,TABLE);put(owner,p+0x4c,WATCH+RECORDS+32*i)
        put(owner,p+0x54,8 if (i+j)%3 else 0)
        put(owner,RECORDS+32*i+24,r.randrange(64))
        struct.pack_into('<4I',owner,p+12,WATCH+p,WATCH+p+140 if i+1<count else 0,WATCH+p-116 if i else WATCH+0x1c,WATCH+0x1c)
    q[0]=bytes(ob);q[1]=bytes(table);q[3]=bytes(bank);q[6]=word(fbits(1.))
    q.extend([bytes(owner),bytes(data),word(WATCH+0x6000 if present else 0)])
    return tuple(q),gl,silent,free

def expected(before,silent,free):
    owner=bytearray(before[9]);count=get(owner,0x2c);enabled=get(before[11])!=0
    owner[0x2a0:0x6a0]=bytes(0x400)
    step=single(fbits(56./(count+1)))
    x=648. if get(owner,0x1000)else 24.
    calls=[];serial=get(before[2]);active=0
    flow=Counter()
    def next_token(i):
        nonlocal serial
        serial=((serial+1)&65535)or 1
        return (serial<<16)|i
    for i in range(count if enabled else 0):
        p=TRACKS+128*i;x=single(fbits(x+step))
        token=next_token(free[2*i]);next_token(free[2*i+1])
        put(owner,0x2a0+4*i,token)
        calls.append(('create',ORIGIN,6,fbits(x),0,0,0,MASK,4,0))
        calls.append(('child',WATCH+0x2a0+4*i,7,0))
        calls.append(('pose',ORIGIN,ptr(free[2*i+1]),get(owner,RECORDS+32*i+24)))
        calls.append(('notify',WATCH+p,token))
        if not silent:calls.append(('signal',token,4))
        if get(owner,p+0x54)&8:
            put(owner,0x6a0+4*active,get(owner,0x2a0))
            put(owner,0xaa0+4*active,WATCH+p);active+=1
    allocated=count if enabled else 0
    flow['absent'if not enabled else 'populated' if count else 'empty']+=1
    flow['silent'if silent else 'signaled']+=1
    flow['right'if get(owner,0x1000)else'left']+=1
    flow['icons']+=allocated;flow['active_icons']+=active
    return bytes(owner),calls,serial,allocated,flow

def run(c,case,j):
    before,gl,silent,free=case
    start_frame(c,before,gl)
    c.flow.clear()
    result=perform(c,dict(addr=STRIP,ecx=WATCH,args=(silent,),limit=2000000,clobber=j),None)
    check(c.read(TABLE+18*4,4)==word(c.addr[NOTIFY]),'notification target changed')
    return result,tuple(c.flow)
def direct(seed,n):
    plan,cpu=start();h=hex(STRIP)
    for c in cpu.values():setup_case(c)
    hashes={m:hashlib.sha256()for m in cpu};stats=Counter();bad=0;diffs={}
    for j in range(n):
        case=fixture(seed,j);before,gl,silent,free=case
        owner,calls,serial,allocated,paths=expected(before,silent,free)
        for m,c in cpu.items():
            try:result,flow=run(c,case,j)
            except Exception as exc:raise ValueError((m,j,str(exc),c.flow[-5:],c.callsites[-8:]))from exc
            if m=='R':
                check(result[0][9]==owner and tuple(calls)==flow,'strip case '+str((j,mismatch(owner,result[0][9]),calls[:5],flow[:5])))
                check(get(result[0][2])==serial and get(result[0][1],4)==ptr(free[2*allocated])+0x634,'wrong free or epoch')
                check(all(get(result[0][0],mark(i)+0x578)==1 for i in (0,1,5)),'retirement missed')
                events=Counter(k[0]for k in result[1]);stats.update(paths)
                check(events['create']==allocated and events['template']==2*allocated and events['run']==3*allocated,'child script not executed')
                stats['vm_ticks']+=events['run'];stats['take']+=events['take']
                ref=result,flow
            if (result,flow)!=ref:
                bad+=1
                d=diffs.setdefault(h,{}).setdefault(m,dict(case=j,n=0,first=reason(ref[0],result),expected_calls=ref[1][:5],seen_calls=flow[:5]))
                d['n']+=1
            hashes[m].update(trace_hash(result)+repr(flow).encode())
    dig={m:x.hexdigest()for m,x in hashes.items()};blocks={m:c.seen(STRIP,c.n)for m,c in cpu.items()}
    obs=dict(cases=n,failures=bad,paths=stats,models=list(GUARDS),blocks=blocks,expected=dig['R'],hashes=dig,
             same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=bad),observations={h:obs},differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
