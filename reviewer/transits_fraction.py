"""Exercise the same symm(Rng*) pilot adapter on arbitrary states. The original runs
the exact 404B70 method with its original register calling convention. No game entry credit."""
import sys,math
sys.path[:0]=['/judge','/libpy']
from transits_probe import *
def float_top(v):
    top=(v.reg_read(x.UC_X86_REG_FPSW)>>11)&7
    value,sign_exp=v.reg_read(x.UC_X86_REG_FP0+top)
    if value==0:return 0x80000000 if sign_exp&0x8000 else 0
    exponent=(sign_exp&0x7fff)-16383-63
    result=math.ldexp(value,exponent)
    return fbits(-result if sign_exp&0x8000 else result)
def probe(seed,n):
    plan,cpus=start();r=keyed(seed,'pilot-symm');seen=Counter();sums={m:hashlib.sha256()for m in cpus};answer=hashlib.sha256()
    for m,c in cpus.items():
        init(c)
        if m!='R':
            entry=c.img.symbols['_symm']
            check(c.img.code(entry)and entry in c.img.starts and c.img.units['_symm']=='battle.obj','unexpected adapter')
            check(entry not in c.addr,'reserved entry');c.pilot=entry;c.addr[entry]=entry
    for j in range(n):
        state=RNG1 if j%2 else RNG4;other=RNG4 if j%2 else RNG1
        before=bytearray(r.randbytes(24));limit=r.choice([7,65537,0xffff00,0x3fffffff,0x80000001,MASK])
        prev=r.getrandbits(32);after=forward(prev)
        put(before,4,prev);put(before,16,limit);expected=bytearray(before)
        put(expected,4,after);put(expected,20,after)
        value=unit(after%limit,limit);side=r.randbytes(24)
        based=bytes(expected)+word(fbits(value))+side;answer.update(based)
        seen['first'if state==RNG1 else'fourth']+=1
        for m,c in cpus.items():
            c.v.mem_write(c.addr[state],bytes(before));c.v.mem_write(c.addr[other],side)
            c.v.mem_write(0,word(MASK));c.callsites.clear();c.extra.clear();c.seq.clear();c.bad.clear()
            if m=='R':c.call(UNIT,c.addr[state],clobber=j);got=c.v.reg_read(X0)&MASK
            else:c.call(c.pilot,args=(c.addr[state],),pop=0,clobber=j);got=float_top(c.v)
            check(not c.held and not c.bad and c.read(0,4)==word(MASK)and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock')
            out=c.read(c.addr[state],24)+word(got)+c.read(c.addr[other],24)
            check(out==based and c.seq==[(NEXT,1 if state==RNG1 else 4,prev,limit)]and c.callsites==[('next',3 if state==RNG1 else 4),('enter',1),('leave',1)],'different generated value '+str((m,j,got,fbits(value),c.callsites)))
            sums[m].update(out)
    d={m:h.hexdigest()for m,h in sums.items()}
    return dict(summary=dict(roots=1,invocations=sum(c.calls for c in cpus.values()),cases=n,failures=0,additional_credit=0),
                hashes=d,expected=answer.hexdigest(),paths=seen,differences={})
if __name__=='__main__':print(json.dumps(probe(sys.argv[1],int(sys.argv[2]))))
