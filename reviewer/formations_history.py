"""Snapshot and restore each CPU independently after allocation and after a second binding.
Check what survives a correction, and what stale state remains visible at a non-deleting release."""
import sys
sys.path[:0]=['/judge','/libpy']
from formations_world import *
POOL=DATA+0x18000
ANM=0x5d19bc
def arm(c):
    c.v.mem_write(c.addr[ANM],word(POOL));c.write(POOL,bytes(0x754))
    c.dispose=[]
    def touch(v,p,n,x):
        if x==0x4cb3d0:check(v.reg_read(CX)==c.target+0xa8,'wrong handle')
        else:check(v.reg_read(CX)==POOL and get(c.read(v.reg_read(SP)+4,4))==0,'nonempty handle')
        c.dispose.append(x)
    for x in (0x4cb3d0,0x4cb8b0):
        q=c.addr[x];c.v.hook_add(UC_HOOK_CODE,touch,x,begin=q,end=q)
def snapshot(c,p,n):
    fields=[(p-16,n+32),(PLAYERS,2*STEP),(c.addr[SIDES],120),(c.lock,48),(0,4)]+[(c.addr[a],4)for a in GLOBAL]
    if c.heap:fields.append((c.heap,16))
    return tuple((x,c.read(x,s))for x,s in fields)
def restore(c,p,n,saved,skip=None):
    stale=c.read(skip,4)if skip else b''
    for x,b in saved:c.v.mem_write(x,b)
    if skip:c.v.mem_write(skip,stale)
    check((snapshot(c,p,n)==saved)==(skip is None),'failed omitted-state control')
def status(c,p,f,release):
    n,t,drop,act=profile(f)
    data=c.read(p-16,n+32)
    check(get(data,16)==c.addr[t]and get(data,16+0xa8)==0,'not a live zero-handle object')
    c.extra=[];c.factory=False;c.bad.clear();c.events.clear();c.params=0;c.dispose.clear()
    c.extent=n if release else 0
    mark=snapshot(c,p,n)
    if release:
        c.extra=[(0,4)]
        result=c.call(table(c,t,0,drop),p,args=(0,))
        expected=paint(data,16,c.addr[TABLE])
        check(result==p and c.dispose==[0x4cb3d0,0x4cb8b0],'wrong disposal path '+str((result,c.dispose)))
    else:
        result=c.call(table(c,t,2,READY),p)
        expected=data
        check(result==(signed(get(data,16+0x8c))>=0)and not c.dispose,'clock sign query')
    check(not c.events and not c.bad and c.read(p-16,n+32)==expected and snapshot(c,p,n)[1:]==mark[1:],'unexpected release writes '+str(c.bad[:2]))
    u=bytearray(expected)
    put(u,16,TABLE if release else t)
    side=get(u,16+0xcc)
    check(side<2 and get(u,16+0xd0)==c.addr[SIDES]+side*60,'wrong terminal context')
    put(u,16+0xd0,SIDES+60*side)
    return bytes(u)+word(result)+c.read(PLAYERS,2*STEP)+b''.join(word(i)for i in globals_read(c))
def journey(c,f,b,ctx,vals,p,side,depth,j,counts):
    n,t,drop,act=profile(f)
    c.write(p-16,b);initialize(c,ctx,vals)
    first=step(c,f,p,side,depth,j)
    before=snapshot(c,p,n)
    def bind(who):return step(c,act,p,who,0,j,owner=f)
    real=bind(side)
    state=snapshot(c,p,n)
    active=status(c,p,f,False);end=status(c,p,f,True)
    restore(c,p,n,before)
    prediction=bind(1-side)
    check(prediction!=real,'side prediction did not diverge')
    if act in TIER:
        # Wrong-side state must not survive replay on the correct side.
        skip=PLAYERS+(1-side)*STEP+0x38
        restore(c,p,n,before,skip)
        check(bind(side)!=real and status(c,p,f,True)!=end,'lost side output detected too late')
        counts['omitted_other_amount']+=1
    restore(c,p,n,before)
    check(bind(side)==real and snapshot(c,p,n)==state and status(c,p,f,False)==active and status(c,p,f,True)==end,'entry replay')
    counts['restored']+=1
    restore(c,p,n,state)
    check(bind(1-side)==prediction,'second prediction path changed')
    wrong=c.read(p+0xcc,8);restore(c,p,n,state);c.write(p+0xcc,wrong)
    check(snapshot(c,p,n)!=state and status(c,p,f,True)!=end,'omitted ownership escaped')
    counts['omitted_owner']+=1
    restore(c,p,n,state)
    bind(1-side)
    restore(c,p,n,state)
    check(status(c,p,f,False)==active and status(c,p,f,True)==end,'midpoint replay')
    counts['midpoint']+=1
    # Independently probe the sign query using a live snapshot and explicit clock inputs.
    # These clocks are outside the correction run. No clock field is supplied in the replay.
    restore(c,p,n,state)
    tick=(-2147483648,-1,0,1,2147483647)[j%5]
    c.write(p+0x8c,word(tick))
    observed=status(c,p,f,False)
    counts['clock_negative' if tick<0 else 'clock_nonnegative']+=1
    return first+real+active+end+prediction+observed
def setup_queue(c):
    c.v.hook_del(c.hook);c.events=[];c.bad=[];c.target=0
    def write(vm,k,p,n,v,x):
        if STACK-65536<=p and p+n<=STACK or c.target<=p and p+n<=c.target+40:return
        c.bad.append((p,n))
    def invoke(vm,p,n,x):
        c.events.append((QUEUE,vm.reg_read(CX),get(c.read(vm.reg_read(SP)+4,4))))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    entry=c.addr[QUEUE]
    c.v.hook_add(UC_HOOK_CODE,invoke,begin=entry,end=entry)
def queue(c,p,record,b):
    c.target=p;c.extent=40;c.params=0;c.bad.clear();c.extra=[];c.factory=False;c.events.clear()
    c.write(p-16,b)
    if c.mode=='R':c.call(QUEUE,p,args=(record,))
    else:
        entry=c.img.symbols['_reset_queue']
        check(c.img.code(entry) and entry in c.img.starts and entry not in (c.addr[QUEUE],c.addr[OWNER]),'unexpected queue caller')
        c.addr[entry]=entry
        c.call(entry,args=(p,record),pop=0)
    want=bytearray(b);want[16:56]=bytes(40);put(want,16,record);put(want,32,p)
    check(c.events==[(QUEUE,p,record)] and c.read(p-16,len(b))==want and not c.bad,'external record path')
    return bytes(want)
def verify(seed,n):
    plan,cpus=start();hs={m:hashlib.sha256()for m in cpus};counts=Counter()
    _,extra=start()
    for c in extra.values():setup_queue(c)
    for c in cpus.values():setup(c,plan);arm(c)
    for f in FACTORY:
        r=keyed(seed,'binding-'+hex(f));size=profile(f)[0]
        for j in range(n):
            p=DATA+0x1000+16*r.randrange(48);side=(j//2)%2;depth=j%3
            b=r.randbytes(size+32);ctx,vals=scene(r,j);initial=r.randbytes(72)
            record=0 if j%4==0 else DATA+0x24000+16*r.randrange(64)
            for m,c in cpus.items():
                try:
                    q=queue(extra[m],p,record,initial)
                    result=q+journey(c,f,b,ctx,vals,p,side,depth,j,counts)
                except Exception as exc:raise ValueError((hex(f),m,j,str(exc),c.events,c.bad[:3]))from exc
                if m=='R':want=result
                check(want==result,'clock window '+str((hex(f),j,m,mismatch(want,result))))
                hs[m].update(result)
            counts[hex(f)]+=1;counts['record_live'if record else'record_empty']+=1
    result={m:h.hexdigest()for m,h in hs.items()}
    return dict(summary=dict(windows=n*len(FACTORY),cases=n*len(FACTORY),roots=len(FACTORY),
        invocations=sum(c.calls for c in cpus.values())+sum(c.calls for c in extra.values()),failures=0,additional_credit=0),history=counts,
        hashes=result,expected=result['R'],differences={})
if __name__=='__main__':print(json.dumps(verify(sys.argv[1],int(sys.argv[2]))))
