"""Bomb owners, animation trees and the observed x86 object interface.
Only storage and the OS lock in the retail column are adapted. Each owner retains its
real retail slot-0 method. No result of that method is supplied to either candidate.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from credit_probe import LOCK_INIT,OS_NAMES
import wk_bomb_tree as tree
import wk_slot_tick as callback
TABLE=0x5a83e0;SIDES=0x5d1a60;SCENE=0x5d1a50;ANIMATION=0x5d19bc
OWNER=DATA+0x300;GATE=DATA+0x500;PORT=0x3500000
POOL=tree.POOL;RANGE=0x7200;N=0x400
SIGNAL,DISPOSE,FLAG,LOOK=0x4cb830,0x4cb3d0,0x4cb710,0x4cb8b0
LOCK,ENTER,LEAVE,FREE,ERROR=0x62ad48,0x46230c,0x46231d,0x4633ed,0x4627e2
SLOT5={0x40d030:[(TABLE,0x40d000,200)],0x41ab30:[(0x5a8f24,0x417060,300),(0x5a8f90,0x417060,300)],
       0x53c410:[(0x5a8b50,0x417060,300)],0x53d8b0:[(0x5a8c28,0x417e70,252)],0x53f9c0:[(0x5a8e68,0x41aa60,308)]}
SLOT4={0x41f3e0:[(0x5a91e8,0x420be0,296)],0x4260b0:[(0x5a94e4,0x426fc0,288)],0x4298c0:[(0x5a9610,0x42a8e0,292)]}
FOLLOWS={0x41f3e0:0xfc,0x4260b0:0x100,0x4298c0:0x104}
SLOT4={};SLOT5={h:SLOT5[h]for h in (0x41ab30,0x53c410)};TYPES=SLOT5
def sprite(j):return tree.OBJECTS+j*0x64c
def val(c,p):return get(c.read(p,4))
def initialize(c,plan):
    v=c.v;v.hook_del(c.hook)
    c.bases={};c.sizes={};c.loc={};c.entry=0
    c.retail=c.img if c.mode=='R'else Image(Path('/reference/original.exe'))
    if c.mode!='R':
        # Map just the original executable range and the data of its method tables.
        # The linked image begins at 0x600000 or above. No code is patched.
        src=c.retail;size=0x600000-src.base
        check(c.img.base>=0x600000 and src.code_end<0x600000,'overlapping ABI clients')
        v.mem_map(src.base,size,UC_PROT_READ);v.mem_write(src.base,src.read(src.base,size))
        v.mem_protect(src.code_start,(src.code_end-src.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
    check(good_table(c),'table mismatch')
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.lock=c.addr[LOCK];c.ticket=c.img.symbols['_actor_heap']if c.mode!='R'else None
    for p in (ANIMATION,c.addr[ANIMATION]):v.mem_write(p,word(POOL))
    v.mem_write(SCENE,word(0))
    for target in [c.lock,c.lock+47]+([c.ticket,c.ticket+11]if c.ticket else[]):
        check(target>=c.img.code_end,'writable data location')
        v.mem_protect(target&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    def monitor(vm,p,n,h):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX);arg=val(c,sp+4)
        if h==DISPOSE:
            c.events.append(('clear',cx,val(c,cx)))
        elif h==SIGNAL:
            c.events.append(('signal',arg,val(c,sp+8)))
        elif h==LOOK:
            check(cx==POOL,'manager instance');c.events.append(('lookup',arg))
        elif h in (ENTER,LEAVE):
            check(arg==c.lock,'wrong allocation gate')
            c.events.append(('enter'if h==ENTER else'leave',val(c,c.lock+44)))
        elif h==FREE:
            check(c.live and arg==OWNER and c.read(c.lock+40,8)==word(41)+word(1)and val(c,OWNER)==TABLE,'release without ownership')
            check(val(c,GATE+20)==val(c,GATE+24)==0,'release before owner cleared')
            c.events.append(('free',arg));c.live=0
            if c.mode=='R':leave(sp,0,0x50ce55ed)
        elif h==0x4ed640:
            check(cx==OWNER,'destructor instance')
            c.events.append(('destroy',cx))
        elif h==ERROR:raise ValueError('unexpected lock exception')
        else:
            check(cx==OWNER and h==c.slot0 and not arg,'incorrect destructor dispatch')
            c.events.append(('slot0',h))
    targets={c.addr[h]:h for h in [DISPOSE,SIGNAL,LOOK,ENTER,LEAVE,ERROR,FREE]}
    targets.update({h:h for h in [DISPOSE,LOOK,0x4ed640,*{r[1]for t in TYPES.values()for r in t}]})
    for p,t in targets.items():v.hook_add(UC_HOOK_CODE,monitor,t,begin=p,end=p)
    def leave(sp,pop,ret):
        pc=val(c,sp);check(c.img.code(pc),'bad service return')
        v.reg_write(AX,ret);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,pc)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os(vm,p,n,k):
            sp=vm.reg_read(SP);c.services[k]+=1
            if not k:return leave(sp,0,41)
            check(val(c,sp+4)==c.lock+8 and c.held==(k==2),'lock imbalance')
            c.held=k==1;leave(sp,1,0)
        for k,z in enumerate(OS_NAMES):
            slot,=[q for q,vv in c.img.imports.items()if vv==('kernel32.dll',z)]
            t=PORT+16*k;v.mem_write(slot,word(t));v.hook_add(UC_HOOK_CODE,os,k,begin=t,end=t)
    def write(vm,k,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if c.lock<=p and p+n<=c.lock+48 or c.ticket and c.ticket<=p and p+n<=c.ticket+12:return
        check((OWNER<=p and p+n<=OWNER+c.extent)or(p in (GATE+20,GATE+24)and n==4)or
              (POOL<=p and p+n<=POOL+RANGE),'write escaped '+hex(p))
        c.stores.append((p,n,x&((1<<(8*n))-1)))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    def block(vm,p,n,h):
        if h!=c.entry:return
        off=p-c.addr[h];check(0<=off and off+n<=c.sizes[h],'escaped body')
        c.loc[h].add((off,n))
    for h in TYPES:
        p=c.addr[h];length=plan['procedures'][hex(h)]['length']
        if c.mode!='R':check(c.img.procs[p][0][1]==plan['procedures'][hex(h)]['pdb'],'code bound')
        c.sizes[h]=length;c.loc[h]=set()
        v.hook_add(UC_HOOK_BLOCK,block,h,begin=p,end=p+length-1)
def good_table(c):
    for h,rows in TYPES.items():
        slot=4 if h in SLOT4 else 5
        for t,d,_ in rows:
            for offset,target in ((0,d),(4*slot,h)):
                check(t+offset in c.retail.reloc and val(c,t+offset)==target and c.retail.code(target),'slot identity')
    return True
def sample(r,j,h,paths):
    start=bytearray(r.randbytes(N))
    if h in (DISPOSE,FLAG):
        raw,out,p,args=tree.make_tree(r,j,'release'if h==DISPOSE else'mark')
        return (bytes(start),bytes(raw),0,0),(p,args),(bytes(start),bytes(out),None,None,0)
    tab,dest,width=TYPES[h][j%len(TYPES[h])]
    pool=tree.make_tree(r,j,'mark')[0];side=j%2
    for k in range(9):put(pool,sprite(k)-POOL+0x604,0)
    put(start,0,tab);put(start,0xc0,side);put(start,0xc4,SIDES+side*60)
    put(start,GATE-OWNER+20,OWNER);put(start,GATE-OWNER+24,1)
    # Include live, stale, inactive, both fallback slots, a missing key and the null key.
    ids=[0,0x10000,0x20001,0x70006,0x42ffff,0x91ffff,0xed0003,0x22ffff]
    offsets=[0x78,0x7c]+([FOLLOWS[h],FOLLOWS[h]+4]if h in SLOT4 else[])
    for k,offset in enumerate(offsets):
        t=ids[(j+3*k)%8]if j<64 else r.choice(ids)
        put(start,offset,t)
    paths['side'+str(side)]+=1;paths[hex(tab)]+=1
    before=(bytes(start),bytes(pool),dest,width);out=start.copy();log=[]
    def write(p,t):put(pool,p-POOL,t)
    def read(p):return get(pool,p-POOL)
    def children(p):
        q=read(p+0x540)
        while q:yield read(q);q=read(q+4)
    def root(t):
        k=t&65535
        if not t:return 0
        if k==65535:
            paths['indirect']+=1
            return {0x42ffff:sprite(7),0x91ffff:sprite(8)}.get(t,0)
        p=sprite(k)
        if not pool[p-POOL+0x644]or read(p+0x4d8)!=t:return 0
        return p
    def remove(p):
        write(p+0x578,1)
        for q in children(p):remove(q)
    def clear(off):
        t=get(out,off);log.extend([('clear',OWNER+off,t),('lookup',t)])
        obj=root(t);paths['found'if obj else'missing']+=1
        if obj:remove(obj)
        put(out,off,0)
    if h in SLOT5:
        order=(0x78,0x7c)if h==0x40d030 else(0x7c,0x78)
        for off in order:clear(off)
    else:
        for off in (0x7c,0x78,*offsets[2:]):
            t=get(start,off);log.extend([('signal',t,1),('lookup',t)])
            obj=root(t)
            if obj:
                write(obj+0x454,1)
                for q in children(obj):write(q+0x454,1)
            paths['broadcast'if obj else'no_target']+=1
    log.extend([('slot0',dest),('destroy',OWNER)]);put(out,0,TABLE)
    clear(0x78);clear(0x7c)
    put(out,GATE-OWNER+20,0);put(out,GATE-OWNER+24,0)
    log.extend([('enter',0),('free',OWNER),('leave',1)])
    return before,(OWNER,()),(bytes(out),bytes(pool),0,tuple(log),0)
def place(c,b):
    start,buf,dest,width=b;c.extent=width;c.slot0=dest
    c.write(OWNER,start);c.write(POOL,buf)
    a=bytearray(120)
    if width:put(a,60*get(start,0xc0)+28,GATE)
    c.v.mem_write(SIDES,bytes(a));c.v.mem_write(c.lock,LOCK_INIT)
    c.live=int(bool(width))
    if c.ticket:c.v.mem_write(c.ticket,word(OWNER)+word(c.live)+word(0))
    c.held=False;c.services=Counter()
def invoke(c,h,params,j):
    c.entry=h;c.stores=[];c.events=[]
    ret=c.call(h,ecx=params[0],args=params[1],limit=100000,clobber=j)
    check(not c.held and c.read(c.lock,48)==LOCK_INIT and val(c,0)==MASK,'lock, guard or exception head')
    check(val(c,ANIMATION)==val(c,c.addr[ANIMATION])==POOL and val(c,SCENE)==0,'changed context')
    if c.ticket:check(c.read(c.ticket,12)==word(OWNER)+word(c.live)+word(int(bool(c.extent))-c.live),'ownership accounting')
    if c.mode=='R':check(c.services[1]==c.services[2]==int(h in TYPES),'missing mutex calls')
    return c.read(OWNER,N),c.read(POOL,RANGE),ret if h in TYPES else None,tuple(c.events)if h in TYPES else None,c.live
def digest(q):return hashlib.sha256(q[0]+q[1]+repr(q[2:]).encode()).digest()
def direct(seed,n):
    plan,cs=start();obs,bad={},{}
    for c in cs.values():initialize(c,plan)
    for h in TYPES:
        key=hex(h);r=keyed(seed,'bomb-release/'+key);paths=Counter();truth=hashlib.sha256()
        hashes,order=({m:hashlib.sha256()for m in cs}for _ in range(2))
        for j in range(n):
            b,params,want=sample(r,j,h,paths);truth.update(digest(want))
            for m,c in cs.items():
                place(c,b);actual=invoke(c,h,params,j)
                hashes[m].update(digest(actual));order[m].update(repr(c.stores).encode())
                if m=='R':original=list(c.stores)
                if actual!=want or original!=c.stores:
                    report=dict(case=j,owner=mismatch(want[0],actual[0]),pool=mismatch(want[1],actual[1]),ret=actual[2],
                        calls=actual[3],expected=want[3],order=c.stores[:20],correct=original[:20])
                    check(m!='R','wrong prediction '+key+' '+str(report))
                    d=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=report));d['n']+=1
        blocks={}
        for m,c in cs.items():
            b=sorted(c.loc[h]);blocks[m]=dict(blocks=b,body=c.sizes[h],covered=len({i for k,sz in b for i in range(k,k+sz)}))
        obs[key]=dict(cases=n,failures=len(bad.get(key,{})),paths=paths,blocks=blocks,
             same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=['external retail slot-0 destructor; OS lock and release']if h in TYPES else[],
             expected=truth.hexdigest(),hashes={m:q.hexdigest()for m,q in hashes.items()},writes={m:q.hexdigest()for m,q in order.items()})
    total=sum(t['cases']for t in obs.values())
    return dict(summary=dict(roots=len(obs),cases=total,invocations=3*total,failures=len(bad)),observations=obs,differences=bad)
def history(seed,n):
    plan,cs=start();hs={m:hashlib.sha256()for m in cs};counts=Counter()
    for c in cs.values():initialize(c,plan)
    for h in TYPES:
        r=keyed(seed,'owner-snapshot/'+hex(h))
        for j in range(n):
            b,params,_=sample(r,j,h,Counter())
            # Two unrelated live slots are both visible before a predicted cleanup.
            k=0x10000;v=0x20001
            b=(paint(paint(b[0],0x78,k),0x7c,v),*b[1:])
            for m,c in cs.items():
                def snapshot():
                    check(c.live and c.read(c.lock,48)==LOCK_INIT and not c.held,'cannot snapshot dead owner')
                    if c.ticket:check(c.read(c.ticket,12)==word(OWNER)+word(1)+word(0),'lost ticket')
                    return c.read(OWNER,N),c.read(POOL,RANGE),c.slot0,c.extent
                def call(key,args):
                    q=invoke(c,key,args,j)
                    return digest(q)+repr(c.stores).encode()
                def clear(offset):return call(DISPOSE,(OWNER+offset,()))
                place(c,b);saved=snapshot()
                first=clear(0x78);mid=snapshot();last=call(h,params)
                check(not c.live and val(c,GATE+20)==val(c,GATE+24)==0,'cleanup outside lifecycle')
                place(c,saved);guess=clear(0x7c);forecast=call(h,params)
                check(guess!=first and forecast!=last,'unobservable prediction')
                place(c,(paint(mid[0],0x7c,val(c,OWNER+0x7c)),*mid[1:]))
                stale=call(h,params);check(stale!=last,'missed missing emission');counts['omitted_handle']+=1
                place(c,mid);check(call(h,params)==last,'resume mismatch');counts['midpoint']+=1
                place(c,saved);check(clear(0x78)==first and snapshot()==mid and call(h,params)==last,'correction');counts['corrected']+=1
                hs[m].update(first+last+guess+forecast+stale)
    actual={m:t.hexdigest()for m,t in hs.items()};check(len(set(actual.values()))==1,'inconsistent teardown')
    return dict(summary=dict(roots=len(TYPES),cases=len(TYPES)*n,windows=len(TYPES)*n,
                invocations=sum(c.calls for c in cs.values()),failures=0),differences={},history=counts,expected=actual['R'],hashes=actual)
if __name__=='__main__':
    mode=sys.argv[3];check(mode in ('direct','history'),'unknown phase')
    print(json.dumps((history if mode=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
