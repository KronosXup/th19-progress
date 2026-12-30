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
    check(set(tests)==set(plan['procedures'])-CHAIN-NEW_ROOTS-ADDITIONS and len(tests)==120,'incomplete combined scope')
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
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-CHAIN-ADDITIONS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_effect_calls_probe as adapter
import wk_effect_calls_panel as panel
import wk_effect_calls_cards as paths
import hashlib
ADDITIONS=set(map(hex,(adapter.CUSTOM,panel.CURSOR,panel.PART)))
def joined_blocks(x,y):
    check(x['body']==y['body'],'different function extents')
    entries=sorted({tuple(p)for r in (x,y)for p in r['blocks']})
    touched={offset for p,n in entries for offset in range(p,p+n)}
    check(touched and 0<=min(touched)<=max(touched)<x['body'],'out of range')
    return dict(body=x['body'],covered=len(touched),blocks=entries)
def joined(x,y):
    check(x['models']==y['models'] and x['models'],'call boundaries changed')
    b={m:joined_blocks(x['blocks'][m],y['blocks'][m])for m in 'RAB'}
    summary=dict(x['paths'])
    for k,v in y['paths'].items():summary[k]=summary.get(k,0)+v
    def join(d,e):return hashlib.sha256(bytes.fromhex(d)+bytes.fromhex(e)).hexdigest()
    return dict(cases=x['cases']+y['cases'],models=x['models'],paths=summary,failures=x['failures']+y['failures'],
        hashes={m:join(x['hashes'][m],y['hashes'][m])for m in 'RAB'},expected=join(x['expected'],y['expected']),
        blocks=b,same_observed_blocks=x['same_observed_blocks'] and y['same_observed_blocks'] and b['R']==b['A']==b['B'])
def evaluate(seed,n,items,layer,overlay,extended):
    previous=together(seed,n,items)
    extra=paths.direct(seed,extended)
    bank=adapter.direct(seed,layer)
    ui=panel.direct(seed,overlay)
    observations=previous['observations'].copy()
    check(set(extra['observations'])=={'0x4dcbd0','0x4e0b20','0x4e0c60'}<=observations.keys(),'card checks')
    for h,t in extra['observations'].items():observations[h]=joined(observations[h],t)
    check(not observations.keys()&ADDITIONS and set(bank['observations'])|set(ui['observations'])==ADDITIONS,'repeated caller')
    observations.update(bank['observations']);observations.update(ui['observations'])
    check(observations.keys()==load('plan')['procedures'].keys()-CHAIN,'missing entry')
    differences={}
    for group in (previous,extra,bank,ui):
        for h,x in group['differences'].items():differences.setdefault(h,[]).append(x)
    sums={a:sum(g['summary'][a]for g in (previous,extra,bank,ui))for a in ('cases','invocations','failures')}
    check(sums['cases']==sum(x['cases']for x in observations.values())and sums['invocations']==3*sums['cases'],'duplicate calls')
    return dict(summary=dict(roots=len(observations),**sums),observations=observations,differences=differences,
                previous=previous,additional_cards=extra,adapter=bank['summary'],overlay=ui['summary'])

CHAIN=set(['0x409920', '0x40cdb0', '0x4db750', '0x4dcf60', '0x4dd130', '0x4dd3f0', '0x4dd460', '0x4dd490', '0x4dd4d0', '0x4eba70', '0x4ebe70', '0x527e40'])
import wk_card_chain_updates as scene_updates
import wk_card_chain_probe as listeners


import wk_card_views_extra as display

def prior_scope(seed,*params):
    original=evaluate(seed,*params[:-3])
    parts=[original,scene_updates.direct(seed,params[-3]),listeners.direct(seed,params[-2]),display.direct(seed,params[-1])]
    ops={};bad={}
    for item in parts:
        check(not ops.keys()&item['observations'].keys(),'duplicate behavior')
        ops.update(item['observations']);bad.update(item['differences'])
    summary={k:sum(item['summary'][k]for item in parts)for k in ('roots','cases','invocations','failures')}
    check(set(ops)==set(load('plan')['procedures'])-MORE and summary['roots']==len(ops),'incomplete inventory')
    return dict(observations=ops,differences=bad,summary=summary,original=original,added=[t['summary']for t in parts[1:]])

MORE=set(['0x4f6730', '0x534860', '0x534920'])
CHAIN=CHAIN|MORE
import wk_segments_probe as segments
import wk_segments_event as trigger

def prior_all(seed,*args):
    previous=prior_scope(seed,*args[:-1])
    added=[segments.direct(seed,args[-1]),trigger.direct(seed,args[-1])]
    ops=dict(previous['observations']);errors=dict(previous['differences'])
    for r in added:
        check(not ops.keys()&r['observations'].keys(),'duplicate test')
        ops.update(r['observations']);errors.update(r['differences'])
    total={k:sum(v['summary'][k]for v in [previous,*added])for k in ['cases','roots','invocations','failures']}
    check(ops.keys()==load('plan')['procedures'].keys()-HUD and total['roots']==len(ops),'missing entry')
    return dict(observations=ops,differences=errors,summary=total,prior=previous,parts=[t['summary']for t in added])

HUD=set(['0x50f780', '0x50f8a0', '0x50fe60'])
MORE=MORE|HUD
CHAIN=CHAIN|HUD
import wk_enemy_effects_probe as position
import wk_enemy_effects_create as creation

def before_gauges(seed,*args):
    before=prior_all(seed,*args[:-2])
    pos=position.direct(seed,args[-2])
    ids=creation.direct(seed,args[-1])
    ops=before['observations']|pos['observations']|ids['observations']
    counts={k:sum(p['summary'][k]for p in (before,pos,ids)) for k in ['cases','invocations','roots','failures']}
    check(ops.keys()==load('plan')['procedures'].keys()-GAUGES-RETIRING-SELECTION-REQUESTS and len(ops)==counts['roots'],'HUD scope')
    return dict(summary=counts,observations=ops,prior=before,parts=[pos['summary'],ids['summary']],
                differences=before['differences']|pos['differences']|ids['differences'])

import wk_gauge_rows_probe as gauges
GAUGES=set(['0x5141c0', '0x5142f0', '0x515200', '0x537750', '0x537820', '0x537af0'])
CHAIN|=GAUGES
MORE|=GAUGES
HUD|=GAUGES

def before_retirement(seed,*args):
    former=before_gauges(seed,*args[:-1]);current=gauges.direct(seed,args[-1])
    obs=former['observations']|current['observations']
    summary={k:former['summary'][k]+current['summary'][k]for k in ('roots','cases','invocations','failures')}
    check(obs.keys()==load('plan')['procedures'].keys()-RETIRING-SELECTION-REQUESTS and len(obs)==summary['roots'] and current['observations'].keys()==GAUGES,'new inventory')
    return dict(summary=summary,observations=obs,differences=former['differences']|current['differences'],prior=former,
                added=current['summary'])

import wk_recycle_objects_retire as spr
import wk_recycle_objects_probe as pool
RETIRING=set(['0x4f4ee0', '0x51b3d0', '0x51c7f0'])

CHAIN|=RETIRING
MORE|=RETIRING
HUD|=RETIRING
def before_selection(seed,*args):
    former=before_retirement(seed,*args[:-2])
    added=[spr.direct(seed,args[-2]),pool.direct(seed,args[-1])]
    obs=former['observations']|added[0]['observations']|added[1]['observations']
    summary={k:sum(t['summary'][k] for t in [former,*added]) for k in ('roots','cases','invocations','failures')}
    check(obs.keys()==load('plan')['procedures'].keys()-SELECTION-REQUESTS and len(obs)==summary['roots'] and obs.keys()-former['observations'].keys()==RETIRING,'incomplete inventory')
    return dict(summary=summary,observations=obs,differences=former['differences']|added[0]['differences']|added[1]['differences'],prior=former,added=[t['summary']for t in added])

import wk_loss_event_probe as side
SELECTION={hex(side.SIDE)}
CHAIN|=SELECTION
HUD|=SELECTION
MORE|=SELECTION
def complete(seed,*args):
    old=before_selection(seed,*args[:-1]);now=side.direct(seed,args[-1])
    obs=old['observations']|now['observations']
    count={k:old['summary'][k]+now['summary'][k]for k in ('roots','cases','invocations','failures')}
    check(obs.keys()==load('plan')['procedures'].keys()-REQUESTS and len(obs)==count['roots']and now['observations'].keys()==SELECTION,'inventory')
    return dict(summary=count,observations=obs,differences=old['differences']|now['differences'],prior=old,added=now['summary'])

import wk_side_requests_child as child_case
import wk_side_requests_page as selection
import wk_side_requests_cursor as cursor_task
import wk_side_requests_send as outbound
REQUESTS=set(['0x40f090', '0x4e3df0', '0x530f60', '0x531080'])

CHAIN|=REQUESTS
MORE|=REQUESTS
HUD|=REQUESTS
def current(seed,*args):
    old=complete(seed,*args[:-3])
    added=[cursor_task.direct(seed,args[-3]),selection.direct(seed,args[-2]),outbound.direct(seed,args[-1])]
    obs=dict(old['observations']);diff=dict(old['differences'])
    for item in added:
        check(not (obs.keys()&item['observations'].keys()),'duplicate sample')
        obs.update(item['observations']);diff.update(item['differences'])
    counts={k:sum(t['summary'][k]for t in [old,*added])for k in ['roots','cases','invocations','failures']}
    check(obs.keys()==load('plan')['procedures'].keys()and len(obs)==counts['roots']and obs.keys()-old['observations'].keys()==REQUESTS,'new scope')
    # Re-observe with all 2048 old inputs, full interval hooks and physical debug checks.
    test=child_case.run(seed,args[0]);h=hex(child_case.DETACHED)
    x=test['observations'][h];base=obs[h]
    check(not test['differences'] and not test['summary']['failures']and
          all(x[t]==base[t] for t in ['cases','hashes','expected','models','failures','paths']),'child samples differ')
    for m in 'RAB':
        a=base['blocks'][m];b=x['blocks'][m]
        check(a['body']==(380 if m=='R'else 381) and b['body']==380 and a['blocks']==b['blocks'] and a['covered']==b['covered']==356,'earlier hook coverage')
    obs[h]=x
    return dict(summary=counts,observations=obs,differences=diff,prior=old,
        added=[t['summary'] for t in added],repeat_child=test['summary'],cursor_states=added[0]['reference_state_digests'],
        reference_cross_abi_raw_equal=added[0]['identical_cross_abi_raw_traces'])
if __name__=='__main__':print(json.dumps(current(sys.argv[1],*map(int,sys.argv[2:]))))
