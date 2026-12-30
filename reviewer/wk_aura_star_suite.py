"""Retain every old observation and independently remeasure the star containment path."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_aura_fields_probe as fields
import wk_aura_fields_history as previous
import wk_aura_star_first as star
def run(seed,*params):
    old=previous.together(seed,*params[:-1]);extra=fields.direct(seed,params[-1])
    a=old['observations'];b=extra['observations']
    check(b.keys()==set(previous.ADDITIONS)and not a.keys()&b.keys() and a.keys()|b.keys()==load('plan')['procedures'].keys(),'incomplete role tests')
    key=hex(star.poly.STAR_TEST)
    measured=star.first(seed,params[1]);star.recheck(a[key],measured)
    totals={k:old['summary'][k]+extra['summary'][k]for k in ('roots','cases','invocations','failures')}
    return dict(summary=totals,observations=a|b|{key:measured},differences=old['differences']|extra['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=extra['summary'],
                prior_star=a[key],additional_star_calls=3*params[1])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
