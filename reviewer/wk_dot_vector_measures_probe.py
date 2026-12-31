"""Three real entry points; direct input/return and exception-state comparisons."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
ROOTS={0x4074d0:(17,0x407490),0x40ddf0:(29,0x405000),0x40e040:(43,0x47a640)}
def direct(seed,n,which=None):
    plan,cs=start()
    obs={};bad={};P=DATA+0x8100
    corners=[(0,0),(0,0x80000000),(0x80000000,0),(0x80000000,0x80000000),(fbits(3),fbits(4)),(fbits(-3),fbits(-4)),(fbits(1),0),(0,fbits(-1)),(fbits(-1),1),(0x80800000,fbits(2)),(0x00000001,0x80000001),(fbits(8.e-20),fbits(-8.e-20)),(fbits(1.e10),fbits(1.e10))]
    special=[0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fa00001,0xffa00003,0x7fc00015,0xffc80017,0x7fffffff,0xffffffff]
    for h,(body,target) in ROOTS.items():
        if which is not None and h not in which:continue
        k=hex(h);rng=keyed(seed,k);cov={m:set()for m in cs};tally=Counter();hashes={m:hashlib.sha256()for m in cs};before={m:c.calls for m,c in cs.items()}
        for j in range(n):
            vx,vy=corners[j]if j<len(corners)else (fbits(rng.uniform(-8192,8192)),fbits(rng.uniform(-4096,4096)))
            vz=rng.getrandbits(32);scalar=special[j] if j<len(special) else rng.getrandbits(32)
            raw=word(0xd16e942a)+word(vx)+word(vy)+word(vz)+word(0x024d4516)
            row={}
            for m,c in cs.items():
                c.blocks.clear();c.write(P-4,raw)
                c.call(h,ecx=P,fp=(scalar if h==0x40e040 else 0x7fc00011,0xc019999a),clobber=j)
                data=word(c.v.reg_read(X0)&MASK)
                if h==0x40e040:
                    data+=word(c.v.reg_read(x.UC_X86_REG_MXCSR)&63)+word(c.v.reg_read(x.UC_X86_REG_FPSW)&63)
                check(c.read(P-4,len(raw))==raw,'modified vector input')
                a=c.addr[h];observed=sorted((p-a,n0)for p,n0 in c.blocks if a<=p<a+body)
                check(observed and all(i+n0<=body for i,n0 in observed),'root body coverage '+repr((m,k,j,observed,body)))
                cov[m].update(observed)
                check(any(i==c.addr[target]for i,_ in c.blocks),'true numerical callee not observed '+k)
                tally['callee '+m]+=1;row[m]=data;hashes[m].update(data)
            for m in 'AB':
                if row[m]!=row['R']:
                    t=bad.setdefault(k,{}).setdefault(m,dict(first=j,input=[hex(x)for x in(vx,vy,vz,scalar)],reference=row['R'].hex(),actual=row[m].hex(),failures=0))
                    t['failures']+=1
            if h==0x40e040:
                tally['nan']+=int(scalar&0x7f800000==0x7f800000 and bool(scalar&0x7fffff))
                tally['subnormal']+=int(scalar&0x7f800000==0 and bool(scalar&0x7fffff))
        blocks={m:dict(body=body,blocks=sorted(z),covered=len({i for a,s in z for i in range(a,a+s)}))for m,z in cov.items()}
        dig={m:z.hexdigest()for m,z in hashes.items()};calls={m:c.calls-before[m]for m,c in cs.items()}
        check(set(calls.values())=={n},'actual count')
        obs[k]=dict(cases=n,hashes=dig,expected=dig['R'],measured_calls=calls,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=dict(tally),failures=len(bad.get(k,{})),models=['bounded finite vector inputs; actual linked atan/sqrt wrapper and independent numerical library boundary' if h!=0x40e040 else 'all bit patterns including NaN and subnormal; actual linked absolute-value runtime, status and raw result bits'])
    return dict(observations=obs,summary=dict(roots=len(obs),cases=sum(o['cases']for o in obs.values()),invocations=sum(sum(o['measured_calls'].values())for o in obs.values()),failures=len(bad)),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
