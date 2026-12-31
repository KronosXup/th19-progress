"""Replay the untouched pair_reward observers on the old 29-entry subset of the full verified actual mapping, plus two complete timed roots."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import reward_suite as r
from wk_dot_shake_pair_probe import run_shake,ROOTS
from bare import *
from collections import Counter
def joint(seed,n,k,tick,frames,rewards,shake):
 plan=load('plan')
 # Actual complete address mapping remains validated by the untouched bare.start.
 expected=set(plan['procedures'])-{hex(x)for x in ROOTS}
 original_start=r.start
 def selected_start():
  p,cpus=original_start();check(p==plan,'actual full plan');return dict(p,procedures={h:v for h,v in p['procedures'].items()if h in expected}),cpus
 r.start=selected_start
 try:base=r.run(seed,n)
 finally:r.start=original_start
 extension=r.events.evaluate(seed,k);callers=r.ticks.run(seed,tick);streams=r.sync.run(seed,frames);credits=r.reward_calls.exercise(seed,rewards)
 prior=[base,extension,callers,streams,credits];observations={h:v for q in prior for h,v in q['observations'].items()}
 check(set(observations)==expected,'actual original 29 entries')
 q=observations[hex(r.events.CONSUME)]
 check(q['stats']['alloc'] and q['stats']['notify'] and all(v in q['paths']for v in ('empty_first','empty_second','too_early','inactive','other_side')),'old consume paths')
 for a in (r.ticks.PUMP,r.ticks.FINAL):check(observations[hex(a)]['stats']['restore_selection']>0,'old backup paths')
 check(credits['summary']['operations']['RNG1']>0 and credits['summary']['operations']['issue']>0,'old reward caller')
 groups=prior[:]
 if shake:
  groupsic=run_shake(seed,shake);groups.append(groupsic);observations.update(groupsic['observations'])
 counts=Counter()
 for data in groups:counts.update({key:data['summary'][key]for key in ('cases','roots','invocations','failures')})
 check(len(observations)==counts['roots'] and set(observations)==(set(plan['procedures']) if shake else expected),'full actual root accounting')
 return dict(summary=counts,observations=observations,differences={h:v for q in groups for h,v in q['differences'].items()},parts=[g['summary']for g in groups])
if __name__=='__main__':print(json.dumps(joint(sys.argv[1],*map(int,sys.argv[2:]))))
