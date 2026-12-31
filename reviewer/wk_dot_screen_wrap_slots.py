import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
def run(seed,n):
    _,cs=start();r=keyed(seed,'real slot indexing');h=0x40d270;cv={m:set()for m in cs};idx=Counter();size={'R':20,'A':18,'B':18};digest={m:hashlib.sha256()for m in cs};bad={}
    for j in range(n):
        a=DATA+(j%4)*0x4000+0x1200+(j%31)*4;i=(j*9+j//14)%14;buf=r.randbytes(14*80+32);idx[i]+=1
        for m,c in cs.items():
            c.write(a-16,buf);c.blocks.clear();v=c.call(h,ecx=a,edx=r.getrandbits(32),args=(i,),clobber=j)
            if v!=a+i*80 or c.read(a-16,len(buf))!=buf:
                bad.setdefault(hex(h),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
            for k,s in c.blocks:
                if c.addr[h]<=k<c.addr[h]+size[m]:cv[m].update(range(k-c.addr[h],min(size[m],k-c.addr[h]+s)))
            digest[m].update(word(v)+c.read(a-16,len(buf)))
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),differences=bad,details=dict(indices=dict(idx),coverage={m:len(z)for m,z in cv.items()},digests={m:v.hexdigest()for m,v in digest.items()},measured_calls={m:c.calls for m,c in cs.items()},note='Valid 14 slots and preserved ABI/memory. Actual helper bytes differ; uncredited.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
