import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_ribbon_views_probe import direct as old_direct
from wk_dot_long_ribbon_probe import direct
if __name__=='__main__':
 seed=sys.argv[1];a=old_direct(seed,int(sys.argv[2]));b=direct(seed,int(sys.argv[3]));assert not set(a['observations'])&set(b['observations'])
 print(json.dumps(dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],prior=a['summary'])))
