import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_native_card_base_probe import *
import wk_dot_ref_cards_probe as fresh
def both(seed,n,more):
 a=report(seed,n);b=fresh.direct(seed,more);check(not a['observations'].keys()&b['observations'].keys(),'distinct actual roots')
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],prior=dict(a,observations=None),new=dict(b,observations=None))
if __name__=='__main__':print(json.dumps(both(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
