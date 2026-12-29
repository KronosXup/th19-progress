"""Union of the prior 164 roots with the ten method-table starts."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import compass_parent,compass_probe
def run(seed,n,timer,activate,transfer,inline,directions):
    old=compass_parent.run(seed,n,timer,activate,transfer,inline)
    new=compass_probe.run(seed,directions)
    check(not(set(old['observations'])&set(new['observations'])),'duplicate case')
    combined=old['observations']|new['observations']
    check(len(combined)==174 and set(combined)==set(load('plan')['procedures']),'incomplete coverage')
    stats={key:old['summary'][key]+new['summary'][key]for key in ('roots','cases','invocations','failures')}
    check(stats['invocations']==stats['cases']*3 and sum(v['cases']for v in combined.values())==stats['cases'],'wrong measurements')
    return dict(summary=stats,observations=combined,differences=old['differences']|new['differences'],
                groups=old['groups']+[dict(summary=new['summary'],system=new['system'])])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
