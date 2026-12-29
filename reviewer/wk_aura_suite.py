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
    check(set(tests)==set(plan['procedures'])-EVENT_ROOTS-EFFECT_ROOTS-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS and len(tests)==75,'incomplete combined scope')
    for h,q in tests.items():
        check(q['cases']==n,'incomplete batch')
        check(bool(q.get('failures'))==(h in errors),'unreported mismatch')
    return dict(summary=dict(cases=n*len(tests),roots=len(tests),invocations=n*len(tests)*3,failures=sum(q.get('failures',0)for q in tests.values())),
        observations=tests,differences=errors,parts=summaries,services=controls)

import wk_actor_probe as events
EVENT_ROOTS=set(['0x54c7c0', '0x54ccf0', '0x54d960', '0x54d9e0', '0x54fba0'])
def actor_part(seed,*params):
    old=run(seed,*params[:-1])
    new=events.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==EVENT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-EFFECT_ROOTS-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_sparks_probe as effects
EFFECT_ROOTS=set(['0x4cacd0', '0x54bd90', '0x54bf50', '0x54da60'])
def effects_part(seed,*params):
    old=actor_part(seed,*params[:-1])
    new=effects.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==EFFECT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_aim_probe as aim
AIM_ROOTS=set(['0x54b830', '0x54b9a0'])
def aim_part(seed,*params):
    old=effects_part(seed,*params[:-1])
    new=aim.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==AIM_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_bomb_probe as retirement
RETIRE_ROOTS=set(['0x40d030', '0x41ab30', '0x41f3e0', '0x4260b0', '0x4298c0', '0x4cb3d0', '0x4cb710', '0x4eda90', '0x4edab0', '0x53c410', '0x53d8b0', '0x53f9c0'])
def retired(seed,*params):
    old=aim_part(seed,*params[:-1])
    new=retirement.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==RETIRE_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_rectbomb_probe as rectangles
RECT_ROOTS=set(['0x419000', '0x4bb8a0', '0x53d9b0'])
def rect_part(seed,*params):
    old=retired(seed,*params[:-1])
    new=rectangles.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==RECT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_marker_probe as marker_cases
WK_MARKER_ROOTS=set(['0x41b420', '0x50d740', '0x50d800', '0x50db70', '0x51cc70', '0x54c2f0'])
def marker_cases_suite(seed,*params):
    old=rect_part(seed,*params[:-1])
    new=marker_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_MARKER_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_reigeki_probe as reigeki_cases
WK_REIGEKI_ROOTS=set(['0x50d640', '0x530c60', '0x53b280', '0x53b3a0', '0x53b920'])
def reigeki_cases_suite(seed,*params):
    old=marker_cases_suite(seed,*params[:-1])
    new=reigeki_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_REIGEKI_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_STARTS_ROOTS-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_starts_probe as starts_cases
WK_STARTS_ROOTS=set(['0x417f10', '0x418e60', '0x41bf70', '0x41d650', '0x4244f0', '0x4ed3d0', '0x4ed4a0', '0x4ed580'])
def starts_cases_suite(seed,*params):
    old=reigeki_cases_suite(seed,*params[:-1])
    new=starts_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_STARTS_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_TWIN_ROOTS-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_twin_probe as twin_cases
WK_TWIN_ROOTS=set(['0x41b5c0', '0x41ed00', '0x4259e0', '0x53c7d0', '0x53fe30', '0x540f00'])
def twin_cases_suite(seed,*params):
    old=starts_cases_suite(seed,*params[:-1])
    new=twin_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_TWIN_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_EXWAVE_ROOTS-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_exwave_probe as exwave_cases
WK_EXWAVE_ROOTS=set(['0x424000', '0x426ba0', '0x42cb50', '0x42f020', '0x54f150', '0x54f340', '0x54f990'])
def exwave_cases_suite(seed,*params):
    old=twin_cases_suite(seed,*params[:-1])
    new=exwave_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_EXWAVE_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_EXCAST_ROOTS-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_excast_probe as excast_cases
WK_EXCAST_ROOTS=set(['0x417650', '0x417ad0', '0x419ae0', '0x420380', '0x42b6b0', '0x515200', '0x537820', '0x537af0', '0x537b90'])
def excast_cases_suite(seed,*params):
    old=exwave_cases_suite(seed,*params[:-1])
    new=excast_cases.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_EXCAST_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_aura_probe as fresh
NEW_ROOTS=set(['0x4caed0', '0x4e95c0', '0x4e9740'])
def together(seed,*params):
    old=excast_cases_suite(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
