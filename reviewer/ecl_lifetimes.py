"""Numerical scheduler and child removal, driven from the actual 56B4E0 entry.
Construct small original typed programs, track all guest memory and release order, and compare
against a separate high-level interpreter. No values are supplied to a guest during its program."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import defaultdict
SCHEDULE=0x56b4e0
EXECUTE=0x5687d0
LOCK=0x62ad48
ENTER=0x46230c
LEAVE=0x46231d
RELEASE=0x4633ed
START=DATA+0x1000
HEAD=0x121c
ARCHIVE=0x1600
ENTRIES=0x1900
LINKS=0x1b00
QUEUE=0x1d00
BASE=0x2000
SIZE=0x8000
INPUT=DATA+0x10000
BANK_SIZE=0x6000
PORT=0x3500000
SERVICES=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
CLEAN=word(0x101)+bytes(36)+word(-1)+word(0)
def init_guest(cpu):
    v=cpu.v;cpu.trace=[];cpu.held=False;cpu.depth=0;cpu.escape=[]
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    guard=cpu.addr[LOCK]
    check(guard>=cpu.img.code_end,'lock in code')
    v.mem_protect(guard&~4095,((guard+48+4095)&~4095)-(guard&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(guard,CLEAN);cpu.writes=[];cpu.permitted=set()
    def observe(v,p,n,key):
        sp=v.reg_read(SP)
        if key==EXECUTE:
            cpu.trace.append(('run',v.reg_read(CX),v.reg_read(X0+1)&MASK,get(cpu.read(START+12,4))))
        elif key in (ENTER,LEAVE):
            check(get(cpu.read(sp+4,4))==guard,'wrong allocator mutex')
            cpu.trace.append(('enter'if key==ENTER else'leave',))
            cpu.depth+=1 if key==ENTER else -1
            check(cpu.depth==(1 if key==ENTER else 0),'unbalanced lock')
        elif key==RELEASE:
            check(cpu.depth==1 and get(cpu.read(guard+44,4))==1,'unguarded release')
            addr=get(cpu.read(sp+4,4));check(START<=addr<START+SIZE,'unowned release')
            cpu.trace.append(('release',addr,get(cpu.read(START+12,4))))
            if cpu.mode=='R':
                v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,get(cpu.read(sp,4)))
    for k in (EXECUTE,ENTER,LEAVE,RELEASE):
        p=cpu.addr[k];v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
    def write(v,k,p,n,value,arg):
        if STACK-65536<=p and p+n<=STACK:return
        if guard<=p and p+n<=guard+48:return
        if START<=p and p+n<=START+SIZE:return
        if INPUT<=p and p+n<=INPUT+BANK_SIZE:
            check(p in cpu.permitted and n==1 and value==0,'unlisted command write '+hex(p))
            cpu.writes.append((p-INPUT,n,value));return
        cpu.escape.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    if cpu.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,i):
            sp=v.reg_read(SP)
            if i:
                check(get(cpu.read(sp+4,4))==guard+8 and cpu.held==(i==2),'invalid SRW ownership')
                cpu.held=(i==1)
            v.reg_write(AX,0 if i else 41);v.reg_write(SP,sp+(8 if i else 4));v.reg_write(IP,get(cpu.read(sp,4)))
        for i,key in enumerate(SERVICES):
            match=[a for a,s in cpu.img.imports.items()if s==('kernel32.dll',key)]
            check(len(match)==1,'unexpected operating system dependency')
            p=PORT+16*i;v.mem_write(match[0],word(p));v.hook_add(UC_HOOK_CODE,system,i,begin=p,end=p)
    return cpu
def node(i):return HEAD if i==0 else LINKS+i*16
def frame(i):return 16 if i==0 else BASE+(i-1)*0x1300
def instruction(t,op,*args,mask=0,rank=255,drop=0):
    return struct.pack('<iHHHBBI',t,op,16+len(args)*4,mask,rank,len(args),drop)+b''.join(word(n)for n in args)
def single_value(x):return single(fbits(x))
def int_cast(x):
    check(-2147483648<=x<2147483648,'out of range conversion')
    return int(x)
def numeric(r,k,number,terminal=False):
    # Test payloads are generated without any retail script content.
    modes=(*range(50,79),83,84)
    op=modes[(k+number*13)%len(modes)]
    out=[]
    def send(kind,*args,time=0,**kw):out.append(instruction(time,kind,*args,**kw))
    def literal(x,f):send(44 if f else 42,fbits(x)if f else int(x))
    send(40,64)
    for i in (0,22,30,31):send(i)
    send(42,0x1357,rank=0)
    literal(r.randrange(-80,100),False);send(43,0,mask=1)
    literal(r.uniform(-7,7),True);send(45,fbits(4.),mask=1)
    send(42,0,mask=1);send(44,fbits(4.),mask=1)
    send(45,fbits(12.),mask=1);send(43,8,mask=1)
    send(78,0,mask=1);send(43,16,mask=1)
    kind=(k+number)%4;a=r.choice([-17,0,12,11.5,-2.25]);b=r.choice([1,-3,3.5,-2,4])
    if op==78:
        send(78,0,mask=1)
    else:
        literal(a,kind&1)
        if op not in [71,72,83,84]:literal(b,kind&2)
        send(op,drop=8 if 50<=op<=58 and k%2 else 0)
    floating=op in (51,53,55,57,84)
    send(45 if floating else 43,fbits(20.)if floating else 20,mask=1)
    # Numeric stack references select typed conversions. No external provider is needed.
    literal(r.choice([2.5,-6.5,7.25]),True);send(42,-1,mask=1);send(43,24,mask=1)
    literal(r.randrange(-10,30),False);send(44,fbits(-1),mask=1);send(45,fbits(28.),mask=1)
    send(23,0);send(24,fbits(.25))
    flag=r.randrange(2);literal(flag,False)
    send(13 if k&1 else 14,64,0);send(42,99);send(43,32,mask=1)
    send(12,64,0);send(42,88);send(43,36,mask=1)
    send(41)
    send(1,time=0 if terminal else 1+(number+k)%5)
    return b''.join(out),op
def make_case(r,j,pattern='mixed'):
    d=bytearray(r.randbytes(SIZE));inputs=bytearray(BANK_SIZE);seq=[];modes=[]
    count=1+j%5
    put(d,12,START+frame(0));put(d,0x1218,START+ARCHIVE);put(d,ARCHIVE+8,count);put(d,ARCHIVE+0x20c,START+ENTRIES)
    put(d,QUEUE+16,START+node(count-1))
    for i in range(count):
        p=frame(i);link=node(i)
        active=j%11!=0 or i>0
        for off in [0,0x100c,0x1010]:put(d,p+off,0)
        put(d,p,fbits((0.,.25,.5,2.,3.)[j%5] if pattern!='long' else 0.))
        put(d,p+4,i if active else -1);put(d,p+8,0 if active else -1)
        put(d,p+0x1018,START);put(d,p+0x1020,1<<r.randrange(4))
        for idx in range(8):put(d,p+0x1024+48*idx+40,0)
        put(d,link,START+p);put(d,link+4,START+node(i+1)if i+1<count else 0)
        put(d,link+8,START+node(i-1)if i else 0)
        put(d,link+12,START+QUEUE if j%3!=0 else 0)
        needs_stop=(i>0 and (j+i)%2==0)or (i==0 and j%17==0)
        tape,op=numeric(r,j,i,needs_stop and pattern!='long')
        loc=i*0x1000;check(len(tape)<0xff0,'oversize input')
        inputs[loc+16:loc+16+len(tape)]=tape;put(d,ENTRIES+8*i+4,INPUT+loc)
        seq.append(tape);modes.append(op)
    return bytes(d),bytes(inputs),seq,modes
def number(buf,p):return single(get(buf,p))
def calc(state,p,tape,rate,counts,bank,slot,stores):
    time=number(state,p);pc=signed(get(state,p+8))
    if pc==-1 or signed(get(state,p+4))==-1:return -1
    origin=p+12;top=get(state,p+0x100c);base=get(state,p+0x1010);active=get(state,p+0x1020)&255
    def pop(floating=False):
        nonlocal top
        top-=8;check(0<=top<=4088,'invalid pop')
        tag=state[origin+top];val=get(state,origin+top+4)
        x=single(val)if tag==102 else signed(val)
        return single_value(float(x))if floating else int_cast(x)
    def push(v,floating=False):
        nonlocal top
        check(0<=top<=4088,'invalid push')
        state[origin+top]=102 if floating else 105;put(state,origin+top+4,fbits(v)if floating else int(v));top+=8
    budget=1024
    while True:
        t,code,n,mask,rank,_,discard=struct.unpack_from('<iHHHBBI',tape,pc)
        if t>time:break
        budget-=1;check(budget>0,'control flow')
        counts['instructions']+=1
        nxt=pc+n
        if rank&active:
            counts['op'+str(code)]+=1
            arg=get(tape,pc+16)if n>16 else 0
            def read(f):
                v=single(arg)if f else signed(arg)
                if not mask&1:return v
                if v<0:return pop(f)
                raw=get(state,origin+base+int(v));return single(raw)if f else signed(raw)
            drop=True
            if code==1:
                put(state,p+4,-1);nxt=-1
            elif code in (12,13,14):
                if code==12 or bool(pop())==(code==14):
                    nxt=pc+signed(arg);time=single_value(signed(get(tape,pc+20)));drop=False
            elif code in (23,24):time=single_value(time-read(code==24))
            elif code==40:
                requested=read(False)
                if top+requested<4096:
                    put(state,origin+top+requested,base);base,top=top,top+requested+4
            elif code==41:top,base=base,get(state,origin+top-4)
            elif code in (42,44):push(read(code==44),code==44);drop=False
            elif code in (43,45):
                f=code==45;loc=int(single(arg))if f else signed(arg)
                x=pop(f);put(state,origin+base+loc,fbits(x)if f else x);drop=False
            elif 50<=code<=58:
                pos=slot*4096+16+pc+12
                bank[pos]=0;stores.append((pos,1,0))
                f=code in (51,53,55,57);b=pop(f);a=pop(f)
                if code in (50,51):v=a+b
                elif code in (52,53):v=a-b
                elif code in (54,55):v=a*b
                elif code==56:v=int(a/b)
                elif code==57:v=a/b
                else:v=a-int(a/b)*b
                push(v,f);drop=False
            elif 59<=code<=70:
                f=not(code&1);b=pop(f);a=pop(f)
                push((a==b,a!=b,a<b,a<=b,a>b,a>=b)[(code-59)//2]);drop=False
            elif code in (71,72,83,84):
                v=pop(code in (72,84));push(not v if code<80 else -v,code==84);drop=False
            elif 73<=code<=77:
                b=pop();a=pop()
                push((bool(a or b),bool(a and b),a^b,a|b,a&b)[code-73]);drop=False
            elif code==78:
                x=read(False);put(state,origin+base+arg,x-1);push(x);drop=False
            else:check(code in (0,22,30,31),'unsupported interpreter input')
            if drop:top-=discard&255
        else:counts['skipped']+=1
        pc=nxt
        if pc==-1:break
    put(state,p+0x100c,top);put(state,p+0x1010,base);put(state,p+8,pc)
    put(state,p,fbits(time if pc==-1 else time+single(rate)))
    return -1 if pc==-1 else 0
def mutable_fields(seq):
    for i,tape in enumerate(seq):
        k=0
        while k<len(tape):
            code,n=struct.unpack_from('<HH',tape,k+4)
            check(n>=16 and k+n<=len(tape),'bad command extent')
            if 50<=code<=58:yield INPUT+4096*i+16+k+12
            k+=n
def reference(data,seq,rate,counts,original):
    bank=bytearray(original);stores=[]
    state=bytearray(data);events=[];q=HEAD;answer=0
    while q:
        active=get(state,q);first=q==HEAD;next=get(state,q+4)
        put(state,12,active);p=active-START
        events.append(('run',active,rate,active))
        i=0 if p==16 else (p-BASE)//0x1300+1
        status=calc(state,p,seq[i],rate,counts,bank,i,stores)
        if status:
            if first:answer=MASK;break
            def discard(ptr):
                events.extend([('enter',),('release',ptr,active),('leave',)])
            discard(active);prev=get(state,q+8);owner=get(state,q+12)
            if owner and get(state,owner-START+16)==START+q:put(state,owner-START+16,prev)
            if next:put(state,next-START+8,prev)
            if prev:put(state,prev-START+4,next)
            state[q+4:q+16]=bytes(12);discard(START+q)
        q=next-START if next else 0
    if not answer:put(state,12,START+16)
    counts['main_finished']+=answer==MASK
    counts['releases']+=sum(k[0]=='release'for k in events)
    return bytes(state),events,answer,bytes(bank),stores
def run_one(c,rate):
    c.trace.clear();c.writes.clear()
    value=c.call(SCHEDULE,START,fp=(fbits(-3.5),rate),limit=850000)
    check(not c.escape and not c.depth and not c.held and c.read(c.addr[LOCK],48)==CLEAN,'write or lock escape '+repr(c.escape[:3]))
    return c.read(START,SIZE),c.trace.copy(),value,c.read(INPUT,BANK_SIZE),c.writes.copy()
def diff(x,y):
    offset=mismatch(x[0],y[0])
    if offset!=None:return dict(where=hex(offset),expected=x[0][offset:offset+12].hex(),got=y[0][offset:offset+12].hex())
    if x[1]!=y[1]:return dict(events=x[1][:6],actual=y[1][:6])
    if x[2]!=y[2]:return dict(code=[x[2],y[2]])
    return dict(write_offset=mismatch(x[3],y[3]),wanted=x[4],observed=y[4])
def pack(value):return value[0]+value[3]+repr((value[1],value[2],value[4])).encode()
def exercise(seed,n):
    plan,cpus=start()
    for c in cpus.values():init_guest(c)
    h=hex(SCHEDULE);stats=Counter();errors={};bad=0
    hashes={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();failure_counts=Counter()
    r=keyed(seed,h)
    for j in range(n):
        data,program,seq,modes=make_case(r,j)
        rate=fbits(r.choice([0,.25,.5,.875,1,1.25,1.5,2.]))
        target=reference(data,seq,rate,stats,program);ref.update(pack(target))
        for m,c in cpus.items():
            c.permitted=set(mutable_fields(seq));c.write(START,data);c.write(INPUT,program)
            got=run_one(c,rate);hashes[m].update(pack(got))
            if target!=got:
                bad+=1;failure_counts[str(modes[0])]+=1
                errors.setdefault(h,{}).setdefault(m,dict(case=j,ops=modes,diff=diff(target,got)))
    blocks={}
    for m,c in cpus.items():
        p=c.addr[SCHEDULE];length=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
        pts=sorted((q-p,n)for q,n in c.blocks if p<=q<p+length)
        check(pts and all(a+b<=length for a,b in pts),'scheduler escaped')
        blocks[m]=pts
    fields=dict(cases=n,failures=bad,models=plan['procedures'][h]['details']['models'],stats=stats,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},blocks=blocks,
        same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=bad,failing_programs=failure_counts),observations={h:fields},differences=errors)
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]))))
