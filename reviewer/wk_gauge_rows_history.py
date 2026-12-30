"""Per-image profile, generation and marker-window restoration with real caller actions."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_gauge_rows_probe import *
def direct(seed,n):
    plan,cpu=start();summary=Counter();dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():prepare(c,SHOW)
    for j in range(n):
        state,gl,args,info=fixture(seed,4*j+j%2,SHOW)
        def variant(lives,active,pending,stock):
            q=list(state);profile=bytearray(state[10])
            for k,v in [(0x54,lives),(0x58,5),(0x68,active),(0x6c,pending),(0xbc,stock)]:put(profile,info['slot']+k,v)
            q[10]=bytes(profile)
            return tuple(q),gl,args,info
        good=variant(1,2,3,3);guess=variant(5,1,0,1)
        check(not get(state[9],info['row']+0x44),'no marker creation')
        for m,c in cpu.items():
            original=run(c,good);validate(good,original,expected(good))
            speculative=run(c,guess);validate(guess,speculative,expected(guess))
            check(original[1]!=speculative[1],'prediction changed no action')
            for k,which in ((2,'epoch'),(9,'scene'),(10,'profile')):
                stale=list(good[0]);stale[k]=speculative[0][0][k]
                repro=run(c,(tuple(stale),gl,args,info))
                check(repro!=original,'did not detect omitted '+which)
                summary['missing_'+which]+=1
            check(run(c,good)==original,'replay changed')
            dig[m].update(digest(original)+digest(speculative));summary['restored']+=1
    values={m:v.hexdigest()for m,v in dig.items()};check(len(set(values.values()))==1,'different replay digests')
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=summary,expected=values['R'],hashes=values,differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
