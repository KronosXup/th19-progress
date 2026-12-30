"""Observe star containment before any caller enters it. Preserve the historic input stream."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import polygon_probe as poly
from collections import Counter
def first(seed,n):
    h=poly.STAR_TEST;key=hex(h);plan,cpus=start();r=keyed(seed,key);paths=Counter()
    wanted=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    for m,c in cpus.items():
        poly.bind(c)
        addr=c.addr[h]
        c.length=plan['procedures'][key]['length']if m=='R'else c.img.procs[addr][0][1]
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=addr,end=addr+c.length-1)
    for j in range(n):
        args,value,events,stats=poly.generate(r,j,h);paths.update(stats)
        expected=repr((value,events)).encode();wanted.update(expected)
        for m,c in cpus.items():
            c.events.clear()
            result=c.call(h,**args,clobber=j,limit=300000)&255
            trace=repr((result,c.events)).encode()
            check(trace==expected and not c.stray,'star edge or return mismatch '+m+' '+str(j))
            hashes[m].update(trace)
    blocks={m:c.seen(h,c.length)for m,c in cpus.items()}
    return dict(cases=n,paths=paths,expected=wanted.hexdigest(),models=[],failures=0,hashes={m:d.hexdigest()for m,d in hashes.items()},
                blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
def recheck(old,now):
    check(set(old)==set(now)and all(old[k]==now[k]for k in old if k not in ('blocks','same_observed_blocks')),'historic trace changed')
    check(now['same_observed_blocks']and all(q['body']==q['covered']==603 for q in now['blocks'].values()),'star containment has unverified paths')
if __name__=='__main__':
    seed=sys.argv[1];n=int(sys.argv[2]);r=first(seed,n)
    print(json.dumps(dict(summary=dict(cases=n,invocations=3*n,failures=0),observations={hex(poly.STAR_TEST):r},differences={})))
