"""Real prior fifteen-root direct suite plus independently observed new upward curve."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_curve_history import suite
from wk_dot_curve_direct import direct
def together(seed,*args):
 old=suite(seed,*args[:-1]);fresh=direct(seed,int(args[-1]));q=load('plan')
 check(not set(old['observations'])&set(fresh['observations'])and set(old['observations'])|set(fresh['observations'])==set(q['procedures']),'actual complete sixteen roots')
 counts={k:old['summary'][k]+fresh['summary'][k]for k in ('roots','cases','invocations','failures')}
 return dict(summary=counts,observations=old['observations']|fresh['observations'],differences=old['differences']|fresh['differences'],historical_all15=old,new_direct=fresh['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
