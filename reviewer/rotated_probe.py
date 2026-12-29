"""Execute the real flush, transformation, trigonometry, mode setter and callback sequence.
The isolated device observes arguments and consumed numerical values. No native driver is loaded."""
import sys
sys.path[:0]=['/judge','/libpy']
import math
from materials_probe import *
LAYER,TRI,LINE,FRAME,FILL=ALL=(0x4c42b0,0x4c4380,0x4c46b0,0x4c4910,0x4c4d20)
WIDTH={TRI:3,LINE:2,FRAME:5,FILL:4}
MODE={TRI:(5,1),LINE:(3,1),FRAME:(3,4),FILL:(5,2)}
SIN,COS=0x47a070,0x47a0c0
WINDOW=640;FIRST=COLORED-WINDOW
def f(t):return single(fbits(t))
def setup_rot(c):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(RES&~4095,8192,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(RING&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(FIRST&~4095,8192,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    v.mem_write(c.addr[GLOBAL],word(ANM));v.mem_write(c.addr[DEVICE],word(DEV))
    check(c.addr[FLAG]>=c.img.code_end,'foreign flag')
    v.mem_protect(c.addr[FLAG]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.writes=[];c.events=[];c.bad=[]
    def watch(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==c.addr[FLAG]:p=FLAG
        bases=((ANM,1),(ANM+0xc0,4),(CACHE+6,1),(PENDING,4),(RING+4,4),(COLORED,4),(FLAG,4),(FIRST,WINDOW))
        if not any(a<=p and p+n<=a+b for a,b in bases):c.bad.append((hex(p),n))
        c.writes.append((p,n,value&((1<<(8*n))-1)))
    def mark(vm,p,n,k):
        sp=vm.reg_read(SP)
        if k in (SIN,COS):
            x=struct.unpack('<d',c.read(sp+4,8))[0];check(math.isfinite(x)and x==f(x),'invalid extended angle')
            c.events.append((k,fbits(x)));return
        check(vm.reg_read(CX)==ANM,'unexpected receiver')
        if k==FILL:
            reg=[vm.reg_read(X0+j)&MASK for j in (1,2,3)]
            args=list(struct.unpack('<6I',c.read(sp+4,24)))
            c.events.append((k,tuple(reg+args)))
        if k==FLUSH:c.events.append((k,get(c.read(PENDING,4))))
        if k==STAGE:c.events.append((k,get(c.read(sp+4,4))&255))
    def endpoint(vm,p,n,slot):
        sp=vm.reg_read(SP)
        args=struct.unpack('<'+'I'*SLOTS[slot],c.read(sp+4,4*SLOTS[slot]))
        check(args[0]==DEV,'wrong numeric device')
        before=summary(c.read(ANM,1)[0],c.read(ANM+0xbc,24),c.read(CACHE,20),c.read(PENDING,4),c.read(RING,12),get(c.read(c.addr[FLAG],4)))
        c.events.append((slot,args,before,c.read(COLORED,8).hex(),sha(c.read(FIRST,WINDOW))))
        value=c.answer;vm.reg_write(CX,0x13aa1122);vm.reg_write(DX,0x22ab4400)
        vm.reg_write(AX,value);vm.reg_write(SP,sp+4+4*len(args));vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    for k in (FLUSH,STAGE,SIN,COS,FILL):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,mark,k,begin=p,end=p)
    for k in SLOTS:
        p=PORT+8*k;v.hook_add(UC_HOOK_CODE,endpoint,k,begin=p,end=p)
def sample(r,j,a):
    state,q=new(r,j,STRIP);b=bytearray(state[0]);x=ANM-DATA
    d=WIDTH.get(a,4)
    # The line writes RHW in five slots, even though the draw consumes only two.
    # Exercise live cursor values with space for every write, and the exact early return.
    space=(d,5 if a==LINE else d+1,8,9,18,21,27)[j%7]
    if j%5==1:put(b,x+0xc0,MASK)
    for k in (0xcc,0xd0):put(b,x+k,fbits(r.uniform(-5.,10.)))
    state=(bytes(b),*state[1:5],word(COLORED-20*space)+word(FIRST),state[6],r.randbytes(WINDOW))
    q['left']=r.getrandbits(32);q['right']=r.getrandbits(32)
    angles=(0.,-0.,.25,-.5,1.,3.14159265,-3.14159265,1.570796326,-2.5,6.2831853,r.uniform(-7.,7.))
    q['coords']=[f(r.uniform(-300.,300.))for _ in range(4)]+[f(angles[j%len(angles)])]
    q['align']=(j%3,(j//3)%3)
    return state,q
def load_rot(c,st):
    load_state(c,st[:-1]);c.v.mem_write(FIRST,st[-1])
def state_rot(c):return (*current(c),c.read(FIRST,WINDOW))
def parameters(q):
    return tuple(map(fbits,q['coords']))+(q['left'],q['right'],*q['align'])
def invoke(c,a,q,j):
    c.writes.clear();c.bad.clear();c.events.clear();c.answer=q['reply']
    vals=parameters(q);fp=(0xba313050,*vals[:3]);args=vals[(4 if a==LINE else 3):]
    ret=c.call(a,ANM,args=args,fp=fp,clobber=j,limit=100000)
    check(not c.bad and get(c.read(c.addr[GLOBAL],4))==ANM and get(c.read(c.addr[DEVICE],4))==DEV,'outside writes '+str(c.bad[:2]))
    return state_rot(c),ret,c.events.copy(),c.writes.copy()
def axes(size,choice,third=False):
    if choice==0:return (f(-size/3),f(f(size*2.)/3)) if third else(f(-size*.5),f(size*.5))
    if choice==1:return 0.,size
    if choice==2:return -size,0.
    return 0.,0.
def goal(st,q,a):
    b,meta,cache,pending,ring,cursor,flag,window=map(bytearray,st);x=ANM-DATA
    count=Counter();events=[];changed=set()
    def store(buf,k,base,v):
        put(buf,k,v);changed.update(range(base+k,base+k+4))
    def dev(slot,*args):
        events.append((slot,(DEV,*args),summary(b[x],b[x+0xbc:x+0xd4],cache,pending,ring,get(flag)),cursor.hex(),sha(bytes(window))))
    def submit():store(b,x+0xc0,DATA,get(b,x+0xc0)+1)
    def flush():
        n=get(pending);events.append((FLUSH,n))
        if n:
            dev(89,0x144);dev(83,4,(n*2)&MASK,get(ring,4),28)
            submit();store(ring,4,RING,get(ring));store(pending,0,PENDING,0);count['flush']+=1
    def paint_shape(kind,values):
        if kind==FILL:events.append((FILL,values))
        n=WIDTH[kind];p=get(cursor,0);at=p-FIRST
        if p+n*20>=COLORED:count['capacity']+=1;return
        flush()
        cx,cy,w,h,angle=map(single,values[:5]);left,right,across,down=values[5:]
        events.extend([(SIN,fbits(angle)),(COS,fbits(angle))])
        sn=f(math.sin(angle));cs=f(math.cos(angle))
        l,r=axes(w,across,kind==TRI);t,d=axes(h,down);m=0. if not down else f(h*.5)if down==1 else f(-h*.5)
        pairs={LINE:[(l,0.),(r,0.)],TRI:[(l,t),(r,m),(l,d)],FILL:[(l,t),(r,t),(l,d),(r,d)],
              FRAME:[(l,t),(r,t),(r,d),(l,d),(l,t)]}[kind]
        colors={LINE:[left,right],TRI:[left,right,left],FILL:[left,right,left,right],FRAME:[left,right,right,left,left]}[kind]
        for i,(u,v) in enumerate(pairs):
            qx=f(f(f(u*cs)-f(v*sn))+cx);qy=f(f(f(u*sn)+f(v*cs))+cy)
            vals=[fbits(qx+single(get(b,x+0xcc))),fbits(qy+single(get(b,x+0xd0))),0,fbits(1.),colors[i]]
            for j,w0 in enumerate(vals):store(window,at+20*i+j*4,FIRST,w0)
        if kind==LINE:
            for i in (2,3,4):store(window,at+20*i+12,FIRST,fbits(1.))
        if get(flag):
            flush();store(flag,0,FLAG,0);dev(57,14,0);count['clear14']+=1
        if cache[6]!=1:cache[6]=1;changed.add(CACHE+6)
        events.append((STAGE,2))
        if b[x]!=2:
            flush()
            for op,param in zip((5,6,2,3,4,1),STAGES[2]):dev(67,0,op,param)
            b[x]=2;changed.add(ANM);count['stage']+=1
        dev(89,0x44);dev(83,*MODE[kind],p,20);store(cursor,0,COLORED,p+n*20)
        submit();count['draws']+=1
    vals=parameters(q)
    if a==LAYER:
        dim=lambda u:(u&0xffffff)|((u>>1)&0x7f000000)
        first=(*vals[:2],fbits(q['coords'][2]+1.),fbits(q['coords'][3]+1.),vals[4],dim(vals[5]),dim(vals[6]),*vals[7:])
        paint_shape(FILL,first);paint_shape(FILL,vals)
    else:paint_shape(a,vals)
    return tuple(map(bytes,(b,meta,cache,pending,ring,cursor,flag,window))),0,events,changed,count
def stamp(st,value,events):
    return b''.join(st)+word(value)+repr(events).encode()
def audit(want,out):
    expected,ret,events,addresses,stats=want
    got,value,seen,writes=out
    actual={p+j for p,n,v in writes for j in range(n)}
    if actual!=addresses:return dict(missing=sorted(addresses-actual)[:6],added=sorted(actual-addresses)[:6])
    if value!=ret:return dict(ret=value)
    if expected!=got:
        k=next(i for i in range(len(got))if expected[i]!=got[i]);n=mismatch(expected[k],got[k])
        return dict(segment=k,offset=n,want=expected[k][n:n+12].hex(),seen=got[k][n:n+12].hex())
    if events!=seen:
        t=next((i for i in range(min(len(events),len(seen)))if events[i]!=seen[i]),min(len(events),len(seen)))
        return dict(index=t,expected=str(events[t:t+1])[:200],actual=str(seen[t:t+1])[:200])
def trial(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup_rot(c)
    for a in ALL:
        h=hex(a);rng=keyed(seed,h)
        stats=Counter();want=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus}
        stores={m:hashlib.sha256()for m in cpus};hooks={};bad=0
        for m,c in cpus.items():
            pc=c.addr[a];extent=plan['procedures'][h]['length']if m=='R'else c.img.procs[pc][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=pc,end=pc+extent-1),extent
        for j in range(n):
            state,q=sample(rng,j,a);e=goal(state,q,a)
            stats.update(e[4]);stats['submissions_'+str(e[4]['draws'])]+=1;stats['axes_'+''.join(map(str,q['align']))]+=1
            want.update(stamp(*e[:3]))
            for m,c in cpus.items():
                load_rot(c,state)
                try:got=invoke(c,a,q,j)
                except Exception as ex:raise ValueError((h,m,j,str(ex),str(c.events[:3])[:172]))from ex
                problem=audit(e,got)
                if problem:bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,**problem))
                hs[m].update(stamp(*got[:3]));stores[m].update(repr(got[3]).encode())
        block={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);block[m]=c.seen(a,length)
        obs[h]=dict(cases=n,paths=stats,models=plan['procedures'][h]['details']['models'],expected=want.hexdigest(),hashes={m:v.hexdigest()for m,v in hs.items()},store_sequences={m:v.hexdigest()for m,v in stores.items()},blocks=block,same_observed_blocks=block['R']==block['A']==block['B'],failures=bad)
    return dict(summary=dict(cases=n*len(ALL),invocations=sum(c.calls for c in cpus.values()),roots=len(ALL),failures=sum(v['failures']for v in obs.values())),
        observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(trial(sys.argv[1],int(sys.argv[2]))))
