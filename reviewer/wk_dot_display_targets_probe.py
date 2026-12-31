"""Real 535150 surface release with controlled COM terminal boundary."""
import sys,json,itertools
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
H=0x535150;P=0x62bcdc;PORT=0x3500000;VT=DATA+0x1000;OBJS=(0,DATA+0x2000,DATA+0x2040,DATA+0x2080,DATA+0x20c0)
GUARD=16;N=44
def slots(c):return tuple(get(c.read(c.p+4*i,4))for i in range(3))
def setup(c):
    c.p=c.addr[P];a=c.p-GUARD
    for p in range(a&~4095,((a+N+4095)&~4095),4096):
        check(not c.img.code(p)and not c.img.code(p+4095),'actual global data');c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);c.write(VT+8,word(PORT))
    for q in OBJS[1:]:c.write(q,word(VT))
    c.events=[];c.writes=[];c.cover=set()
    def release(vm,pc,n,_):
        sp=vm.reg_read(SP);ret=get(c.read(sp,4));receiver=get(c.read(sp+4,4))
        check(c.img.code(ret)and receiver in OBJS[1:] and get(c.read(receiver,4))==VT,'actual receiver and return')
        i=len(c.events);check(i<3,'too many release calls')
        before=slots(c);ops,status=c.actions[i]
        for k,v in ops:c.v.mem_write(c.p+4*k,word(v))
        c.events.append((receiver,before,slots(c),status))
        vm.reg_write(CX,0x11884422+i);vm.reg_write(DX,0x22995566+i);vm.reg_write(AX,status);vm.reg_write(SP,sp+8);vm.reg_write(IP,ret)
    c.v.hook_add(UC_HOOK_CODE,release,None,begin=PORT,end=PORT)
    def writes(vm,access,p,n,v,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(c.p<=p and p+n<=c.p+12,'outside three pointer slots')
        c.writes.append((p-c.p,n,v&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    a=c.addr[H];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,u:c.cover.update(range(p-a,p-a+n)),None,begin=a,end=a+88)
def fixture(seed,j):
    r=keyed(seed,'surface release/'+str(j));values=list(itertools.product(OBJS,repeat=3));v=values[(j//4)%125];case=j%4
    ops=[[]for _ in range(3)]
    if case==1:ops[2]=[(0,OBJS[2]),(1,OBJS[1])]
    elif case==2:ops[0]=[(2,OBJS[1]),(1,0)];ops[1]=[(0,OBJS[3])]
    elif case==3:ops=[[(r.randrange(3),r.choice(OBJS))for _ in range(3)]for _ in range(3)]
    seq=tuple((tuple(x),r.getrandbits(32))for x in ops)
    return v,seq,r.randbytes(32)
def oracle(v,seq,guards):
    z=list(v);events=[];writes=[]
    for k in range(3):
        if not z[k]:continue
        receiver=z[k];before=tuple(z);ops,res=seq[len(events)]
        for i,v in ops:z[i]=v
        events.append((receiver,before,tuple(z),res));z[k]=0;writes.append((4*k,4,0))
    z[0]=0;writes.append((0,4,0))
    return tuple(z),tuple(events),tuple(writes),guards
def run_one(c,f,j,initialize=True):
    v,c.actions,guards=f;c.events.clear();c.writes.clear();c.blocks.clear()
    if initialize:c.v.mem_write(c.p-GUARD,guards[:16]+b''.join(word(x)for x in v)+guards[16:])
    else:check(slots(c)==v and c.read(c.p-GUARD,16)+c.read(c.p+12,16)==guards,'actual prior pointer state')
    before=c.calls;c.call(H,pop=0,clobber=j,limit=512);check(c.calls==before+1,'actual root')
    a=c.addr[H];blocks={(p-a,n)for p,n in c.blocks if a<=p<a+89}
    check(blocks and all(0<=p and p+n<=89 for p,n in blocks),'actual native root blocks')
    actual=(slots(c),tuple(c.events),tuple(c.writes),c.read(c.p-16,16)+c.read(c.p+12,16))
    return actual,blocks
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():setup(c)
    paths=Counter();tallies={m:Counter()for m in cs};coverage={m:set()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for j in range(n):
        f=fixture(seed,j);wanted=oracle(*f)
        paths['release'+str(len(wanted[1]))]+=1
        if len(set(f[0])&set(OBJS[1:]))<sum(bool(v)for v in f[0]):paths['alias']+=1
        if len(wanted[1])==3 and wanted[1][-1][2][0]:paths['republish_primary']+=1
        for m,c in cs.items():
            got,b=run_one(c,f,j);coverage[m].update(b);digits[m].update(repr(got).encode())
            tallies[m]['release_calls']+=len(got[1]);tallies[m]['slot_writes']+=len(got[2])
            if m=='R':check(got==wanted,'independent actual release ordering')
            elif got!=wanted:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    blocks={m:dict(body=89,blocks=sorted(v),covered=len({i for p,n in v for i in range(p,p+n)}))for m,v in coverage.items()}
    dig={m:v.hexdigest()for m,v in digits.items()}
    obs=dict(cases=n,measured_calls={m:c.calls for m,c in cs.items()},hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_coverage={m:len(c.cover)for m,c in cs.items()},paths=dict(paths),actual_events={m:dict(t)for m,t in tallies.items()},failures=len(bad),models=['Actual native caller with explicit D3D COM Release receiver/callback boundary. Three slot writes, exact call ordering and mutations, duplicate object alias and canaries. No GPU allocated.'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations={hex(H):obs},differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
