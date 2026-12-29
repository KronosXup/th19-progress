"""Re-run the earlier effects and exercise every declared attack member, including misses."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import relay_parent,deployment_probe
def run(seed,n,timer,activate,transfer,inline,directions,attack):
    old=relay_parent.run(seed,n,timer,activate,transfer,inline,directions)
    new=deployment_probe.run(seed,attack)
    check(not(set(old['observations'])&set(new['observations'])),'duplicate samples')
    combined=old['observations']|new['observations']
    check(len(combined)==204 and set(combined)==set(load('plan')['procedures']),'incomplete coverage')
    stats={key:old['summary'][key]+new['summary'][key]for key in ('roots','cases','invocations','failures')}
    check(stats['invocations']==stats['cases']*3 and sum(v['cases']for v in combined.values())==stats['cases'],'wrong measurements')
    return dict(summary=stats,observations=combined,differences=old['differences']|new['differences'],
          groups=old['groups']+[dict(summary=new['summary'],system=new['system'])])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
