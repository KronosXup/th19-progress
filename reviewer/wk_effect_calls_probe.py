"""Run the explicit-layer animation adapter, real allocation and script update.
Only thread identity and locks use spawn_check's existing OS model."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_deck_queue_probe import *

CUSTOM=0x40a490
SERVICES_USED=['OS thread and lock']

def direct(seed,n):
    plan,cpu=start()
    for c in cpu.values():
        prepare(c,CUSTOM)
    h=hex(CUSTOM)
    actual={m:hashlib.sha256()for m in cpu}
    diffs={};paths=Counter()
    for j in range(n):
        state,gl,kw,ret,info=seed_state(seed,j,CREATE)
        out,file,idx,point,angle,layer,opts,pointer=kw['args']
        info['opts']=0
        params=dict(kw,addr=CUSTOM,args=(out,file,idx,point,angle,layer,pointer))
        for m,c in cpu.items():
            start_frame(c,state,gl)
            c.created.clear()
            value=perform(c,params,ret)
            if m=='R':
                expect(state,info,value,ret)
                check(c.created==[(ORIGIN,idx,point,angle,layer&MASK,0,pointer)],'changed creation request')
                if not pointer:
                    check(get(value[0][3],DIRECT-ORIGIN)==get(state[3],DIRECT-ORIGIN),'implicit return write')
                paths['point' if point else 'origin']+=1
                paths['direct' if pointer else 'handle_only']+=1
                paths['default_layer' if layer<0 else 'screen_layer' if layer<24 else 'other_layer']+=1
                paths['epoch_wrap']+=int((info['generation']&65535)==65535)
                paths['used_stream']+=int(bool(c.draws))
                paths.update(p[0]for p in value[1])
            trace=trace_hash(value)+repr(c.created).encode()
            if m=='R':expected=trace
            actual[m].update(trace)
            if trace!=expected:
                d=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(expected,trace)))
                d['n']+=1
    blocks={m:c.seen(CUSTOM,c.n)for m,c in cpu.items()}
    failures=sum(d['n']for d in diffs.get(h,{}).values())
    hashes={m:u.hexdigest()for m,u in actual.items()}
    obs=dict(cases=n,failures=failures,blocks=blocks,paths=paths,models=SERVICES_USED,
             expected=hashes['R'],hashes=hashes,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=failures),
                differences=diffs,observations={h:obs})

if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
