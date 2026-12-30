"""Preserve the prior roots and re-observe both star containment and the shared box test from entry."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_aura_fields_probe as geometry
import wk_aura_seven_history as prior
import wk_aura_star_first as star
import wk_aura_seven_probe as query
def run(seed,*params):
    old=prior.together(seed,*params[:5]);fields=geometry.direct(seed,params[5]);fresh=query.measured(seed,params[6])
    a,b,c=[r['observations']for r in (old,fields,fresh)]
    check(not b.keys()&c.keys()and b.keys()|c.keys()==set(prior.ADDITIONS) and not a.keys()&(b.keys()|c.keys())
          and a.keys()|b.keys()|c.keys()==load('plan')['procedures'].keys(),'missing geometry roots')
    key=hex(star.poly.STAR_TEST);box=hex(query.BOX)
    first=star.first(seed,params[1]);star.recheck(a[key],first)
    full=query.observe_box(seed,params[0],a[box])
    counts={k:sum(p['summary'][k]for p in (old,fields,fresh))for k in ('roots','cases','invocations','failures')}
    return dict(summary=counts,observations=a|b|c|{key:first,box:full},differences=old['differences']|fields['differences']|fresh['differences'],
                prior={k:v for k,v in old.items()if k not in ('observations','differences')},added=fields['summary'],new_role=fresh['summary'],
                prior_star=a[key],additional_star_calls=3*params[1],prior_box=a[box],additional_box_calls=3*params[0])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
