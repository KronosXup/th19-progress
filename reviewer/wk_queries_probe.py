"""Typed members, guarded choices and the condition/category call boundaries of pair_events."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter

ACTION,NAME,MODE,SIDE=0x430e90,0x430ec0,0x431000,0x563160
LOCAL,GLOBAL=0x412d90,0x430c00
LOW,HIGH,NOT_HIGH=0x412dd0,0x412df0,0x412e30
SAME,MAKE,EQUIV=0x406300,0x406330,0x406350
PAIR,STORE=0x5d1c28,0x5d1c2c
COPY,APPEND,AVAIL,GET=0x46d433,0x40ae00,0x4493b0,0x448e70
CAT,SELECT,CURRENT=0x5c5e80,0x5d1c08,0x62ba88
QUERY=(LOW,HIGH,NOT_HIGH)
ROOTS=(ACTION,NAME,MODE,SIDE,LOCAL,GLOBAL,*QUERY,SAME,MAKE,EQUIV)
PORT=0x3500000
P=DATA+0x80
S=DATA+0x1460
VIEW=DATA+0x1540
TABLE=DATA+0x1600
CATEGORY=DATA+0x16c0
CAT2=DATA+0x16f0
VALUE=DATA+0x1740
RESULT=DATA+0x17a0
VIRT=DATA+0x18a0
LEN=0x1900
GUARDS={**{h:['availability, condition lookup, status method']for h in QUERY},ACTION:['observed list append'],NAME:['bounded string service in candidate']}

def bind(c):
    c.owner=c.addr[PAIR];c.store=c.addr[STORE]
    c.catalog=c.addr.get(CAT);c.select=c.addr.get(SELECT);c.global_choice=c.addr.get(CURRENT)
    for page in {p&~4095 for p in (c.owner,c.store,c.select,c.global_choice,(c.global_choice+19 if c.global_choice else None))if p}:
        check(c.img.code_end<=page,'not a global')
        c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.owner,word(P));c.v.mem_write(c.store,word(S))
    if c.catalog:
        c.table=c.read(c.catalog,17*16)
        check(c.addr[CURRENT+8]==c.global_choice+8 and c.addr[CURRENT+16]==c.global_choice+16,'choice layout')
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    def monitor(v,kind,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK:return
        val=x&((1<<(8*n))-1)
        if DATA<=p and p+n<=DATA+LEN:c.events.append(('write',p,n,val))
        elif p==c.select and n==4:c.events.append(('select',val-c.catalog))
        elif c.global_choice and c.global_choice<=p and p+n<=c.global_choice+20:c.events.append(('global',p-c.global_choice,n,val))
        else:raise ValueError('unexpected write '+hex(p))
    c.v.hook_add(UC_HOOK_MEM_WRITE,monitor)
    def endpoint(v,ip,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        def arg(i):return get(c.read(sp+4*i,4))
        if k==COPY:
            c.events.append(('copy',arg(1),arg(2),arg(3)))
            return
        if k==MAKE:
            dst=arg(1)
            if c.which==EQUIV:dst=('stack',dst-c.entry)
            c.events.append(('make',cx,dst,arg(2)))
            return
        if k==EQUIV:c.entry=sp;return
        if k==APPEND:
            dest=cx+4*sum(e[0]=='append' for e in c.events)
            c.events.append(('append',cx,arg(1),get(c.read(P+0x70,4))))
            c.write(dest,word(arg(1)));ret=0xbcd1243c;pop=1
        else:
            ret={AVAIL:0xa0b0ff00|c.ready,GET:VIEW,PORT:c.number}[k];pop=0
            c.events.append(('query',k,cx,ret&MASK))
        v.reg_write(AX,ret&MASK);v.reg_write(CX,0xd0aa0017);v.reg_write(DX,0x770094ee)
        v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,arg(0))
    for h in (COPY,APPEND,AVAIL,GET,PORT,MAKE,EQUIV):
        p=PORT if h==PORT else c.addr.get(h)
        if p:c.v.hook_add(UC_HOOK_CODE,endpoint,h,begin=p,end=p)

def prime(c,h,s):
    raw,cfg,ready,number=s
    if h in (EQUIV,SAME,MAKE):
        raw=paint(raw,VIRT+12-DATA,c.addr[MAKE])
        c.value_target=c.addr[MAKE]
    c.write(DATA,raw)
    if c.catalog:
        c.v.mem_write(c.select,word(c.catalog));c.v.mem_write(c.global_choice,cfg)
    c.which=h;c.events=[];c.ready=ready;c.number=number
def after(c,h,cfg,ret):
    raw=c.read(DATA,LEN)
    check(c.read(c.owner,4)==word(P)and c.read(c.store,4)==word(S),'owner or store pointer drift')
    if h in (EQUIV,SAME,MAKE):
        check(get(raw,VIRT-DATA+12)==c.value_target,'changed virtual endpoint')
        raw=paint(raw,VIRT+12-DATA,0)
    sel=0
    if c.catalog:
        check(c.read(c.catalog,len(c.table))==c.table,'catalog contents changed')
        sel=get(c.read(c.select,4))-c.catalog;cfg=c.read(c.global_choice,20)
    if h in (SAME,EQUIV,*QUERY):ret&=255
    elif h not in (SIDE,MAKE):ret=None
    return raw,cfg,sel,ret,tuple(c.events)

def choose(h,j,r,stats):
    buf=bytearray(r.randbytes(LEN));choice=r.randbytes(20);args=();base=P;ev=[];ret=None;offset=0
    ready=(j//10)%2
    number=(-2147483648,-7,-2,-1,0,1,2,3,2147483647,signed(r.getrandbits(32)))[j%10]
    def put_at(p,v):put(buf,p-DATA,v)
    put_at(VIEW,TABLE);put_at(TABLE+20,PORT);put_at(VIRT+12,0)
    if h in QUERY:
        if h!=LOW:ev.append(('query',AVAIL,S+16,0xa0b0ff00|ready))
        if h==LOW or ready:
            ev.extend([('query',GET,S+16,VIEW),('query',PORT,VIEW,number&MASK)])
        ret=int(number<=1 if h==LOW else (ready and number>1) if h==HIGH else (not ready or number<=1))
        stats['ready%d_%s'%(ready,'negative'if number<0 else 'low'if number<=1 else 'high')]+=1
        stats['called' if h==LOW or ready else 'short']+=1
    if h in (LOCAL,GLOBAL):
        index=j%17;args=(index,);offset=index*16;stats['index'+str(index)]+=1
    if h==NAME:
        n=j%256;name=bytes(r.randrange(1,256)for _ in range(n))+b'\0'
        buf[P+0x820-DATA:P+0x820-DATA+len(name)]=name
        stats['empty'if n==0 else 'max'if n==255 else 'middle']+=1
    if h==SIDE:
        side=(0,1,-1,0,0x80000000,0,2,r.getrandbits(32))[j%8];index=j%17-5
        put_at(P+0x11fc,side);args=(index,);ret=P+(0xf04 if side else 0xee4)+4*index
        stats['one'if side else 'zero']+=1
    if h==MODE:
        inp=number;args=(inp,);res=(abs(inp)%4)*(-1 if inp<0 else 1)
        prev=res if (j//10)%2 else res+1
        put_at(P+0xe24,prev);put_at(P+0x3c,r.getrandbits(32)|1)
        stats['changed'if res!=prev else 'same']+=1;stats['negative']+=int(res<0)
    if h in (SAME,MAKE,EQUIV):
        base=CATEGORY;id0=r.getrandbits(32)
        cp=(CATEGORY,CAT2,CAT2)[j%3];equal=j%3!=2
        value=(0,MASK,0x80000000,r.getrandbits(32))[j%4];test=value^(1 if (j//3)&1 else 0)
        put_at(CATEGORY,VIRT);put_at(CATEGORY+4,id0);put_at(CAT2+4,id0^int(not equal))
        put_at(VALUE,test);put_at(VALUE+4,cp)
        stats['other_same_id']+=int(equal and cp!=CATEGORY);stats['diff_id']+=int(not equal)
        ret=int(value==test and equal)
        if h==SAME:args=(VALUE,value)
        if h==MAKE:args=(RESULT,value);ret=RESULT;ev.append(('make',base,RESULT,value))
        if h==EQUIV:args=(value,VALUE);ev.append(('make',base,('stack',-12),value))
    before=(bytes(buf),choice,ready,number)
    def store(p,x,n=4):
        buf[p-DATA:p-DATA+n]=word(x)[:n];ev.append(('write',p,n,x&MASK))
    if h==ACTION:
        flags=get(buf,P+0x70-DATA)
        for ix,code in enumerate((6,8)):
            ev.append(('append',P+0xf28,code,flags));put_at(P+0xf28+4*ix,code)
        store(P+0x70,flags|1)
    elif h==NAME:
        ev.append(('copy',P+0x720,256,P+0x820))
        for off,x in enumerate(name):store(P+0x720+off,x,1)
    elif h==MODE and prev!=res:
        store(P+0xe24,res);store(P+0x3c,0)
    elif h==MAKE:
        store(RESULT,value);store(RESULT+4,CATEGORY)
    elif h in (LOCAL,GLOBAL):
        for k,x in ((8,MASK),(16,0),(0,index)):
            if k==16:ev.append(('select',offset))
            if h==LOCAL:store(P+0x9c8+k,x)
            else:choice=paint(choice,k,x);ev.append(('global',k,4,x))
    return before,base,args,(bytes(buf),choice,offset,ret,tuple(ev))

def digest(msg):
    buf,cfg,ix,value,order=msg
    return buf+cfg+repr((ix,value,order)).encode()
def direct(seed,n):
    plan,cpus=start();obs={};bad={}
    for c in cpus.values():bind(c)
    for h in ROOTS:
        label=hex(h)
        if label not in plan['procedures']:continue
        lengths={m:(plan['procedures'][label]['length'] if m=='R'else c.img.procs[c.addr[h]][0][1]) for m,c in cpus.items()}
        rng=keyed(seed,'joint-query/'+label)
        stats=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(n):
            state,base,args,want=choose(h,j,rng,stats)
            truth.update(digest(want))
            for m,c in cpus.items():
                prime(c,h,state)
                v=c.call(h,base,edx=j,args=args,clobber=j)
                got=after(c,h,state[1],v)
                hashes[m].update(digest(got))
                if got!=want:
                    detail=dict(j=j,offset=mismatch(want[0],got[0]),cfg=mismatch(want[1],got[1]),
                                expect=[*want[2:4],want[4][:5]],seen=[*got[2:4],got[4][:5]])
                    check(m!='R','reference '+label+str(detail))
                    e=bad.setdefault(label,{}).setdefault(m,dict(n=0,first=detail));e['n']+=1;fails+=1
        blocks={}
        for m,c in cpus.items():
            start_addr=c.addr[h];size=lengths[m]
            c.blocks={(x,q)for x,q in c.blocks if start_addr<=x<start_addr+size}
            blocks[m]=c.seen(h,size)
        obs[label]=dict(cases=n,paths=stats,models=GUARDS.get(h,[]),hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),
            failures=fails,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=len(bad)),differences=bad,observations=obs)

# Run four bounded slices of the same archived caller. The instructions are never patched.
# Re-enter the corresponding image only at the natural target of an observed direct call.
SITES={NAME:(0x558ad2,0x558adf,(0x558ae4,)),MODE:(0x558af2,0x558afa,(0x558aff,)),
       HIGH:(0x558de3,0x558de3,(0x558df0,0x558e82)),NOT_HIGH:(0x558796,0x558796,(0x5592bf,0x5587a3))}
TOP=STACK-2048
PRESERVE=[0x23344301,0x40302010,0x6234440a,TOP+512]
def install(c,original):
    if c.mode!='R':
        for p in (0x412000,0x430000,0x431000,0x558000,0x559000):
            c.v.mem_map(p,4096,UC_PROT_READ|UC_PROT_EXEC)
            c.v.mem_write(p,original.read(p,4096))
        c.v.mem_map(0x5d1000,4096,UC_PROT_READ)
        c.v.mem_write(PAIR,word(P))
    def monitor(v,p,n,_):
        if p in c.boundaries:v.emu_stop();return
        if 0x558000<=p<0x55a000:c.frames.append((p,n))
    c.v.hook_add(UC_HOOK_CODE,monitor)
    for target,(begin,site,ends)in SITES.items():
        raw=c.read(site,5)
        check(raw[0]==0xe8 and (get(raw,1)+site+5)&MASK==target and c.read(begin,site+5-begin)==original.read(begin,site+5-begin),'client image')
def frame(c,h):
    vm=c.v;c.which=h;c.events=[];c.frames=[]
    begin,site,ends=SITES[h]
    vm.mem_write(TOP-512,bytes(512)+word(0x61771122))
    for k,v in zip(SAVED,PRESERVE):vm.reg_write(k,v)
    for k,v in ((SP,TOP),(AX,0x99999999),(DX,0x11111111),(CX,0x12345678),(x.UC_X86_REG_EFLAGS,2)):vm.reg_write(k,v)
    c.boundaries={h}
    vm.emu_start(begin,STOP,count=40)
    sp=vm.reg_read(SP)
    check(vm.reg_read(IP)==h and c.frames[-1]==(site,5) and sp==TOP-(8 if h==MODE else 4) and get(c.read(sp,4))==site+5,'call frame '+hex(site))
    if h in (MODE,NAME):check(vm.reg_read(CX)==P,'actual receiver')
    if h==MODE:check(get(c.read(sp+4,4))==1,'mode argument')
    c.boundaries=set(ends)
    vm.emu_start(c.addr[h],STOP,count=10000)
    stop=vm.reg_read(IP)
    check(stop in ends and vm.reg_read(SP)==TOP and c.read(TOP,4)==word(0x61771122)and
          all(vm.reg_read(q)==t for q,t in zip(SAVED,PRESERVE)),'return to real caller')
    check(get(c.read(PAIR,4))==get(c.read(c.owner,4))==P,'pair change')
    c.calls+=1
    return (stop,c.read(DATA,LEN),tuple(c.events))

def history(seed,n):
    plan,cpus=start();stats=Counter()
    hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():bind(c);install(c,cpus['R'].img)
    rng=keyed(seed,'actual-client')
    for j in range(n):
        src=bytearray(rng.randbytes(LEN));cfg=rng.randbytes(20)
        ready=j%2;number=(-2147483648,-1,0,1,2,2147483647)[(j//2)%6]
        new=bytes([1+j%126])*(j%25)+bytes(1);old=b'P'*54+bytes(1)
        off=P-DATA
        def field(p,v):put(src,p-DATA,v)
        field(P+0x3c,0x88000000+j);field(P+0xe24,2);field(VIEW,TABLE);field(TABLE+20,PORT)
        src[off+0x820:off+0x820+len(new)]=new
        src[off+0x720:off+0x820]=b'Q'*256
        start_bytes=bytes(src)
        expect={}
        for m,c in cpus.items():
            prime(c,NAME,(start_bytes,cfg,ready,number))
            save=c.read(DATA,LEN)
            def route(buf):
                c.write(DATA,buf)
                return tuple(frame(c,h)for h in (NAME,MODE,HIGH,NOT_HIGH))
            canonical=route(save)
            first=bytearray(save);put(first,off+0x7c,2)
            first[off+0x720:off+0x720+len(new)]=new
            check(canonical[0][1]==first and canonical[0][2][1]==('copy',P+0x720,256,P+0x820),'caller copy')
            put(first,off+0xe24,1);put(first,off+0x3c,0)
            check(all(t[1]==first for t in canonical[1:]),'caller mode')
            pass_high=int(bool(ready)and number>1)
            check(canonical[2][0]==SITES[HIGH][2][pass_high] and canonical[3][0]==SITES[NOT_HIGH][2][1-pass_high],'signed branches')
            check(len(canonical[2][2])==len(canonical[3][2])==(3 if ready else 1),'status source')
            forecast=bytearray(save);forecast[off+0x820:off+0x820+len(old)]=old
            wrong=route(forecast)
            check(wrong[0][1]!=canonical[0][1],'prediction')
            result=route(save);check(result==canonical,'restored pair state')
            stats['corrected']+=1
            for label,offset,length in [('name',0x720,256),('mode',0xe24,4)]:
                stale=bytearray(save)
                stale[off+offset:off+offset+length]=wrong[-1][1][off+offset:off+offset+length]
                neg=route(stale)
                check(neg[0][1]!=result[0][1]and neg[-1][1]!=result[-1][1],'undetected stale '+label)
                if label=='mode':check(get(neg[-1][1],off+0x3c)==0x88000000+j,'pending field')
                stats['omitted_'+label]+=1
                expect_key=hashlib.sha256(repr(neg).encode()).digest()
                if m=='R':expect[label]=expect_key
                else:check(expect[label]==expect_key,'opposite stale outcomes')
            for series in (result,wrong):
                for pc,buf,ev in series:hashes[m].update(word(pc)+buf+repr(ev).encode())
    return dict(summary=dict(cases=n,windows=n,roots=4,invocations=sum(c.calls for c in cpus.values()),failures=0),
                history=stats,differences={},expected=hashes['R'].hexdigest(),hashes={m:h.hexdigest()for m,h in hashes.items()},
                scope='Four original call sites with independently supplied starting state, no intervening logic claimed.',additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
