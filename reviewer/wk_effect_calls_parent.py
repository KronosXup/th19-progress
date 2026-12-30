"""Actual retail 4fecc0 instruction paths vs C++ command clients after operand evaluation.
No change to game returns. Use the existing OS, lock, and private heap test environment.
Only the four named paths are exercised. This does not give the parent any byte credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_deck_queue_probe import *
PARENT=0x4fecc0
CUSTOM=0x40a490
ROUTES={307:PLACED,308:FLAT,314:CUSTOM,338:PLACED}
ACTOR=DATA+0x50000
TEAM=ACTOR+0x6000
MANAGER=ACTOR+0x7000
CONTEXT=ACTOR+0xd000
FRAME=ACTOR+0xe800
ARCHIVE=ACTOR+0x11000
ENTRY=ACTOR+0x11500
STREAM=ACTOR+0x11800
POINT=ACTOR+0x48
ARENA=0x12000

def attach(c):
    prepare(c,HANDLE)
    if c.mode=='R':c.addr[PARENT]=PARENT
    else:c.addr[PARENT],=[p for k,p in c.img.symbols.items()if k.startswith('?register_effect@CreditQueue@')]
    c.args=[];c.taken=[];c.slot=[]
    def hit(v,p,n,root):
        if root==CREATE:
            args=struct.unpack('<8I',c.read(v.reg_read(SP)+4,32))
            pos=args[3];where=c.read(pos,12)if pos else b''
            c.args.append((v.reg_read(CX),args[2],where,*args[4:]))
        elif root==HANDLE:c.slot.append(v.reg_read(AX))
        else:c.taken.append(root)
    for target in (CUSTOM,FLAT,PLACED,CREATE,RESERVE,HANDLE):
        p=c.addr[target]+(37 if target==HANDLE else 0)
        c.v.hook_add(UC_HOOK_CODE,hit,target,begin=p,end=p)
def scene(seed,j):
    op=list(ROUTES)[j%4];r=keyed(seed,'command-registry/'+str(j))
    state,gl,k=generate(seed,j);buffer=bytearray(r.randbytes(ARENA));ring=bytearray(state[9])
    cursor=1023 if j%3==0 else j%1024
    put(ring,32,cursor);ring[LIVE:LIVE+4096]=bytes(4096)
    # Leave occasional stale slots so the verified lookup is also exercised.
    if j%5==0:put(ring,LIVE+4*((cursor+1)%1024),STALE)
    state=tuple((*state[:9],bytes(ring),*state[10:]))
    choice=2+j%27;script=k['chosen']
    for addr,val in [(ACTOR+0x55c8,CONTEXT),(ACTOR+0x563c,TEAM),(TEAM+8,MANAGER),(TEAM+40,QUEUE_BASE),
        (MANAGER+0x4ad0+4*choice,ORIGIN),(CONTEXT+12,FRAME),(CONTEXT+0x1218,ARCHIVE),
        (ARCHIVE+0x20c,ENTRY),(ENTRY+4,STREAM),(FRAME+4,0),(FRAME+8,0),(FRAME+0x1018,CONTEXT),
        (FRAME+0x100c,0x180),(FRAME+0x1010,0x40)]:put(buffer,addr-ACTOR,val)
    w=[single(fbits(r.uniform(-34,76)))for _ in range(3)]
    struct.pack_into('<fff',buffer,POINT-ACTOR,*w)
    dx,dy,ang=[fbits(r.uniform(-2,2))for _ in range(3)]
    # Each other group supplies bank and script through the real local operand stack.
    mask=0
    for i,raw in enumerate((choice,script,dx,dy,ang)):
        if (j//4)%2:
            off=16+4*i;put(buffer,FRAME-ACTOR+12+0x40+off,raw)
            raw=off if i<2 else fbits(float(off))
            mask|=1<<i
        put(buffer,STREAM-ACTOR+32+4*i,raw)
    struct.pack_into('<IHHH',buffer,STREAM-ACTOR+16,0,op,40,mask)
    pos=b''if op==308 else struct.pack('<fff',w[0]+single(dx),w[1]+single(dy),w[2])if op==338 else struct.pack('<fff',*w)
    expected=(ORIGIN,script,pos,ang if op==338 else 0,MASK,0 if op==314 else 2,0)
    return state,gl,k,bytes(buffer),(ORIGIN,op,script,POINT,dx,dy,ang),expected,cursor
def apply(c,scene,j):
    x,g,k,b,argv,expected,cursor=scene
    load_case(c,x,g,k);c.write(ACTOR,b);c.args.clear();c.taken.clear();c.slot.clear();c.created.clear();c.reserve.clear()
    op=argv[1];adapter=ROUTES[op]
    ret=c.call(PARENT,ACTOR if c.mode=='R'else QUEUE_BASE,args=()if c.mode=='R'else argv,clobber=j,limit=480000)
    check(not c.bad and not c.held and c.read(ACTOR,ARENA)==b and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'state escaped')
    check(c.taken==[adapter,RESERVE]and c.args==[expected],('wrong client path',op,c.mode,c.taken,c.args,expected))
    index=(cursor+(1 if j%5==0 else 0))%1024
    check(ret==(0 if c.mode=='R'else 0x80000000|index)and c.slot==[0x80000000|index],'registration result')
    now=tuple(c.read(p,n)for p,n in c.compare)
    issued=((((k['generation']+1)&0xffff)or 1)<<16)|4
    check(get(now[0],mark(4)+0x4d8)==issued and get(now[9],LIVE+4*index)==issued,'handle publication')
    check(get(now[9],32)==(index+1)%1024 and get(now[1],4)==get(x[0],mark(4)+0x638),'ring and free slots')
    calls=[]
    for v in c.callsites:
        if v[0]=='create':
            # The two stack temporaries have distinct addresses. At entry observe all three components by value.
            if op==338:check(STACK-65536<=v[3]<=STACK-12,'offset storage')
            else:check(v[3]==(0 if op==308 else POINT),'world position')
            v=v[:3]+(c.args[0][2],)+v[4:]
        calls.append(v)
    return sha(b''.join(now)+repr((calls,c.args,c.slot,c.taken)).encode())
def run(seed,n):
    plan,cpu=start();hist=Counter();hashes={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():attach(c)
    for j in range(n):
        before=scene(seed,j);pred=scene(seed,j+1)
        for m,c in cpu.items():
            direct=apply(c,before,j);wrong=apply(c,pred,j+1);again=apply(c,before,j)
            check(again==direct and wrong!=direct,'reset mismatch')
            hashes[m].update((direct+wrong+again).encode())
            hist['op_'+str(before[4][1])]+=1;hist['restored']+=1
            hist['local'if(j//4)%2 else 'literal']+=1
    dig={m:x.hexdigest()for m,x in hashes.items()}
    check(len(set(dig.values()))==1,'command trace mismatch')
    return dict(summary=dict(roots=4,windows=n,cases=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=hist,expected=dig['R'],hashes=dig,
        differences={},additional_credit=0,scope='Retail full dispatcher vs C++ post-operand command calls. Real create, reserve, lookup and initialized numeric programs. Thread and synchronization supplied.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
