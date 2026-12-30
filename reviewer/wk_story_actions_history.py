"""Rollback with an incorrect early threshold crossing, using each image's own snapshots."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_story_actions_probe import *
def scenario(seed,i,j):
    phase=j%len(LIMITS[i]);difficulty=(j//len(LIMITS[i]))%4
    buf,rank,reply=sample(seed,phase*96+6+difficulty,i)
    b=bytearray(buf)
    for k in (0x4c,0x50):put(b,STATS+k-P,7+j)
    put(b,STORY+8-P,0)
    return (bytes(b),rank,reply),LIMITS[i][phase]
def history(seed,n):
    p,cs=start();trace={m:hashlib.sha256()for m in cs};history=Counter()
    for c in cs.values():setup(c,p,cs['R'].img)
    for i,a in enumerate(STAGES):
        for j in range(n):
            initial,limit=scenario(seed,i,j)
            def predict(state,value):
                mem,rank,reply=state;stimulus=paint(mem,STORY+8-P,value),rank,reply
                return model(i,stimulus,Counter())
            low=predict(initial,limit-1)
            hit=predict((low[0],low[1],initial[2]),limit)
            idle=predict((hit[0],hit[1],initial[2]),0)
            for m,c in cs.items():
                def step(value):
                    c.write(STORY+8,word(value))
                    return invoke(c,a,j,True)
                restore(c,initial);start_state=snapshot(c)
                before=step(limit-1);mid=snapshot(c);commit=step(limit);after=snapshot(c);end=step(0)
                check(before[0]==low and commit[0]==hit and end[0]==idle,'uninterrupted trajectory')
                restore(c,mid)
                check(step(limit)==commit and snapshot(c)==after and step(0)==end,'midpoint replay');history['midpoint']+=1
                restore(c,start_state)
                forecast=step(limit);wrong=snapshot(c)
                check(forecast[0]!=before[0] and wrong!=mid,'ambiguous prediction')
                restore(c,start_state)
                c.write(STORY+4,wrong[0][STORY+4-P:STORY+8-P])
                check(step(limit-1)[0]!=before[0],'phase omission missed');history['omitted_phase']+=1
                restore(c,start_state)
                c.write(STATS+0x4c,wrong[0][STATS+0x4c-P:STATS+0x54-P])
                check(step(limit-1)[0]!=before[0],'counter omission missed');history['omitted_count']+=1
                restore(c,start_state)
                check(step(limit-1)==before and step(limit)==commit and step(0)==end,'correction');history['corrected']+=1
                for row in (before,commit,end,forecast):trace[m].update(digest(row[0])+word(row[1]))
    hashes={m:v.hexdigest()for m,v in trace.items()};check(len(set(hashes.values()))==1,'independent windows')
    return dict(summary=dict(roots=6,cases=n*6,windows=n*6,invocations=sum(c.calls for c in cs.values()),failures=0),history=history,
                expected=hashes['R'],hashes=hashes,differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
