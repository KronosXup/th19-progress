"""Actual true two default contact virtual slots and previous one true Zanmu receiver."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_default_late_history import run as old_run
from wk_dot_default_late_probe import run as defaults
def together(seed,n):
 old=old_run(seed,'wk_dot_late_role_slots');new=defaults(seed,n);q=load('plan')
 observations=old['observations']|new['observations'];check(set(observations)==set(q['procedures'])and not old['observations'].keys()&new['observations'].keys(),'actual three real native slots')
 return dict(summary={k:old['summary'][k]+new['summary'][k]for k in ('roots','cases','invocations','failures')},observations=observations,differences=old['differences']|new['differences'],historical_old=old,defaults=new['summary'],tables=new['tables'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],int(sys.argv[2]))))
