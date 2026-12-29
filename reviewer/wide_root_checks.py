"""One independent arena per CPU. Only external reserve/release and format I/O
are modeled. The submitted methods actually maintain their two headers, copy, search and clear."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from collections import Counter
COPY_RANGES=[(0x464df0,0x46504c),
    (0x465064,0x46506b),
    (0x46506c,0x465077),
    (0x465078,0x465089),
    (0x46508c,0x4650a3),
    (0x4650a4,0x4650ff),
    (0x465110,0x465117),
    (0x465118,0x465125),
    (0x465128,0x46513b),
    (0x46513c,0x46523b),
    (0x465240,0x465327),
    (0x465330,0x465364)]
TLS=DATA+0x2400
MEM=DATA+0x100
SIZE=0x2100
X=MEM+0x80
Y=MEM+0xc0
P1=MEM+0x180
P2=MEM+0x1c0
VT=MEM+0x200
OLD=MEM+0x400
RIGHT=MEM+0x800
POOL=[MEM+0xc00,MEM+0x1000,MEM+0x1400]
TAKE=0x3500000
GIVE=TAKE+8
PICK=0x43d730
FORMAT=0x472c38
WRAP=0x438390
OPTIONS=0x401f50
FLAGS=0x5d1990
ASSIGN=0x436fb0
ROOM=0x437a00
COPY=0x464df0
CLEAR=0x465370
TEXT=0x437bf0
FORWARD=0x437ce0
AFTER=0x437d10
LAST=0x437e30
FIND={TEXT:0x464851,FORWARD:0x464d4e,AFTER:0x464d4e,LAST:0x4647ae}
EQUAL=0x437710
DIFFER=0x437760
LENGTH=0x437e90
RELEASE={0x43d710,0x43b060}
REQUEST={0x43d810,0x43b070}
ALLOC=RELEASE|REQUEST
NUMBERS={0x436ff0:(4,0x57b4c8),0x437080:(7,0x57b4d4),0x437120:(6,0x57b4dc),
         0x4371b0:(12,0x57b4e4),0x437240:(11,0x57b4ec),0x4372d0:(48,0x57b500),
         0x437370:(318,0x57b500),0x4375d0:(21,0x57b4f4),0x437660:(5,0x57b508)}
ROOTS={ASSIGN,ROOM,EQUAL,DIFFER,LENGTH,*FIND,*ALLOC,*NUMBERS}
def at(data,p):return get(data,p-MEM)
def write(data,p,*vals):
    for j,t in enumerate(vals):put(data,p-MEM+4*j,t)
def fill(data,p,buf):
    check(MEM<=p and p+len(buf)<=MEM+SIZE,'input region')
    data[p-MEM:p-MEM+len(buf)]=buf
def region(data,p,n):return bytes(data[p-MEM:p-MEM+n])
def u16(v):return struct.pack('<H',v&65535)
def cells(items):return b''.join(u16(x) for x in items)
def real64(v):return struct.unpack('<II',struct.pack('<d',v))
def choose(n):return P1 if n<=32768 else P2
def digest(data,result,trace):return bytes(data)+(word(result)if result is not None else b'')+repr(trace).encode()
def numbers(r,j,a):
    n,fmt=NUMBERS[a]
    raw=r.choice([0,1,255,256,0x8000,0xffff,0x80000000,0x7fffffff,MASK,r.getrandbits(32)])
    incoming=(raw,)
    if a==0x436ff0:v=raw&255
    if a==0x437080:v=struct.unpack('<h',u16(raw))[0]
    if a==0x437120:v=raw&65535
    if a==0x4371b0:v=signed(raw)
    if a==0x437240:v=raw
    if a==0x437660:
        v=j%2;incoming=(v,)
        if not v:n,fmt=6,0x57b514
        return incoming,n,fmt,word(v),'true'if v else'false'
    if a in (0x4372d0,0x437370):
        v=r.choice([-0.,0.,1.375,-1024.,1e6,1e-5,r.randint(-1000000,1000000)/1024])
        if a==0x4372d0:
            incoming=(fbits(v),);v=single(incoming[0])
        else:incoming=real64(v)
        return incoming,n,fmt,struct.pack('<d',v),format(v,'.6f')
    if a==0x4375d0:
        v=r.choice([0,1,-1,-2**63,2**63-1,r.randint(-2**63,2**63-1)])
        return (v&MASK,v>>32&MASK),n,fmt,struct.pack('<q',v),str(v)
    return incoming,n,fmt,word(v),str(v)
def fixture(r,j,a):
    buf=bytearray(r.randbytes(SIZE));flags=r.getrandbits(64)
    write(buf,P1,VT);write(buf,P2,VT);write(buf,VT,0,0,TAKE,GIVE)
    def sample(n):return [r.choice([1,48,49,65,122,0x7fff,0x8000,0x9f9c,0xffff,r.randint(1,65535)]) for _ in range(n)]
    left=sample(r.choice([0,1,2,3,8,25,56,r.randrange(50)]))
    right=sample(r.choice([0,1,2,3,16,49,r.randrange(60)]))
    if j%5==0:right=left[:]
    if j%5==1 and left:
        right=left[:];right[r.randrange(len(left))]^=0x8001
        right=[max(1,x)for x in right]
    if j%5==2 and left:
        k=r.randrange(len(left));right=left[k:k+r.randint(1,3)]
    if j%13==0 and len(left)>2 and a in (EQUAL,DIFFER):
        left[1]=0;right=left[:];right[-1]^=0x400
    def init(p,storage,letters,cap):
        n=cap+1
        write(buf,p+4,storage+12,cap,len(letters))
        write(buf,storage,4+n*2,choose(12+n*2),n)
        fill(buf,storage+12,cells([*letters,0]))
    if a in (ROOM,*NUMBERS):left=left[:r.choice([0,0,1,2,5,44])]
    cap=len(left)+r.choice([0,0,1,6,32])
    init(X,OLD,left,cap);init(Y,RIGHT,right,len(right))
    # Previously allocated storage may belong to a different provider.
    if j%2:write(buf,OLD+4,P2)
    if a in (*NUMBERS,ASSIGN,ROOM) and j%9==0:
        write(buf,X+4,0,0,0);left=[];cap=0
    if a==LAST and j%3==0:fill(buf,OLD+12+2*len(left),u16(0xcccc))
    out=buf.copy();events=[];tags=[];slots=iter(POOL);info=None
    def allocate(count):
        if not count:return 0
        p=next(slots)
        sz=count+8;owner=choose(sz)
        events.append(('select',sz,owner))
        events.append(('take',owner,sz,p))
        write(out,p,count)
        events.append(('select',sz,owner))
        write(out,p+4,owner);return p+8
    def release(p):
        if p:events.append(('give',at(out,p-4),p-8,at(out,p-8)))
    def reserve(count):
        before=at(out,X+8)
        if before and count<=before:
            tags.append('reuse');return
        tags.append('allocate')
        old=at(out,X+4);write(out,X+8,count)
        n=count+1;size=4+2*n
        p=allocate(size);write(out,p,n);p+=4
        prev=at(out,old-4)if old else 0
        keep=min(n,prev)
        fill(out,p,(region(out,old,2*keep)if keep else b'')+bytes((n-keep)*2))
        if old:release(old-4)
        write(out,X+4,p)
    args=();ret=None;pop=None;cx=X
    if a in REQUEST:
        count=r.choice([0,1,4,32,56,57,128,640,j%310])
        args=(count,);pop=0;cx=0;ret=allocate(count)
        tags.append('null'if count==0 else'nonzero')
    elif a in RELEASE:
        t=OLD+8 if j%4 else 0;args=(t,);cx=0;pop=0;release(t)
        tags.append('null'if not t else'nonzero')
    elif a==ROOM:
        count=r.choice([0,1,2,3,cap,cap+1,90,318,r.randrange(240)])
        args=(count,);reserve(count)
    elif a==ASSIGN:
        self=j%6==0;args=(X if self else Y,);ret=X
        if self:tags.append('self')
        else:
            write(out,X+12,len(right));reserve(len(right))
            fill(out,at(out,X+4),cells([*right,0]))
    elif a in NUMBERS:
        args,n,fmt,payload,text=numbers(r,j,a);ret=X
        p=allocate(2*n+4);write(out,p,n);dst=p+4
        fill(out,dst,bytes(n*2));reply=(text+'\0').encode('utf-16-le')
        check(len(reply)<=2*n,'test format overflow')
        events.append(('wide',dst,n,fmt,flags|1,payload.hex()))
        info=(dst,n,fmt,payload,reply);fill(out,dst,reply)
        write(out,X+12,len(text));reserve(len(text))
        fill(out,at(out,X+4),reply);release(p)
        if len(text)+1==n:tags.append('at_capacity')
    elif a in (EQUAL,DIFFER):
        args=(Y,)
        same=len(left)==len(right) and (left[:left.index(0)]if 0 in left else left)==(right[:right.index(0)]if 0 in right else right)
        ret=int(same if a==EQUAL else not same)
        tags.append('same' if same else 'different')
        if 0 in left:tags.append('embedded_end')
    elif a==LENGTH:ret=len(left)
    elif a==TEXT:
        ret=-1;args=(Y,)
        if left:
            for k in range(len(left)+1):
                if left[k:k+len(right)]==right:ret=k;break
    else:
        key=r.choice([0,1,65,0xffff,r.randrange(65536),r.choice(left)if left else 9])
        off=0 if a!=AFTER else r.choice([0,1,len(left),max(0,len(left)-1),MASK,r.randrange(32)])
        args=(key,off) if a==AFTER else (key,)
        ret=-1
        if off<len(left):
            got=[k for k,val in enumerate(left+[0])if val==key and k>=off]
            if got:ret=got[-1]if a==LAST else got[0]
            if a==LAST:
                pos=OLD+12+2*len(left)
                events.extend([('end',pos,0),('end',pos,struct.unpack('<H',region(buf,pos,2))[0])])
    if a in FIND:tags.append('missing'if ret==-1 else'found')
    return buf,flags,dict(ecx=cx,args=args,pop=pop),info,ret,digest(out,ret,events),events,tags
def setup(c):
    c.log=[];c.outer=[]
    v=c.v;v.mem_map(TAKE,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(TAKE,b'\xcc'*4096)
    for addr in (TAKE,GIVE):c.addr[addr]=addr
    if c.mode=='R':
        check(get(c.read(0x5c203c,4))==32768,'different heap threshold')
        check(c.read(0x5d03cc,8)==bytes(8) and c.read(0x5d0d50,4)==word(0),'unexpected TLS image state')
        v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(0,word(MASK));v.mem_write(0x2c,word(TLS))
        v.mem_write(TLS,word(TLS+0x80));v.mem_write(TLS+0x84,word(1))
        v.mem_write(0x5d03c4,word(P1))
        def low_read(vm,k,p,n,val,_):
            check(p in (0,0x2c) and n==4 and PICK<=vm.reg_read(IP)<PICK+222,'unexpected low read')
        v.hook_add(UC_HOOK_MEM_READ,low_read,begin=0,end=4095)
    else:
        sym=c.img.symbols
        check(get(c.read(sym['_provider_limit'],4))==32768,'wrong rebuilt threshold')
        v.mem_write(sym['_primary_store'],word(P1));v.mem_write(sym['_large_store'],word(P2))
    def guard(vm,k,p,n,val,_):
        if c.mode=='R' and p==0 and n==4 and PICK<=vm.reg_read(IP)<PICK+222:return
        if STACK-65536<=p and p+n<=STACK:return
        if c.entry==LAST and n==2:c.log.append(('end',p,val&65535))
        if not (MEM<=p and p+n<=MEM+SIZE):c.outer.append((p,n))
    def route(vm,p,n,entry):
        sp=vm.reg_read(SP);count=0
        arg=get(c.read(sp+4,4))
        if entry==PICK:
            c.log.append(('select',arg,choose(arg)));return # continue through the real size decision
        elif entry in (TAKE,GIVE):
            owner=vm.reg_read(CX);check(owner in (P1,P2),'foreign provider');count=1
            if entry==TAKE:
                check(8<arg<=1024 and choose(arg)==owner,'invalid request')
                result=next(c.available);c.log.append(('take',owner,arg,result))
            else:
                check(arg in [OLD,*POOL] and get(c.read(arg+4,4))==owner,'wrong block')
                c.log.append(('give',owner,arg,get(c.read(arg,4))));result=0x33445566
        elif entry==WRAP:
            c.param=sp+16;return
        else:
            check(entry==FORMAT and c.info is not None,'unexpected format boundary')
            low,high,dst,cap,label,locale,ap=struct.unpack('<7I',c.read(sp+4,28))
            where,limit,original,payload,reply=c.info
            check(dst==where and cap==limit and c.addr[original]==label,'format array or pattern mismatch')
            check(locale==0 and ap==c.param and c.read(dst,cap*2)==bytes(2*cap)and get(c.read(dst-4,4))==cap,'scratch state')
            values=c.read(ap,len(payload))
            c.log.append(('wide',dst,cap,original,low|(high<<32),values.hex()))
            vm.mem_write(dst,reply);result=len(reply)//2-1
        vm.reg_write(CX,0x13167001);vm.reg_write(DX,0x02224455)
        vm.reg_write(AX,result);vm.reg_write(SP,sp+4+4*count);vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for t in [TAKE,GIVE,PICK,FORMAT,WRAP]:
        p=c.addr[t];v.hook_add(UC_HOOK_CODE,route,t,begin=p,end=p)
def run(seed,n):
    plan,cpus=start();obs={};diff={};total=0
    threshold=[0,1,8,32759,32760,32767,32768,32769,32776,65536,0x7fffffff,0x80000000,MASK]
    for m,c in cpus.items():
        setup(c);c.entry=PICK;c.available=iter(())
        for amount in threshold:
            c.log.clear()
            observed=c.call(PICK,args=(amount,),pop=0)
            wanted=0x5c2040 if m=='R' and amount>32768 else choose(amount)
            check(observed==wanted and c.log==[('select',amount,choose(amount))] and not c.outer,'provider cutover')
            if m=='R':check(get(c.read(0,4))==MASK,'exception chain not restored')
        c.seen(PICK,222 if m=='R' else c.img.procs[c.addr[PICK]][0][1])
    measured={m:c.calls for m,c in cpus.items()}
    check(all(q==len(threshold) for q in measured.values()),'unexpected setup calls')
    for a in sorted(ROOTS):
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h]
        stats=Counter();ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(n):
            buf,flags,params,info,ret,expected,events,tags=fixture(r,j,a)
            stats.update(tags);stats.update(e[0]for e in events)
            total+=1;ref.update(expected);edge=r.randbytes(16)
            for m,c in cpus.items():
                c.entry=a;c.log.clear();c.outer.clear();c.available=iter(POOL);c.param=0;c.info=info
                c.write(MEM-16,edge+buf+edge);c.v.mem_write(c.addr[FLAGS],struct.pack('<Q',flags))
                value=c.call(a,**params,clobber=j,limit=100000)
                if a in (EQUAL,DIFFER):value&=255
                data=digest(c.read(MEM,SIZE),None if ret is None else value,c.log)
                check(c.read(MEM-16,16)==edge==c.read(MEM+SIZE,16),'arena overrun')
                hashes[m].update(data)
                if data!=expected or c.outer:
                    at0=mismatch(data,expected);fails+=1
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=at0,want=events,actual=c.log.copy(),result=[ret,value],outside=c.outer[:3],near=[expected[at0:at0+8].hex(),data[at0:at0+8].hex()]if at0 is not None else []))
        seen={}
        for m,c in cpus.items():
            def length(t):
                if t in (TAKE,GIVE):return 1
                if m!='R':return c.img.procs[c.addr[t]][0][1]
                support={COPY:0x465364-COPY,CLEAR:346,0x464851:608,0x464d4e:161,0x4647ae:163,PICK:222,FORMAT:65}
                return support[t]if t in support else plan['procedures'][hex(t)]['length']
            other=set()
            if a in ALLOC or a in (ROOM,ASSIGN,*NUMBERS):other.update([*ALLOC,TAKE,GIVE,PICK])
            if a in (ROOM,ASSIGN,*NUMBERS):other.update([ROOM,COPY,CLEAR])
            if a in NUMBERS:other.update([WRAP,OPTIONS,FORMAT])
            if a in FIND:other.add(FIND[a])
            other.discard(a)
            if m=='R':
                check(get(c.read(0,4))==MASK,'thread exception head not restored')
                for p,size in c.blocks:
                    if COPY<=p<0x465370:
                        check(any(lo<=p and p+size<=hi for lo,hi in COPY_RANGES),'executed gap in split copy routine')
                    if PICK<=p<PICK+222:
                        check(p+size<=0x43d7a1,'provider initialized during a steady-state test')
            for t in other&{FORMAT}:
                check(not any(c.addr[t]<p<c.addr[t]+length(t) for p,z in c.blocks),'unexpected service continuation')
            seen[m]=c.seen(a,length(a),[(p,length(p))for p in other])
        obs[h]=dict(cases=n,failures=fails,models=row['details'].get('models',[]),paths=stats,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'],expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()})
    return dict(summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls-measured[m] for m,c in cpus.items()),including_selector_checks=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values()),modeled=['provider slots 2 and 3','wide formatting'],selector_active='initialized only',selector_checks=3*len(threshold)),observations=obs,differences=diff)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
