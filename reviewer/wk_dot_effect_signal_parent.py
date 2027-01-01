"""Actual old signal dispatcher: read +604, invoke true table slot, store request code once."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from wk_dot_effect_slot_common import *
def run(seed,count):
    plan,cpus=start();paths=collections.Counter() if 'collections'in globals()else None
    from collections import Counter
    paths=Counter();hsh={m:hashlib.sha256()for m in cpus}
    for m,c in cpus.items():
        tables(c,plan);c.writes=[];c.calls0=[]
        p=c.addr[PARENT]
        check(sha(cpus['R'].read(PARENT,64))==plan['anchors'][hex(PARENT)]['reference'],'actual known original full parent')
        def write(v,k,a,n,val,ctx):
            if STACK-65536<=a and a+n<=STACK:return
            ctx.writes.append((a-DATA,n,val&((1<<(8*n))-1)))
        def seen(v,p,n,state):
            ctx,slot=state;sp=v.reg_read(SP);ctx.calls0.append((slot,get(ctx.read(sp+4,4)),get(ctx.read(sp+8,4))))
        c.v.hook_add(UC_HOOK_MEM_WRITE,write,c)
        for k,h in SIGNALS.items():
            a=c.addr[h];c.v.hook_add(UC_HOOK_CODE,seen,(c,k),begin=a,end=a)
    out=DATA+0x100
    for j in range(count):
        rr=keyed(seed,'actual-signal-parent-'+str(j));data=bytearray(rr.randbytes(0x1000));slot=(0,3,4,5)[j%4]
        opposite=next(v for v in (2,3,4,6,0)if v!=slot);put(data,0x100+0x600,opposite);put(data,0x100+0x604,slot)
        code=[0,1,0xffffffff,0x80000000,rr.getrandbits(32)][(j//4)%5];want=bytearray(data);put(want,0x100+0x454,code)
        for m,c in cpus.items():
            c.write(DATA,data);c.writes.clear();c.calls0.clear();c.call(PARENT,out,args=(code,),clobber=j)
            check(c.read(DATA,len(data))==want and c.writes==[(0x100+0x454,4,code)]and c.calls0==([]if slot==0 else[(slot,out,code)]),
                'actual precise signal slot followed by one request write')
            hsh[m].update(bytes(want)+repr(c.writes).encode()+repr(c.calls0).encode())
        paths[str(slot)]+=1
    blocks={m:c.seen(PARENT,60,allow=[(h,3)for h in SIGNALS.values()])for m,c in cpus.items()};s={m:d.hexdigest()for m,d in hsh.items()}
    check(blocks['R']==blocks['A']==blocks['B']and all(x['covered']==60 for x in blocks.values())and len(set(s.values()))==1,'actual old parent body both branches')
    return dict(summary=dict(roots=1,cases=count,invocations=3*count,failures=0),differences={},observations={hex(PARENT):dict(cases=count,models=[],failures=0,paths=dict(paths),expected=s['R'],hashes=s,blocks=blocks,same_observed_blocks=True)})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
