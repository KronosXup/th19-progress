"""Separate the receiver from the selected global manager. Preserve every store, including same-value writes."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
SIDE,SET,POINTER=0x40a6e0,0x40f0a0,0x5d19bc
OBJ,OTHER,PROF=DATA+0x500,DATA+0x1500,DATA+0x2400
SIZE=0x2800
def setup(c):
    c.writes=[]
    def observe(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(DATA<=p and p+n<=DATA+SIZE,'store outside test receiver')
        c.writes.append((p,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observe)
def resume(c,before,target):
    c.write(DATA,before);c.v.mem_write(c.addr[POINTER],word(target));c.writes.clear()
def result(c,target):
    check(c.read(c.addr[POINTER],4)==word(target),'active manager changed')
    return c.read(DATA,SIZE),tuple(c.writes)
def hashed(v):return hashlib.sha256(v[0]+repr(v[1:]).encode()).digest()
def direct(seed,n):
    plan,cpu=start();h=hex(SIDE);r=keyed(seed,'set-side')
    count=collections.Counter();diffs={};dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():setup(c)
    for j in range(n):
        manager=(OBJ,OTHER)[j%2];receiver=(OBJ,OTHER)[(j//2)%2]
        value=(0,1,0xffffffff,r.getrandbits(32),0x80000000,0x7fffffff)[(j//4)%6]
        count['same' if manager==receiver else 'different']+=1
        initial=r.randbytes(SIZE)
        p=manager+0x710;expected=paint(initial,p-DATA,value),((p,4,value),)
        for m,c in cpu.items():
            resume(c,initial,manager)
            returned=c.call(SIDE,receiver,args=(value,),clobber=j)
            actual=result(c,manager)
            if m=='R':check(actual==expected and returned==manager,'retail side semantics')
            if actual!=expected or returned!=manager:
                issue=diffs.setdefault(h,{}).setdefault(m,dict(index=j,n=0));issue['n']+=1
            dig[m].update(hashed((*actual,returned)))
    blocks={m:c.seen(SIDE,21)for m,c in cpu.items()};digest={m:h0.hexdigest()for m,h0 in dig.items()}
    failed=sum(v['n']for v in diffs.get(h,{}).values())
    obs=dict(cases=n,models=[],paths=count,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
        failures=failed,hashes=digest,expected=digest['R'])
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=failed),observations={h:obs},differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
