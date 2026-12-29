"""Exercise real release-side code, including nested guard ownership and the order of item records.
The retail CPU stops at external lock primitives and the heap. No direct heap manipulation occurs.
Compiled tests check each release against two independently initialized ownership slots."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
SHUT,POOL,ITEM,FREE=0x4068d0,0x4050b0,0x414700,0x4051a0
ROOTS=(SHUT,POOL,ITEM,FREE)
LOCK,ENTER,LEAVE,ERROR,DELETE,DROP=0x62ad48,0x46230c,0x46231d,0x4627e2,0x47a4db,0x4633ed
PORT=0x3500000
ORIGIN=DATA+0x140
OBJ=0x80
BASE=ORIGIN+OBJ
SIZE=0x1b00
FIRST=0xeff
def setup(c):
    v=c.v
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.lock=c.addr[LOCK];c.arena=None if c.mode=='R'else c.img.symbols['_live_set']
    for p in (c.lock,c.arena):
        if p is not None:
            check(p>=c.img.code_end,'data in code')
            v.mem_protect(p&~4095,((p+48+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.trace=[];c.stray=[];c.released=[];c.os=Counter();c.held=False
    def stores(v,k,p,n,value,extra):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if ORIGIN<=p and p+n<=ORIGIN+SIZE or c.lock<=p and p+n<=c.lock+48:return
        if c.arena and c.arena<=p and p+n<=c.arena+12:return
        c.stray.append((hex(p),n))
    def returning(v,sp,pop,value=0):
        ret=get(c.read(sp,4));check(c.img.code(ret),'return outside image')
        v.reg_write(AX,value);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,ret)
    def step(v,p,n,k):
        sp=v.reg_read(SP);arg=get(c.read(sp+4,4))
        if k==SHUT:c.trace.append(('shutdown',v.reg_read(CX)-ORIGIN))
        elif k in (ENTER,LEAVE):
            check(arg==c.lock,'wrong guard')
            c.trace.append(('enter'if k==ENTER else'leave',get(c.read(c.lock+44,4))))
        elif k in (DROP,DELETE):
            owner,level=struct.unpack('<II',c.read(c.lock+40,8))
            check(owner==41 and level==c.depth+1,'no guard on release')
            c.trace.append(('free'if k==DELETE else'outer',arg-ORIGIN))
            if k==DROP:return
            check(arg in c.assigned and arg not in c.released,'unowned or repeated release')
            c.released.append(arg)
            if c.mode=='R':returning(v,sp,0)
        elif k==ERROR:
            c.trace.append(('error',arg));c.fault=arg;v.emu_stop()
    v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for a in [ENTER,LEAVE,ERROR,DELETE,DROP,SHUT]:
        p=c.addr[a];v.hook_add(UC_HOOK_CODE,step,a,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def service(v,p,n,code):
            sp=v.reg_read(SP);c.os[code]+=1
            if code=='GetCurrentThreadId':returning(v,sp,0,41);return
            check(get(c.read(sp+4,4))==c.lock+8,'wrong OS lock')
            if code.startswith('Acquire'):
                check(not c.held,'double acquire');c.held=True
            else:check(c.held,'release without acquire');c.held=False
            returning(v,sp,1)
        for i,code in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            slots=[k for k,w in c.img.imports.items()if w==('kernel32.dll',code)]
            check(len(slots)==1,'unrecognized primitive')
            p=PORT+16*i;v.mem_write(slots[0],word(p));v.hook_add(UC_HOOK_CODE,service,code,begin=p,end=p)
    c.v.hook_del(c.hook)
def sample(r,j,a,base):
    d=bytearray(base);assigned=[];stats=Counter();params=dict(ecx=BASE)
    depth=(0,1,3,0)[j//4%4];events=[]
    live=a!=FREE or j%5!=0
    objects=[OBJ+0x648,OBJ+0x14]if a==ITEM else[OBJ]if live else[]
    if a==FREE:params=dict(ecx=r.getrandbits(32),args=(BASE if live else 0,))
    out=bytearray(d)
    def release(block,outer=False):
        assigned.append(ORIGIN+block);events.append(('enter',depth))
        if outer:events.append(('outer',block))
        events.extend([('free',block),('leave',depth+1)])
    for i,at in enumerate(objects):
        block=FIRST+1+0x300*i+(j%4)*4
        used=bool((j>>i)&1)
        for offset,value in [(0x570,ORIGIN+block if used else 0),(0x55c,0),(0x574,r.choice([0,8,63,128])),(0x4d8,r.getrandbits(32)),(0x2c,j+1)]:
            put(d,at+offset,value);put(out,at+offset,value)
        events.append(('shutdown',at))
        if used:release(block);stats['owned']+=1
        else:stats['unallocated']+=1
        for p,value in [(0x570,0),(0x574,0),(0x4d8,0),(0x2c,-1)]:put(out,at+p,value)
    if a==FREE and live:release(OBJ,True);stats['outer']+=1
    if not live:stats['null']+=1
    if depth and assigned:stats['recursive']+=1
    if len(assigned)==2:stats['two']+=1
    return bytes(d),bytes(out),params,depth,assigned,events,stats
def prime(c,data,depth,assigned):
    check(len(assigned)<=2 and len(set(assigned))==len(assigned),'bad test owners')
    lock=bytearray(word(0x101)+bytes(36)+word(41 if depth else MASK)+word(depth))
    if depth:put(lock,8,41)
    c.v.mem_write(c.lock,bytes(lock));c.depth=depth;c.held=bool(depth);c.fault=None
    c.assigned=assigned;c.released.clear();c.trace.clear();c.stray.clear()
    if c.arena:c.v.mem_write(c.arena,b''.join(word(k)for k in assigned)+bytes(12-4*len(assigned)))
    c.write(ORIGIN,data)
    return bytes(lock)
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);stat=Counter()
        hashes={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256();bad=0;hooks={}
        for m,c in cpus.items():
            p=c.addr[a];length=plan['procedures'][h]['length'] if m=='R'else load(m)['observed'][hex(p)]['n']
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1),length)
        for j in range(n):
            before,out,params,depth,owners,expected,paths=sample(r,j,a,src);stat.update(paths)
            want=out+repr((expected,owners,depth)).encode();expect.update(want)
            for m,c in cpus.items():
                lock=prime(c,before,depth,owners)
                try:c.call(a,**params,clobber=j,limit=24000)
                except Exception as exc:raise ValueError(str((m,h,j,c.trace[-7:],str(exc))))from exc
                guard=c.read(c.lock,48);after=c.read(ORIGIN,SIZE)
                got=after+repr((c.trace,c.released,get(guard,44))).encode();hashes[m].update(got)
                if got!=want or guard!=lock or c.held!=bool(depth) or c.stray or c.read(0,4)!=word(MASK)or (c.arena and c.read(c.arena,12)!=bytes(8)+word(len(owners))):
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,expected=expected,observed=c.trace.copy(),first=mismatch(out,after),
                          lock_byte=mismatch(guard,lock),held=c.held,owners=owners,returned=c.released.copy(),stray=c.stray[:4]))
        marks={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);marks[m]=c.seen(a,length)
        obs[h]=dict(cases=n,failures=bad,models=plan['procedures'][h]['details']['models'],paths=stat,expected=expect.hexdigest(),
            hashes={m:v.hexdigest()for m,v in hashes.items()},blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors,system=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
