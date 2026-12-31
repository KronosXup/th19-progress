"""Native player circle and damage; count each actual direct test, and compare the exact nested events."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_dot_player_contact_fixture as fx
from collections import Counter
GOALS=(fx.SHIELD,fx.DAMAGE,fx.CIRCLE)
LENS={fx.SHIELD:319,fx.DAMAGE:354,fx.CIRCLE:421}
def run_goal(seed,n,h,control=False):
    oldstart=fx.start;oldrun=fx.run;world=[];actual={m:Counter()for m in 'RAB'}
    def opening():
        p,cs=oldstart();world.append(cs);return p,cs
    def recording(c,a,q):
        z=oldrun(c,a,q);seq=[int(e[0],16)for e in z[3]]
        counts=actual[c.mode]
        for key,t in [('guard',fx.SHIELD),('damage',fx.DAMAGE),('turn',fx.ANGLE),('erase',fx.ERASE),('shots',fx.REMOVE)]:counts[key]+=seq.count(t)
        if a==fx.CIRCLE:counts['code-'+str(z[2])]+=1
        return z
    fx.start=opening;fx.run=recording
    try:d=fx.analyze(seed,n,h)
    finally:fx.start=oldstart;fx.run=oldrun
    check(len(world)==1,'actual three images')
    counted={m:c.calls for m,c in world[0].items()};check(set(counted.values())=={n},'actual native direct calls')
    if not control:check(all(dict(v)==d['counts']for v in actual.values()),'actual nested event counts independently')
    blocks={m:dict(body=v[hex(h)]['body'],covered=v[hex(h)]['covered'],blocks=v[hex(h)]['hits'])for m,v in d['blocks'].items()}
    bad={}
    for fault,nread in d['wrong'].items():
        mode=fault[0];kind=fault[1:];z=bad.setdefault(mode,dict(failures=0,kinds={},first={}));z['failures']+=nread;z['kinds'][kind]=nread;z['first'][kind]=d['first'][fault]
    return dict(cases=n,measured_calls=counted,hashes=d['states'],expected=d['states']['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=d['counts'],actual_events={m:dict(v)for m,v in actual.items()},failures=len(bad),models=['actual native player objects, initialized animation resources and scene list traversal including nested shield and damage; explicit bounded allocator and uncontended OS locks'],nested_bodies=d['blocks']),bad
def direct(seed,n,control=False,selection=None):
    plan=load('plan');goals=set(plan['procedures']);obs={};bad={}
    for h in GOALS:
        if (selection is None and hex(h)not in goals)or(selection is not None and h not in selection):continue
        q,d=run_goal(seed,n,h,control);obs[hex(h)]=q
        if d:bad[hex(h)]=d
    return dict(summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(sum(v['measured_calls'].values())for v in obs.values()),failures=len(bad)),observations=obs,differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
