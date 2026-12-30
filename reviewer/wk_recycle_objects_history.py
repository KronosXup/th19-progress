"""Test idempotence after retirement and per-image rewind of the owner and spare list."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_recycle_objects_probe import *
def direct(seed,n):
    plan,cpu=start();dig={m:hashlib.sha256()for m in cpu};stats=Counter()
    for c in cpu.values():install(c)
    for j in range(n):
        case=fixture(seed,j,True)
        for m,c in cpu.items():
            before,expected,paths,k=case
            first=execute(c,case)
            check(first[:2]==expected,'initial retirement')
            after=first[0]
            def replay(q):return execute(c,(q,expected,paths,k))
            inactive=replay(after)
            check(inactive==(after,(),()),'inactive replay is not idle')
            for i,key in ((0,'owner'),(1,'free_list')):
                wrong=list(before);wrong[i]=after[i]
                check(replay(tuple(wrong))!=first,'omitted state undetected')
                stats['omitted_'+key]+=1
            check(replay(before)==first,'snapshot failed')
            stats['restored']+=1;stats['inactive']+=1
            dig[m].update(digest(first)+digest(inactive))
    hashes={m:v.hexdigest()for m,v in dig.items()}
    check(len(set(hashes.values()))==1,'different restored replay')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=stats,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
