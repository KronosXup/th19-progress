"""Direct screen wrapping root with one real call per counted case."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_dot_screen_wrap_fixture as fx
from collections import Counter
H=0x4ef8e0
def setup(c):
    fx.init(c);q=c.addr[0x625440];c.v.mem_protect(q&~4095,((q+0x22f4+4095)&~4095)-(q&~4095),UC_PROT_READ|UC_PROT_WRITE)
def capture(seed,n,single=True,control=False):
    _,cs=start();counts={m:0 for m in cs};prep=Counter();cov={m:set()for m in cs};path=Counter();dig={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c)
    order=list(range(n));keyed(seed,'wrap-positions').shuffle(order)
    for j in order:
        row={}
        for m,c in cs.items():
            a=c.addr[H];before=c.calls;c.blocks.clear();r=fx.one(c,j,single)
            t,rows,mask,num,direct=r
            if single:
                check(c.calls-before==2 and len(rows)==1 and direct,'one preparation plus one direct case')
                counts[m]+=1;prep[m]+=1
            else:counts[m]+=c.calls-before
            if not control:
                for z,w in c.blocks:
                    if a<=z<a+652:
                        check(z+w<=a+652,'unexpected block length');cov[m].add((z-a,w))
            for frame in t:
                for b in frame:dig[m].update(b)
            dig[m].update(repr((rows,mask,num,direct)).encode());row[m]=r
        ref=row['R']
        path['direct'if ref[-1]else'frame']+=1;path['snapshots']+=len(ref[0])
        for ix,z,last,now,x,y,bits,marker,was in ref[1]:
            path['crossed' if last!=now else 'unchanged']+=1
            if last!=now and ix in (13,14,15,16):path['corner']+=1
            if was and not bits&0x1000:path['completed']+=1
            if marker==17:path['following']+=1
        for m in 'AB':
            if row[m]!=ref:
                b=bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0));b['failures']+=1
    blocks={m:dict(body=652,blocks=sorted(v),covered=len({a for p,n in v for a in range(p,p+n)}))for m,v in cov.items()}
    hashes={m:v.hexdigest()for m,v in dig.items()}
    if single:
        check(set(counts.values())=={n}and set(prep.values())=={n},'direct count')
        obs=dict(cases=n,measured_calls=counts,preparation_calls=dict(prep),hashes=hashes,expected=hashes['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=dict(path),failures=len(bad),models=['Actual 0x1000 script prep and single wrap root, real slot indexing and original notice queue; valid sprite resources and bounded scenes'])
        return dict(observations={hex(H):obs},summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(bad)),differences=bad)
    return dict(summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(bad)),differences=bad,details=dict(path=dict(path),blocks=blocks,hashes=hashes,calls=counts))
def direct(seed,n):return capture(seed,n)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
