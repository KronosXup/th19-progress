"""Native lost-device bank teardown. Callback mutations are computed from each actual receiver/loop state."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.x86_const import UC_X86_REG_EDI,UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EBP
from collections import Counter
H=0x401ce0;MGR=0x5d19bc;MAN=0x1000000;BT=MAN+0x64c0780
BN=DATA+0x10000;TB=DATA+0x16000;OB=DATA+0x18000;VT=DATA+0x19000;PORT=0x3500000
BANKS=tuple(BN+0x400*i for i in range(6));TABLES=tuple(TB+0x100*i for i in range(8));OBJECTS=tuple(OB+64*i for i in range(6));N=6
REGIONS=((BT-8,1040),(BN,6*0x400),(TB,8*0x100))
def locate(d,p):
    for a,b in d.items():
        if a<=p and p+4<=a+len(b):return b,p-a
    raise ValueError('outside fixture '+hex(p))
def rd(d,p):b,off=locate(d,p);return get(b,off)
def wr(d,p,v):b,off=locate(d,p);put(b,off,v)
def fixture(seed,j):
    z=keyed(seed,'lost texture banks/'+str(j//6));mode=j%6;d={a:bytearray(z.randbytes(n))for a,n in REGIONS}
    for i in range(256):wr(d,BT+4*i,0)
    for i in (0,1,5,31,42,63,64,127,193,255):wr(d,BT+4*i,z.choice((0,*BANKS)))
    for bank in BANKS:
        wr(d,bank+0x214,z.choice((-2,-1,0,1,2,3,4,5,6)))
        wr(d,bank+0x228,z.choice(TABLES))
    for tab in TABLES:
        for i in range(N):
            wr(d,tab+24*i,z.choice((0,*OBJECTS)))
            wr(d,tab+24*i+20,z.getrandbits(16))
    # Real present banks outside the loop, plus explicit signed-count and valid last eligible boundary.
    if j//6%16==0:
        for i in range(64):wr(d,BT+4*i,0)
        wr(d,BT+64*4,BANKS[0]);wr(d,BANKS[0]+0x214,6);wr(d,BANKS[0]+0x228,TABLES[0]);wr(d,TABLES[0],OBJECTS[0]);wr(d,TABLES[0]+20,1)
    elif j//6%16==1:
        wr(d,BT,BANKS[1]);wr(d,BANKS[1]+0x214,-2)
        wr(d,BT+63*4,BANKS[2]);wr(d,BANKS[2]+0x214,1);wr(d,BANKS[2]+0x228,TABLES[1]);wr(d,TABLES[1],OBJECTS[1]);wr(d,TABLES[1]+20,1)
    return {a:bytes(b)for a,b in d.items()},mode
def callback(mode,k,slot,i,bank,tab,target):
    if k>4 or mode==0:return ()
    other=BANKS[(BANKS.index(bank)+1)%len(BANKS)];nt=TABLES[(TABLES.index(tab)+1)%len(TABLES)]
    if mode==1:return ((BT+4*slot,other),(other+0x228,nt),(other+0x214,N),(nt+24*i,OBJECTS[(i+k)%6]))
    if mode==2:return ((bank+0x228,nt),(nt+24*i,OBJECTS[1]),(bank+0x214,N-i))
    if mode==3:return ((bank+0x214,0),(BT+4*((slot+1)%64),other))
    if mode==4:return ((target,OBJECTS[2]),(tab+24*((i+1)%N)+20,0x81),(tab+24*((i+1)%N),OBJECTS[(i+2)%6]))
    return ((BT+4*slot,other),(other+0x214,0),(BT+4*((slot+2)%64),bank),(target,OBJECTS[5]))
def oracle(f):
    initial,mode=f;d={a:bytearray(v)for a,v in initial.items()};events=[];writes=[]
    for slot in range(64):
        at=BT+4*slot
        if not rd(d,at):continue
        i=0
        while i<signed(rd(d,rd(d,at)+0x214)):
            bank=rd(d,at);tab=rd(d,bank+0x228);target=tab+24*i;obj=rd(d,target)
            if rd(d,target+20)&1 and obj:
                ops=callback(mode,len(events),slot,i,bank,tab,target)
                events.append((slot,i,bank,tab,obj,ops))
                for a,v in ops:wr(d,a,v)
                dest=rd(d,rd(d,at)+0x228)+24*i;wr(d,dest,0);writes.append((dest,4,0))
            i+=1
    return tuple((a,bytes(b))for a,b in d.items()),tuple(events),tuple(writes)
def setup(c,control=False):
    c.control=control and c.mode!='R';c.events=[];c.writes=[];c.cover=set();c.length=120 if c.mode=='R'else c.img.procs[c.addr[H]][0][1]
    p=c.addr[MGR]&~4095;c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(c.addr[MGR],word(MAN))
    for p in range((BT-8)&~4095,(BT-8+1040+4095)&~4095,4096):c.v.mem_map(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);c.write(VT+8,word(PORT))
    for q in OBJECTS:c.write(q,word(VT))
    def release(vm,pc,n,_):
        sp=vm.reg_read(SP);ret=get(c.read(sp,4));receiver=get(c.read(sp+4,4))
        check(c.img.code(ret)and receiver in OBJECTS and get(c.read(receiver,4))==VT,'real COM receiver and continuation')
        # Actual register/stack allocation independently decoded for the successful and natural cached mutant.
        if c.control:
            at=get(c.read(vm.reg_read(UC_X86_REG_EBP)-4,4));i=vm.reg_read(UC_X86_REG_EDI);off=vm.reg_read(UC_X86_REG_EBX)
        else:
            at=vm.reg_read(UC_X86_REG_EDI);i=vm.reg_read(UC_X86_REG_EBX);off=vm.reg_read(UC_X86_REG_ESI)
        check(BT<=at<BT+256 and (at-BT)%4==0 and 0<=i<N and off==24*i,'actual bank iteration')
        bank=get(c.read(at,4));check(bank in BANKS and signed(get(c.read(bank+0x214,4)))>i,'actual signed live count')
        tab=get(c.read(bank+0x228,4));target=tab+24*i
        check(tab in TABLES and get(c.read(target+20,4))&1 and get(c.read(target,4))==receiver,'actual eligible current record')
        slot=(at-BT)//4;ops=callback(c.callback_mode,len(c.events),slot,i,bank,tab,target)
        c.events.append((slot,i,bank,tab,receiver,ops))
        for a,v in ops:c.v.mem_write(a,word(v))
        vm.reg_write(CX,0x55662244);vm.reg_write(DX,0xaa229944);vm.reg_write(AX,0x7890abcd^len(c.events));vm.reg_write(SP,sp+8);vm.reg_write(IP,ret)
    c.v.hook_add(UC_HOOK_CODE,release,None,begin=PORT,end=PORT)
    def writes(vm,access,p,n,v,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(n==4 and v==0 and any(tab<=p<tab+24*N and (p-tab)%24==0 for tab in TABLES),'unexpected actual data write '+hex(p))
        c.writes.append((p,n,v))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    a=c.addr[H];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,u:c.cover.update(range(p-a,p-a+n)),None,begin=a,end=a+c.length-1)
def run_one(c,f,j,initialize=True):
    initial,c.callback_mode=f;c.events.clear();c.writes.clear();c.blocks.clear()
    for a,blob in initial.items():
        if initialize:c.v.mem_write(a,blob)
        else:check(c.read(a,len(blob))==blob,'actual prior resource state')
    before=c.calls;c.call(H,pop=0,clobber=j,limit=50000);check(c.calls==before+1 and get(c.read(c.addr[MGR],4))==MAN,'actual root and manager pointer')
    z=tuple((p,c.read(p,n))for p,n in REGIONS);first=dict(z)[BT-8]
    check(first[8+64*4:8+256*4]==initial[BT-8][8+64*4:8+256*4],'higher banks untouched')
    a=c.addr[H];blocks={(p-a,n)for p,n in c.blocks if a<=p<a+c.length}
    return (z,tuple(c.events),tuple(c.writes)),blocks
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():setup(c,control)
    paths=Counter();tallies={m:Counter()for m in cs};coverage={m:set()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for j in range(n):
        f=fixture(seed,j);wanted=oracle(f)
        paths['mode'+str(f[1])]+=1;paths['empty_eligible']+=int(not wanted[1]);paths['slot63']+=int(any(v[0]==63 for v in wanted[1]));paths['live_higher']+=int(any(get(f[0][BT-8],8+4*i)for i in range(64,256)))
        for m,c in cs.items():
            got,b=run_one(c,f,j);coverage[m].update(b);digits[m].update(repr(got).encode())
            tallies[m]['release_calls']+=len(got[1]);tallies[m]['mutations']+=sum(bool(v[5])for v in got[1]);tallies[m]['actual_writes']+=len(got[2]);tallies[m]['bank_slot_state_bytes']+=sum(len(b)for _,b in got[0])
            if m=='R':check(got==wanted,'independent resource state oracle')
            elif got!=wanted:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    blocks={m:dict(body=cs[m].length,blocks=sorted(v),covered=len({i for p,n in v for i in range(p,p+n)}))for m,v in coverage.items()}
    dig={m:v.hexdigest()for m,v in digits.items()}
    obs=dict(cases=n,measured_calls={m:c.calls for m,c in cs.items()},hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_coverage={m:len(c.cover)for m,c in cs.items()},paths=dict(paths),actual_events={m:dict(v)for m,v in tallies.items()},failures=len(bad),models=['Actual COM Release with independently read current receiver/slot/record local loop state; callback mutations and all 256 pointer slots, full six banks, eight tables, guards and exact post-callback writes. No GPU created.'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations={hex(H):obs},differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
