"""Use both real 50FFF0 call windows and the follow-up position action.
Replay from each image's own initial free list and overlay. No intermediate state is injected."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_enemy_effects_create import *
def direct(seed,n):
    plan,cpu=start();paths=Counter();d={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():setup_create(c)
    for j in range(n):
        case=create_fixture(seed,j)
        state,gl,info=case
        for m,c in cpu.items():
            good=execute(c,case,True);validate_case(case,good,True)
            predicted=list(state);value=single(get(state[9],0x1ec))
            predicted[9]=paint(state[9],0x1ec,fbits(value+7.5))
            prediction=tuple(predicted),gl,info
            speculative=execute(c,prediction,True);validate_case(prediction,speculative,True)
            check(speculative!=good,'trivial prediction')
            for i,role in ((2,'generation'),(9,'overlay')):
                stale=list(state);stale[i]=speculative[0][0][i]
                wrong=execute(c,(tuple(stale),gl,info),True)
                check(wrong!=good,'omitted '+role)
                paths['omitted_'+role]+=1
            check(execute(c,case,True)==good,'replay changed')
            paths['restored']+=1
            if m=='R':
                reference=good,speculative
                paths['right'if info['right']else'left']+=1
                paths['created_child'if info['linked']else'empty']+=1
            check((good,speculative)==reference,'action pair mismatch '+str((j,m,reason(reference[0][0],good[0]),reference[0][1][:5],good[1][:5])))
            for v in [good,speculative]:d[m].update(trace_hash(v[0])+repr(v[1]).encode())
    hashes={m:h.hexdigest()for m,h in d.items()}
    check(len(set(hashes.values()))==1,'window digest mismatch')
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),paths=paths,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
