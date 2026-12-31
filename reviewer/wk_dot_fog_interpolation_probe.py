"""Actual fog value interpolation, native clock, color scale and sum, easing and stack-cookie."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x40bed0;CLOCK=0x4026c0;ADD=0x40cb90;SCALE=0x40cb10;EASE=0x4d5e10;COOKIE=0x462f2d
SET=0x40cc90;SCRIPT=0x4ea770;S=DATA;OUT=S+0x18000;RATE=S+0x19000;OWNER=S+0x20000;PROGRAM=S+0x30000;N=0x3800;TRACK=S+0x14c
def fog(r,i):
    samples=(0.,-0.,.125,255.,-127.5,4096.,-1.e-4,2.,-280.,1.e-20)
    return struct.pack('<6fI',*(r.choice(samples+(r.uniform(-432,525),)) for _ in range(6)),r.getrandbits(32))
def protect(c,p):
    a=p&~4095;check(not c.img.code(a) and not c.img.code(a+4095),'actual data only');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
def init(c):
    c.root=c.addr[ROOT];c.cover=set();c.path=[];c.writes=[];c.counters=Counter()
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(-1))
    protect(c,c.addr[0x596da0])
    def hit(v,p,n,k):c.path.append(k);c.counters[k]+=1
    for k in (ROOT,CLOCK,ADD,SCALE,EASE,COOKIE,SET,SCRIPT):
        c.v.hook_add(UC_HOOK_CODE,hit,hex(k),begin=c.addr[k],end=c.addr[k])
    def code(v,p,n,_):c.cover.update(range(p-c.root,p-c.root+n))
    c.v.hook_add(UC_HOOK_CODE,code,begin=c.root,end=c.root+(1085 if c.mode=='R'else c.img.procs[c.root][0][1])-1)
    def wrote(v,kind,p,n,val,_):
        if (S<=p<S+N or OUT<=p<OUT+64) and c.root<=v.reg_read(IP)<c.root+1085:
            c.writes.append((p,n,val&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,wrote)
def prepare(c,data,j,r):
    c.write(S,data);c.write(OUT,bytes([0xa5])*64);c.write(RATE,word(fbits(r)))
    c.v.mem_write(c.addr[0x596da0],word(0 if j%9==0 else RATE));c.path.clear();c.writes.clear();c.blocks.clear()
def make(seed,j):
    r=keyed(seed,'fog-independent-'+str(j));b=bytearray(r.randbytes(N))
    p=TRACK-S
    for i in range(5):b[p+28*i:p+28*i+28]=fog(r,i)
    method=j%18;phase=j//18%8;end=(0,0,-3,1,2,17,17,17)[phase];t=(0,3,2,0,1,0,7,16)[phase]
    struct.pack_into('<iifIIii',b,p+140,t-1,t,float(t)+(0.,.25,.5,.75)[j//2%4],j%3,(0,1,2,17)[j//3%4],end,method)
    return bytes(b),method,phase,(0.,.25,.99,1.,1.01,1.75,-.5)[j//5%7]
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    digs={m:hashlib.sha256()for m in cs};bad={};phases=Counter();modes=Counter()
    for j in range(n):
        data,method,phase,rate=make(seed,j);ref=None;phases[phase]+=1;modes[method]+=1
        for m,c in cs.items():
            prepare(c,data,j,rate)
            v=c.call(ROOT,ecx=TRACK,args=[OUT+8],clobber=j,limit=90000)
            res=(v,c.read(S,N),c.read(OUT,64),tuple(c.path),tuple(c.writes))
            check(v==OUT+8 and c.read(OUT,8)==b'\xa5'*8 and c.read(OUT+36,28)==b'\xa5'*28 and c.read(0,4)==word(-1),'actual returned value and guards')
            if m=='R':ref=res
            elif res!=ref:
                b=bad.setdefault(m,dict(n=0,first=j));b['n']+=1
            digs[m].update(repr(res).encode())
    hashes={m:v.hexdigest()for m,v in digs.items()};counts={m:dict(c.counters)for m,c in cs.items()};blocks={m:dict(body=1085 if m=='R'else c.img.procs[c.root][0][1],covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()}
    if not control:check(not bad and len(set(hashes.values()))==1 and all(z['covered']==z['body']==1085 for z in blocks.values()),('actual fog direct',bad,{m:z['covered']for m,z in blocks.items()}))
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(v['n']for v in bad.values())),observations={hex(ROOT):dict(cases=n,expected=hashes['R'],hashes=hashes,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,actual_events=counts,phases=dict(phases),modes=dict(modes),failures=sum(v['n']for v in bad.values()),models=['Native clock, ease, scale, add and security protect; all fog fields, exact root memory writes and real callee order.'])},differences={hex(ROOT):bad}if bad else {})
def replay(seed,n):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};events={};phases=Counter();root_paths=Counter()
    for j in range(n):
        r=keyed(seed,'fog-replay-'+str(j));b=bytearray(N);b[0x394:0x3b0]=fog(r,j)
        struct.pack_into('<iifII',b,0,-1,0,0.,0,1);put(b,0x3b0,OWNER);dur=2+j%5;method=j%18
        # actual script 9 installs a fog transition, subsequent frames wait at opcode 0.
        sc=bytearray(64);struct.pack_into('<ihhiiIff',sc,0,0,9,32,dur,method,r.getrandbits(32),r.uniform(-250,100),r.uniform(200,600));struct.pack_into('<ihh',sc,32,100,0,8)
        own=bytearray(N);put(own,0x35f8,PROGRAM);ref=None
        for m,c in cs.items():
            prepare(c,bytes(b),j,1.);c.write(OWNER,own);c.write(PROGRAM,sc);seq=[]
            for t in range(8):
                c.path.clear();previous_count=c.counters[hex(ROOT)]
                v=c.call(SCRIPT,ecx=S,limit=140000,clobber=t+j)
                # native parent returns and publishes all fog channels; actual temporary output is on its stack.
                check(v==0 and c.read(0,4)==word(-1),'actual scene script return')
                data=c.read(S,N)
                # Original caller has no cookie, while the real independently rebuilt caller has one extra
                # guard per call. Keep full event totals and compare semantic paths separately.
                expected_cookie=(c.counters[hex(ROOT)]-previous_count)+(m!='R')
                check(c.path.count(hex(COOKIE))==expected_cookie,'actual cookie counters')
                seq.append((data,c.read(OWNER,N),c.read(PROGRAM,len(sc)),tuple(k for k in c.path if k!=hex(COOKIE))))
                if m=='R':root_paths['sample' if c.counters[hex(ROOT)]>previous_count else 'idle']+=1
            value=tuple(seq)
            if m=='R':ref=value
            elif value!=ref:
                diff=[]
                for t,(a,b) in enumerate(zip(ref,value)):
                    if a!=b:
                        diff.append((t,[[k, [(hex(i),x,y) for i,(x,y) in enumerate(zip(a[k],b[k])) if x!=y][:14]]for k in range(3)],a[3],b[3]))
                raise ValueError(('actual script start and fog transition',m,j,diff))
            dig[m].update(repr(value).encode())
        phases[method]+=1
    events={m:dict(c.counters)for m,c in cs.items()};hs={m:g.hexdigest()for m,g in dig.items()}
    check(len(set(hs.values()))==1 and events['A']==events['B'] and events['A'][hex(COOKIE)]-events['R'][hex(COOKIE)]==8*n and all(events['R'][k]==events['A'][k]for k in events['R']if k!=hex(COOKIE)),'actual continuous scene script')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),observations={},differences={},details=dict(hashes=hs,events=events,phases=dict(phases),root_paths=dict(root_paths)))
