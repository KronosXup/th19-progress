import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from bare import *
import wk_dot_tsukasa_prior17 as prior,wk_dot_tsukasa_native_starts as starts
def test(seed,pseed,tseed,a,b,c,d,e,nt):
 q=prior.test(pseed,a,b,c,d,e)
 starts.ROLES=(starts.TOU,);r=starts.direct(tseed,nt,prior=True)
 obs=q['observations']|r['observations'];summary={k:q['summary'][k]+r['summary'][k]for k in q['summary']};diff=q['differences']|r['differences']
 # The original historical rejected startup is replayed independently as a new candidate, without adding an old counted root.
 starts.ROLES=(starts.TSU,);previous_unmatched=starts.direct(tseed,nt,prior=True)
 return dict(summary=summary,observations=obs,differences=diff,historical_seeds=[pseed,tseed],previous_unmatched_now_native_probe=previous_unmatched)
if __name__=='__main__':print(json.dumps(test(*sys.argv[1:4],*(int(x)for x in sys.argv[4:]))))
