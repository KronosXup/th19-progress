"""Actual fixed-function state startup. Explicit D3D9 COM service-only boundary."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
H=0x4b47c0;ANIM=0x5d19bc;GRAPHICS=0x62bb48
M=0x23000000;O2=M+0x4000;MANAGERS=(0,M,O2);C=0x64c0efc
DEV=DATA+0x5000;DEVS=tuple(DEV+16*i for i in range(4));VT=DATA+0x5100;PORT=0x3500000
OPS=(
 (57,7,1),(57,137,0),(57,22,1),(57,27,1),(57,206,1),(57,9,2),(57,19,5),(57,20,6),(57,23,8),(57,171,1),(57,207,2),(57,208,1),(57,209,1),(57,15,1),(57,24,1),(57,25,7),(57,28,1),(57,38,0x3f800000),(57,35,0),(57,140,3),(57,34,0xffa0a0a0),(57,36,0x447a0000),(57,37,0x459c4000),(57,161,0),
 (67,0,4,4),(67,0,5,2),(67,0,6,3),(67,0,1,4),(67,0,2,2),(67,0,3,3),(67,0,24,2),(67,0,11,0),
 (69,0,7,0),(69,0,5,2),(69,0,6,2),(69,0,3,3),(69,0,1,1),(69,0,2,1))
HRESULT=(0,0x80004005,0x80070057,1)
def set32(c,p,v):c.v.mem_write(p,word(v))
def get32(c,p):return get(c.read(p,4))
def configure(c):
    check(len(OPS)==38,'device protocol')
    v=c.v;c.events=[];c.cache_writes=[]
    for h in (ANIM,GRAPHICS):
        page=c.addr[h]&~4095;check(not c.img.code(page)and not c.img.code(page+4095),'actual global page');v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    for i,owner in enumerate(MANAGERS[1:]):
        start=owner+C-24;page=start&~4095;v.mem_map(page,4096,UC_PROT_READ|UC_PROT_WRITE)
        check(start+64<=page+4096,'cache fixture')
        def writes(vm,access,p,n,x,_,i=i,start=start):
            check(start<=p and p+n<=start+64,'outside cache witness')
            c.cache_writes.append((i+1,p-start,n,x&((1<<(8*n))-1)))
        v.hook_add(UC_HOOK_MEM_WRITE,writes,begin=page,end=page+4095)
    for t in DEVS:set32(c,t,VT)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    def service(vm,pc,n,slot):
        count=3 if slot==57 else 4;sp=vm.reg_read(SP);ret=get32(c,sp);check(c.img.code(ret),'actual COM continuation')
        args=tuple(get32(c,sp+4+4*j)for j in range(count));this=args[0];check(this==get32(c,c.addr[GRAPHICS])and this in DEVS and get32(c,this)==VT,'actual current D3D receiver')
        before=MANAGERS.index(get32(c,c.addr[ANIM]));ix=len(c.events)
        check(ix<len(c.pattern),'too many actual COM calls')
        did,owner,hr=c.pattern[ix]
        c.events.append((slot,DEVS.index(this),*args[1:],before,hr))
        set32(c,c.addr[GRAPHICS],DEVS[did]);set32(c,c.addr[ANIM],MANAGERS[owner])
        vm.reg_write(AX,hr);vm.reg_write(SP,sp+4+4*count);vm.reg_write(IP,ret)
    for i,k in enumerate((57,67,69)):
        addr=PORT+16*i;set32(c,VT+k*4,addr);v.hook_add(UC_HOOK_CODE,service,k,begin=addr,end=addr)
def fixture(seed,j):
    r=keyed(seed,'device defaults/'+str(j))
    seq=[(r.randrange(4),r.randrange(3),r.choice(HRESULT))for _ in OPS]
    did,_,hr=seq[-1];seq[-1]=(did,j%3,hr)
    return r.randrange(3),tuple(seq),(r.randbytes(64),r.randbytes(64))
def oracle(f):
    initial,pattern,buffers=f;owner=initial;device=0;events=[]
    for op,(next_device,next_owner,hr)in zip(OPS,pattern):
        events.append((op[0],device,*op[1:],owner,hr))
        device,owner=next_device,next_owner
    caches=[bytearray(x)for x in buffers];writes=[]
    if owner:
        z=caches[owner-1];z[24:28]=word(-1);z[28:31]=bytes([11,255,255]);z[32]=255
        writes=[(owner,28,2,0xff0b),(owner,30,1,0xff),(owner,24,4,MASK),(owner,32,1,0xff)]
    return tuple(events),tuple(bytes(z)for z in caches),tuple(writes),device,owner
def run_one(c,f,j):
    initial,seq,buffers=f;c.pattern=seq;c.events.clear();c.cache_writes.clear();c.blocks.clear()
    for owner,blob in zip(MANAGERS[1:],buffers):c.v.mem_write(owner+C-24,blob)
    set32(c,c.addr[ANIM],MANAGERS[initial]);set32(c,c.addr[GRAPHICS],DEVS[0]);before=c.calls
    c.call(H,args=(),pop=0,clobber=j,limit=1200);check(c.calls-before==1,'actual root invocation')
    got=(tuple(c.events),tuple(c.read(owner+C-24,64)for owner in MANAGERS[1:]),tuple(c.cache_writes),DEVS.index(get32(c,c.addr[GRAPHICS])),MANAGERS.index(get32(c,c.addr[ANIM])))
    a=c.addr[H];b={(st-a,min(n,a+813-st))for st,n in c.blocks if a<=st<a+813};check(b,'real root coverage')
    return got,b
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():configure(c)
    paths=Counter();tallies={m:Counter()for m in cs};coverage={m:set()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for j in range(n):
        f=fixture(seed,j);wanted=oracle(f);paths['owner'+str(wanted[-1])]+=1
        for m,c in cs.items():
            got,seen=run_one(c,f,j);coverage[m].update(seen);digits[m].update(repr(got).encode())
            t=tallies[m];t['owner'+str(got[-1])]+=1
            for event in got[0]:
                t['slot'+str(event[0])]+=1;t['HR'+hex(event[-1])]+=1
            t['cache_writes']+=len(got[2]);t['actual_events']+=len(got[0])
            if m=='R':check(got==wanted,'independent exact D3D startup oracle')
            elif got!=wanted:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    blocks={m:dict(body=813,blocks=sorted(s),covered=len({x for a,k in s for x in range(a,a+k)}))for m,s in coverage.items()}
    dig={m:v.hexdigest()for m,v in digits.items()};calls={m:c.calls for m,c in cs.items()}
    check(set(calls.values())=={n},'actual number of root calls')
    obs=dict(cases=n,measured_calls=calls,hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=dict(paths),actual_events={m:dict(v)for m,v in tallies.items()},failures=len(bad),models=['True native root with all 38 COM calls, independent state table, actual device and manager mutation and HRESULT responses. Full two cache windows and exact writes; no GPU rendering claim.'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(calls.values()),failures=len(bad)),observations={hex(H):obs},differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
