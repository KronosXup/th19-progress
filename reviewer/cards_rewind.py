"""Allocate a card, predict the alternate option, then independently recover the bank and handle allocator.
Use only snapshots of the current CPU. Also exercise the same request with the direct descriptor."""
import sys
sys.path[:0]=['/judge','/libpy']
from cards_probe import *
def digest(c,result):
    out,trace,ret=result
    return hashlib.sha256(b''.join(out)+repr((trace,ret)).encode()).digest()
def run(seed,n):
    plan,cpus=start();hashes={m:hashlib.sha256()for m in cpus};stats=Counter()
    for c in cpus.values():setup(c,plan,False)
    for j in range(n):
        data,glob,request=fixture(seed,j,REF_CARD)
        wrong=dict(request,args=(RETURN,AT,25 if request['args'][2]==13 else 13,REF+0x60))
        direct=dict(request,args=(RETURN,AT,request['args'][2],WATCH+0x900))
        for m,c in cpus.items():
            start_frame(c,data,glob)
            own=tuple(c.read(p,w)for p,w in c.regions);check(own==data,'fixture changed before snapshot')
            good=invoke(c,(own,glob,request),REF_CARD)
            alternative=invoke(c,(own,glob,direct),DIRECT_CARD)
            check(alternative[0]==good[0]and alternative[2]==good[2]and alternative[1][0]==good[1][0],'descriptor forms disagree')
            stats['same_creation']+=1
            predicted=invoke(c,(own,glob,wrong),REF_CARD)
            check(good[0]!=predicted[0],'control path did not change')
            for name,missing in [('epoch',(2,)),('pool_and_list',(0,1))]:
                stale=list(own)
                for k in missing:stale[k]=predicted[0][k]
                changed=invoke(c,(tuple(stale),glob,request),REF_CARD)
                check(get(changed[0][10],RETURN-WATCH)!=get(good[0][10],RETURN-WATCH),'stale generation or free slot not detected')
                stats[name]+=1
            replay=invoke(c,(own,glob,request),REF_CARD)
            check(good==replay,'corrected call mismatch')
            stats['restored']+=1
            for item in (good,alternative,predicted,replay):hashes[m].update(digest(c,item))
    hs={m:t.hexdigest()for m,t in hashes.items()};check(len(set(hs.values()))==1 and all(v==n*3 for v in stats.values()),'replay verification')
    return dict(summary=dict(roots=2,windows=n,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
       checks=stats,expected=hs['R'],hashes=hs,differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
