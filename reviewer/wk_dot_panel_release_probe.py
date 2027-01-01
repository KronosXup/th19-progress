"""Actual panel release callback direct; no fake game services."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
ROOT=0x4dbe80
def run(seed,n):
    p,cpus=start();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():
        c.writes=[]
        def watch(v,k,a,sz,val,ctx):
            if STACK-65536<=a and a+sz<=STACK:return
            ctx.writes.append((a,sz,val))
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
    for j in range(n):
        rr=keyed(seed,'real-panel-release-'+str(j));data=rr.randbytes(0xa00);receiver=DATA+16*(j%8) if j%4 else 0
        for m,c in cpus.items():
            c.write(DATA,data);c.writes.clear();r=c.call(ROOT,0x12345678,args=(receiver,),pop=0,clobber=j)
            check(r==0 and c.read(DATA,len(data))==data and not c.writes,'actual no side-effects, zero return, real release callback')
            hashes[m].update(data+word(r))
    blocks={m:c.seen(ROOT,3)for m,c in cpus.items()};dig={m:h.hexdigest()for m,h in hashes.items()}
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==3 and len(set(dig.values()))==1,'actual full callback instructions')
    z=dict(cases=n,models=[],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True)
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(ROOT):z},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
