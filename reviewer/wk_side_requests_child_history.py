"""Prediction uses a missing group. Restore the runtime's own starting state, with
an explicit negative run where the pre-issue generation is omitted."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_side_requests_child import *
def history(seed,n):
    plan,cpu=start();digest={m:hashlib.sha256()for m in cpu};events=Counter()
    for c in cpu.values():setup(c)
    for j in range(n):
        case=make(seed,7*j+1,DETACHED)
        state,gl,args,ret=case
        pool=bytearray(state[0]);check(get(pool,mark(5)+0x508)!=0,'no owner')
        put(pool,mark(5)+0x508,0)
        alternate=((bytes(pool),*state[1:]),gl,args,ret)
        for m,c in cpu.items():
            predicted=execute(c,alternate);real=execute(c,case)
            check(not get(predicted[0][3],OUTPUT-ORIGIN)and get(real[0][3],OUTPUT-ORIGIN),'prediction inactive')
            omitted=(*state[:2],real[0][2],*state[3:])
            stale=execute(c,(omitted,gl,args,ret))
            check(get(stale[0][3],OUTPUT-ORIGIN)!=get(real[0][3],OUTPUT-ORIGIN),'stale generation not detected')
            replay=execute(c,case);check(real==replay,'rollback drift')
            events['prediction_without_group']+=1;events['stale_generation_rejected']+=1;events['restored']+=1
            if m=='R':expect=predicted,real,stale
            check((predicted,real,stale)==expect,'version disagreement')
            digest[m].update(trace_hash(predicted)+trace_hash(real)+trace_hash(stale)+trace_hash(replay))
    checks={m:v.hexdigest()for m,v in digest.items()}
    check(len(set(checks.values()))==1,'history differs')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),history=events,hashes=checks,expected=checks['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
