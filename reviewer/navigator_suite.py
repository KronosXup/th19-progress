"""No shared state between the old tests and the new cursor sets."""
import sys
sys.path[:0]=['/judge','/libpy']
import enemy_probe as previous
import query_probe as extra
from bare import *
from collections import Counter
import steer_probe as steer
import traverse_probe as lists
import nav_probe as nav
def run(seed,prior,n,turns,cursors,decisions,large):
    expected=load('plan')['procedures']
    first=previous.test(seed,prior,set(expected)-{hex(a)for a in (*extra.EXTEND,*steer.ROOTS,steer.CALLEE,*lists.ROOTS,*nav.ALL)})
    added=extra.run(seed,n)
    direct=steer.run(seed,turns)
    traversal=lists.run(seed,cursors)
    control=nav.run(seed,decisions,large)
    counts=Counter()
    for q in (first,added,direct,traversal,control):counts.update({k:q['summary'][k]for k in ('cases','roots','invocations','failures')})
    obs=first['observations']|added['observations']|direct['observations']|traversal['observations']|control['observations']
    check(obs.keys()==expected.keys() and counts['roots']==len(obs),'missing address')
    check(obs[hex(extra.REMOVE)]['paths']['tail_repair']and obs[hex(extra.PICK)]['paths']['tie']and obs[hex(extra.FIND)]['paths']['depth_limit'],'incomplete cases')
    return dict(observations=obs,summary=counts,differences=first['differences']|added['differences']|direct['differences']|traversal['differences']|control['differences'],parts=[first['summary'],added['summary'],direct['summary'],traversal['summary'],control['summary']])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
