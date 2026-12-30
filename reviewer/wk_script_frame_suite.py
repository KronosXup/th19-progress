"""Keep all previous operand, scheduler and lifetime tests alongside stack consumption."""
import sys
sys.path[:0]=['/judge','/libpy']
from ecl_probe import *
import ecl_lifetimes as scheduler
import owner_probe as owners
import pop_probe as pops
def test(seed,n):
    plan,cpus=start();obs={};errors={};total=0;paths=Counter()
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        if h in NEW_ROOTS or h in CLOCK_ROOTS or int(h,16)in (scheduler.SCHEDULE,*owners.EXTEND,*pops.EXTEND):continue
        address=int(h,16);r=keyed(seed,h);src=base(r);ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus};counts=Counter();bad=0
        for j in range(n):
            before,params,response,expected,events,ans,kind=sample(r,j,address,src)
            counts[kind]+=1;paths[kind]+=1;total+=1;want=record(expected,events,ans);ref.update(want)
            for m,c in cpus.items():
                c.response=response;c.write(A,before);value=invoke(c,address,params)
                result=c.read(A,SIZE);dat=record(result,c.trace,value if ans!=None else None);tracks[m].update(dat)
                if dat!=want or c.outside:
                    bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(sample=j,case=kind,offset=mismatch(expected,result),actual=value,expected=ans,observed=c.trace[:],events=events,escape=c.outside[:3]))
                    c.outside.clear()
        blocks={}
        for m,c in cpus.items():
            p=c.addr[address];length=row['length']if m=='R'else c.img.procs[p][0][1]
            related={BRIDGES[address]} if address in BRIDGES else {0x436a40}if address in (0x56beb0,0x56bf30)else set()
            valid=[(c.addr[k],plan['procedures'][hex(k)]['length']if m=='R'else c.img.procs[c.addr[k]][0][1])for k in related]
            valid+=[(PORT+16*i,1)for i in range(2,6)]
            check(all(any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)for z,w in c.blocks),'unexpected code outside '+h+' '+m+' '+str([hex(z)for z,w in c.blocks if not any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)][:3]))
            seen=sorted((z-p,w)for z,w in c.blocks if p<=z<p+length);check(seen,'no paths')
            c.blocks.clear();blocks[m]=seen
        models=row['details'].get('models',[])
        obs[h]=dict(cases=n,failures=bad,models=models,paths=counts,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in tracks.items()},blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(z['failures']for z in obs.values()),paths=paths),observations=obs,differences=errors)

def grouped(seed,operands,scripts,context,take):
    groups=[test(seed,operands),scheduler.exercise(seed,scripts),owners.test_owners(seed,context),pops.test_pop(seed,take)]
    required={k:v for k,v in load('plan')['procedures'].items() if k not in NEW_ROOTS and k not in CLOCK_ROOTS}
    obs={};errors={};counts=Counter()
    for result in groups:
        check(not set(obs)&set(result['observations']),'two tests for same address')
        obs.update(result['observations']);errors.update(result['differences'])
        counts.update({k:result['summary'][k]for k in ('roots','cases','invocations','failures')})
    check(obs.keys()==required.keys() and counts['roots']==len(required),'missing entries')
    q=obs[hex(scheduler.SCHEDULE)]['stats']
    check(q['main_finished']and q['releases'] and q['skipped'],'scheduler coverage')
    q=obs[hex(owners.TEARDOWN)]['stats']
    check(q['release']>0 and q['no_calls']>0,'release coverage')
    kinds=groups[-1]['summary']['paths']
    check(all(kinds.get(k) for k in ('literal','local','consume_i','consume_f','consume_?','provider_2','provider_4','provider_5','front','last','first_equal','absent')),'missing consumption path')
    return dict(observations=obs,differences=errors,summary=counts,parts=[g['summary']for g in groups])

import wk_spawn_clock_probe as clock_update
CLOCK_ROOTS=set(['0x40e220', '0x40ff90', '0x415d90', '0x431680', '0x4cac40', '0x4cae60', '0x4cae90', '0x4caec0', '0x4caed0', '0x4cafa0', '0x4cc840', '0x4cc8e0', '0x4d0990', '0x4da840', '0x508f20', '0x509030', '0x50d2e0'])
def original_set(seed,*params):
    old=grouped(seed,*params[:-1])
    new=clock_update.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==CLOCK_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_script_frame_probe as fresh
NEW_ROOTS=set(['0x5682d0'])
def together(seed,*params):
    old=original_set(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
