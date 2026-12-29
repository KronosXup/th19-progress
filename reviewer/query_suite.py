"""No shared state between the old tests and the new cursor sets."""
import sys
sys.path[:0]=['/judge','/libpy']
import enemy_probe as previous
import query_probe as extra
from bare import *
from collections import Counter
def run(seed,prior,n):
    expected=load('plan')['procedures']
    first=previous.test(seed,prior,set(expected)-{hex(a)for a in extra.EXTEND})
    added=extra.run(seed,n)
    counts=Counter()
    for q in (first,added):counts.update({k:q['summary'][k]for k in ('cases','roots','invocations','failures')})
    obs=first['observations']|added['observations']
    check(obs.keys()==expected.keys() and counts['roots']==len(obs),'missing address')
    check(obs[hex(extra.REMOVE)]['paths']['tail_repair']and obs[hex(extra.PICK)]['paths']['tie']and obs[hex(extra.FIND)]['paths']['depth_limit'],'incomplete cases')
    return dict(observations=obs,summary=counts,differences=first['differences']|added['differences'],parts=[first['summary'],added['summary']])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
