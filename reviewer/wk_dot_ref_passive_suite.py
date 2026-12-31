import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_cards_suite import both as older
from wk_dot_ref_passive_probe import direct as fresh
from bare import check
import json
def run(seed,n0,n1,n2):
 a=older(seed,n0,n1);b=fresh(seed,n2);check(not a['observations'].keys()&b['observations'].keys(),'distinct actual roots')
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],prior=dict(a,observations=None),new=dict(b,observations=None))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*[int(v)for v in sys.argv[2:]])))
