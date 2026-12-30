"""Run the previous 28 roots through their original independent drivers.
The three new CPU methods are exercised by their own callers and fixtures.
"""
import sys
sys.path[:0]=['/judge','/libpy']
import navigator_suite as old
from bare import *
from collections import Counter
NEW={'0x4f8f60','0x4f9530','0x4fa3e0'}
def run(seed,prior,n,turns,cursors,decisions,large):
    expected=set(load('plan')['procedures'])-NEW
    check(len(expected)==28,'unexpected roster')
    other={hex(a)for a in (*old.extra.EXTEND,*old.steer.ROOTS,old.steer.CALLEE,*old.lists.ROOTS,*old.nav.ALL)}
    parts=(old.previous.test(seed,prior,expected-other),old.extra.run(seed,n),old.steer.run(seed,turns),
           old.lists.run(seed,cursors),old.nav.run(seed,decisions,large))
    counts=Counter();obs={};errors={}
    for q in parts:
        counts.update({k:q['summary'][k]for k in ('cases','roots','invocations','failures')})
        obs.update(q['observations']);errors.update(q['differences'])
    check(obs.keys()==expected and counts['roots']==len(obs),'missing address')
    check(obs[hex(old.extra.REMOVE)]['paths']['tail_repair']and obs[hex(old.extra.PICK)]['paths']['tie']and obs[hex(old.extra.FIND)]['paths']['depth_limit'],'incomplete cases')
    return dict(observations=obs,summary=counts,differences=errors,parts=[q['summary']for q in parts])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
