"""Manager queue and retirement checks including distinct owners, cross-list children, disabled clocks,
nonzero pending values, already retired records, and both paused and unpaused task callbacks."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
MGR=0x10000000
FREE=MGR+0x64c076c
N=12
WIDTH=0x64c
SIZE=0x754+N*WIDTH
EXTRA=DATA+0x6000
PAUSE_STATE=EXTRA+0x400
G=0x62aec8
PAUSE=0x5d1a54
MANAGER=0x5d19bc
SPEED=0x5c6418
ENTER=0x46230c
LEAVE=0x46231d
PRIMARY=0x4cce00
SECONDARY=0x4cccc0
ADVANCE=0x4bd660
RETIRE=0x4ccaf0
RECYCLE=0x4cbbd0
TASK=(0x4cc980,0x4cca30)
METHOD=(0x4ccc10,0x4ccd60)
ROOTS=(*TASK,*METHOD,PRIMARY,SECONDARY,RETIRE)
INIT=word(0x101)+bytes(36)+word(-1)+word(0)
KERNEL=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
PORT=0x3500000
def slot(i):return 0x754+i*WIDTH
def address(i):return MGR+slot(i)
def setup(c):
    v=c.v
    for a,n in [(0,4096),(MGR,(SIZE+4095)&~4095),(FREE&~4095,4096)]:v.mem_map(a,n,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0x24,word(41));v.mem_write(0,word(MASK))
    c.regions=[(MGR,SIZE),(FREE,0x120),(EXTRA,0x600),(c.addr[SPEED],4),(c.addr[G],48)]
    for k,n in [(SPEED,4),(G,48)]:
        p=c.addr[k];check(p>=c.img.code_end,'writable pages')
        v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[MANAGER],word(MGR));v.mem_write(c.addr[G],INIT)
    c.log=[];c.outside=[];c.locked=False;c.depth=0
    def write(v,k,p,n,val,arg):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if not any(a<=p and p+n<=a+s for a,s in c.regions):c.outside.append([hex(p),n])
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    def observe(v,p,n,k):
        sp=v.reg_read(SP)
        if k in (ENTER,LEAVE):
            check(get(c.read(sp+4,4))==c.addr[G],'wrong guard')
            c.depth+=1 if k==ENTER else -1
            check(c.depth==(1 if k==ENTER else 0),'depth')
            c.log.append((hex(k),))
        else:
            q=get(c.read(sp+4,4))if k in (RETIRE,RECYCLE)else v.reg_read(CX)
            c.log.append((hex(k),q))
    for k in (PRIMARY,SECONDARY,ENTER,LEAVE,ADVANCE,RECYCLE,RETIRE):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,k):
            sp=v.reg_read(SP)
            if k:
                check(get(c.read(sp+4,4))==G+8 and c.locked==(k==2),'bad OS lock')
                c.locked=k==1
            v.reg_write(AX,41 if not k else 0);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
        for j,name in enumerate(KERNEL):
            q=[a for a,item in c.img.imports.items()if item==('kernel32.dll',name)]
            check(len(q)==1,'system import')
            p=PORT+j*16;v.mem_write(q[0],word(p));v.hook_add(UC_HOOK_CODE,system,j,begin=p,end=p)
def fixture(r,j,a):
    base=bytearray(r.randbytes(SIZE));free=bytearray(r.randbytes(0x120));extra=bytearray(r.randbytes(0x600))
    speed=word(fbits(r.choice([0,.25,.5,1.,1.5])))
    flags=(j//2)&7 if j<32 else r.getrandbits(32);ph=0 if j%5==0 else PAUSE_STATE
    put(extra,0x540,flags);put(base,0x710,0)
    free[:20]=bytes(20);extra[:16]=bytes(16)
    slots=r.sample(range(N),N);used=1+j%N if a==RETIRE else j%(N+1)
    if j==0 and a!=RETIRE:used=N
    ids=slots[:used];spares=slots[used:];side=j%2;target=j%4
    heads=[[]for k in range(4)]
    for i,u in enumerate(ids):
        group=target if j%4==0 else (i+target)%4
        heads[group].append(u)
    membership={v:k for k,q in enumerate(heads)for v in q}
    children={v:[]for v in ids};parent={}
    for i,v in enumerate(ids):
        if i and (a==RETIRE or r.random()<.48):
            prev=ids[0]if j%3==0 else r.choice(ids[:i])
            children[prev].append(v);parent[v]=prev
    def link(d,k,me,next,prev,owner=0):d[k:k+16]=word(me)+word(next)+word(prev)+word(owner)
    for i in slots:
        p=slot(i);q=address(i);live=i in membership
        base[p+0x644]=int(live);put(base,p+0x648,i)
        link(base,p+0x634,q,0,0)
        if not live:continue
        put(base,p+0x4d8,(r.randint(1,65535)<<16)+i);put(base,p+0x4dc,i)
        put(base,p+0x508,MGR+0x714+32*(membership[i]//2))
        put(base,p+0x2c,-1);put(base,p+0x4bc,r.choice([0,0x100,16]))
        put(base,p+0x56c,fbits(r.choice([0.,-.5,.5,.875])))
        for off in [0x5f8,0x600,0x570,0x574,0x454]:put(base,p+off,0)
        for k in range(5):link(base,p+0x50c+16*k,q,0,0)
        put(base,p+0x578,r.choice([0,1,1,2,3])if j%3 else 1)
        put(base,p+0x564,address(parent[i])if i in parent else 0)
        put(base,p+0x568,address(parent[i])if i in parent else 0)
        put(base,p+0x55c,EXTRA+0x240);put(base,p+0x560,r.randrange(1,0xffff))
    for k,order in enumerate(heads):
        start=0x714+32*(k//2)+8*(k%2);links=[address(i)+0x50c for i in order]
        put(base,start,links[0]if order else 0);put(base,start+4,links[-1]if order else 0)
        for ix,i in enumerate(order):link(base,slot(i)+0x50c,address(i),(links+[0])[ix+1],links[ix-1]if ix else 0)
    for par,nodes in children.items():
        head=address(par)+0x53c;prev=head;owner=EXTRA+0x40+par*32 if (j+par)%3 else 0
        for i in nodes:
            child=address(i)+0x52c;put(base,prev-MGR+4,child)
            link(base,child-MGR,address(i),0,prev,owner)
            prev=child
        if owner:put(extra,owner-EXTRA+16,prev)
    def set_free(order):
        head=FREE
        for i in order:
            current=address(i)+0x634
            if head==FREE:put(free,4,current)
            else:put(base,head-MGR+4,current)
            put(base,current-MGR+8,head);put(base,current-MGR+4,0)
            head=current
    set_free(spares)
    prior=(bytes(base),bytes(free),bytes(extra),speed,INIT)
    trace=[];pending=[]
    def retire(i):
        trace.append((hex(RETIRE),address(i)))
        for ch in tuple(children[i]):retire(ch)
        offset=slot(i)
        if get(base,offset+0x578)!=2:
            pending.insert(0,i);link(base,offset+0x54c,address(i),0,0)
        put(base,offset+0x578,2);base[offset+0x55c:offset+0x56c]=bytes(16)
        if i in parent:
            par=parent.pop(i);children[par].remove(i)
            n=offset+0x52c;next,prev,owner=struct.unpack_from('<3I',base,n+4)
            put(base,prev-MGR+4,next)
            if next:put(base,next-MGR+8,prev)
            if owner and get(extra,owner-EXTRA+16)==MGR+n:put(extra,owner-EXTRA+16,prev)
            base[n+4:n+16]=bytes(12)
    def run_list(k):
        trace.append((hex(SECONDARY if k%2 else PRIMARY),MGR+0x714+(k//2)*32))
        for i in heads[k]:
            p=slot(i);base[p+0x55c:p+0x564]=bytes(8)
            state=get(base,p+0x578)
            if state==1:retire(i)
            if state==0:trace.append((hex(ADVANCE),address(i)))
        for i in pending:
            trace.append((hex(RECYCLE),address(i)))
            p=slot(i);g=membership[i];hd=0x714+(g//2)*32+(g%2)*8
            heads[g].remove(i);next=get(base,p+0x510);prev=get(base,p+0x514)
            if next:put(base,next-MGR+8,prev)
            else:put(base,hd+4,prev)
            if prev:put(base,prev-MGR+4,next)
            else:put(base,hd,next)
            base[p+0x510:p+0x51c]=bytes(12);base[p+0x644]=0
            put(base,p+0x4d8,0);put(base,p+0x2c,-1)
            spares.insert(0,i)
        pending.clear();set_free(spares)
    if a==RETIRE:
        retire(ids[0]);q=EXTRA
        for i in pending:
            cur=address(i)+0x54c
            if q==EXTRA:put(extra,4,cur)
            else:put(base,q-MGR+4,cur)
            put(base,cur-MGR+8,q);q=cur
        params=dict(ecx=MGR,args=(address(ids[0]),EXTRA))
    elif a in (PRIMARY,SECONDARY):
        run_list(2*side+(a==SECONDARY))
        params=dict(ecx=MGR+0x714+side*32)
    else:
        params=dict(args=(MGR,),pop=0)if a in TASK else dict(ecx=MGR)
        if not(a==0x4cca30 and ph and flags&2 and flags&5):
            trace.append((hex(ENTER),))
            second=a in (0x4cc980,0x4ccc10)
            if second:put(base,0xd4,0)
            run_list(int(second));run_list(2+int(second))
            trace.append((hex(LEAVE),))
    return prior,ph,params,(bytes(base),bytes(free),bytes(extra),speed,INIT),trace,(1 if a in TASK+METHOD else None)
def payload(data,events,ret):return b''.join(data)+repr((events,ret)).encode()
def test(seed,count):
    plan,cpus=start();obs={};errors={};total=0
    for c in cpus.values():setup(c)
    for a in ROOTS:
        h=hex(a)
        if h not in plan['procedures']:continue
        row=plan['procedures'][h];r=keyed(seed,h);bad=0
        digests={m:hashlib.sha256()for m in cpus};reference=hashlib.sha256();counts=Counter()
        for j in range(count):
            data,ph,params,want,trace,ret=fixture(r,j,a);desired=payload(want,trace,ret)
            total+=1;reference.update(desired);counts.update(x[0]for x in trace);counts['skipped']+=not trace
            for m,c in cpus.items():
                for (p,n),d in zip(c.regions,data):check(len(d)==n,'buffer mismatch');c.v.mem_write(p,d)
                c.v.mem_write(c.addr[PAUSE],word(ph));c.log.clear()
                answer=c.call(a,**params,limit=200000,clobber=j)
                check(not c.locked and not c.depth and c.read(0,4)==word(MASK),'unfinished phase')
                raw=tuple(c.read(p,n)for p,n in c.regions)
                result=payload(raw,c.log,answer if ret is not None else None)
                digests[m].update(result)
                if result!=desired or c.outside:
                    bad+=1
                    reason=dict(frame=j,ret=[answer,ret]if ret is not None else None,escape=c.outside[:3])
                    for idx,(s,t)in enumerate(zip(want,raw)):
                        if s!=t:
                            q=mismatch(s,t);reason.update(region=idx,offset=hex(q),field=hex((q-0x754)%WIDTH)if not idx and q>=0x754 else None,original=s[q:q+12].hex(),got=t[q:q+12].hex());break
                    if c.log!=trace:reason.update(wanted=trace[:8],observed=c.log[:8])
                    errors.setdefault(h,{}).setdefault(m,reason);c.outside.clear()
        blocks={}
        for m,c in cpus.items():
            begin=c.addr[a];width=row['length']if m=='R'else c.img.procs[begin][0][1]
            seen=sorted((z-begin,l)for z,l in c.blocks if begin<=z<begin+width)
            check(seen and all(off+n<=width for off,n in seen),'root control flow')
            c.blocks.clear();blocks[m]=seen
        obs[h]=dict(cases=count,failures=bad,counts=counts,models=row['details'].get('models',[]),expected=reference.hexdigest(),
            hashes={m:z.hexdigest()for m,z in digests.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=total,invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(o['failures']for o in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
