"""The original 19 role factories consume each compiled controller's actual request.
This supplement measures compatibility at that boundary. It does not attribute any retail
factory or constructor code to the independently compiled implementation."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_aura_probe import *
GUARD,ENTER,LEAVE,RESERVE,PMR,CLEAR,RESET,BIND=0x62ad48,0x46230c,0x46231d,0x47a4d0,0x4d6b50,0x465370,0x4111e0,0x4177d0
SIDES=0x5d1a60
def connect(c,retail):
    spawn.setup(c);v=c.v
    c.regions.extend([(OWNER,0xd0),(TASKS,0x80),(SIDE,60),(SELECT,0x30),(ROLE-16,0x420),(GUARD,48)])
    c.ticket=None
    if c.mode!='R':
        base=retail.base;end=0x5d2000
        check(retail.code_end<end<=c.img.base and not c.img.base<=GUARD<c.img.base+len(c.img.data),'image conflict')
        v.mem_map(base,end-base,UC_PROT_READ);v.mem_write(base,retail.read(base,end-base))
        v.mem_protect(retail.code_start,(retail.code_end-retail.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        v.mem_map(GUARD&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        v.mem_map(spawn.OS_BOUNDARY,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os(vm,p,n,k):
            sp=vm.reg_read(SP);ret=rd(c,sp);pop=0;value=41
            if k!=spawn.OS_NAMES[0]:
                check(rd(c,sp+4)==GUARD+8,'unknown native lock')
                if k.startswith('Acquire'):
                    check(GUARD not in c.held,'recursive');c.held.add(GUARD)
                else:c.held.remove(GUARD)
                value=0;pop=4
            vm.reg_write(AX,value);vm.reg_write(SP,sp+4+pop);vm.reg_write(IP,ret)
            c.os[k]+=1
        for i,k in enumerate(spawn.OS_NAMES):
            slot,=[a for a,val in retail.imports.items()if val==('kernel32.dll',k)]
            target=spawn.OS_BOUNDARY+i*16
            v.mem_write(slot,word(target));v.hook_add(UC_HOOK_CODE,os,k,begin=target,end=target)
        c.ticket=c.img.symbols['_aura_host'];protect(c,c.ticket,44)
        def enter(vm,p,n,i):
            sp=vm.reg_read(SP);ret=rd(c,sp);start=c.addr[INIT]
            check(start<=ret<start+c.img.procs[start][0][1]and rd(c,SELECT+12)==i,'wrong caller or selection')
            c.redirects+=1;vm.reg_write(IP,FACTORIES[i])
        for i,k in enumerate(FACTORIES):
            p=c.addr[k];v.hook_add(UC_HOOK_CODE,enter,i,begin=p,end=p)
        def lock(vm,p,n,k):
            check(rd(c,vm.reg_read(SP)+4)==GUARD,'incorrect allocator lock')
            c.callsites.append(('enter'if k==ENTER else 'leave',2))
        for k in (ENTER,LEAVE):v.hook_add(UC_HOOK_CODE,lock,k,begin=k,end=k)
    else:protect(c,GUARD,48)
    c.mutex[GUARD]=2
    for i,k in enumerate(FACTORIES):
        check(rd(c,c.addr[TABLE]+4*i)==c.addr[k] and retail.ptr(TABLE+4*i)==k,'factory table')
    def visit(vm,p,n,h):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        def arg(k=0):return rd(c,sp+4+k*4)
        def back(value):
            vm.reg_write(AX,value);vm.reg_write(SP,sp+4);vm.reg_write(IP,rd(c,sp))
        if h in FACTORIES:
            i=FACTORIES.index(h);check(rd(c,SELECT+12)==i,'wrong original entry')
            c.steps.append(('factory',i,arg()))
        if h==PMR:
            check(rd(c,cx)==0x5a7220 and arg(1)==4,'resource')
            c.steps.append(('pmr',arg(),arg(1)))
        if h==RESERVE:
            check(not c.width and 0<arg()<=1024 and c.read(GUARD+40,8)==word(41)+word(1),'allocation')
            c.width=arg();c.steps.append(('heap',arg()));back(ROLE)
        if h==CLEAR:
            check(arg()==ROLE and arg(1)==0 and arg(2)==c.width,'full zeroing')
            c.steps.append(('fill',arg(2)))
        if h==RESET:
            check(ROLE<=cx<=ROLE+c.width-72,'motion location');c.steps.append(('motion',cx-ROLE))
        if h==BIND:
            check(cx==ROLE and rd(c,cx)+4 in retail.reloc and retail.ptr(rd(c,cx)+4)==BIND and arg()==c.side,'live virtual bind')
            c.steps.append(('bind',cx,arg(),rd(c,cx)))
        if h==REFRESH:
            check(cx==OWNER and rd(c,OWNER+0x8c)==ROLE,'owner after factory')
            c.steps.append(('refresh',rd(c,OWNER+0xb8)))
            if c.mode=='R':back(0)
        if h==EVT:c.steps.append(('signal',arg(),arg(1)))
        if h==LOG:raise AssertionError('unexpected selection failure')
    for k in (*FACTORIES,PMR,CLEAR,RESERVE,RESET,BIND,REFRESH,EVT,LOG):
        p=c.addr[k] if k in (REFRESH,EVT,LOG)else k
        v.hook_add(UC_HOOK_CODE,visit,k,begin=p,end=p)
    def writes(vm,kind,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        val&=(1<<(8*n))-1
        if c.ticket and c.ticket<=p and p+n<=c.ticket+44:
            check(16<=p-c.ticket<32,'unexpected host call')
            return
        for h,width in ((spawn.CREATION,48),(spawn.LOCK,48),(spawn.SPEED,4),(spawn.RNG3,24),(spawn.RNG4,24)):
            if c.addr[h]<=p<c.addr[h]+width:p+=h-c.addr[h];break
        c.writes.append((p,n,val))
    v.hook_add(UC_HOOK_MEM_WRITE,writes)
def run(c,seed,i,side):
    j=2*i+side
    base,gl,extra,k=initial_fixture(seed,j)
    extras=list(extra[:4]);extras[3]=paint(extras[3],12,i)
    sentinel=keyed(seed,'guard'+str(j)).randbytes(0x420)
    spawn.start_frame(c,base+extras+[sentinel,spawn.LOCK_INIT],gl)
    c.steps=[];c.side=side;c.width=0;c.redirects=0;c.os.clear();c.writes=[]
    if c.ticket:
        c.regions.append((c.ticket,44));c.v.mem_write(c.ticket,bytes(44))
    try:rows,ev,_=spawn.perform(c,dict(addr=INIT,ecx=OWNER,clobber=j,limit=660000),None)
    finally:
        if c.ticket:c.regions.pop()
    issued=rd(c,OWNER+0xb8)
    if c.ticket:
        check(rows[-1]==bytes(16)+word(OWNER)+word(ROLE)+word(issued)+word(1)+bytes(12)and c.redirects==1,'compiled host')
        rows=rows[:-1]
    b=rows[13]
    check(c.read(GUARD,48)==spawn.LOCK_INIT and b[:16]==sentinel[:16]and b[16+c.width:]==sentinel[16+c.width:],'storage guards')
    check(rd(c,ROLE+0x64)==side and rd(c,ROLE+0x68)==SIDES+60*side and rd(c,ROLE+4)==MASK and rd(c,ROLE+8)==0,'bind output')
    check(issued and rd(c,spawn.ptr(4)+0x460)==777+j and
          c.read(spawn.ptr(4)+0x614,12)==struct.pack('<3f',164. if side==0 else 476.,456.,0.),'animation')
    check(c.steps[:4]==[('factory',i,side),('pmr',c.width,4),('heap',c.width),('fill',c.width)]and
          c.steps[-3:]==[('bind',ROLE,side,rd(c,ROLE)),('refresh',issued),('signal',issued,4)]and
          c.steps[4]==('motion',0x18)and all(t[0]=='motion'for t in c.steps[4:-3]),'interaction order')
    # Original allocation uses its own lock on every execution. Only compiled animation
    # locking adds a private interlocked word, checked in its exact place in the trace.
    if c.mode=='R':
        os=Counter(c.os)
        for key in spawn.OS_NAMES[1:]:os[key]-=1
        w,_=service_writes(c.writes,os)
    else:
        check(c.os[spawn.OS_NAMES[1]]==c.os[spawn.OS_NAMES[2]]==1,'native heap lock')
        w=tuple(c.writes)
    return (rows,ev,tuple(c.steps),w)
def verify(seed):
    plan,cs=start();ledger=[];digests={m:hashlib.sha256()for m in cs}
    for c in cs.values():connect(c,cs['R'].img)
    for i,k in enumerate(FACTORIES):
        for side in (0,1):
            for m,c in cs.items():
                try:x=run(c,seed,i,side)
                except Exception as e:raise ValueError((i,m,side,str(e),c.steps))from e
                if m=='R':
                    ref=x
                    if not side:ledger.append([hex(k),hex(rd(c,ROLE)),c.width,len(c.steps)-7])
                if ref!=x:raise ValueError((i,side,m,spawn.reason((ref[0],ref[1],None),(x[0],x[1],None)),first_delta(ref[3],x[3])))
                digests[m].update(hashlib.sha256(b''.join(x[0])+repr(x[1:]).encode()).digest())
    return dict(cases=38,invocations=sum(c.calls for c in cs.values()),factories=ledger,hashes={m:t.hexdigest()for m,t in digests.items()})
if __name__=='__main__':
    d=verify(sys.argv[1]);print(json.dumps(dict(summary=dict(roots=1,cases=38,failures=0),details=d,differences={})))
