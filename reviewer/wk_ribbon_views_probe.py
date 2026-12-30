"""Measure each native strip method, its numerical rendering traffic and the combined update/draw windows."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import render_strip_model as render
from collections import Counter
def direct(seed,n):
    p,cpus=start()
    for c in cpus.values():render.set_up(c,p)
    obs={};bad={}
    for a in (render.TRAIL,render.DRAW):
        h=hex(a);hashes={k:hashlib.sha256()for k in cpus};writes={k:hashlib.sha256()for k in cpus};paths=Counter()
        for c in cpus.values():c.blocks.clear()
        for j in range(n):
            t=render.fixture(seed,j)
            for m,c in cpus.items():
                result=render.act(c,t,j,a)
                hashes[m].update(repr(result).encode());writes[m].update(repr(result[2]).encode())
                if m=='R':
                    reference=result
                    for event in result[1]:
                        if event[0]=='D3DX':paths[render.NAMES[event[1]]]+=1
                        elif event[0]=='device' and event[1]==83 and event[2][1]==5:paths['submitted']+=1
                    for event in result[3]:paths[hex(event[0])]+=1
                elif result!=reference:
                    reason=next(i for i,x in enumerate(result)if x!=reference[i])
                    record=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=j,part=('state','calls','writes','entries')[reason]))
                    record['n']+=1
        blocks={}
        for m,c in cpus.items():
            start0=c.addr[a];size=p['procedures'][h]['length']if m=='R'else c.img.procs[start0][0][1]
            edges=sorted((pc-start0,width)for pc,width in c.blocks if start0<=pc<start0+size)
            row={i for off,width in edges for i in range(off,off+width)}
            check(all(0<=i<size for i in row),'edge beyond body')
            blocks[m]=dict(body=size,blocks=edges,covered=len(row))
        digest={m:v.hexdigest()for m,v in hashes.items()}
        obs[h]=dict(cases=n,failures=sum(t['n']for t in bad.get(h,{}).values()),models=p['procedures'][h]['details']['models'],
                paths=paths,blocks=blocks,hashes=digest,expected=digest['R'],writes={m:v.hexdigest()for m,v in writes.items()},
                same_observed_blocks=blocks['A']==blocks['B']==blocks['R'])
    check(sum(c.calls for c in cpus.values())==6*n,'missing method')
    return dict(observations=obs,differences=bad,summary=dict(roots=2,cases=2*n,invocations=6*n,failures=sum(t['failures']for t in obs.values())))
def histories(seed,n):
    z=render.run(seed,n)
    check(not z['differences'] and not z['summary']['failures']and len(set(z['hashes'].values()))==1,'rendered record mismatch')
    return dict(z,summary=dict(z['summary'],roots=2,windows=z['counts']['rollback']),expected=z['hashes']['R'],
         uncredited=['0x4c6480'],history=dict(rewound=z['counts']['rollback']),additional_credit=0)
if __name__=='__main__':print(json.dumps((histories if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
