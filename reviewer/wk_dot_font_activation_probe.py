"""True notification activation, native task insertion, full sprite reset and parameter installation."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4e7430;LOAD=0x4ce870;ERROR=0x4d6be0;CREATE=0x4d5a60;DRAW=0x4d5bb0;UPDATE=0x4d5c70;RESET=0x404cf0;INSTALL=0x4c1c20;ENTER=0x46230c;LEAVE=0x46231d
SCALE=0x62eeb0;ALERT=0x62b06c;CHAIN=0x5d1a24;LOCK=0x62ad18
Q=DATA+0x1000;J=DATA+0x1b000;B=DATA+0x20000;M=DATA+0x31000;O=DATA+0x32000;M2=DATA+0x33000;O2=DATA+0x34000;ADD=STOP+0x80
N=0x19800;HOOKS=(8,12,0x197c4,0x197c8,0x197cc,0x197d0)
CB=(0x4e6f00,0x4e6ef0,0x4e6e90,0x4e6da0,0x4e6d80,0x4e6d60);PRI=(8,100,59,82,73,83)
FACTORS=(0,0x3f8ccccc,0x3f8ccccd,0x3f8cccce,0x3fcccccc,0x3fcccccd,0x3fccccce,0x7fc00001,0xff800000,0x7f800000,0xc0000000,0x3f800000)
def wr(c,p,v):c.v.mem_write(p,word(v))
def rd(c,p):return get(c.read(p,4))
def cstr(c,p):return c.read(p,64).split(b'\0')[0].hex()
def protect(c,p,n=4):
    for a in range(p&~4095,(p+n+4095)&~4095,4096):
        check(not c.img.code(a)and not c.img.code(a+4095),'actual data only');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
def init(c):
    c.events=[];c.cover=set();c.role={c.addr[k]:k for k in CB};c.root=c.addr[ROOT];c.counter=Counter();c.job=0;c.idx=0;c.j=0;c.control=False
    for k,n in ((SCALE,4),(ALERT,4),(CHAIN,4),(LOCK,48)):protect(c,c.addr[k],n)
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK);wr(c,0x24,271)
    c.v.mem_map(STOP&~4095,4096,UC_PROT_READ|UC_PROT_EXEC)
    def ret(v,r,n):sp=v.reg_read(SP);v.reg_write(AX,r&MASK);v.reg_write(SP,sp+4+n);v.reg_write(IP,rd(c,sp))
    def service(v,a,n,k):
        sp=v.reg_read(SP);arg=lambda j:rd(c,sp+4+4*j);c.counter[k]+=1
        if k=='load':
            slot=arg(0);nm=cstr(c,arg(1));check(slot==2,'actual font slot')
            c.events.append(('load',slot,nm));ret(v,0 if c.j%5==0 else B,8)
        elif k=='error':
            check(arg(0)==c.addr[ALERT],'actual error channel');c.events.append(('error',cstr(c,arg(1)),rd(c,Q+0x197b8)));ret(v,0,0)
        elif k=='create':
            idx=c.idx;ptr=J+idx*0x40;addr=c.role[arg(0)];check(addr==CB[idx]and idx<6,'actual six callback identities')
            c.events.append(('create',addr,tuple(rd(c,Q+k0)for k0 in HOOKS)))
            # External task provisioning may carry an initialization callback. Its actual body
            # is executed by the native insert, not by the service fixture.
            onadd=ADD if (idx+c.j)%3==0 or idx==5 and c.j%7==1 else 0
            c.write(ptr,struct.pack('<10I',0,1|(2 if c.j%2 else 0),c.addr[addr],onadd,0,ptr,0,0,0,0));c.idx+=1;ret(v,ptr,4)
        elif k=='enter' or k=='leave':
            check(arg(0)==c.addr[LOCK],'actual synchronization target');d=rd(c,c.addr[LOCK]+44);check(d==(0 if k=='enter'else 1),'actual native lock pair');wr(c,c.addr[LOCK]+44,d+(1 if k=='enter'else-1));c.events.append((k,c.job,rd(c,Q+0x197b8)));ret(v,0,0)
        elif k=='callback':
            check(arg(0)==Q,'actual task init receiver')
            c.events.append(('callback',c.job,rd(c,Q+0x197b8),rd(c,Q+HOOKS[-1])))
            if c.control:
                # Simulate a true initialization callback republishing the manager.
                wr(c,c.addr[CHAIN],M2)
            elif c.job==J+5*0x40 and c.j%7==1:wr(c,Q+0x197b8,B+0x300)
            ret(v,23,0)
    for k,name in [(LOAD,'load'),(ERROR,'error'),(CREATE,'create'),(ENTER,'enter'),(LEAVE,'leave')]:
        c.v.hook_add(UC_HOOK_CODE,service,name,begin=c.addr[k],end=c.addr[k])
    c.v.hook_add(UC_HOOK_CODE,service,'callback',begin=ADD,end=ADD)
    def real(v,a,n,k):
        sp=v.reg_read(SP);arg=lambda j:rd(c,sp+4+4*j);cx=v.reg_read(CX);c.counter[k]+=1
        if k in ('draw','update'):
            c.job=arg(0);pri=arg(1);c.events.append((k,c.job,pri,rd(c,c.job+4),rd(c,c.job+0x24),tuple(rd(c,Q+k0)for k0 in HOOKS)))
            check(rd(c,c.job+4)&2==0 and rd(c,c.job+0x24)==Q,'native task receiver/flags')
        elif k=='reset':c.events.append((k,cx,rd(c,Q+0x197b8)))
        else:
            obj,script=arg(0),arg(1);c.events.append((k,cx,obj,script,rd(c,obj+0x20),rd(c,obj+0x50c),rd(c,Q+0x197b8)));check(rd(c,obj+0x50c)==obj and rd(c,obj+0x20)==rd(c,cx),'native actual sprite owner')
            if script==0 and c.j%3==2:wr(c,Q+0x197b8,B+0x600)
    for k,name in [(DRAW,'draw'),(UPDATE,'update'),(RESET,'reset'),(INSTALL,'install')]:
        c.v.hook_add(UC_HOOK_CODE,real,name,begin=c.addr[k],end=c.addr[k])
    def body(v,a,n,_):c.cover.update(range(a-c.root,a-c.root+n))
    c.v.hook_add(UC_HOOK_CODE,body,begin=c.root,end=c.root+354)
def chain(c,m,old):
    c.write(m,bytes(0x100));c.write(old,bytes(0x200))
    for k,(head,ps)in enumerate(((m+0x14,(2,8,22)),(m+0x3c,(12,73,88)))):
        prev=head;nodes=[]
        for i,pri in enumerate(ps):
            a=old+(k*3+i)*0x40;p=a+0x14;wr(c,a,pri);wr(c,p,a);wr(c,p+8,prev);wr(c,prev+4,p);nodes.append(a);prev=p
        wr(c,head,head-0x14)
def ordered(c,m):
    result=[]
    for head in (m+0x14,m+0x3c):
        prev=head;p=rd(c,head+4);seq=[]
        while p:
            check(rd(c,p+8)==prev and len(seq)<20,'actual chain integrity')
            a=rd(c,p);seq.append((a,rd(c,a)));prev=p;p=rd(c,p+4)
        check([z[1]for z in seq]==sorted(z[1]for z in seq),'actual sorted task priority')
        result.append(seq)
    return result
def fixture(c,seed,j):
    rng=keyed(seed,'font-activation-'+str(j));c.j=j;c.idx=0;c.job=0;c.events.clear();c.blocks.clear();c.control=False
    c.write(Q,rng.randbytes(N));c.write(J,rng.randbytes(0x300));c.write(B,rng.randbytes(0xc00));chain(c,M,O);chain(c,M2,O2)
    wr(c,c.addr[CHAIN],M);c.v.mem_write(c.addr[LOCK],bytes(48));wr(c,c.addr[SCALE],FACTORS[j%len(FACTORS)]);wr(c,c.addr[ALERT],0)
    for idx,bank in enumerate((B,B+0x300,B+0x600)):
        entries=B+0x1000+idx*0x3000;wr(c,bank+0x20c,0 if(j+idx)%9==0 else 99);wr(c,bank,100+j+idx);wr(c,bank+0x220,entries)
        for k in (0,98):
            a=entries+k*0x58;c.write(a,rng.randbytes(0x58));c.write(a+0x1c,struct.pack('<ff',float(1+j%500),float(1+(j+idx)%301)));c.write(a+0x38,struct.pack('<8f',*(rng.uniform(-220,840)for _ in range(8))))
def snapshot(c):
    j=c.j;x=bytearray(c.read(J,0x300))
    for k in range(c.idx):
        v=get(x,k*0x40+8);check(v in c.role,'actual callback identity');put(x,k*0x40+8,c.role[v])
    return (c.read(Q,N),bytes(x),c.read(M,0x100),c.read(O,0x200),c.read(M2,0x100),c.read(O2,0x200),tuple(c.events),ordered(c,M),ordered(c,M2),rd(c,c.addr[CHAIN]),rd(c,c.addr[LOCK]+44))
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};bad={};paths=Counter()
    for j in range(n):
        ref=None
        for m,c in cs.items():
            fixture(c,seed,j);v=c.call(ROOT,ecx=Q,clobber=j,limit=80000);got=(v,snapshot(c))
            check(rd(c,c.addr[LOCK]+44)==0 and v==(MASK if j%5==0 else 0),'real root completion')
            if m=='R':
                check(c.idx==(0 if j%5==0 else 6),'actual number of registered tickets')
                if c.idx:
                    seq=ordered(c,M);check([k for _,k in seq[0]]==[2,8,8,22]and [k for _,k in seq[1]]==[12,59,73,73,82,83,88,100],'actual six native sorted priorities')
                    check(dict(seq[1])[J+4*0x40]==73 and seq[1].index((J+4*0x40,73))<seq[1].index((O+4*0x40,73)),'equal priority insertion before existing')
                    paths['success']+=1
                else:paths['missing']+=1
                ref=got
            elif got!=ref:
                bad.setdefault(m,dict(n=0,first=j));bad[m]['n']+=1
            dig[m].update(repr(got).encode())
    hashes={m:k.hexdigest()for m,k in dig.items()};blocks={m:dict(body=355 if m=='R'else c.img.procs[c.root][0][1],covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()};events={m:dict(c.counter)for m,c in cs.items()}
    if not control:check(not bad and len(set(hashes.values()))==1 and all(v['body']==v['covered']==355 for v in blocks.values())and events['R']==events['A']==events['B'],'actual native full root')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(v['n']for v in bad.values())),observations={hex(ROOT):dict(cases=n,expected=hashes['R'],hashes=hashes,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,actual_events=events,paths=dict(paths),failures=sum(v['n']for v in bad.values()),models=['Resource load/error, task provisioning and synchronization boundary; real native task insertion and callback, both full sprite helper implementations; no GPU execution claim.'])},differences={hex(ROOT):bad}if bad else {})
def replay(seed,n):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};counts=Counter()
    for j in range(n):
        ref=None
        for m,c in cs.items():
            fixture(c,seed+'-attach',j);c.control=True;c.idx=1;c.write(J,struct.pack('<10I',0,1,c.addr[CB[0]],ADD,0,J,0,0,0,Q))
            k=DRAW if j%2 else UPDATE;pri=(0,2,8,73,100)[j%5]
            val=c.call(k,args=(J,pri),clobber=j,limit=80000)
            seq=ordered(c,M);other=ordered(c,M2)
            check(val==23 and (J,pri)in seq[j%2]and all((J,pri)not in t for t in other)and rd(c,c.addr[CHAIN])==M2 and rd(c,J+12)==0,'native caller captured old manager before true callback changes current manager')
            actual=(val,snapshot(c))
            if m=='R':ref=actual
            else:check(actual==ref,'actual old manager, insertion and callback')
            dig[m].update(repr(actual).encode())
            counts[m]+=1
    events={m:dict(c.counter)for m,c in cs.items()};hs={m:g.hexdigest()for m,g in dig.items()}
    check(len(set(hs.values()))==1 and events['R']==events['A']==events['B'],'actual independent task switch')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),observations={},differences={},details=dict(hashes=hs,events=events,actual=dict(counts),scope='Actual separate native draw/update insertion with real callback replacing global manager, validated captured old manager and sorted chain.'))
