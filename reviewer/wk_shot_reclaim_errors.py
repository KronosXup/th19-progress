"""Stop at the actual two error transfers after a heap shot has left the active list.
Lock-private writes are observed separately. No allocator return or exception is provided.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_shot_motion_cleanup import *
THROW=0x4627e2
def arm(c):
    open_lifecycle(c)
    def halt(vm,p,n,_):
        sp=vm.reg_read(SP);c.edge=(get(c.read(sp+4,4)),get(c.read(sp,4))-c.addr[RELEASE]);vm.emu_stop()
    def writes(v,t,p,n,x,_):
        a=c.addr[LOCK]
        if a<=p<a+48:c.locks.append((p-a,n,x&((1<<(8*n))-1)))
        if DATA<=p<DATA+SIZE:c.operations.append((p-DATA,n,x&((1<<(8*n))-1)))
    def system(vm,at,n,u):c.system.append(at-PORT)
    p=c.addr[THROW];c.v.hook_add(UC_HOOK_CODE,halt,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    if c.mode=='R':c.v.hook_add(UC_HOOK_CODE,system,begin=PORT,end=PORT+63)
def prepare(seed,j):
    r=keyed(seed,'release-lock/'+str(j))
    state=fixture(r,RELEASE,j*13)
    b,sides,base,entries,ptrs=state
    check(base==AH,'not dynamic')
    mask=1<<((j//2)%31);tag=(r.getrandbits(32)|mask)&MASK
    set32(b,AH+0x118,mask);set32(b,AH+16,tag)
    expected,events=predict(b,sides,base,entries,RELEASE,Counter())
    check(events[-3:]==[(ENTER,LOCK),(DELETE,AH),(UNLOCK,LOCK)],'not a heap return')
    code=5+(j&1);depth=(1+j%11)if code==5 else 0x7ffffffe
    lock=word(2 if code==5 else 0x101)+word(0)+word(41)+bytes(28)+word(41)+word(depth)
    return state,expected,events[:-2],code,lock
def exercise(c,q,j):
    scenario,expected,events,code,lock=q
    b,sides,base,entries,pointers=scenario
    c.events.clear();c.bad.clear();c.active=RELEASE;c.pool=base;c.owned=AH;c.edge=None;c.locks=[];c.operations=[];c.system=[]
    v=c.v;addr=c.addr[LOCK]
    v.mem_write(c.addr[S],sides);v.mem_write(addr,lock);v.mem_write(c.addr[ANIM],word(SCENE))
    allocation=word(AH)+word(1)+word(0)
    if c.mode!='R':v.mem_write(c.ticket,allocation)
    data=b.copy()
    for p in pointers:
        value=at(data,p);check(value in (S,S+60),'wrong side')
        set32(data,p,c.addr[S]+value-S)
    c.write(DATA,data)
    try:c.call(RELEASE,ecx=base,limit=50000,clobber=j)
    except ValueError as e:check(str(e)=='stack or return error '+hex(RELEASE),'different error '+str(e))
    else:raise ValueError('expected lock error')
    check(v.reg_read(IP)==c.addr[THROW]and c.edge==(code,271 if code==5 else 288),'wrong exception '+str(c.edge))
    out=bytearray(c.read(DATA,SIZE))
    for p in pointers:
        check(at(out,p)==at(data,p),'changed context')
        set32(out,p,at(out,p)-c.addr[S]+S)
    check(not c.bad and not c.held and c.read(c.addr[S],120)==sides and c.read(0,4)==word(MASK)and c.read(addr,48)==lock and
        c.read(c.addr[ANIM],4)==word(SCENE)and(c.mode=='R'or c.read(c.ticket,12)==allocation),'guard changed')
    check(c.events==events and bytes(out)==expected,'unexpected lifecycle')
    depth=get(lock,44);adjust=[(44,4,depth+1),(44,4,depth)]
    native=adjust if c.mode=='R'else[(8,4,41)]+(adjust if code==6 else [])
    check(c.system==([0]if c.mode=='R'else[])and c.locks==native,'private mutex '+str((c.mode,code,c.locks,c.system)))
    return hashlib.sha256(out+lock+repr((c.operations,c.events,c.edge)).encode()).digest()
def run(seed,n):
    p,cpu=start();h=hex(RELEASE)
    check(p['procedures'][h]['length']==288,'length')
    for c in cpu.values():arm(c)
    hashes={m:hashlib.sha256()for m in cpu};paths=Counter();private={m:Counter()for m in cpu};fail={};modes=Counter()
    for j in range(n):
        q=prepare(seed,j);paths['error_'+str(q[3])]+=1
        for m,c in cpu.items():
            v=exercise(c,q,j);hashes[m].update(v)
            private[m][repr((q[3],tuple(c.system),tuple(c.locks)))]+=1
            if m=='R':truth=v
            elif v!=truth:fail.setdefault(m,dict(case=j));modes[m]+=1
    blocks={}
    for m,c in cpu.items():
        a=c.addr[RELEASE]
        rel=sorted((pc-a,size)for pc,size in c.blocks if a<=pc<a+288)
        seen={k for o,v in rel for k in range(o,o+v)}
        check(set(range(264,288))<=seen and max(seen)==287,'missing error transfer')
        blocks[m]=dict(blocks=rel,covered=len(seen),body=288)
    check(blocks['R']==blocks['A']==blocks['B'],'different execution')
    result={m:v.hexdigest()for m,v in hashes.items()}
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpu.values()),failures=sum(modes.values())),paths=paths,blocks=blocks,
        hashes=result,expected=result['R'],private_lock_writes_and_imports=private,differences=fail)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
