"""Replay the preceding tree and allocator cases and an independent series on the actual new linked client."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_owned_prior_tree import test as tree
from wk_owned_prior_parent import test as parent
def run(seed,seed_tree,seed_parent):
    rows={}
    for series,s,t in [('prior',seed_tree,seed_parent),('new',seed,seed)]:
        rows[series]={'tree':tree(s,192),'client':parent(t,64)}
    assert all(not z['differences'] and not z['summary']['failures']for series in rows.values()for z in series.values())
    k=sum(x['summary']['cases'] for group in rows.values() for x in group.values())
    return dict(summary=dict(roots=5,cases=k,invocations=3*k,failures=0),rows=rows,differences={})
if __name__=='__main__':print(json.dumps(run(*sys.argv[1:])))
