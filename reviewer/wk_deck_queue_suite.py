"""Full combined test set. No selected root can be omitted or assigned to two drivers."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import credit_probe,paired_effects,spawn_check,feedback_probe
import tween_probe,template_pooled,phase_probe,extra_children
import reaction_probe,fallback_probe
import cards_probe,drive_probe,drive_signals,partners_probe,beam_probe,drops_probe,pickup_lists,pickup_effects
def run(seed,n):
    plan=load('plan')
    # These partitions are the previously declared public interfaces, never filtered by score.
    operands=('0x404320','0x404990','0x4049a0','0x4049c0','0x404ae0','0x4c1400','0x4c14c0',
      '0x4c1600','0x4c1760','0x4c1c20','0x4d0b30','0x50f1d0','0x521c60','0x549fb0')
    workers=[
        ('operands',lambda:credit_probe.exercise(seed,n,operands)),
        ('storage',lambda:paired_effects.test(seed,n)),
        ('construction',lambda:spawn_check.test(seed,n)),
        ('queue',lambda:feedback_probe.check_direct(seed,n)),
        ('interpolation',lambda:tween_probe.run(seed,n,('0x402bf0', '0x402c00', '0x402c10', '0x402c20', '0x402c30', '0x402dd0', '0x403000', '0x403250', '0x403410', '0x4037e0', '0x403b40', '0x403b70', '0x403c80', '0x403d00', '0x4bc9a0', '0x4d5e10'))),
        ('initialize',lambda:template_pooled.test(seed,n)),
        ('ownership',lambda:phase_probe.test(seed,n)),
        ('child_objects',lambda:extra_children.extra_test(seed,n)),
        ('interrupt',lambda:reaction_probe.run_group(seed,n)),
        ('fallback',lambda:fallback_probe.run_handles(seed,n)),
        ('beam',lambda:beam_probe.test(seed,n)),
        ('drops',lambda:drops_probe.run(seed,n)),
        ('pickup_lists',lambda:pickup_lists.run(seed,n)),
        ('pickup_effects',lambda:pickup_effects.run(seed,n)),
        ('player',lambda:partners_probe.run(seed,n)),
        ('controller',lambda:drive_probe.run(seed,n)),
        ('broadcasts',lambda:drive_signals.exercise(seed,n)),
        ('cards',lambda:cards_probe.test(seed,n))]
    controls={};tests={};errors={};summaries={}
    for name,measure in workers:
        x=measure()
        check(not set(x['observations'])&set(tests),'duplicate')
        check(x['summary']['invocations']==3*sum(q['cases']for q in x['observations'].values()),'wrong invocation count')
        tests.update(x['observations']);errors.update(x['differences']);summaries[name]=x['summary']
        controls[name]=x.get('os',x.get('original_os',{}))
    check(set(tests)==set(plan['procedures'])-NEW_ROOTS and len(tests)==120,'incomplete combined scope')
    for h,q in tests.items():
        a=int(h,16)
        required=n
        if a==cards_probe.RING:required=n//4
        elif a in (cards_probe.PAIR,cards_probe.ARRANGE,cards_probe.PAGE):required=n//2
        check(q['cases']==required,'incomplete batch '+h)
        check(bool(q.get('failures'))==(h in errors),'unreported mismatch')
    total=sum(v['cases']for v in tests.values())
    check(total==114*n+2*n+3*(n//2)+n//4,'test scope')
    return dict(summary=dict(cases=total,roots=len(tests),invocations=total*3,failures=sum(q.get('failures',0)for q in tests.values())),
        observations=tests,differences=errors,parts=summaries,services=controls)

import wk_deck_queue_probe as fresh
NEW_ROOTS=set(['0x40fee0', '0x40ff30', '0x40ff60', '0x410000', '0x4e09b0', '0x4e0ee0'])
def together(seed,*params):
    old=run(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
