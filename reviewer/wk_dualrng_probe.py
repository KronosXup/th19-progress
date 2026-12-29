"""Exercise real in-memory record updates and vector returns with independent random streams."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
import reward_calls as os_layer
R1,R4,MUTEX=os_layer.RNG1,os_layer.RNG4,os_layer.LOCK
WORLD=DATA+0x100
REC=WORLD+0x2e868
QUEUE=WORLD+0x5d700
STATE=0x5d1c00
VEC=DATA+0x40
EXTENT=QUEUE-DATA+0x510
SUM=0x408130
REFRESH,SET,FLAG1,FLAG2,ADMIT,VECTOR=0x408080,0x40a3b0,0x4132c0,0x413320,0x413390,0x413d10
ROOTS=(REFRESH,SET,FLAG1,FLAG2,ADMIT,VECTOR)
def f(x0):return single(fbits(x0))
def physical(plan,cpus):
    check(hex(SUM)not in plan['procedures'] and plan['anchors'][hex(SUM)]['code'],'not a standalone entry')
    original=cpus['R'].img
    size=load('retail')['observed'][hex(SUM)]['n'];gap=0x408220-SUM
    check(size==225 and gap==240 and original.read(0x408220,5)!=bytes([204])*5,'wrong diagnostic')
    seen={}
    for m,c in cpus.items():
        if m=='R':continue
        p=c.addr[SUM]
        check([v[1] for v in c.img.procs[p]]==[size] and min(t for t in c.img.starts if t>p)-p==gap,'physical helper changed')
        b=c.img.read(p,gap);check(original.read(SUM,gap)==b,'changed record helper')
        seen[m]=dict(raw=sha(b),offset=p-c.img.base)
    check(seen['A']['offset']!=seen['B']['offset'],'stationary diagnostic')
    return dict(physical=gap,body=size,interval=256,retail=sha(original.read(SUM,256)),moved=seen['A']['offset']!=seen['B']['offset'],
          observed={m:dict(raw=z['raw']) for m,z in seen.items()},
          other_entry='0x408220',credit=0)
def setup(c,plan):
    os_layer.cpu_setup(c,plan)
    c.v.mem_write(0,word(MASK));c.place=VEC
    p=c.addr[STATE]
    check(p>=c.img.code_end,'world pointer in code')
    c.v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(p,word(WORLD))
    def event(vm,p,n,k):
        cx=vm.reg_read(CX)
        if k==REFRESH:
            check(cx==WORLD,'wrong receiver');c.ops.append(('refresh',))
        else:
            check(cx==REC,'wrong record');c.ops.append(('sum',))
    for h in (SUM,REFRESH):
        addr=c.addr[h];c.v.hook_add(UC_HOOK_CODE,event,h,begin=addr,end=addr)
    def write(v,k,p,n,x,_):
        if c.place!=VEC and c.place<=p and p+n<=c.place+12:
            c.ops.append(('write',VEC-DATA+p-c.place,n,x&((1<<(n*8))-1)))
            return
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if c.addr[MUTEX]<=p and p+n<=c.addr[MUTEX]+48:return
        if n==4 and any(p==c.addr[r]+off for r in (R1,R4)for off in (4,20)):return
        check((REC<=p and p+n<=REC+0x311)or(QUEUE<=p and p+n<=QUEUE+1028)or (VEC<=p and p+n<=VEC+12),'write outside fields '+hex(p))
        c.ops.append(('write',p-DATA,n,x&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def restore(c,s):
    c.write(DATA,s[0]);c.v.mem_write(c.addr[R1],s[1]);c.v.mem_write(c.addr[R4],s[2])
    c.v.mem_write(c.addr[MUTEX],os_layer.LOCK_INIT)
def snapshot(c):
    check(not c.held and c.read(0,4)==word(MASK)and c.read(c.addr[MUTEX],48)==os_layer.LOCK_INIT and
          c.read(c.addr[STATE],4)==word(WORLD),'global state or lock not restored')
    return c.read(DATA,EXTENT),c.read(c.addr[R1],24),c.read(c.addr[R4],24)
def execute(c,h,args,fp):
    c.ops.clear()
    self_ptr=VEC if h==VECTOR else WORLD if h in (REFRESH,FLAG1)else 0xb1c0d9e0
    c.call(h,self_ptr,args=args,fp=fp,limit=64000)
    return snapshot(c),tuple(c.ops)
def oracle(s,h,args,fp,p):
    b,one,four=map(bytearray,s);events=[]
    def write(q,n,x):
        v=x&((1<<(n*8))-1)
        b[q-DATA:q-DATA+n]=v.to_bytes(n,'little');events.append(('write',q-DATA,n,v))
    def draw(k):
        stream=one if k==1 else four;old=get(stream,4);limit=get(stream,16)
        new=(old*48271)%0x7fffffff
        put(stream,4,new);put(stream,20,new)
        events.extend([('next',k,old),('enter',),('leave',)]);p['rng'+str(k)]+=1
        return new%limit
    def add(i,x):
        next_value=b[REC-DATA+i]+x
        p['carry']+=int(next_value>=256)
        write(REC+i,1,next_value)
    if h==VECTOR:
        _,a1,a2=fp;x=single(a1);y=single(a2);maximum=f(get(one,16))
        v=f(f(f(draw(1))/f(f(maximum*.5)-1.))-1.)
        write(VEC,4,fbits(f(f(v*x)*.5)))
        w=f(f(draw(1))/f(maximum-1.))
        write(VEC+8,4,0);write(VEC+4,4,fbits(f(w*y)))
        p['natural']+=int(x==296. and y==64.)
        for key,value in [('x',x),('y',y)]:
            p[key+('negative'if value<0 else 'positive'if value>0 else 'zero')]+=1
    else:
        ix=args[0]if args else -1
        if h==ADMIT:
            if b[REC-DATA+0x1ae+ix]==1:
                p['duplicate']+=1
                return s,()
            size=get(b,QUEUE-DATA);check(size<256,'queue full')
            write(QUEUE+4+4*size,4,ix);write(QUEUE,4,size+1);write(REC+0x1ae+ix,1,1)
            p['admitted']+=1
        if h==SET:write(REC+0x1ac+ix,1,args[-1]&255)
        elif h==FLAG1:write(REC+0x28e+ix,1,1)
        elif h==FLAG2:write(REC+0x26e+ix,1,1)
        if h in (REFRESH,ADMIT):events.append(('refresh',))
        events.append(('sum',));p['sums']+=1
        write(REC+0x2f0,1,sum(b[REC-DATA+0xa4:REC-DATA+0x2ef]))
        index=draw(4)%32;add(0x2cf+index,1);p['a'+str(index)]+=1
        add(0x2f0,1);add(0x2ef,2)
        index=draw(4)%32;add(0x2f1+index,1);p['b'+str(index)]+=1
    return (bytes(b),bytes(one),bytes(four)),tuple(events)
def make(r,j,src,history=False):
    b=bytearray(src)
    for ptr,n in [(REC-24,0x344),(QUEUE-32,1088),(VEC-24,60)]:
        b[ptr-DATA:ptr-DATA+n]=r.randbytes(n)
    if j%11==0:b[REC-DATA+0xa4:REC-DATA+0x311]=bytes([255])*0x26d
    b[REC-DATA+0x1ae+j%32]=(0,1,2,255)[(j//3)%4] if not history else 0
    put(b,QUEUE-DATA,j%255)
    def stream(ranges):
        d=bytearray(r.randbytes(24))
        seed=r.randrange(1,0x7fffffff)if history or j%5 else (0,1,0x7ffffffe,0x7fffffff,MASK)[(j//5)%5]
        put(d,4,seed);put(d,16,0xffff00 if history else ranges[j%len(ranges)])
        return bytes(d)
    return bytes(b),stream([3,7,17,31,32,33,256,65536,0xffff00,0x7fffffff,MASK]),stream([1,2,7,32,256,65536,0x7fffffff]+[0xffff00]*9)
def arguments(h,j,t,r):
    idx=j%32
    if h==VECTOR:
        if j%4==0:x,y=296.,64.
        else:
            x=r.choice([-296.,0.,-0.,296.,-1.,r.uniform(-2200,2200)])
            y=r.choice([-64.,0.,-0.,64.,1.,r.uniform(-2200,2200)])
        return (),(r.getrandbits(128),(r.getrandbits(96)<<32)|fbits(x),(r.getrandbits(96)<<32)|fbits(y))
    if h==REFRESH:return (),()
    if h==ADMIT:return (idx,),()
    a=(idx,r.getrandbits(32))
    if h==SET:a+=((r.getrandbits(24)<<8)|((j+137*t)&255),)
    return a,()
def encode(z):
    return b''.join(z[0])+repr(z[1]).encode()
def detail(got,want):
    return dict(first=[mismatch(a,b)for a,b in zip(got[0],want[0])],expected=want[1],actual=got[1])
def direct(seed,n):
    plan,cpus=start()
    for c in cpus.values():setup(c,plan)
    observed={};bad={}
    for h in ROOTS:
        name=hex(h)
        if name not in plan['procedures']:continue
        r=keyed(seed,'record/'+name);changes=Counter()
        truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        src=r.randbytes(EXTENT);steps=3 if h==VECTOR else 2
        for j in range(n):
            s=make(r,j,src)
            if j<64:
                # Consecutive ordinary states cover all 32 first and second indices.
                s=(s[0],s[1],paint(paint(s[2],4,j+1),16,0xffff00))
            for c in cpus.values():restore(c,s)
            for t in range(steps):
                args,x=arguments(h,j,t,r)
                goal=oracle(s,h,args,x,changes);s=goal[0];truth.update(encode(goal))
                for m,c in cpus.items():
                    got=execute(c,h,args,x);hashes[m].update(encode(got))
                    if goal!=got:
                        first=detail(got,goal)
                        check(m!='R','reference '+str((name,j,t,first)))
                        z=bad.setdefault(name,{}).setdefault(m,dict(n=0,first=dict(j=j,t=t,**first)));z['n']+=1
        blocks={}
        for m,c in cpus.items():
            a=c.addr[h];length=plan['procedures'][name]['length']if m=='R'else c.img.procs[a][0][1]
            c.blocks={(p,n) for p,n in c.blocks if a<=p<a+length}
            blocks[m]=c.seen(h,length)
        observed[name]=dict(cases=n*steps,failures=len(bad.get(name,{})),paths=changes,
            models=['retail thread ID and uncontended lock calls'],hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(observed),cases=sum(z['cases']for z in observed.values()),invocations=sum(c.calls for c in cpus.values()),failures=len(bad)),
        observations=observed,differences=bad,diagnostic=physical(plan,cpus))
TOP=STACK-2048
FRAME=TOP+256
SLOT=FRAME-0x58
def prepare_client(c,ref):
    if c.mode!='R':
        for page in (0x51d000,0x413000,0x5aa000):
            c.v.mem_map(page,4096,UC_PROT_READ|(0 if page==0x5aa000 else UC_PROT_EXEC))
            c.v.mem_write(page,ref.read(page,4096))
    def stop(v,ip,n,_):
        if c.inside:v.emu_stop()
    c.inside=False
    for addr in (VECTOR,0x51da4f):c.v.hook_add(UC_HOOK_CODE,stop,begin=addr,end=addr)
    check(c.read(0x51da37,24)==ref.read(0x51da37,24)and get(c.read(0x51da4b,4))+0x51da4f & MASK==VECTOR,'call site')

def from_client(c,j):
    # The output lives on the real client's stack. Snapshot and compare it independently, leaving DATA unchanged.
    c.ops.clear();v=c.v;c.place=SLOT
    guard=word(0x91334456)*4
    v.mem_write(SLOT-16,guard+c.read(VEC,12)+guard)
    v.mem_write(TOP,word(0xddbccbbc))
    for r,x0 in [(SP,TOP),(SAVED[-1],FRAME),(X0,fbits(float(j))),(X0+1,0x4554),(X0+2,0x8899),(x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_EFLAGS,2)]:v.reg_write(r,x0)
    c.inside=True;v.emu_start(0x51da37,STOP,count=15)
    check(v.reg_read(IP)==VECTOR and v.reg_read(CX)==SLOT and v.reg_read(SP)==TOP-4 and get(c.read(TOP-4,4))==0x51da4f and
          (v.reg_read(X0+1)&MASK,v.reg_read(X0+2)&MASK)==(fbits(296.),fbits(64.)),'caller ABI')
    c.inside=False
    regs=tuple(v.reg_read(r)for r in SAVED)
    v.emu_start(c.addr[VECTOR],0x51da4f,count=20000);c.calls+=1
    check(v.reg_read(IP)==0x51da4f and v.reg_read(SP)==TOP and c.read(TOP,4)==word(0xddbccbbc) and
          c.read(SLOT-16,16)==guard==c.read(SLOT+12,16)and tuple(v.reg_read(r)for r in SAVED)==regs,'client return')
    c.place=VEC
    return snapshot(c),c.read(SLOT,12),tuple(c.ops)

def history(seed,count):
    plan,cpus=start();sums=Counter();hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256()
    for c in cpus.values():setup(c,plan);prepare_client(c,cpus['R'].img)
    r=keyed(seed,'alternating-streams');base=r.randbytes(EXTENT)
    fp=(0,fbits(296.),fbits(64.));other=(1,fbits(-32.),fbits(8.))
    for j in range(count):
        idx=j%32;initial=make(r,j,base,True)
        samples=[(ADMIT,(idx,),()),(VECTOR,(),fp),(FLAG1,(idx,123),()),(ADMIT,(idx,),()),(VECTOR,(),other),(REFRESH,(),())]
        s=initial;reference=[]
        for args in samples:
            outcome=oracle(s,*args,Counter());reference.append(outcome);s=outcome[0]
            truth.update(encode(outcome))
        data,one2,four2=reference[1][0]
        vec=data[VEC-DATA:VEC-DATA+12]
        for m,c in cpus.items():
            restore(c,initial)
            saved=snapshot(c)
            first=execute(c,*samples[0])
            check(first==reference[0],'admission')
            mid=snapshot(c)
            # At this point the natural vector caller should alter RNG1 and its local object only.
            actual,local,events=from_client(c,j)
            check(actual==(mid[0],one2,four2) and local==vec and events==reference[1][1],'caller placement')
            sums['caller']+=1
            restore(c,mid)
            correct=[first]+[execute(c,*g)for g in samples[1:]]
            check(correct==reference and correct[3][0]==correct[2][0] and not correct[3][1],'duplicate record')
            restore(c,saved);prediction=execute(c,VECTOR,(),other)
            check(prediction!=reference[1],'alternate vector')
            execute(c,FLAG2,(idx,456),());stale=snapshot(c)
            restore(c,saved);fixed=[execute(c,*g)for g in samples]
            check(fixed==correct,'combined rewind')
            sums['corrected']+=1
            for z in fixed:hashes[m].update(encode(z))
            restore(c,mid)
            check([execute(c,*g)for g in samples[1:]]==correct[1:],'middle restore')
            sums['midpoint']+=1
            for k in (1,2):
                missing=list(saved);missing[k]=stale[k];restore(c,missing)
                observed=[execute(c,*g)for g in samples[:2]]
                check(observed[1][0][k]!=reference[1][0][k] and observed[1][0][3-k]==reference[1][0][3-k],'stream isolation')
                sums['omitted_rng'+('1'if k==1 else '4')]+=1
            incomplete=list(saved);b=bytearray(incomplete[0]);b[REC-DATA+0x1ae+idx]=1;incomplete[0]=bytes(b)
            restore(c,incomplete);skipped=execute(c,*samples[0])
            check(not skipped[1] and skipped[0][2]!=first[0][2]and get(skipped[0][0],QUEUE-DATA)!=get(first[0][0],QUEUE-DATA),'lost flag')
            sums['omitted_record']+=1
            restore(c,saved);inv1=execute(c,*samples[1]);inv2=execute(c,*samples[0])
            check(inv2[0]==reference[1][0] and inv1[1]+inv2[1]!=first[1]+correct[1][1],'order witness')
            sums['reordered']+=1
    return dict(summary=dict(roots=5,cases=count,windows=count,invocations=sum(c.calls for c in cpus.values()),failures=0),differences={},
        expected=truth.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},history=sums,diagnostic=physical(plan,cpus),additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
