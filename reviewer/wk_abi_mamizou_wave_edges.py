"""Stop at the original exception entry for denied and saturated reentrant RNG locks.
Capture all actor and meter bytes, their writes, RNG state, lock restoration and both tail blocks.
An exception is observed, never unwound or synthesized."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_mamizou_wave_probe import *
def stop_fault(v,p,n,c):
    sp=v.reg_read(SP)
    c.reached=(rd(c,sp+4),rd(c,sp)-c.addr[TARGET]);v.emu_stop()
def setup_fault(c,plan):
    entry=c.addr[THROW]
    c.v.hook_add(UC_HOOK_CODE,stop_fault,c,begin=entry,end=entry)
    attach(c,plan)
def prepare_fault(seed,j):
    state,call=case(seed,j)
    price=COSTS[max(0,state[2])]
    before=bytearray(state[0]);start=price*(1+j%5)+j%7
    set4(before,METER+28,start);set4(before,METER+56,5);set4(before,METER+60,j%4)
    initial=(bytes(before),*state[1:])
    set4(before,METER+28,start-price);set4(before,METER+60,1+j%4)
    code=5+j%2;depth=(1+j%7)if code==5 else 0x7ffffffe
    lock=word(2 if code==5 else 0x101)+word(0)+word(41)+bytes(28)+word(41)+word(depth)
    return initial,call,bytes(before),code,lock
def halt(c,params,plan):
    state,call,goal,code,lock=params
    restore_case(c,state);base=c.addr[LOCKS[1]]
    c.v.mem_write(base,lock)
    c.trace=[];c.writes=[];c.system.clear();c.filling=False;c.reached=None
    try:c.call(TARGET,**call,limit=4800)
    except ValueError as e:check(str(e)=='stack or return error '+hex(TARGET),'other fault: '+str(e))
    else:raise ValueError('unexpected success')
    end=plan['procedures'][hex(TARGET)]['length']
    check(c.v.reg_read(IP)==c.addr[THROW]and c.reached==(code,end if code==5 else end-7),'wrong error call '+str(c.reached))
    check(c.trace==[('lock',LOCKS[1])]and c.read(base,48)==lock,'mutex state changed')
    b=bytearray(c.read(BASE,SIZE));side=load4(b,ROLE+0xcc)
    for pos in (ROLE+0xd0,POOL+0x1293c):
        check(load4(b,pos)==c.addr[SIDES]+60*side,'side changed')
        set4(b,pos,SIDES+60*side)
    check(bytes(b)==goal and c.read(c.addr[RNG],24)==state[1]and signed(rd(c,c.addr[LEVEL]))==max(state[2],0),'unexpected game state')
    check(rd(c,c.addr[SPEED])==fbits(state[3])and c.read(c.addr[LOCKS[0]],48)==LOCK_INIT,'collateral write')
    app=tuple(w for w in c.writes if not LOCKS[1]<=w[0]<LOCKS[1]+48)
    native=tuple(w for w in c.writes if LOCKS[1]<=w[0]<LOCKS[1]+48)
    # The original queries its thread ID and tries the recursive count before
    # denying a nonrecursive acquisition. Local CAS writes its unchanged owner
    # word. Check the full distinct sequences instead of treating them as equal.
    depth=get(lock,44)
    depth_pair=((LOCKS[1]+44,4,depth+1),(LOCKS[1]+44,4,depth))
    local=((LOCKS[1]+8,4,41),)+(depth_pair if code==6 else ())
    check(native==(depth_pair if c.mode=='R' else local),'unexpected private sequence '+str((c.mode,code,native)))
    check(dict(c.system)==({THREAD:1}if c.mode=='R'else{}),'unexpected OS boundary')
    return hashlib.sha256(b+state[1]+lock+repr((c.trace,c.reached,app)).encode()).digest(),native,dict(c.system)
def edges(seed,n):
    plan,cpus=start()
    for c in cpus.values():setup_fault(c,plan)
    scores={m:hashlib.sha256()for m in cpus}
    private={m:{'5':Counter(),'6':Counter()}for m in cpus}
    paths=Counter();bad={}
    for j in range(n):
        prepared=prepare_fault(seed,j);code=prepared[3];paths['error_'+str(code)]+=1
        for m,c in cpus.items():
            record,native,os=halt(c,prepared,plan)
            if m=='R':goal=record
            if record!=goal:bad.setdefault(m,j)
            scores[m].update(record);private[m][str(code)][str((native,os))]+=1
    body=plan['procedures'][hex(TARGET)]['length']
    hit={m:c.seen(TARGET,body)for m,c in cpus.items()}
    check(hit['R']==hit['A']==hit['B'],'tail blocks differ')
    check(all(i in {x for q,l in hit['R']['blocks']for x in range(q,q+l)}for i in range(body-24,body)),'missing exception path')
    hashes={m:x.hexdigest()for m,x in scores.items()}
    return dict(summary=dict(roots=1,cases=n,failures=len(bad),invocations=sum(c.calls for c in cpus.values())),hashes=hashes,expected=hashes['R'],
        paths=paths,blocks=hit,private_lock_writes_and_imports=private,differences=bad)
if __name__=='__main__':print(json.dumps(edges(sys.argv[1],int(sys.argv[2]))))
