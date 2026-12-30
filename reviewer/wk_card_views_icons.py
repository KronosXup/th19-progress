"""Replay the visible card row after predicting silent icon creation.
Verify that both the global generation and the visibility state affect the result."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_card_views_strip import *
def direct(seed,n):
    plan,cpu=start()
    for c in cpu.values():setup_case(c)
    dig={m:hashlib.sha256()for m in cpu};stats=Counter()
    for j in range(n):
        index=j*8+1+j%5
        if index%9==0:index+=1
        state,gl,_,free=fixture(seed,index)
        owner,calls,serial,allocated,paths=expected(state,0,free)
        check(allocated>0,'empty visibility window')
        for m,c in cpu.items():
            start_frame(c,state,gl)
            own=tuple(c.read(p,k)for p,k in c.regions)
            check(own==state,'bad pool snapshot')
            def execute(before,silent):
                value,flow=run(c,(before,gl,silent,free),index)
                return value[0],flow
            good=execute(own,0)
            check(good[0][9]==owner and list(good[1])==calls and get(good[0][2])==serial,'visible publication')
            predicted=execute(own,1)
            check(good[0][0]!=predicted[0][0] and not any(row[0]=='signal' for row in predicted[1]),'silent prediction ineffective')
            stale=list(own);stale[2]=predicted[0][2]
            altered=execute(tuple(stale),0)
            check(altered[0][9]!=good[0][9],'generation omission')
            stale=list(own);stale[11]=word(0)
            missing=execute(tuple(stale),0)
            check(not missing[1] and missing[0][9]!=good[0][9],'visibility omission')
            check(execute(own,0)==good,'replay changed')
            dig[m].update(b''.join(good[0])+repr(good[1]).encode())
            stats.update(['silent','restored','stale_epoch','stale_visibility'])
    hashes={m:v.hexdigest()for m,v in dig.items()};check(len(set(hashes.values()))==1,'different snapshots')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=stats,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
