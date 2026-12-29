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
    check(len(plan['procedures'])==204 and set(['0x401f20', '0x402bf0', '0x402c00', '0x402c10', '0x402c20', '0x402c30', '0x402dd0', '0x403000', '0x403250', '0x403410', '0x4037e0', '0x403b40', '0x403b70', '0x403c80', '0x403d00', '0x403d90', '0x403f70', '0x403fa0', '0x404230', '0x404320', '0x404990', '0x4049a0', '0x4049c0', '0x404ae0', '0x404cf0', '0x405530', '0x405560', '0x40a770', '0x40b7e0', '0x40b810', '0x40b840', '0x40e5d0', '0x40ec10', '0x40ecf0', '0x40f840', '0x40f860', '0x40f870', '0x40f880', '0x40f900', '0x40f920', '0x40f990', '0x40f9b0', '0x40f9d0', '0x413ab0', '0x414760', '0x415d20', '0x416830', '0x416bd0', '0x416ca0', '0x416d50', '0x416e80', '0x417090', '0x4174f0', '0x417650', '0x417710', '0x4177d0', '0x417840', '0x417980', '0x417b10', '0x4184a0', '0x418600', '0x419360', '0x4194d0', '0x41aa90', '0x41b920', '0x41ba80', '0x41d620', '0x41ecd0', '0x420300', '0x424490', '0x426ff0', '0x428d00', '0x42a8b0', '0x430050', '0x431620', '0x431b60', '0x4bc9a0', '0x4bd4b0', '0x4c1400', '0x4c14c0', '0x4c1600', '0x4c1760', '0x4c1b10', '0x4c1c20', '0x4cac70', '0x4caca0', '0x4cb1e0', '0x4cb260', '0x4cb280', '0x4cb500', '0x4cb7a0', '0x4cb830', '0x4cb960', '0x4cbd70', '0x4cbe00', '0x4cbea0', '0x4cbf30', '0x4cc980', '0x4cca30', '0x4ccaf0', '0x4ccc10', '0x4cccc0', '0x4ccd60', '0x4cce00', '0x4cd7b0', '0x4d0770', '0x4d09b0', '0x4d0b30', '0x4d5e10', '0x4d7440', '0x4d74a0', '0x4d9880', '0x4da890', '0x4da930', '0x4daaf0', '0x4dafd0', '0x4dbe90', '0x4dc010', '0x4dc510', '0x4edaf0', '0x505da0', '0x50c6d0', '0x50f1d0', '0x51c600', '0x51ce00', '0x5208e0', '0x520960', '0x520a60', '0x520ad0', '0x520b00', '0x521b70', '0x521c60', '0x528f90', '0x529070', '0x52b490', '0x52dff0', '0x53b110', '0x53c140', '0x53d660', '0x53e480', '0x53e850', '0x541840', '0x545a90', '0x549fb0', '0x54f2c0', '0x54f300'])==set.union(*keys) and set.union(*keys)<=set(plan['procedures']),'incomplete scope')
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
