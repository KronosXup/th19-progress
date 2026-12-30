"""All twelve historical charge functions, the established angle and Orin point checks, and both updates."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_charge_fields_prior as prior
import wk_charge_fields_probe as updates
import wk_aura_seven_probe as query

def together(seed,charge_n,beam_n,point_n,moving_n):
    first=prior.previous(seed,charge_n,beam_n,point_n)
    active=updates.direct(seed,moving_n)
    # Re-observe the whole oriented rectangle entry on new machines before any client has run.
    key=hex(query.BOX)
    old=first['observations'][key]
    first['observations'][key]=query.observe_box(seed,charge_n,old)
    a=first['observations'];b=active['observations']
    check(len(a)==15 and len(b)==2 and not a.keys()&b.keys() and a.keys()|b.keys()==load('plan')['procedures'].keys(),'unaccounted roots')
    counts={k:first['summary'][k]+active['summary'][k]for k in ('roots','cases','invocations','failures')}
    return dict(observations=a|b,summary=counts,differences=first['differences']|active['differences'],
        previous=first['summary'],added=active['summary'],prior_box=old,additional_box_calls=charge_n*3)
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
