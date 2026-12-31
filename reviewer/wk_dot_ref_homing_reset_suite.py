import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_ex_suite import both as older
from wk_dot_ref_homing_reset_probe import direct as fresh
from bare import check
def run(seed,n0,n1,n2,n3,n4,n5):
 a=older(seed,n0,n1,n2,n3,n4);b=fresh(seed,n5);check(not a['observations'].keys()&b['observations'].keys(),'distinct actual roots')
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],prior=dict(a,observations=None),new=dict(b,observations=None))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*[int(x)for x in sys.argv[2:]])))
