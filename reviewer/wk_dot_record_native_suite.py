"""Actual original historical roots and new synthetic-record observation in the same pair."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_record_native_history import suite
from wk_dot_record_native_probe import direct
def together(seed,*params):
 old=suite(seed,*params[:-1]);fresh=direct(seed,int(params[-1]));q=load('plan')
 check(not old['differences']and not fresh['differences']and old['summary']['roots']==39,'actual complete historical drivers, no new failure')
 roots=set(q['procedures']);obs={h:v for h,v in old['observations'].items()if h in roots}|fresh['observations']
 check(set(obs)==roots and len(roots)==26,'actual all 26 verified roots, 14 uncredited old behavior retained separately')
 n=sum(o['cases']for o in obs.values());total=dict(roots=len(obs),cases=n,failures=0,invocations=3*n)
 return dict(summary=total,observations=obs,differences={},historical_all_39=old,new_observation=fresh['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
