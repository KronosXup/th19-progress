"""Independent guarded direct behavior of the six genuine distinct native table leaves."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from wk_dot_effect_slot_common import *
def run(seed,count):
    plan,cpus=start();roots=sorted(set(SIGNALS.values())|set(RELEASES.values()))
    for m,c in cpus.items():
        tables(c,plan);c.writes=[]
        def watch(v,k,a,n,val,ctx):
            if STACK-65536<=a and a+n<=STACK:return
            ctx.writes.append((a,n,val&((1<<(8*n))-1)))
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
    out={}
    for h in roots:
        dig={m:hashlib.sha256()for m in cpus}
        for j in range(count):
            rr=keyed(seed,'actual-effect-slot-'+hex(h)+'-'+str(j));data=rr.randbytes(0xa00)
            obj=DATA+(j%7)*16 if j%4 else 0;code=[0,1,2,9,0xffffffff,0x80000000,0x12345678,rr.getrandbits(32)][j%8]
            args=(obj,code)if h in SIGNALS.values()else(obj,)
            for m,c in cpus.items():
                c.write(DATA,data);c.writes.clear();v=c.call(h,0x12345678,args=args,pop=0,clobber=j)
                check(v==0 and not c.writes and c.read(DATA,len(data))==data,'actual genuine native callback side effect/return')
                dig[m].update(data+word(v))
        blocks={m:c.seen(h,3)for m,c in cpus.items()};s={m:d.hexdigest()for m,d in dig.items()}
        check(blocks['R']==blocks['A']==blocks['B']and all(x['covered']==3 for x in blocks.values())and len(set(s.values()))==1,'actual full body and exact raw behavior')
        out[hex(h)]=dict(cases=count,models=[],failures=0,expected=s['R'],hashes=s,blocks=blocks,same_observed_blocks=True)
    return dict(summary=dict(roots=6,cases=count*6,invocations=18*count,failures=0),differences={},observations=out)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
