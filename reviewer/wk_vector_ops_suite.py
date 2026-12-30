"""No shared state between the old tests and the new cursor sets."""
import sys
sys.path[:0]=['/judge','/libpy']
import enemy_probe as previous
import query_probe as extra
from bare import *
from collections import Counter
import steer_probe as steer
import wk_vectors_probe as leaf
def run(seed,prior,n,turns,vectors):
    expected={h:r for h,r in load('plan')['procedures'].items() if h not in NEW_ROOTS}
    first=previous.test(seed,prior,set(expected)-{hex(a)for a in (*extra.EXTEND,*steer.ROOTS,steer.CALLEE,*leaf.ROOTS)})
    added=extra.run(seed,n)
    direct=steer.run(seed,turns)
    two=leaf.test(seed,vectors)
    counts=Counter()
    for q in (first,added,direct,two):counts.update({k:q['summary'][k]for k in ('cases','roots','invocations','failures')})
    obs=first['observations']|added['observations']|direct['observations']
    check(len(obs)==17 and not obs.keys()&two['observations'].keys(),'parent scope')
    obs.update(two['observations'])
    check(obs.keys()==expected.keys() and counts['roots']==len(obs),'missing address')
    check(obs[hex(extra.REMOVE)]['paths']['tail_repair']and obs[hex(extra.PICK)]['paths']['tie']and obs[hex(extra.FIND)]['paths']['depth_limit'],'incomplete cases')
    return dict(observations=obs,summary=counts,differences=first['differences']|added['differences']|direct['differences']|two['differences'],parts=[first['summary'],added['summary'],direct['summary'],two['summary']])

import wk_vector_ops_probe as fresh
NEW_ROOTS=set(['0x407350', '0x411260', '0x413df0'])
def together(seed,*params):
    old=run(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
