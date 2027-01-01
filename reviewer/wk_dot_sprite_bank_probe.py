"""Independent actual default secondary resource owner member; no services."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
ROOT=0x404980
def run(seed,n):
    p,cpus=start();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():
        c.writes=[]
        def watch(v,k,a,sz,val,ctx):
            if STACK-65536<=a and a+sz<=STACK:return
            ctx.writes.append((a,sz,val))
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
    for j in range(n):
        rr=keyed(seed,'real-default-bank-pointer-'+str(j));data=bytearray(rr.randbytes(0x1a000));off=16*(j%8);receiver=DATA+off
        value=[0,DATA+0x18000,0x80000000,0xffffffff,rr.getrandbits(32)][j%5];put(data,off+0x197b8,value)
        for m,c in cpus.items():
            c.write(DATA,data);c.writes.clear();r=c.call(ROOT,receiver,clobber=j)
            check(r==value and c.read(DATA,len(data))==data and not c.writes,'actual default Bank pointer offset and untouched full object')
            hashes[m].update(bytes(data)+word(r))
    blocks={m:c.seen(ROOT,7)for m,c in cpus.items()};dig={m:h.hexdigest()for m,h in hashes.items()}
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==7 and len(set(dig.values()))==1,'actual full root behavior')
    z=dict(cases=n,models=[],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True,scope='Valid SecondaryResources object; values include null native Bank pointer, no dereference by this method.')
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(ROOT):z},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
