"""The two full inherited sets include three shared entries. Preserve all observations and
sum case counts for those entries. Never pay twice for the same original interval."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import bloom_items,bloom_previous,bloom_probe
def run(seed,n,timer,added):
    items=bloom_items.run(seed,n)
    clocks=bloom_previous.combined(seed,timer,n)
    activation=bloom_probe.run(seed,added)
    rows=(items,clocks,activation);keys=[set(d['observations'])for d in rows]
    common=keys[0]&keys[1]
    check(common=={'0x40f920','0x402c30','0x4d5e10'}and not(keys[2]&(keys[0]|keys[1])),'unidentified overlap')
    plan=load('plan')
    check(len(plan['procedures'])==146 and set(plan['procedures'])==set.union(*keys),'incomplete scope')
    obs={};errors={}
    for what,src in zip(['items','clocks','activation'],rows):
        count=src['summary']['cases']
        check(count*3==src['summary']['invocations'] and sum(q['cases']for q in src['observations'].values())==count,'wrong case count')
        for h,r in src['observations'].items():
            if r.get('failures'):errors.setdefault(h,{})[what]=src['differences'][h]
            if h not in obs:obs[h]=r;continue
            check(h in common,'unknown duplicate')
            first=obs[h]
            obs[h]=dict(cases=first['cases']+r['cases'],failures=first.get('failures',0)+r.get('failures',0),
                        same_observed_blocks=first['same_observed_blocks'] and r['same_observed_blocks'],
                        models=first.get('models',[])+r.get('models',[]),sources={'items':first,'clocks':r})
    summary=dict(roots=len(obs),cases=sum(p['summary']['cases']for p in rows),invocations=sum(p['summary']['invocations']for p in rows),
                 failures=sum(s.get('failures',0)for s in obs.values()))
    return dict(summary=summary,observations=obs,differences=errors,families=[{k:v for k,v in p.items()if k not in ('observations','differences')}for p in rows])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
