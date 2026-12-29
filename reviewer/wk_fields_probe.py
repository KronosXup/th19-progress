"""Exercise the submitted field, adapter and allocation entries in their common module.
Models have no access to the reference run. Heap, tagged and virtual boundaries are reported per entry.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_WRITE

CLAMP,PAIR,INDEX=0x412af0,0x412310,0x62b25c
POP,GROW,PUSH,CONFIG,RESERVE,NEW=0x443cc0,0x443d10,0x443d80,0x443da0,0x443dc0,0x4633f2
SINGLE,ARRAY,UNIT,EMPTY,TAG,RELEASE,INIT=0x43a3e0,0x43a410,0x43a440,0x43a640,0x43a660,0x438ec0,0x43a670
SETTERS={0x456d10:(5,1),0x456d20:(6,1),0x458430:(165,1),0x458450:(144,4),0x458470:(140,4)}
DUAL,ONLY=0x458400,0x458490
POOL=(POP,GROW,PUSH,CONFIG,RESERVE)
TAGS=(SINGLE,ARRAY,UNIT,EMPTY)
ROOTS=(*POOL,CLAMP,PAIR,*TAGS,TAG,*SETTERS,DUAL,ONLY)
MODELS={**{h:['bounded arena']for h in (POP,GROW)},**{h:['tagged receiver']for h in TAGS},DUAL:['virtual receivers'],ONLY:['virtual receivers']}
PORT=0x3500000
OBJ=DATA+0x80
VT=DATA+0x340
SRC=DATA+0x400
PAY=DATA+0x540
FREE=DATA+0x700
HEAP=DATA+0x1400
END=DATA+0x4000
MINI=0x680
HEAP0=(HEAP,0,0)
def w32(blob,p,x):put(blob,p-DATA,x)
def rd(blob,p):return get(blob,p-DATA)
def snapshot(buf,state=HEAP0,index=0):
    return bytes(buf),state,index&MASK

def setup(c,plan):
    c.gv=c.addr.get(INDEX);c.arena=c.img.symbols.get('_pool_arena')if c.mode!='R' else None
    for p in (c.gv,c.arena):
        if p:c.v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.exits=set()
    c.alloc_range=None
    if NEW in c.addr and c.mode!='R':
        target=c.addr[NEW]
        ((name,length),)=c.img.procs[target]
        check(name=='pool_allocate' and 0<length<=c.img.code_end-target,'allocation extent')
        c.alloc_range=(target,target+length)
    def watch(v,kind,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.gv and p==c.gv and n==4:
            if kind==UC_MEM_WRITE:c.events.append(('index',value&MASK))
            return
        if c.arena and c.arena<=p and p+n<=c.arena+16:return
        check(DATA<=p and p+n<=DATA+c.length,'escaped memory '+hex(p))
        if kind==UC_MEM_WRITE:c.events.append(('w',p,n,value&((1<<(n*8))-1)))
        else:c.reads.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,watch)
    def assign(p,n,value):
        value=value&((1<<(8*n))-1)
        c.write(p,value.to_bytes(n,'little'))
        c.events.append(('w',p,n,value))
    def endpoint(v,p,sz,name):
        sp=v.reg_read(SP);back=get(c.read(sp,4));obj=v.reg_read(CX)
        check(c.img.code(back),'invalid service return')
        def args(n):return struct.unpack('<'+'I'*n,c.read(sp+4,4*n))
        result=0xbaa8f932
        if name==NEW:
            size,=args(1);c.events.append(('new',size))
            if c.mode!='R':return
            cursor,count,_=c.heap
            check(HEAP<=cursor<cursor+size<=END,'out of test heap')
            c.heap=(cursor+size,count+1,size)
            result=cursor;drop=0
        elif name==RELEASE:
            c.events.append(('release',obj,*args(2)));drop=2
            assign(obj+24,4,0xaded1023)
        elif name==INIT:
            x,t,s,n,k,flag=args(6);drop=6
            if k==0:ptr=('nil',0);dims=()
            elif STACK-65536<=k<STACK:ptr=('auto',k-c.entry);dims=(get(c.read(k,4)),)
            else:
                ptr=('buffer',k)
                check(DATA<=k and k+12<=DATA+c.length,'external dimensions')
                dims=tuple(get(c.read(k+4*z,4)) for z in range(min(3,max(1,n))))
            c.events.append(('init',obj,x,t,s,n,ptr,dims,flag))
            assign(obj+24,4,x);assign(obj+28,4,dims[0]if dims else 0)
            assign(obj+36,2,(t&255)|((s&255)<<8));assign(obj+40,4,n)
        else:
            a,=args(1);drop=1
            check(DATA<=a and a+4<=DATA+c.length,'virtual input')
            c.events.append(('v',name,obj,a))
            assign(obj+4,4,get(c.read(a,4))^((name+1)*0x1983))
        v.reg_write(AX,result);v.reg_write(CX,0x13333371);v.reg_write(DX,0x02993400)
        v.reg_write(SP,sp+4+4*drop);v.reg_write(IP,back)
    for name,p in [(h,c.addr[h])for h in (RELEASE,INIT,NEW)if h in c.addr]+[(slot,PORT+slot*32)for slot in range(6)]:
        c.v.hook_add(UC_HOOK_CODE,endpoint,name,begin=p,end=p);c.exits.add(p)
    def enter(v,p,n,_):c.entry=v.reg_read(SP)
    for h in TAGS:
        if h in c.addr:c.v.hook_add(UC_HOOK_CODE,enter,begin=c.addr[h],end=c.addr[h])

def restore(c,s):
    buf,heap,index=s
    c.length=len(buf);c.write(DATA,buf);c.heap=heap
    if c.arena:
        ptr,calls,last=heap
        c.v.mem_write(c.arena,struct.pack('<4I',ptr,END,calls,last))
    if c.gv:c.v.mem_write(c.gv,word(index))
    c.index=index
def save_slot(c):
    heap=c.heap
    if c.arena:
        cursor,top,calls,last=struct.unpack('<4I',c.read(c.arena,16))
        check(top==END,'arena limit');heap=(cursor,calls,last)
    ix=get(c.read(c.gv,4))if c.gv else c.index
    return snapshot(c.read(DATA,c.length),heap,ix)
def run(c,h,args,j):
    c.events=[];c.reads=[]
    r=c.call(h,OBJ,edx=~j&MASK,args=args,clobber=j)
    if h==PAIR:r&=255
    elif h not in (POP,CLAMP,DUAL,ONLY) and h not in SETTERS:r=None
    return save_slot(c),r,tuple(c.events)
def specification(s,h,args):
    raw,(cursor,calls,last),ix=s
    buf=bytearray(raw);ev=[];ret=None
    def set_at(p,val,n=4):
        val=val&((1<<(8*n))-1)
        check(DATA<=p and p+n<=DATA+len(buf),'bad model offset')
        buf[p-DATA:p-DATA+n]=val.to_bytes(n,'little')
        ev.append(('w',p,n,val))
    def grow(count):
        nonlocal cursor,calls,last
        size=rd(buf,OBJ+4);stride=size+8
        last=4+count*stride;chunk=cursor;cursor+=last;calls+=1
        check(count>=1 and cursor<=END,'bad fixture')
        ev.append(('new',last))
        nodes=[chunk+4+i*stride for i in range(count)]
        set_at(chunk,rd(buf,OBJ+16));set_at(OBJ+16,chunk);set_at(OBJ,nodes[0])
        set_at(nodes[0],nodes[0]+size*8)
        for before,after in zip(nodes,nodes[1:]):
            set_at(before,after);set_at(before+4,OBJ)
        set_at(nodes[-1]+4,OBJ);set_at(nodes[-1],0)
    if h==CLAMP:
        ix=ret=min(9,max(0,signed(ix)));ev.append(('index',ix))
    elif h==PAIR:ret=int(rd(buf,OBJ+404)==2 and rd(buf,OBJ+408)==3)
    elif h==CONFIG:
        for pos,x in enumerate(args):set_at(OBJ+4*(pos+1),x)
    elif h==RESERVE:set_at(OBJ+12,args[0])
    elif h==PUSH:
        node=args[0]-8;set_at(node,rd(buf,OBJ));set_at(OBJ,node)
    elif h==GROW:grow(args[0])
    elif h==POP:
        qty=rd(buf,OBJ+8)
        if not rd(buf,OBJ):grow(qty)
        head=rd(buf,OBJ);ret=head+8
        set_at(OBJ,rd(buf,head))
        if not rd(buf,OBJ):
            reserve=rd(buf,OBJ+12)
            inc=min(reserve or qty,qty)
            grow(inc);set_at(OBJ+8,qty+inc);set_at(head,rd(buf,OBJ))
    elif h in SETTERS:
        off,n=SETTERS[h];set_at(OBJ+off,args[0],n);ret=OBJ
    elif h in (DUAL,ONLY):
        ret=OBJ
        for i,off,d in ([(0,16,8),(1,48,40)]if h==DUAL else [(2,88,0)]):
            p=args[0]+d
            ev.append(('v',i,OBJ+off,p));set_at(OBJ+off+4,rd(buf,p)^((i+1)*0x1983))
    elif h==TAG:set_at(OBJ+36,args[0],1)
    elif h in TAGS:
        if h!=EMPTY:
            ev.append(('release',OBJ,0,0));set_at(OBJ+24,0xaded1023)
            x,t,a=args[:3];f=args[-1]
        if h==SINGLE:n=1;ptr=('auto',16);dims=(args[3],)
        elif h==ARRAY:
            n=args[3];ptr=('buffer',args[4]);dims=tuple(rd(buf,args[4]+4*i)for i in range(max(1,n)))
        elif h==UNIT:n=0;ptr=('auto',-8);dims=(1,)
        else:x,t,a,f,n=0,42,0,0,0;ptr=('nil',0);dims=()
        ev.append(('init',OBJ,x,t,a,n,ptr,dims,f))
        set_at(OBJ+24,x);set_at(OBJ+28,dims[0]if dims else 0)
        set_at(OBJ+36,(t&255)|((a&255)<<8),2);set_at(OBJ+40,n)
    else:raise ValueError(hex(h))
    return snapshot(buf,(cursor,calls,last),ix),ret,tuple(ev)

def fixture(r,h,j,stats):
    b=bytearray(r.randbytes(END-DATA if h in POOL else MINI))
    state=(HEAP+4*(j%4),j%9,j&255)
    def choice():return (0,1,0x80,255,256,0xffffffff,0xdeadbeef,r.getrandbits(32))[j%8]
    ix=0;arg=()
    if h in POOL:
        size=(1,3,4,8,32,48,72,256)[(j//3)%8]
        count=1+(j//5)%6
        reserve=(0,1,count-1,count,count+1,0xffffffff)[(j//30)%6]
        qty=j%5;nodes=[FREE+0x180*i for i in range(qty)]
        for node,link in zip(nodes,nodes[1:]+[0]):
            w32(b,node,link);w32(b,node+4,OBJ)
        for off,y in enumerate([nodes[0] if nodes else 0,size,count,reserve,0 if j&1 else HEAP-80]):w32(b,OBJ+off*4,y)
        if h==GROW:
            arg=(1+j%11,);stats['one' if j%11==0 else 'chain']+=1
        if h==POP:
            stats['empty' if not nodes else 'last'if len(nodes)==1 else 'many']+=1
            if qty==1:stats['limited'if 0<reserve<count else 'normal']+=1
        if h==PUSH:
            arg=(HEAP-504,);w32(b,arg[0]-4,OBJ);stats['recycle']+=1
        if h==RESERVE:arg=(choice(),)
        if h==CONFIG:arg=(choice(),r.getrandbits(32),r.getrandbits(32))
    elif h in (CLAMP,PAIR):
        z=(-2147483648,-2,-1,0,1,2,3,8,9,10,2147483647)
        ix=z[j%len(z)]if j<121 else r.getrandbits(32)
        right=z[j//len(z)]if j<121 else r.getrandbits(32)
        w32(b,OBJ+404,ix);w32(b,OBJ+408,right)
        if h==PAIR:stats['both'if ix==2 and right==3 else 'right' if ix==2 else 'short']+=1
        else:stats['negative'if signed(ix)<0 else 'high' if ix>9 else 'inside']+=1
    elif h in SETTERS:arg=(choice(),)
    elif h in (DUAL,ONLY):
        for k,delta in enumerate((16,48,88)):
            table=VT+16*k
            w32(b,OBJ+delta,table);w32(b,table,PORT+32*(k+3));w32(b,table+4,PORT+32*k)
        arg=(SRC+4*(j%13),);stats['receivers']+=2 if h==DUAL else 1
    else:
        a=PAY if j%7 else 0
        t=(r.getrandbits(24)<<8)|(0,42,69,127,255)[j%5];k=r.getrandbits(32);f=choice()
        n=j%4
        if h==SINGLE:arg=(a,t,k,r.getrandbits(32),f);stats['stack_arg']+=1
        elif h==ARRAY:arg=(a,t,k,n,SRC+j%13,f);stats['rank'+str(n)]+=1
        elif h==UNIT:arg=(a,t,k,f);stats['local']+=1
        elif h==TAG:arg=(t,)
    return snapshot(b,state,ix),arg

def visit(c,h,plan):
    def length(entry):
        if c.mode=='R':return plan['procedures'][hex(entry)]['length']
        ((name,size),)=c.img.procs[c.addr[entry]]
        check(name.endswith('f_%06x'%entry),'wrong PDB entry')
        return size
    p=c.addr[h];n=length(h)
    selected=set()
    for q,l in c.blocks:
        if p<=q<p+n:selected.add((q,l));continue
        if q in c.exits:continue
        if h==POP and c.addr[GROW]<=q<c.addr[GROW]+length(GROW):continue
        if h in (POP,GROW) and c.alloc_range and c.alloc_range[0]<=q<c.alloc_range[1]:continue
        raise ValueError('escaped dependency '+str((hex(h),hex(q),l)))
    c.blocks=selected
    return c.seen(h,n)
def evidence(x):
    (b,a,i),y,e=x
    return b+repr((a,i,y,e)).encode()
def direct(seed,count,selection=ROOTS):
    plan,cs=start()
    for c in cs.values():setup(c,plan)
    obs={};bad={}
    for h in selection:
        a=hex(h)
        if a not in plan['procedures']:continue
        rng=keyed(seed,'inspection/'+a)
        stats=collections.Counter();flags=collections.Counter()
        hashes={m:hashlib.sha256()for m in cs};want=hashlib.sha256()
        reads={m:hashlib.sha256()for m in cs}
        for j in range(count):
            s,args=fixture(rng,h,j,stats)
            exp=specification(s,h,args);want.update(evidence(exp))
            views={}
            for m,c in cs.items():
                restore(c,s);z=run(c,h,args,j)
                views[m]=z;hashes[m].update(evidence(z))
                reads[m].update(repr(c.reads).encode())
                mismatch_read=False
                if h==PAIR:
                    traffic=[(OBJ+404,4)]+([(OBJ+408,4)]if rd(s[0],OBJ+404)==2 else [])
                    mismatch_read=c.reads!=traffic
                if m=='R':
                    check(exp==z and not mismatch_read,'reference disagreement '+str((a,j,exp[1:],z[1:],mismatch(exp[0][0],z[0][0]))))
                    observed=c.reads
                if z!=exp or mismatch_read or observed!=c.reads:
                    flags[m]+=1
                    d=bad.setdefault(a,{}).setdefault(m,dict(n=0,identical_final=0,first=dict(case=j,offset=mismatch(exp[0][0],z[0][0]),
                         calls_expected=exp[2][:8],calls_seen=z[2][:8],returns=[exp[1],z[1]],read_order=c.reads==observed)))
                    d['n']+=1;d['identical_final']+=exp[:2]==z[:2]
            stats['calls']+=1
        blocks={m:visit(c,h,plan)for m,c in cs.items()}
        obs[a]=dict(cases=count,hashes={m:t.hexdigest() for m,t in hashes.items()},expected=want.hexdigest(),
             models=MODELS.get(h,[]),blocks=blocks,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'],
             failures=flags,paths=stats,reads={m:t.hexdigest()for m,t in reads.items()})
    return dict(observations=obs,differences=bad,summary=dict(cases=count*len(obs),roots=len(obs),invocations=sum(c.calls for c in cs.values()),failures=len(bad)))

def history(seed,count):
    plan,cs=start()
    for c in cs.values():setup(c,plan)
    totals=collections.Counter()
    proof={m:hashlib.sha256()for m in cs};truth=hashlib.sha256();rng=keyed(seed,'pool/history')
    for j in range(count):
        s,_=fixture(rng,POP,j*5,collections.Counter())
        payload=(2,4,9,15,19,24,64)[j%7]
        qty=1+j%4
        prefix=[(CONFIG,(payload,qty,0)),(RESERVE,(1+j%5,)),(POP,())]
        def suffix(release):return [(PUSH,(release,)),(POP,()),(GROW,(2+j%3,)),(POP,()),(RESERVE,(0,)),(POP,())]
        def simulate(buf,steps):
            tape=[]
            for h,args in steps:
                z=specification(buf,h,args);buf=z[0];tape.append(z)
            return tape
        start_path=simulate(s,prefix)
        checkpoint,pointer,_=start_path[-1]
        main=suffix(pointer)
        correct=simulate(checkpoint,main)
        predicted=[(GROW,(6,)),(POP,()),(POP,())]
        wrong=simulate(checkpoint,predicted)
        for z in start_path+correct+wrong+correct:truth.update(evidence(z))
        check(rd(wrong[-1][0][0],OBJ)!=rd(checkpoint[0],OBJ) and wrong[-1][0][1][0]!=checkpoint[1][0],'prediction not distinct')
        for m,c in cs.items():
            def advance(ops,record):
                observed=[]
                for op,ref in zip(ops,record,strict=True):
                    z=run(c,*op,j)
                    check(z==ref,'state disagreement '+str((m,j,hex(op[0]),mismatch(z[0][0],ref[0][0]))))
                    observed.append(z);proof[m].update(evidence(z))
                return observed
            restore(c,s)
            own,release,_=advance(prefix,start_path)[-1]
            ops=suffix(release)
            direct_run=advance(ops,correct)
            restore(c,own);future=advance(predicted,wrong)[-1][0]
            restore(c,own);replayed=advance(ops,correct)
            check(direct_run==replayed,'rollback')
            totals['corrected']+=1
            old,meta,idx=own
            restore(c,snapshot(paint(old,OBJ-DATA,rd(future[0],OBJ)),meta,idx))
            no_head=run(c,*ops[0],j)
            check(no_head[2]!=direct_run[0][2] and no_head[0]!=direct_run[0][0],'head omission missed')
            totals['omitted_head']+=1
            restore(c,snapshot(old,(future[1][0],*meta[1:]),idx))
            no_cursor=[run(c,*op,j)for op in ops[:3]]
            check(no_cursor[2][2]!=direct_run[2][2] and no_cursor[2][0]!=direct_run[2][0],'cursor omission missed')
            totals['omitted_cursor']+=1
    return dict(history=totals,hashes={m:v.hexdigest()for m,v in proof.items()},expected=truth.hexdigest(),differences={},
                summary=dict(cases=count,windows=count,invocations=sum(c.calls for c in cs.values()),roots=5,failures=0),
                scope='Pool controls, growth and recycling in a bounded heap, no general allocator.',additional_credit=0)
if __name__=='__main__':
    print(json.dumps({'direct':direct,'history':history}[sys.argv[3]](sys.argv[1],int(sys.argv[2]))))
