"""Exact original six-entry suite plus guarded callers in the same pair of executable images."""
import sys
sys.path[:0]=['/judge','/libpy']
from input_probe import *
import live_events as events
import live_tick as ticks
import sync_probe as sync
import reward_calls
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    check(set(plan['procedures'])-WK_TURN_ROOTS-NEW_ROOTS=={hex(a)for a in (*IDS,*events.EXTRA,*ticks.EXTENDED,*sync.EXTENDED_STATES,0x549fb0,0x521c60,0x50f1d0)},'incomplete list')
    for c in cpus.values():guard(c)
    for a in IDS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);bad=0;branches=Counter()
        ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            before,after,params,ans,kind=build_case(r,j,a,src)
            branches[kind]+=1;ref.update(after+(word(ans)if ans is not None else b''))
            for m,c in cpus.items():
                c.write(ORIGIN,before);value=c.call(a,**params,clobber=j,limit=80000)
                result=c.read(ORIGIN,SIZE)
                hashes[m].update(result+(word(value)if ans is not None else b''))
                if result!=after or (ans is not None and ans!=value)or c.bad:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,branch=kind,offset=mismatch(after,result),returned=value,wanted=ans,escaped=c.bad[:3]))
                    c.bad.clear()
        seen={}
        for m,c in cpus.items():
            def length(k):
                if m!='R':return c.img.procs[c.addr[k]][0][1]
                return 346 if k==CLEAR else plan['procedures'][hex(k)]['length']
            seen[m]=c.seen(a,length(a),[(k,length(k))for k in (PRIME,CLEAR)]if a==RESET else [])
        if a==PUSH:check({'tail_full','front_full','duplicate','tail_empty','front_empty'}<=branches.keys(),'missing queue cases')
        obs[h]=dict(cases=n,failures=bad,models=[],paths=branches,blocks=seen,expected=ref.hexdigest(),
            hashes={m:q.hexdigest()for m,q in hashes.items()},same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())))

def joint(seed,n,k,tick,frames,rewards):
    base=run(seed,n)
    extension=events.evaluate(seed,k)
    callers=ticks.run(seed,tick)
    streams=sync.run(seed,frames)
    credits=reward_calls.exercise(seed,rewards)
    counts=Counter()
    groups=[base,extension,callers,streams,credits]
    for data in groups:
        counts.update({key:data['summary'][key]for key in ('cases','roots','invocations','failures')})
    obs=base['observations']|extension['observations']|callers['observations']|streams['observations']|credits['observations']
    check(len(obs)==counts['roots'] and obs.keys()==load('plan')['procedures'].keys()-WK_TURN_ROOTS-NEW_ROOTS,'missing pair event')
    q=obs[hex(events.CONSUME)]
    check(q['stats']['alloc'] and q['stats']['notify'] and all(v in q['paths']for v in ('empty_first','empty_second','too_early','inactive','other_side')),'insufficient coverage')
    for a in (ticks.PUMP,ticks.FINAL):
        check(obs[hex(a)]['stats']['restore_selection']>0,'untested backup path')
    check(credits['summary']['operations']['RNG1']>0 and credits['summary']['operations']['issue']>0,'unexercised reward caller')
    return dict(summary=counts,observations=obs,differences={h:v for q in groups for h,v in q['differences'].items()},
        parts=[g['summary']for g in groups])

import wk_turn_probe as prior_wk_turn
WK_TURN_ROOTS=set(['0x54aa00', '0x54b0c0', '0x54ba40', '0x54bb20'])
def run_wk_turn(seed,*params):
    old=joint(seed,*params[:-1])
    new=prior_wk_turn.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==WK_TURN_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_dualrng_probe as fresh
NEW_ROOTS=set(['0x408080', '0x40a3b0', '0x4132c0', '0x413320', '0x413390', '0x413d10'])
def together(seed,*params):
    old=run_wk_turn(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
