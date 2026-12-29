"""Four complete random-state objects. Verify exact seed normalization and the order of all stores.
The owning link, branch flags and actual metadata getter execute in each CPU. External events are observed."""
import sys
sys.path[:0]=['/judge','/libpy']
from live_events import *
SEED=0x563600
APPLY=0x560b90
NEXT=0x402540
BOUNDED=0x402630
STREAM=0x62aef8
STATES=(0x5c65f0,0x5c6608,0x5c6620,0x5c6638)
META=0x4493e0
META_OBJ=0x1580
READ_META=0x40fb20
ROUND=0x62bb10
INITIAL=struct.pack('<6I',0,1,0,0xffff00,0,0)
MASK31=0x7fffffff
AXES=(0,1,2,2147483646,2147483647,2147483648,4294967293,4294967294,4294967295,0xffff00,0x80010000,1234567)
EXTENDED_STATES=(SEED,APPLY)
def setup(c,more=()):
    v=c.v
    c.guards={c.addr[BARRIER]:0,c.addr[TASK]:1,c.addr[STREAM]:2};c.events=[];c.locked=set();c.stack=[];c.outside=[]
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
        for i,x in enumerate(STATES):
            z=c.addr[x]
            if z<=p and p+n<=z+24:
                c.mutations.append((i,p-z,n,val&((1<<(n*8))-1)));return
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
                check((i==0 or i==2) and not c.stack,'unexpected acquisition');c.stack.append(i)
            else:check(c.stack.pop()==i,'non-LIFO release')
            c.events.append(('enter'if k==ENTER else'leave',i))
            return
        if k==DRAIN:
            check(not c.stack and self==PAIR_ADDR,'wrong reset receiver')
            c.events.append(('drain',get(c.read(self+0x70,4)),c.read(self+0xe48,16).hex(),c.read(self+0xecc,32).hex()))
            done();return
        check(c.stack==[0] and get(c.read(c.addr[BARRIER]+44,4))==1,'unprotected service')
        if k==META:
            check(self==STORE_PTR+0x10,'metadata receiver')
            c.events.append(('metadata',get(c.read(PAIR_ADDR+0xecc,4))))
            done(ORIGIN+META_OBJ)
        elif k==CHECK:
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
            check(size in (4,12,16,32) and (STACK-65536<=ptr<=STACK-size or PAIR_ADDR<=ptr<=PAIR_ADDR+0x1200-size),'bad local event')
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
    for k in (ENTER,LEAVE,CHECK,APPEND,ALLOC,CAPTURE,NOTIFY,DRAIN,META,*STEPS.values(),*more):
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
    c.mutations=[]
    for x in STATES:
        z=c.addr[x]
        check(z>=c.img.code_end and c.read(z,24)==INITIAL,'initial random layout')
        v.mem_protect(z&~4095,((z+24+4095)&~4095)-(z&~4095),UC_PROT_READ|UC_PROT_WRITE)
        for i in range(1,6):check(c.addr[x+4*i]==z+4*i,'incorrect random field')
    c.v.hook_del(c.hook)

def state_bytes(c):return b''.join(c.read(c.addr[x],24)for x in STATES)
def put_states(c,old):
    for i,a in enumerate(STATES):c.v.mem_write(c.addr[a],old[24*i:24*i+24])
def state_model(old,x,y):
    after=bytearray(old);history=[]
    for i,raw in enumerate([x,y,x,y]):
        fields=((20,raw),(8,0),(12,0xffff00),(16,0xffff00),(4,(raw%MASK31)or 1))
        for off,val in fields:
            put(after,i*24+off,val)
            history.append((i,off,4,val))
    return bytes(after),history
def source(r,j,a,base):
    d=bytearray(base);old=r.randbytes(96)
    options=tuple(r.getrandbits(32)for k in range(3))
    left,right=(AXES[j%12],AXES[(j//12)%12])if j<144 else(r.getrandbits(32),r.getrandbits(32))
    side=0 if j<144 or j%5 else 1
    put(d,PAIR+0x11fc,side)
    address=0xf14 if a==SEED else 0xe28
    put(d,PAIR+address,left);put(d,PAIR+address+4,right)
    put(d,PAIR+0xe24,j%4)
    after=bytearray(d);log=[]
    expected,writes=state_model(old,left,right)
    if a==APPLY:
        log=[('enter',0)]
        if side:expected=old;writes=[]
        else:
            block=PAIR+0xecc
            flag=get(d,block)&~0x10
            log.append(('metadata',flag))
            data=word(flag&~15)+word(left)+word(right)+word(j%4)+word(get(d,META_OBJ+4))+b''.join(map(word,options))
            after[block:block+32]=data
            put(after,PAIR+0xf14,left);put(after,PAIR+0xf18,right)
            put(after,PAIR+0x38,0)
            emit(log,data)
        log.append(('leave',0))
    kind='unchanged'if not writes else 'normalized_zero'if left%MASK31==0 or right%MASK31==0 else 'reduced'if max(left,right)>MASK31 else 'preserved'
    return bytes(d),old,options,bytes(after),expected,writes,log,kind
def records(buffer,states,stores,events):return buffer+states+repr((stores,events)).encode()
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a in EXTENDED_STATES:
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);src=r.randbytes(REGION)
        hooks={};sizes={};stats=Counter();bad=0;ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];sizes[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+sizes[m]-1)
        for j in range(n):
            before,old,options,after,expected,writes,log,kind=source(r,j,a,src)
            goal=records(after,expected,writes,log);ref.update(goal);stats[kind]+=1
            for m,c in cpus.items():
                c.write(ORIGIN,before);put_states(c,old)
                for i,option in enumerate(options):c.v.mem_write(c.addr[ROUND+4*i],word(option))
                c.mutations.clear();c.events.clear()
                c.call(a,ecx=PAIR_ADDR,clobber=j,limit=80000)
                actual=c.read(ORIGIN,REGION);states=state_bytes(c)
                data=records(actual,states,c.mutations,c.events);tracks[m].update(data)
                check(not c.outside and not c.stack and not c.locked and all(c.read(z,48)==CLEAN for z in c.guards)and get(c.read(0,4))==MASK,'guard or write boundary')
                if data!=goal:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(sample=j,case=kind,offset=mismatch(after,actual),rng=mismatch(expected,states),writes=[writes[:5],c.mutations[:5]],events=[log,c.events[:]]))
        seen={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);seen[m]=c.seen(a,sizes[m])['blocks']
        check(stats['normalized_zero']and stats['reduced']and stats['preserved'],'missing seed class')
        obs[h]=dict(cases=n,models=row['details'].get('models',[]),failures=bad,paths=stats,blocks=seen,expected=ref.hexdigest(),
           hashes={m:z.hexdigest()for m,z in tracks.items()},same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
