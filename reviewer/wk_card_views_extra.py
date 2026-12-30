"""All three card refresh, selection and creation entries, one source snapshot."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_card_views_probe
import wk_card_views_strip
def direct(seed,n):
    view=wk_card_views_probe.direct(seed,n);strip=wk_card_views_strip.direct(seed,n)
    observed=view['observations']|strip['observations']
    check(set(observed)=={'0x4dd130','0x4dd460','0x4dcf60'},'card refresh scope')
    return dict(summary={k:v+strip['summary'][k]for k,v in view['summary'].items()},
                differences=view['differences']|strip['differences'],observations=observed)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
