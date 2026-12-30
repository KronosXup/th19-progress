"""Replay a short course over a predicted longer course. Omit independently the
animation generation and the scratch-buffer image, then require exact restoration."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_segments_probe import *
def direct(seed,n):
    dig={m:hashlib.sha256() for m in 'RAB'};history=Counter();calls=0
    for a in [FIXED,VAR]:
        plan,cpu=start()
        for c in cpu.values():prepare(c,a)
        for j in range(n):
            real=fixture(seed,j,a,2);pred=fixture(seed,j,a,8+j%32)
            check(real[0]==pred[0]and real[1]==pred[1],'different pre-state')
            for m,c in cpu.items():
                good=run(c,real);validate(a,real,good)
                predicted=run(c,pred);validate(a,pred,predicted)
                check(good!=predicted,'empty prediction')
                for i,kind in ((9,'vertex_omission'),(2,'epoch_omission')):
                    stale=list(real[0]);stale[i]=predicted[0][0][i]
                    value=run(c,(tuple(stale),*real[1:]))
                    check(value!=good,'omission not detected: '+kind)
                    history[kind]+=1
                restored=run(c,real)
                check(restored==good,'replay drift')
                dig[m].update(digest(restored)+digest(predicted));history['restored']+=1
        calls+=sum(c.calls for c in cpu.values())
    hashes={m:q.hexdigest()for m,q in dig.items()}
    check(len(set(hashes.values()))==1,'image-dependent checksums')
    return dict(summary=dict(roots=2,cases=2*n,windows=2*n,invocations=calls,failures=0),history=history,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
