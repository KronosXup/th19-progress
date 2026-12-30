"""Observe the two original HUD histories and real preparation in one process."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import spin_probe as spin
import finder_probe as panel
def direct(seed,n,extra):
    x=spin.run(seed,n)
    y=panel.run(seed,n,extra)
    obs={};bad=dict(x['differences'])
    if y['differences']:bad['0x50fe60']=y['differences']
    for h in ('0x404ae0','0x4c8780','0x4ca2e0','0x50fe60'):
        view=h=='0x50fe60'
        t=y if view else x['observations'][h]
        z=t['blocks']if view else x['coverage'][h]
        hashes=t['hashes']
        obs[h]=dict(cases=n,blocks=z,models=['finite transforms and trigonometric library boundary']if view else x['models'],
                     failures=len(bad.get(h,{})),hashes=hashes,expected=hashes['R'],paths=t['paths'],
                     same_observed_blocks=z['R']==z['A']==z['B'])
    # Extra real caller cases are included in the execution counts but are not scored as new roots.
    summary=dict(roots=4,cases=x['summary']['cases']+y['summary']['cases'],failures=x['summary']['failures']+y['summary']['failures'],
                 invocations=x['summary']['invocations']+y['summary']['invocations'])
    return dict(summary=summary,differences=bad,observations=obs,details=dict(preparation=x,overlay=y))

def supplement(seed,n,e):
    result=direct(seed,n,e)
    x=result['details']['preparation'];y=result['details']['overlay']
    import hashlib
    hashes={}
    for m in 'RAB':
        streams=[(h,v['hashes'][m],v['writes'][m])for h,v in sorted(x['observations'].items())]
        streams += [('member',y['hashes'][m]),('draw',y['extended_hashes'][m])]
        hashes[m]=hashlib.sha256(json.dumps(streams,separators=(',',':')).encode()).hexdigest()
    return dict(result,hashes=hashes,expected=hashes['R'],credit=0)
if __name__=='__main__':print(json.dumps(supplement(sys.argv[1],*map(int,sys.argv[2:]))))
