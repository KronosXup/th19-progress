"""Observe actual allocation entries and bounded caller frames on independent heaps."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
import screen_tasks_vm as runtime
from collections import Counter
GEO,ARRAY,SMALL=0x4076d0,0x407830,0x433420
ARRAY_NEW=0x4633f2
SIZES={GEO:160,ARRAY:64,SMALL:16}
EMPTY=((),(),(),0,0)
SOURCE=DATA+0x9000
MIX=(0x90,0,0x2c,0x7c,4,8,12,16,20,24,28,32,36,40,48,52,56,60,64,120,128,132,136,140,148,152,156)
def setup(c):
    c.task_mode=True;c.locks=[];c.held_tasks=[];c.new=0;c.private=[];c.tasks=[]
    def write(q,p,n,x):
        if q.addr[ALLOC]<=p and p+n<=q.addr[ALLOC]+48:return
        if q.mode!='R'and(q.store<=p and p+n<=q.store+132 or q.heap<=p and p+n<=q.heap+144):return
        check(POOL<=p and p+n<=POOL+CAP,'write outside pool '+hex(p))
        q.writes.append((p-POOL,n,x&((1<<(8*n))-1)))
    def observe(q,k):
        v=q.v;sp=v.reg_read(SP)
        def arg(i):return get(q.read(sp+4*i,4))
        if k==NATIVE_NEW:
            check(q.locks==[ALLOC] and q.read(q.addr[ALLOC]+40,8)==word(41)+word(1),'native allocation outside lock')
            n=arg(1);ptr=POOL+q.used
            check(0<n and q.used+aligned(n)<=CAP and ptr not in q.addresses,'invalid allocation')
            q.used+=aligned(n);q.addresses.append(ptr);q.sizes.append(n);q.new+=1;q.trace.append((k,n,ptr))
            if q.mode=='R':v.reg_write(AX,ptr);v.reg_write(SP,sp+4);v.reg_write(IP,arg(0))
        elif k==ARRAY_NEW:
            check(q.locks==[ALLOC],'array lock')
            q.trace.append((k,arg(1)))
        elif k in (ALLOCATE,ENTER,LEAVE):runtime.hook(q,k)
        else:raise ValueError('unexpected service '+hex(k))
    host.setup(c,observe,write)
    for k in (CHAIN,ALLOC):
        p=c.addr[k];c.v.mem_protect(p&~4095,((p+48+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        for p,n in ((c.store,132),(c.heap,144)):
            c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    for k in (ARRAY_NEW,NATIVE_NEW,ALLOCATE):
        if k in c.addr:
            p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,a:observe(c,a),k,begin=p,end=p)
def restore(c,s):
    data,ledger=s
    stage(c,ledger);c.write(POOL,data)
def snapshot(c):
    validate(c)
    check(c.read(0,4)==word(MASK),'exception chain changed')
    return c.read(POOL,CAP),book(c)
def begin(c):
    c.private.clear();c.os.clear();c.bad.clear();c.trace.clear();c.writes=[]
def result(c,val):
    stores=tuple((at+i,b)for at,n,value in c.writes for i,b in enumerate(value.to_bytes(n,'little')))
    return snapshot(c),val,tuple(c.trace),stores
def execute(c,h,params):
    begin(c);return result(c,c.call(h,args=params,clobber=params[0]))
def oracle(s,h):
    pool,(addresses,sizes,tasks,used,count)=s
    size=SIZES[h];ptr=POOL+used;d=bytearray(pool)
    pre=[(ENTER,ALLOC),(ARRAY_NEW,size)]if h==ARRAY else[(ALLOCATE,size,4),(ENTER,ALLOC)]
    fields=MIX if h==GEO else(0,4,8,12)if h==SMALL else()
    writes=tuple((used+off+k,0)for off in fields for k in range(4))
    for off,x in writes:d[off]=x
    new=(addresses+(ptr,),sizes+(size,),tasks,used+size,count+1)
    return (bytes(d),new),ptr,tuple(pre+[(NATIVE_NEW,size,ptr),(LEAVE,ALLOC)]),writes
def payload(z):
    return z[0][0]+repr((z[0][1],*z[1:])).encode()
def direct(seed,n):
    plan,cpus=start();obs={};bad={}
    for c in cpus.values():setup(c)
    for h,size in SIZES.items():
        key=hex(h)
        if key not in plan['procedures']:continue
        r=keyed(seed,'allocator/'+key);hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256()
        stats=Counter()
        for j in range(n):
            used=(0,16,48,CAP-size,r.randrange(0,1+(CAP-size)//16)*16)[j%5]
            ledger=EMPTY if not used else((POOL,),(used,),(),used,1)
            initial=(r.randbytes(CAP),ledger);goal=oracle(initial,h)
            args=(r.getrandbits(32),r.getrandbits(32))if h==ARRAY else(r.getrandbits(32),)
            stats['zero'if not used else 'exact'if used+size==CAP else 'partial']+=1
            if h==GEO:stats['preserved_52']+=1
            if h==ARRAY:stats['unwritten']+=1
            truth.update(payload(goal))
            for m,c in cpus.items():
                restore(c,initial);got=execute(c,h,args)
                if m=='R':writes=c.writes[:]
                if got!=goal or c.writes!=writes:
                    detail=dict(case=j,final_identity=got[:2]==goal[:2],offset=mismatch(got[0][0],goal[0][0]),
                          writes=c.writes[:12],expect=writes[:12],observed=got[2],wanted=goal[2])
                    check(m!='R','original disagreement '+str((key,detail)))
                    a=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=detail));a['n']+=1
                hashes[m].update(payload(got))
        blocks={}
        for m,c in cpus.items():
            start0=c.addr[h]
            length=plan['procedures'][key]['length']if m=='R'else c.img.procs[start0][0][1]
            support=[ENTER,LEAVE,NATIVE_NEW,ARRAY_NEW if h==ARRAY else ALLOCATE]
            if m=='R':
                bound={ENTER:17,LEAVE:30,NATIVE_NEW:5,ALLOCATE:142,ARRAY_NEW:9,COOKIE:9,0x46233b:300,NATIVE:4096}
                for base in (0x46233b,NATIVE):c.addr[base]=base
                support.extend([COOKIE,0x46233b,NATIVE])
                allowed=[(k,bound[k])for k in support]
            else:allowed=[(k,c.img.procs[c.addr[k]][0][1])for k in support]
            blocks[m]=c.seen(h,length,allowed)
        obs[key]=dict(cases=n,failures=len(bad.get(key,{})),paths=stats,models=['OS thread and lock calls, original heap service'],
              blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes={m:d.hexdigest()for m,d in hashes.items()},expected=truth.hexdigest())
    return dict(summary=dict(roots=len(obs),cases=len(obs)*n,invocations=sum(c.calls for c in cpus.values()),failures=len(bad)),observations=obs,differences=bad)
# Reuse the unedited original bytes for the call and the first use of the result.
# No original value is handed to a candidate. Each image produces its own result.
TOP=STACK-2048
FRAME=TOP+256
SITES={0x4d83de:(GEO,0x4d83eb,0x4d83f1),0x4d872d:(GEO,0x4d873a,0x4d8747),
       0x4d849e:(ARRAY,0x4d84a6,0x4d84b6),0x561068:(SMALL,0x56106e,0x56107f),
       0x560aa9:(SMALL,0x560aaf,0x560ab8)}
def clients(c,ref,sites):
    pages={ip&~4095 for s in sites for ip in (s,SITES[s][0],SITES[s][2])}
    for p in sorted(pages):
        if c.mode!='R':
            c.v.mem_map(p,4096,UC_PROT_READ|UC_PROT_EXEC);c.v.mem_write(p,ref.read(p,4096))
    def stop(vm,ip,size,_):
        if c.fence==ip:vm.emu_stop()
    c.fence=None
    for addr in sorted({k for s in sites for k in SITES[s]}):
        c.v.hook_add(UC_HOOK_CODE,stop,begin=addr,end=addr)
    for s in sites:
        target,ret,end=SITES[s]
        check(c.read(s,end-s)==ref.read(s,end-s)and c.read(ret-5,1)==b'\xe8'and
              (ret+get(c.read(ret-4,4)))&MASK==target,'unrelated caller')
def use(s,start,src):
    h,_,_=SITES[start]
    z=oracle(s,h)
    if start!=0x561068:return z
    pool,ledger=z[0];off=z[1]-POOL
    tail=tuple((off+i,b)for i,b in enumerate(src[0xe48:0xe58]))
    return (pool[:off]+src[0xe48:0xe58]+pool[off+16:],ledger),z[1],z[2],z[3]+tail
def from_site(c,start,src):
    h,ret,end=SITES[start];v=c.v
    begin(c);c.write(SOURCE,src)
    saved=(SOURCE,SOURCE,SOURCE,FRAME);guard=src[0:16]
    v.mem_write(TOP-512,src[0:1024])
    for k,y in zip(SAVED,saved):v.reg_write(k,y)
    for k,y in ((AX,get(src,0x10)),(CX,get(src,0x14)),(DX,get(src,0x18)),(SP,TOP),
                (x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80)):v.reg_write(k,y)
    v.mem_write(TOP,guard)
    c.fence=h;v.emu_start(start,STOP,count=12)
    check(v.reg_read(IP)==h and v.reg_read(SP)==TOP-(12 if h==ARRAY else 8) and
          get(c.read(v.reg_read(SP),4))==ret,'client call frame')
    if h!=ARRAY:check(c.read(TOP-4,4)==src[0x14:0x18],'pushed context')
    else:check(c.read(TOP-8,8)==src[504:512],'array call space')
    if h==GEO:check(c.read(FRAME-0x30,4)==word(0),'local initialization')
    c.fence=ret;v.emu_start(c.addr[h],STOP,count=18000);c.calls+=1
    check(v.reg_read(IP)==ret and v.reg_read(SP)==TOP and tuple(v.reg_read(k)for k in SAVED)==saved and
          c.read(TOP,16)==guard,'invalid return')
    p=v.reg_read(AX)
    c.fence=end;v.emu_start(ret,STOP,count=12);c.fence=None
    check(v.reg_read(IP)==end and c.read(TOP,16)==guard and c.read(SOURCE,len(src))==src,'caller overrun')
    if start==0x4d83de:
        check(v.reg_read(SAVED[0])==p and v.reg_read(SP)==TOP-8 and c.read(TOP-8,4)==c.read(FRAME-0x38,4),'first consumer')
    elif start==0x4d872d:
        check(v.reg_read(CX)==get(src,0x14) and v.reg_read(DX)==FRAME-0x30 and
              v.reg_read(X0)==int.from_bytes(src[0x1c:0x2c],'little')and c.read(FRAME-0x34,4)==word(p),'second consumer')
    elif h==ARRAY:check(v.reg_read(SAVED[0])==p and p!=0,'array consumer')
    elif start==0x561068:
        check(v.reg_read(SP)==TOP-4 and v.reg_read(CX)==SOURCE+0xeb4 and
              c.read(TOP-4,4)==word(p) and c.read(p,16)==src[0xe48:0xe58],'four-word consumer')
    else:check(v.reg_read(DX)==p and c.read(FRAME-0x10,4)==word(p),'saved allocation')
    return result(c,p)
def history(seed,n):
    plan,cpus=start()
    sites=tuple(s for s in SITES if hex(SITES[s][0])in plan['procedures'])
    geo=0x4d83de in sites
    chain=(0x4d83de,0x4d849e,0x4d872d)if geo else(0x561068,0x560aa9,0x561068)
    check(set(chain)<=set(sites),'no complete caller group')
    for c in cpus.values():setup(c);clients(c,cpus['R'].img,set(chain))
    stats=Counter();hashes={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
    r=keyed(seed,'actual-allocators'+str(chain))
    for j in range(n):
        limit=CAP-sum(SIZES[SITES[s][0]]for s in chain)
        used=(0,limit,r.randrange(1,limit//16)*16)[j%3]
        state=(r.randbytes(CAP),EMPTY if not used else((POOL,),(used,),(),used,1))
        params=[r.randbytes(0xf00)for i in chain];want=[]
        for site,src in zip(chain,params):
            want.append(use(want[-1][0]if want else state,site,src));expected.update(payload(want[-1]))
        mid=want[0][0];wrong=use(state,chain[1],params[1])
        check(wrong[0]!=mid and mid[0]!=state[0],'ineffective prediction')
        for m,c in cpus.items():
            def run(i):return from_site(c,chain[i],params[i])
            restore(c,state);actual=[run(i)for i in range(3)]
            check(actual==want,'caller effects '+m)
            for part in actual:hashes[m].update(payload(part))
            first=actual[0][0]
            restore(c,state);check(run(1)==wrong,'bad speculative call')
            restore(c,state);check([run(i)for i in range(3)]==actual,'correction');stats['corrected']+=1
            restore(c,first);check([run(i)for i in (1,2)]==actual[1:],'middle');stats['midpoint']+=1
            restore(c,(state[0],first[1]));stale=run(1)
            check(stale[0][0]!=actual[1][0][0]and stale[1:]==actual[1][1:],'pool omission');stats['omitted_pool']+=1
            restore(c,(first[0],state[1]));stale=run(1)
            check(stale[1]!=actual[1][1] and stale[0][1]!=actual[1][0][1],'record omission');stats['omitted_ledger']+=1
    return dict(summary=dict(roots=2 if geo else 1,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
        differences={},history=stats,sites=[hex(SITES[s][1]-5) for s in chain],
        hashes={m:t.hexdigest()for m,t in hashes.items()},expected=expected.hexdigest())
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
