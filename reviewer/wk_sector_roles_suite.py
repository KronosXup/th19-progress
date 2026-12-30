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
    check(set(tests)==set(plan['procedures'])-EVENT_ROOTS-EFFECT_ROOTS-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS and len(tests)==75,'incomplete combined scope')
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
    check(set(b)==EVENT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-EFFECT_ROOTS-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==EFFECT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-AIM_ROOTS-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==AIM_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-RETIRE_ROOTS-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==RETIRE_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-RECT_ROOTS-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==RECT_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_MARKER_ROOTS-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==WK_MARKER_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_REIGEKI_ROOTS-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==WK_REIGEKI_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_STARTS_ROOTS-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==WK_STARTS_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-WK_TWIN_ROOTS-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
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
    check(set(b)==WK_TWIN_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_exwave_probe as fresh
NEW_ROOTS=set(['0x424000', '0x426ba0', '0x42cb50', '0x42f020', '0x54f150', '0x54f340', '0x54f990'])
def together(seed,*params):
    old=twin_cases_suite(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-COMPANIONS-TOUTETSU-STARTING-MAM-PL16-SECTORS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_ex_companions_probe as role
COMPANIONS={hex(role.ORIN),hex(role.PL15)}
def combined(seed,*params):
    prior=together(seed,*params[:-1]);extra=role.direct(seed,params[-1])
    obs=prior['observations']|extra['observations']
    summary={k:prior['summary'][k]+extra['summary'][k]for k in ('roots','cases','invocations','failures')}
    check(extra['observations'].keys()==COMPANIONS and len(obs)==summary['roots'] and obs.keys()==load('plan')['procedures'].keys()-TOUTETSU-STARTING-MAM-PL16-SECTORS,'incomplete EX coverage')
    return dict(observations=obs,differences=prior['differences']|extra['differences'],summary=summary,prior=prior,added=extra['summary'])

import wk_toutetsu_probe as toutetsu
TOUTETSU={hex(toutetsu.TARGET)}
def together_with_consumer(seed,*args):
    past=combined(seed,*args[:-1]);next_role=toutetsu.direct(seed,args[-1])
    combined_obs=past['observations']|next_role['observations']
    summary={k:past['summary'][k]+next_role['summary'][k]for k in ('cases','roots','invocations','failures')}
    check(len(combined_obs)==summary['roots']and combined_obs.keys()==load('plan')['procedures'].keys()-STARTING-MAM-PL16-SECTORS and next_role['observations'].keys()==TOUTETSU,'EX root set')
    return dict(summary=summary,observations=combined_obs,differences=past['differences']|next_role['differences'],added=next_role['summary'],prior=past)

import wk_orin_activation_probe as activate
STARTING={hex(activate.START)}
def with_activation(seed,*args):
    past=together_with_consumer(seed,*args[:-1]);act=activate.direct(seed,args[-1])
    obs=past['observations']|act['observations']
    totals={k:past['summary'][k]+act['summary'][k] for k in ('roots','cases','invocations','failures')}
    check(obs.keys()==load('plan')['procedures'].keys()-MAM-PL16-SECTORS and len(obs)==totals['roots']and act['observations'].keys()==STARTING,'activation root')
    return dict(summary=totals,observations=obs,differences=past['differences']|act['differences'],added=act['summary'],prior=past)

import wk_side_requests_child as check_child
def active_group(seed,*args):
    all_checks=with_activation(seed,*args)
    second=check_child.run(seed,args[0])
    h=hex(check_child.DETACHED)
    earlier=all_checks['observations'][h]
    obs=second['observations'][h]
    check(not second['differences']and not second['summary']['failures'] and
        all(obs[k]==earlier[k]for k in ['cases','hashes','expected','models','failures','paths']),'different child outcomes')
    for m in 'RAB':
        a=earlier['blocks'][m];b=obs['blocks'][m]
        check(a['body']==(380 if m=='R'else 381)and b['body']==380 and a['blocks']==b['blocks']and a['covered']==b['covered']==356,'different detached coverage')
    # As in the earlier approved side-request group, count instructions.
    # Retain the old observation that includes the PDB padding and require
    # complete equality of the common paths and data before using the range.
    check(obs['same_observed_blocks'] and obs['physical_limits']==dict(A=381,B=381,R=380) and
        obs['instruction_ranges']['static_exceptions']==[356,380] and obs['instruction_ranges']['fill']==[380,384],'physical child')
    full=dict(all_checks['observations'])
    full[h]=obs
    return dict(all_checks,observations=full,child_check=second,debug_observation=earlier)

import wk_mamizou_wave_probe as mamizou
import wk_mamizou_wave_edges as faults
MAM={hex(mamizou.TARGET)}
def with_mamizou(seed,*args):
    prior=active_group(seed,*args[:-2])
    direct=mamizou.direct(seed,args[-2])
    tail=faults.edges(seed,args[-1])
    h=hex(mamizou.TARGET);normal=direct['observations'][h]
    check(not direct['differences']and not tail['differences']and
        not direct['summary']['failures']and not tail['summary']['failures']and normal['same_observed_blocks'],'new run differed')
    joined={}
    for m in 'RAB':
        a=normal['blocks'][m];b=tail['blocks'][m]
        check(a['body']==b['body']==1516 and a['covered']==1492 and
            {x for p,n in a['blocks']for x in range(p,p+n)}==set(range(1492)),'success extent')
        blocks=sorted({tuple(row)for row in a['blocks']+b['blocks']})
        body={x for p,n in blocks for x in range(p,p+n)}
        check(body==set(range(a['body'])),'incomplete measured coverage')
        joined[m]=dict(body=a['body'],blocks=blocks,covered=len(body))
    import hashlib
    digest=lambda a,b:hashlib.sha256(bytes.fromhex(a)+bytes.fromhex(b)).hexdigest()
    hh={m:digest(normal['hashes'][m],tail['hashes'][m])for m in 'RAB'}
    combined=dict(normal,blocks=joined,same_observed_blocks=joined['R']==joined['A']==joined['B'],
        cases=normal['cases']+tail['summary']['cases'],hashes=hh,expected=digest(normal['expected'],tail['expected']))
    check(combined['same_observed_blocks']and set(hh.values())=={combined['expected']},'combined trace')
    totals={k:sum(t['summary'][k]for t in [prior,direct,tail])for k in ['cases','invocations','failures']}
    totals['roots']=prior['summary']['roots']+1
    obs=prior['observations']|{h:combined}
    check(len(obs)==totals['roots']and obs.keys()==load('plan')['procedures'].keys()-PL16-SECTORS and direct['observations'].keys()==MAM,'role scope')
    return dict(summary=totals,observations=obs,prior=prior,direct=direct,terminal=tail,
        differences=prior['differences']|direct['differences']|tail['differences'])

import wk_pl16_wave_probe as pl16
PL16={hex(pl16.TARGET)}
def with_routes(seed,*args):
    first=with_mamizou(seed,*args[:-1])
    extra=pl16.direct(seed,args[-1])
    obs=first['observations']|extra['observations']
    total={k:first['summary'][k]+extra['summary'][k]for k in ['cases','roots','invocations','failures']}
    check(total['roots']==len(obs)and obs.keys()==load('plan')['procedures'].keys()-SECTORS and extra['observations'].keys()==PL16,'lost root')
    return dict(prior=first,added=extra['summary'],observations=obs,summary=total,differences=first['differences']|extra['differences'])

import wk_laser_area_probe as contacts
import wk_sector_roles_bomb as sectors
import wk_yachie_wave_probe as yachie
SECTORS={hex(h)for h in (contacts.A,contacts.BETA,contacts.C,*sectors.ROOTS,yachie.TARGET)}
def complete_sector(seed,*args):
    initial=with_routes(seed,*args[:-3])
    checks=[contacts.direct(seed,args[-3]),sectors.direct(seed,args[-2]),yachie.direct(seed,args[-1])]
    obs=dict(initial['observations']);bad=dict(initial['differences'])
    for q in checks:
        check(not obs.keys()&q['observations'].keys(),'duplicate observations')
        obs.update(q['observations']);bad.update(q['differences'])
    total={k:sum(q['summary'][k]for q in [initial,*checks])for k in ('roots','cases','invocations','failures')}
    check(obs.keys()==load('plan')['procedures'].keys()and len(obs)==total['roots']and
       obs.keys()-initial['observations'].keys()==SECTORS,'area tests')
    return dict(prior=initial,observations=obs,summary=total,differences=bad,added=[v['summary'] for v in checks])
if __name__=='__main__':print(json.dumps(complete_sector(sys.argv[1],*map(int,sys.argv[2:]))))
