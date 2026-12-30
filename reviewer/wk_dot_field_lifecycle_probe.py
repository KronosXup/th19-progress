"""Compare bounded field-frame semantics against retail, with real compiled code/no guest code hooks."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
F=0x4100000; M=DATA+0x8000; P=DATA+0x1000; SHOT=DATA+0x12000
FRAME=0x4f4950; GROUP=0x4f4c30; ONE=0x4f55c0
def setup(c,j,n):
    vm=c.v;w=lambda off,blob:vm.mem_write(off,bytes(blob)); wi=lambda p,val:w(p,word(val))
    for a,g in [(0x5d19bc,M),(0x5d1a54,0 if j%7==0 else P)]:wi(c.addr[a],g)
    wi(c.addr[0x5c6418],fbits([1.,.5,1.5,0.,1.][j%5]));wi(c.addr[0x596da0],0 if j%13==1 else c.addr[0x5c6418])
    wi(P+0x140,[0,0x800,1,4,0x1000,0,0][j%7]);wi(M+0x710,0x8813)
    w(F,bytes(0x48));w(F+0x14,bytes([0xcd])*0x34);w(F+0x8156ac,bytes(0x80))
    wi(F+0x8156d8,SHOT if n else 0);wi(F+0x8156fc,0xffffffff if j%8==0 else j);wi(F+0x81571c,j%2)
    dep=3 if j%7==2 else 1 if j%7==3 else 0;wi(F+0x8156f8,dep)
    if j%9==4:wi(F+0x8156e8+dep*4,SHOT)
    for s in range(max(n,1)):
        a=SHOT+s*0x1100;w(a,bytes([0xcd])*0x1100)
        wi(a,a);wi(a+4,a+0x1100 if s<n-1 else 0)
        wi(a+0x10,0x400|([0,0x200,0x100][(j+s)%3]));wi(a+0x64c,0)
        wi(a+0x1044,[1,2,3,4][(s+j)%4]);wi(a+0x1048,j);wi(a+0x104c,4 if j%4==1 else 8)
        wi(a+0x1050,fbits(4.25 if j%4==1 else 8.25));wi(a+0x1054,3 if j%3==0 else 0)
        wi(a+0x6c0,(s//2+j)%6)

from unicorn import UC_HOOK_MEM_WRITE
def run(seed,n):
    plan,cs=start();obs={};bad={};tot=0
    for c in cs.values():
        c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE);c.writes=[]
        def mark(v,o,a,n,val,c):
            c.writes.append((a,n,val&((1<<(8*n))-1)))
        c.v.hook_add(UC_HOOK_MEM_WRITE,mark,c,begin=DATA,end=DATA+LIMIT-1)
        c.v.hook_add(UC_HOOK_MEM_WRITE,mark,c,begin=F,end=F+0x816000-1)
    for entry in (FRAME,GROUP,ONE):
        h=hex(entry);size=plan['procedures'][h]['length'];rng=keyed(seed,h);paths=Counter();seen={m:set()for m in cs};hashes={m:hashlib.sha256()for m in cs};count={m:c.calls for m,c in cs.items()}
        for q in range(n):
            j=q if q<72 else rng.randrange(0,10000);howmany=j%5;records={}
            paths['empty' if not howmany else 'linked']+=1
            for m,c in cs.items():
                setup(c,j,howmany);c.writes.clear();c.blocks.clear()
                value=c.call(entry,ecx=SHOT if entry==ONE else F,args=(F,)if entry==FRAME else (),pop=0,clobber=j,limit=60000)
                reads=(c.read(F,0x48),c.read(F+0x8156ac,0x80),c.read(M+0x710,4),c.read(SHOT,0x1100*max(howmany,1)))
                rec=(value,reads,tuple(c.writes))
                records[m]=rec;hashes[m].update(word(value)+b''.join(reads)+repr(rec[2]).encode())
                at=c.addr[entry];seen[m].update((a-at,k)for a,k in c.blocks if at<=a<at+size)
            for m in 'AB':
                if records[m]!=records['R']:
                    f=bad.setdefault(h,{}).setdefault(m,dict(first=q,failures=0));f['failures']+=1
        calls={m:c.calls-count[m]for m,c in cs.items()};check(set(calls.values())=={n},'direct call accounting')
        blocks={m:dict(body=size,blocks=sorted(z),covered=len({k for a,n0 in z for k in range(a,a+n0)}))for m,z in seen.items()}
        dig={m:v.hexdigest()for m,v in hashes.items()};tot+=sum(calls.values())
        obs[h]=dict(cases=n,paths=paths,hashes=dig,expected=dig['R'],failures=len(bad.get(h,{})),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],measured_calls=calls,models=['bounded neutral contact, pre-stepped traversal, pause and six layers; active contact and directives separately exercised'])
    return dict(observations=obs,summary=dict(roots=3,cases=3*n,invocations=tot,failures=len(bad)),differences=bad)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
