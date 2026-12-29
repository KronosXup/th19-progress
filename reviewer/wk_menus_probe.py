"""Both menu initializers and the existing 40A670 selector on the same image."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
from screen_tasks_probe import seed_lists
import screen_tasks_vm as machinery
import wk_thunks_probe as members
import fields_probe as previous
from wk_screenflow_visual import note,report,covered
SMALL,BIG,CHOOSE=0x537580,0x51aaf0,0x40a670
HANDLERS={SMALL:(0x536a30,0x536a20),BIG:(0x519760,0x519750)}
PASSIVE=0x519750
OWNER=DATA+0x5400;WIDTH=0x260
INPUT=DATA+0x6210;VT=DATA+0x6280
ENABLED=PORT+0x730
def prepare(c,plan):
    c.task_mode=True;c.held_tasks=[];c.locks=[];c.tasks=[];c.new=0;c.private=[]
    c.reverse={c.addr[k]:k for pair in HANDLERS.values()for k in pair}
    def tick(q,k):
        if k==CHOOSE:
            arg=get(q.read(q.v.reg_read(SP)+4,4))
            check(q.v.reg_read(CX)==OWNER+20,'selection receiver')
            q.trace.append(('select',arg));return
        machinery.hook(q,k)
    def watch(q,p,n,x):
        for k in (CHAIN,ALLOC):
            if q.addr[k]<=p and p+n<=q.addr[k]+48:return
        if q.mode!='R' and (q.store<=p and p+n<=q.store+132 or q.heap<=p and p+n<=q.heap+144):return
        if OWNER<=p and p+n<=OWNER+WIDTH:
            q.trace.append(('write',p-OWNER,n,x&((1<<(8*n))-1)));return
        if POOL<=p and p+n<=POOL+CAP or MANAGER<=p and p+n<=MANAGER+MN:return
        q.bad.append((p,n))
    host.setup(c,tick,watch)
    def prepare_global(p,n):
        lo=p&~4095;check(lo>=c.img.code_end,'data protection')
        c.v.mem_protect(lo,((p+n+4095)&~4095)-lo,UC_PROT_READ|UC_PROT_WRITE)
    for k in (CHAIN,ALLOC):prepare_global(c.addr[k],48)
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        prepare_global(c.store,132);prepare_global(c.heap,144)
    for k in (NATIVE_NEW,ALLOCATE,TASK_NEW,ADD_DRAW,ADD_STEP,CHOOSE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,lambda v,q,n,a:tick(c,a),k,begin=p,end=p)
    def enable(v,p,n,_):
        sp=v.reg_read(SP)
        check(v.reg_read(CX)==OWNER and c.addresses==[POOL,POOL+48] and not c.locks,'published before enable')
        for i,ptr in enumerate(c.addresses):
            check(get(c.read(OWNER+8+i*4,4))==ptr and get(c.read(ptr+36,4))==OWNER,'owner backlink')
        c.trace.append(('enable',get(c.read(OWNER+20,4)),get(c.read(OWNER+0xe4,4))))
        c.write(OWNER+4,word(get(c.read(OWNER+4,4))^0x800))
        v.reg_write(AX,0x98db78ed);v.reg_write(CX,0x549ac945);v.reg_write(DX,0x63775522)
        v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
    c.v.hook_add(UC_HOOK_CODE,enable,begin=ENABLED,end=ENABLED)
    c.write(VT,word(0)+word(ENABLED))
def source(r,j,h,chain=False):
    manager=seed_lists(r,j);buf=bytearray(r.randbytes(WIDTH))
    count=8 if chain else (0,1,2,3,4,8,12,16,17,64)[j%10]
    blocked=([0,1,3,6] if chain else r.sample(range(count),min(j%17,max(0,count-1))))
    if not chain and count>=4 and j%6==4:blocked=[2,1,0]
    for k,val in ((0,VT),(8,0),(12,0),(0x1c,count),(0xe4,0),(0xe8,len(blocked))):put(buf,k,val)
    for i,val in enumerate(blocked):put(buf,0xa4+i*4,val)
    first=0xec if h==SMALL else 0x1c8
    for i,off in enumerate((first,first+32,first+52)):
        put(buf,off+16,(get(buf,off+16)&~1)|(0 if chain else (j>>i)&1))
        put(buf,off+12,0x74b40320+i)
    pos=word((0,0x80000000,0x80000001,0x3f800000)[j%4])+r.randbytes(8)
    return r.randbytes(CAP),bytes(manager),bytes(buf),pos
def expect(state,h,stats):
    pool,m,owner,pos=state;p=bytearray(pool);mgr=bytearray(m);o=bytearray(owner);events=[]
    def set_owner(off,x,n=4):
        o[off:off+n]=x.to_bytes(n,'little');events.append(('write',off,n,x))
    for i,fn in enumerate(HANDLERS[h]):
        rank=92 if i else 10;slot=POOL+i*48;node=slot+20
        if not i or h==SMALL:events.append((TASK_NEW,fn))
        events.extend(((ALLOCATE,40,4),(ENTER,ALLOC),(NATIVE_NEW,40,slot),(LEAVE,ALLOC),
                       (ADD_DRAW if i else ADD_STEP,slot,rank),(ENTER,CHAIN),(LEAVE,CHAIN)))
        prev=20+i*40
        while get(mgr,prev+4):
            k=get(mgr,prev+4)-MANAGER
            other=signed(get(mgr,get(mgr,k)-MANAGER))
            if other>=rank:
                if other==rank:stats['before_equal']+=1
                break
            prev=k
        after=get(mgr,prev+4)
        stats['head'if prev==20+i*40 else 'tail'if not after else 'middle']+=1
        if after:put(mgr,after-MANAGER+8,node)
        put(mgr,prev+4,node)
        for j,x0 in enumerate((rank,3,fn,0,0,slot,after,MANAGER+prev,0,OWNER)):put(p,48*i+4*j,x0)
        set_owner(8+i*4,slot)
    events.append(('enable',get(o,20),get(o,0xe4)));put(o,4,get(o,4)^0x800)
    events.append(('select',0));set_owner(20,0)
    count=get(o,28);disabled={get(o,0xa4+i*4) for i in range(get(o,0xe8))}
    pick=0
    while count and pick in disabled:
        pick+=1;set_owner(20,pick);stats['blocked']+=1
        check(pick<count,'fixture has no legal entry')
    stats['empty'if not count else 'selected']+=1
    set_owner(0xe4,1)
    clock=0xec if h==SMALL else 0x1c8
    for i,t in enumerate((clock,clock+32,clock+52)):
        flags=get(o,t+16);stats['timer%d_%d'%(i,flags&1)]+=1
        if not flags&1:
            for off,v in ((4,0),(8,0),(12,0),(16,flags|1)):set_owner(t+off,v)
        for off,v in ((4,0),(8,0),(0,MASK)):set_owner(t+off,v)
    set_owner(clock+20,int.from_bytes(pos[:8],'little'),8);set_owner(clock+28,get(pos,8))
    return (bytes(p),bytes(mgr),bytes(o),pos,((POOL,POOL+48),(40,40),(POOL,POOL+48),96,2)),0,events
def prime(c,state):
    stage(c,((),(),(),0,0))
    for addr,b in zip((POOL,MANAGER,OWNER,INPUT),state):c.write(addr,b)
    c.trace=[];c.os.clear();c.private=[];c.bad=[]
def snapshot(c):
    p=bytearray(c.read(POOL,CAP))
    for ptr in c.tasks:
        k=ptr+8-POOL;put(p,k,c.reverse[get(p,k)])
    return bytes(p),c.read(MANAGER,MN),c.read(OWNER,WIDTH),c.read(INPUT,12),book(c)
def call(c,h,state,j):
    prime(c,state);ret=c.call(h,ecx=OWNER,args=(INPUT,),clobber=j)
    validate(c);return snapshot(c),ret,c.trace[:]
def pack(z):
    (p,m,o,pos,book0),ret,events=z
    return p+m+o+pos+word(ret)+repr((book0,events)).encode()
def measure(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():prepare(c,plan)
    for h in HANDLERS:
        stats=Counter();r=keyed(seed,hex(h)+'/menus')
        truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
        for j in range(n):
            s=source(r,j,h);want=expect(s,h,stats)
            truth.update(pack(want))
            for m,c in cs.items():
                z=call(c,h,s,j);hashes[m].update(pack(z))
                if z!=want:
                    before=want[2];after=z[2]
                    i=next((i for i,v in enumerate(zip(before,after)) if v[0]!=v[1]),min(len(before),len(after)))
                    note(bad,h,m,j,dict(memory=[mismatch(x,y)for x,y in zip(want[0][:4],z[0][:4])],ret=z[1],first=i,
                                        expected=before[i:i+4],actual=after[i:i+4]))
        obs[hex(h)]=report(cs,plan,h,stats,n,bad,truth,hashes,['OS/heap support, supplied enable virtual method'])
    return obs,bad

def selector(seed):
    # Replay the independent existing fields test, including its original random stream and guards.
    plan,cpus=start();key=hex(CHOOSE)
    data=plan['procedures'][key];r=keyed(seed,key)
    ref=hashlib.sha256();sums={m:hashlib.sha256()for m in cpus}
    n=0
    for j,(buf,params,want,result)in enumerate(previous.selection(data['details'],r,4096)):
        guard=r.randbytes(32)
        src=guard[:16]+buf+guard[16:];out=guard[:16]+want+guard[16:]
        obj=DATA+64+4*r.randrange(1024)
        if j%16==14:obj=DATA+LIMIT-len(src)
        if j%16==15:obj=DATA
        ref.update(out+word(result))
        for m,c in cpus.items():
            c.write(obj,src)
            value=c.call(CHOOSE,obj+16,edx=j,args=params,clobber=j)
            actual=c.read(obj,len(src))
            check(actual==out and value==result,'historical selection')
            sums[m].update(actual+word(value))
        n+=1
    ranges={m:c.seen(CHOOSE,data['length'])for m,c in cpus.items()}
    check(n==4096 and ranges['R']==ranges['A']==ranges['B'],'legacy block coverage')
    return dict(cases=n,expected=ref.hexdigest(),hashes={m:x0.hexdigest()for m,x0 in sums.items()},failures=0,
                  same_observed_blocks=True,models=[],blocks=ranges,paths=dict(legacy=n))
def direct(seed,n):
    obs,bad=measure(seed,n)
    obs[hex(CHOOSE)]=selector(seed)
    count=sum(x['cases']for x in obs.values())
    return dict(summary=dict(roots=len(obs),cases=count,invocations=count*3,failures=len(bad)),observations=obs,differences=bad)
def check_passive(cs):
    ref=cs['R'].img.read(PASSIVE,16)
    pos=[]
    for m in 'AB':
        c=cs[m];fn=c.addr[PASSIVE];pos.append(fn-c.img.base)
        check([q[1]for q in c.img.procs[fn]]==[6] and min(t-fn for t in c.img.starts if t>fn)==16 and c.img.read(fn,16)==ref,'physical callback')
    check(pos[0]!=pos[1],'physical callback not moved')
    return dict(credit=0,debug=6,span=16,digest=sha(ref),moved=True)
def history(seed,n):
    plan,cs=start();callback_map=members.roots(plan)
    for c in cs.values():
        prepare(c,plan)
        members.install_members(c,{k:callback_map[k] for k in (*HANDLERS[SMALL],HANDLERS[BIG][0])})
    evidence=check_passive(cs);r=keyed(seed,'schedule-and-rewind')
    stats=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        h=(SMALL,BIG)[j%2]
        base=source(r,j,h,True);expected=expect(base,h,Counter())
        alter=bytearray(base[2]);put(alter,0xa4,5)
        wrong=(*base[:2],bytes(alter),word(get(base[-1])^0x80000000)+base[-1][4:])
        error=expect(wrong,h,Counter())
        for m,c in cs.items():
            prime(c,base)
            snap=snapshot(c)[:4]
            direct_run=call(c,h,snap,j);check(direct_run==expected,'first call')
            observed=[]
            for side,fn in enumerate(HANDLERS[h]):
                p=get(c.read(OWNER+8+4*side,4));arg=get(c.read(p+36,4))
                check(p==POOL+48*side and arg==OWNER and get(c.read(p+8,4))==c.addr[fn],'chain registration')
                if fn==PASSIVE:
                    ret=c.call(fn,args=(arg,),pop=0,clobber=j);check(ret==1,'passive task');trace=(fn,ret)
                    stats['passive']+=1
                else:
                    reply=(0,1,2,MASK)[j%4]
                    ret,member,obj,slot=members.invoke(c,fn,arg,reply,j)
                    check(obj==OWNER and member==callback_map[fn],'registered owner')
                    trace=(fn,member,ret,slot);stats['member']+=1
                check(snapshot(c)==expected[0]and not c.bad,'callback changed menu')
                observed.append(trace)
            forecast=call(c,h,wrong,j)
            check(forecast==error and get(forecast[0][2],20)==0 and get(expected[0][2],20)==2,'selection control')
            corrected=call(c,h,snap,j);check(corrected==direct_run,'restore')
            stats['corrected']+=1
            # Keep a published flag without restoring the associated timer slot.
            t=(0xec if h==SMALL else 0x1c8)+16
            stale=paint(snap[2],t,get(forecast[0][2],t))
            diff=call(c,h,(*snap[:2],stale,snap[3]),j)
            check(diff[0][2]!=expected[0][2] and diff[2]!=expected[2],'timer omission');stats['omitted_timer']+=1
            diff=call(c,h,(*snap[:2],wrong[2],snap[3]),j)
            check(diff[0][2]!=expected[0][2] and get(diff[0][2],20)==0,'exclusion omitted');stats['omitted_exclusions']+=1
            diff=call(c,h,(*snap[:3],wrong[3]),j)
            check(diff[0][2]!=expected[0][2] and diff[2]!=expected[2],'position omitted');stats['omitted_position']+=1
            raw=pack(corrected)+pack(forecast)+repr(observed).encode();hashes[m].update(raw)
            if m=='R':truth.update(raw)
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),history=stats,expected=truth.hexdigest(),
            hashes={m:t.hexdigest()for m,t in hashes.items()},differences={},additional_credit=0,passive=evidence)
if __name__=='__main__':print(json.dumps({'direct':direct,'history':history,'selector':lambda seed,n:dict(summary={'cases':4096},observations={hex(CHOOSE):selector(seed)})}[sys.argv[3]](sys.argv[1],int(sys.argv[2]))))
