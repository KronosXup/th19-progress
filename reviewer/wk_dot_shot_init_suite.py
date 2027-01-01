"""The unchanged previous ten-root driver plus five actual original initializer entries."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_shot_init_history import suite
from wk_dot_shot_init_direct import direct
def together(seed,*params):
 old=suite(seed,*params[:-1]);new=direct(seed,int(params[-1]));q=load('plan')
 check(not set(old['observations'])&set(new['observations']) and set(old['observations'])|set(new['observations'])==set(q['procedures']),'actual complete fifteen root coverage')
 summary={k:old['summary'][k]+new['summary'][k]for k in ('roots','cases','invocations','failures')}
 return dict(summary=summary,observations=old['observations']|new['observations'],differences=old['differences']|new['differences'],retirement_calls=old['retirement_calls'],prior_direct=old['summary'],new_direct=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
