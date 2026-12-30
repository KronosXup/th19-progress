"""Replay the three creation paths on each implementation's own pool snapshot.
Stale object pointers and stale generation counters must each be detectable."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_effect_calls_probe import *

def history(seed,n):
    plan,cpu=start()
    hashes={m:hashlib.sha256()for m in cpu}
    hist=Counter()
    for c in cpu.values():prepare(c,CUSTOM)
    for j in range(n):
        state,gl,kw,ret,info=seed_state(seed,j,CREATE)
        out,file,idx,point,angle,layer,opts,pointer=kw['args']
        check(get(state[3],DIRECT-ORIGIN)!=ptr(4),'direct slot already points to allocated object')
        for m,c in cpu.items():
            start_frame(c,state,gl)
            own=tuple(c.read(p,w)for p,w in c.regions)
            check(own==state,'snapshot changed')
            def run(before,a,args):
                start_frame(c,before,gl)
                c.created.clear()
                value=perform(c,dict(kw,addr=a,args=args),ret)
                check(len(c.created)==1,'unexpected number of creations')
                if m=='R':
                    expect(before,dict(info,opts=0 if a==CUSTOM else 2,
                           direct=args[-1]if a==CUSTOM else 0,generation=get(before[2])),value,ret)
                return value,tuple(c.created)
            corrected=(out,file,idx,point,angle,layer,0)
            wanted=run(own,CUSTOM,corrected)
            flat=run(own,FLAT,(out,file,idx,layer,0))
            placed=run(own,PLACED,corrected)
            check(flat[1][0][-2:]==(2,0) and placed[1][0][-2:]==(2,0),'mode 2 adapter')
            predicted=run(own,CUSTOM,(*corrected[:-1],DIRECT))
            stale=predicted[0][0]
            check(get(stale[3],DIRECT-ORIGIN)==ptr(4),'no speculative direct pointer')
            missing=list(own)
            missing[3]=paint(own[3],DIRECT-ORIGIN,get(stale[3],DIRECT-ORIGIN))
            wrong=run(tuple(missing),CUSTOM,corrected)
            check(wrong!=wanted,'missed stale direct pointer')
            missing=list(own);missing[2]=stale[2]
            wrong=run(tuple(missing),CUSTOM,corrected)
            check(get(wrong[0][0][3],OUTPUT-ORIGIN)!=get(wanted[0][0][3],OUTPUT-ORIGIN),'missed stale epoch')
            again=run(own,CUSTOM,corrected)
            check(again==wanted,'replay mismatch')
            for value,created in (wanted,flat,placed,predicted,again):
                hashes[m].update(trace_hash(value)+repr(created).encode())
            hist.update(['corrected','stale_direct','stale_epoch','flat','placed'])
    digest={m:v.hexdigest()for m,v in hashes.items()}
    check(len(set(digest.values()))==1,'replay diverged')
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),
                history=hist,expected=digest['R'],hashes=digest,differences={},additional_credit=0)

if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
