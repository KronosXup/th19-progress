"""Exercise the caller through the real repeated queue operations, with explicit observer boundaries.
Both builds stop at the same external allocation, list, notification and job calls as the original.
Guards execute normally. Only the original needs OS thread / SRW responses. No online subsystem runs."""
import sys
sys.path[:0]=['/judge','/libpy']
from input_probe import *
from unicorn import UC_HOOK_CODE
PAIR_ADDR=ORIGIN+PAIR
CHECK=0x4493b0
APPEND=0x40ae00
ALLOC=0x433420
CAPTURE=0x4320d0
NOTIFY=0x432b30
DRAIN=0x432ee0
ENTER,LEAVE=0x46230c,0x46231d
OWNER=0x5d1c28
STORE=0x5d1c2c
BARRIER,TASK=0x62b018,0x62afb8
KERNEL=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
CLEAN=word(0x101)+bytes(36)+word(-1)+word(0)
RESTART=0x432b00
CODES={0x55eee0:4,0x55efa0:2,0x55f070:1,0x563230:3,0x5632f0:5,0x5633c0:6}
GLOBAL_IDS=(0x55efa0,0x563230,0x5632f0)
STEPS={0x55f110:0x55f6c0,0x55f370:0x561c30,0x55f5e0:0x5624d0}
EVENTS={0x560da0:5,0x560e50:1}
CONSUME=0x560f00
EXTRA=(RESTART,*CODES,*STEPS,*EVENTS,CONSUME)
PORT=0x3500000
SHADOW=0x1420
STORE_PTR=ORIGIN+0x1500
REGION=0x1640
def setup(c,more=()):
    v=c.v
    c.guards={c.addr[BARRIER]:0,c.addr[TASK]:1};c.events=[];c.locked=set();c.stack=[];c.outside=[]
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_write(c.addr[OWNER],word(PAIR_ADDR));v.mem_write(c.addr[STORE],word(STORE_PTR))
    for address in c.guards:
        check(address>=c.img.code_end,'guard in code')
        v.mem_protect(address&~4095,((address+48+4095)&~4095)-(address&~4095),UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(address,CLEAN)
    def watch(v,k,p,n,val,data):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if ORIGIN<=p and p+n<=ORIGIN+REGION:return
        if any(z<=p and p+n<=z+48 for z in c.guards):return
        c.outside.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    def intercept(v,p,n,k):
        sp=v.reg_read(SP);self=v.reg_read(CX)
        def arg(i):return get(c.read(sp+i*4,4))
        def done(ret=0,count=0):
            v.reg_write(AX,ret&MASK);v.reg_write(CX,0x11335577);v.reg_write(DX,0x22446688)
            v.reg_write(SP,sp+4+4*count);v.reg_write(IP,arg(0))
        if k in (ENTER,LEAVE):
            target=arg(1);i=c.guards[target]
            if k==ENTER:
                check(i==len(c.stack),'unexpected acquisition');c.stack.append(i)
            else:check(c.stack.pop()==i,'non-LIFO release')
            c.events.append(('enter'if k==ENTER else'leave',i))
            return
        if k==DRAIN:
            check(not c.stack and self==PAIR_ADDR,'wrong reset receiver')
            c.events.append(('drain',get(c.read(self+0x70,4)),c.read(self+0xe48,16).hex(),c.read(self+0xecc,32).hex()))
            done();return
        check(c.stack and all(get(c.read(c.addr[q]+44,4))==1 for q in (BARRIER,TASK)[:len(c.stack)]),'unprotected service')
        if k==CHECK:
            check(self==STORE_PTR+0x10,'condition receiver')
            c.events.append(('condition',int(get(c.read(self+0x158,4))==15)))
        elif k==APPEND:
            off=self-PAIR_ADDR;key=arg(1)
            check(off in (0xeb4,0xf28),'unexpected list')
            if off==0xeb4:
                check(key==ORIGIN+SHADOW,'wrong pointer to outbound frame')
                c.events.append(('append',off,c.read(key,16).hex()))
            else:c.events.append(('append',off,key))
            done(count=1)
        elif k==CAPTURE:
            size=arg(1);ptr=arg(2)
            check(size in (4,12,16) and (STACK-65536<=ptr<=STACK-size or PAIR_ADDR<=ptr<=PAIR_ADDR+0x1200-size),'bad local event')
            c.events.append(('event',c.read(ptr,size).hex()))
            done(count=2)
        elif k==NOTIFY:
            check(self==PAIR_ADDR,'notify receiver')
            c.events.append(('notify',));done()
        elif k==ALLOC:
            c.events.append(('alloc',arg(1)));done(ORIGIN+SHADOW,1)
        elif k in STEPS.values():
            check(self==PAIR_ADDR and c.stack==[0,1],'task not double-guarded')
            c.events.append(('step',hex(k),c.result));done(c.result)
        else:raise ValueError('unsupported observer boundary '+hex(k))
    for k in (ENTER,LEAVE,CHECK,APPEND,ALLOC,CAPTURE,NOTIFY,DRAIN,*STEPS.values(),*more):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,intercept,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,i):
            sp=v.reg_read(SP)
            if i:
                address=get(c.read(sp+4,4))-8
                check(address in c.guards and (address in c.locked)==(i==2),'unexpected OS lock')
                if i==1:c.locked.add(address)
                else:c.locked.remove(address)
            v.reg_write(AX,41 if not i else 0);v.reg_write(SP,sp+(8 if i else 4));v.reg_write(IP,get(c.read(sp,4)))
        for i,name in enumerate(KERNEL):
            items=[a for a,item in c.img.imports.items() if item==('kernel32.dll',name)]
            check(len(items)==1,'unexpected import')
            p=PORT+16*i;v.mem_write(items[0],word(p));v.hook_add(UC_HOOK_CODE,system,i,begin=p,end=p)
    c.v.hook_del(c.hook)
def emit(events,payload):
    events.append(('event',payload.hex()));events.append(('notify',))
def consuming(d,j,r):
    # Independently vary gate and queue states, including delayed, blocked, empty and nonempty cases.
    which=j%12
    side=1 if which==0 else 0
    n1=0 if which==1 else 1+r.randrange(8)
    n0=0 if which==4 else 1+r.randrange(8)
    wait=(0,9,10,11,80)[(j//12)%5]
    if which==3:wait=10
    number=wait+2 if which==3 else max(1,wait-1)
    enabled=which!=2
    flags=(get(d,PAIR+0x70)&~0x404)|(4 if enabled else 0)|(0x400 if j&1 else 0)
    blocked=(j//5)&1;threshold=0 if which==5 else r.randint(1,5);remaining=r.randint(0,6)
    for at,val in [(0x11fc,side),(0x48,wait),(0x70,flags),(0x68,blocked),(0xe24,threshold),(0xea4,remaining)]:put(d,PAIR+at,val)
    for k,n in enumerate([n0,n1]):
        put(d,count_pos(k),n)
        for i in range(10):put(d,position(k,i)+4,number+i+k)
    if which==6:put(d,PAIR+0xe68,get(d,PAIR+0xe4c))
    out=bytearray(d);log=[]
    if side:return out,0,'other_side',log
    if not n1:return out,1,'empty_second',log
    if not enabled:return out,0,'inactive',log
    if wait>=10 and wait<number-1:return out,1,'too_early',log
    prev=PAIR+0xe64;live=PAIR+0xe48
    if get(out,prev+4)!=get(out,live+4):out[prev:prev+16]=out[live:live+16]
    if not n0:return out,1,'empty_first',log
    slots=[position(i,0)for i in range(2)]
    # Pop via the independent list model, keeping the last-known area as the destination.
    for i in range(2):pop(out,i,QUEUE+0xf0+12*i)
    key=(get(out,live)&0xffff8023)|(get(d,slots[0])&0x780)|(get(d,slots[1])&0x7800)|0x23
    entry=word(key)+word(get(d,slots[1]+4))+word(get(d,slots[0]+8))+word(get(d,slots[1]+8))
    out[live:live+16]=entry
    if wait<10:out[prev:prev+16]=entry
    out[SHADOW:SHADOW+16]=entry
    log=[('alloc',key),('append',0xeb4,entry.hex())]
    if flags&0x400:emit(log,out[prev:prev+16])
    if not blocked:
        put(out,live,key|0x40 if threshold>0 and remaining>=threshold else key&~0x40)
        emit(log,out[live:live+16])
    put(out,PAIR+0x70,flags|0x400);put(out,PAIR+0x6c,60)
    return out,0,'delivered_'+str((wait<10,blocked,bool(flags&0x400),bool(get(out,live)&0x40))),log
def build_event(r,j,a,src):
    d=bytearray(src);side=(j//3)%2;flags=(get(d,PAIR+0x70)&~1)|(j%2)
    put(d,PAIR+0x70,flags);put(d,PAIR+0x11fc,side)
    condition=(j//2)%2;result=r.getrandbits(32)
    params=dict(ecx=PAIR_ADDR);events=[];ans=None
    out=bytearray(d)
    if a==RESTART:
        events=[('drain',flags,bytes(16).hex(),bytes(32).hex())]
        out[PAIR+0xe48:PAIR+0xe58]=bytes(16)
        out[PAIR+0xecc:PAIR+0xeec]=bytes(32)
        put(out,PAIR+0x70,flags&~0x463c)
        reset(out);kind='restart'
    elif a in CODES:
        if a in GLOBAL_IDS:params['ecx']=PAIR_ADDR+0x441
        k=CODES[a]
        if not flags&1:
            if k in (2,3,4,5):
                events.append(('condition',condition))
                if condition:events.append(('append',0xf28,6))
            events.append(('append',0xf28,k))
            if k==2:flags|=0x8000
            if k==5:flags&=~0x8000
        if k in (2,3,4):flags&=~0x10000
        if k==5:flags|=0x10000
        if k==6:flags&=~0x8000
        put(out,PAIR+0x70,flags)
        kind='request_'+str((k,flags&1,condition))
    elif a in STEPS:
        params=dict(ecx=PAIR_ADDR+8,args=(PAIR_ADDR,),pop=0)
        events=[('enter',1),('step',hex(STEPS[a]),result),('leave',1)]
        ans=result;kind='callback'
    elif a in EVENTS:
        emit(events,word(side<<4|EVENTS[a]));ans=0;kind='event_'+str(side)
    else:
        check(a==CONSUME,'unexpected test entry')
        out,ans,kind,events=consuming(d,j,r)
    if a!=RESTART:events=[('enter',0),*events,('leave',0)]
    return bytes(d),params,bytes(out),ans,events,kind,condition,result
def evaluate(seed,n,extra=EXTRA,sample=build_event,prepare=setup):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():prepare(c)
    for a in extra:
        h=hex(a);row=plan['procedures'][h]
        r=keyed(seed,h);src=r.randbytes(REGION);bad=0;stats=Counter();paths=Counter()
        ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus}
        hooks={};length={}
        for m,c in cpus.items():
            p=c.addr[a];length[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length[m]-1)
        for j in range(n):
            before,params,after,ret,events,kind,condition,result=sample(r,j,a,src)
            paths[kind]+=1;stats.update(x[0]for x in events)
            goal=after+repr((ret,events)).encode();ref.update(goal)
            for m,c in cpus.items():
                c.condition=condition;c.write(STORE_PTR+0x168,word(15 if condition else 1));c.result=result;c.events.clear();c.write(ORIGIN,before)
                v=c.call(a,**params,clobber=j,limit=80000)
                final=c.read(ORIGIN,REGION)
                got=final+repr((v if ret is not None else None,c.events)).encode();tracks[m].update(got)
                check(not c.outside and not c.locked and not c.stack and all(c.read(z,48)==CLEAN for z in c.guards)and get(c.read(0,4))==MASK,'guard or write boundary '+h+' '+m+' '+str(c.outside[:2]))
                if got!=goal:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,which=kind,offset=mismatch(after,final),returns=[ret,v],expected=events,observed=c.events[:]))
        visited={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);visited[m]=c.seen(a,length[m])['blocks']
        obs[h]=dict(cases=n,models=row['details']['models'],failures=bad,paths=paths,stats=stats,
                    expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in tracks.items()},blocks=visited,
                    same_observed_blocks=visited['R']==visited['A']==visited['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1],int(sys.argv[2]))))
