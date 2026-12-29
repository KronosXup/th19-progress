"""Full combined test set. No selected root can be omitted or assigned to two drivers."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import credit_probe,paired_effects,spawn_check,feedback_probe
import tween_probe,template_pooled,phase_probe,extra_children
import reaction_probe,fallback_probe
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
        ('fallback',lambda:fallback_probe.run_handles(seed,n))]
    controls={};tests={};errors={};summaries={}
    for name,measure in workers:
        x=measure()
        check(not set(x['observations'])&set(tests),'duplicate')
        check(x['summary']['invocations']==3*sum(q['cases']for q in x['observations'].values()),'wrong invocation count')
        tests.update(x['observations']);errors.update(x['differences']);summaries[name]=x['summary']
        controls[name]=x.get('os',x.get('original_os',{}))
    check(set(tests)==set(plan['procedures'])-PRIOR_ROOTS-DIRECTION_ROOTS-WK_POSITION_ROOTS-NEW_ROOTS and len(tests)==75,'incomplete combined scope')
    for h,q in tests.items():
        check(q['cases']==n,'incomplete batch')
        check(bool(q.get('failures'))==(h in errors),'unreported mismatch')
    return dict(summary=dict(cases=n*len(tests),roots=len(tests),invocations=n*len(tests)*3,failures=sum(q.get('failures',0)for q in tests.values())),
        observations=tests,differences=errors,parts=summaries,services=controls)

import wk_chargefx_probe as earlier_probe
PRIOR_ROOTS=set(['0x4251f0', '0x425390', '0x426140', '0x426360', '0x4dea70', '0x50db70'])
def earlier(seed,*params):
    old=run(seed,*params[:-1])
    new=earlier_probe.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==PRIOR_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-DIRECTION_ROOTS-WK_POSITION_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_heading_probe as headings
DIRECTION_ROOTS=set(['0x41f470', '0x429950'])
def heading(seed,*params):
    old=earlier(seed,*params[:-1])
    new=headings.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==DIRECTION_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_POSITION_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_position_probe as prior_wk_position
WK_POSITION_ROOTS=set(['0x41e5e0', '0x42e6c0'])
def run_wk_position(seed,*params):
    old=heading(seed,*params[:-1])
    new=prior_wk_position.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_POSITION_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_cooldown_probe as fresh
NEW_ROOTS=set(['0x544dd0'])
def together(seed,*params):
    old=run_wk_position(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
