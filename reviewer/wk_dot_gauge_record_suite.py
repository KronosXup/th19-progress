"""Observe every historical function, keep old rejected functions uncredited, add real queue append."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
from wk_dot_gauge_record_history import main
from wk_dot_gauge_record_direct import run as new
def run(seed,*params):
 p=load('plan');prior=main(seed,*params[:-1]);check(len(prior['observations'])==153 and not prior['differences']and prior['summary']['failures']==0,'actual full prior group behavior')
 extra=new(seed,int(params[-1]));obs={h:x for h,x in prior['observations'].items()if h in p['procedures']}|extra['observations'];check(set(obs)==set(p['procedures'])and not extra['differences'],'actual complete formal procedures and retained unscored old functions')
 n=sum(x['cases']for x in obs.values());return dict(summary=dict(roots=len(obs),cases=n,invocations=3*n,failures=0),observations=obs,differences={},historical_full=prior,retained_uncredited={h:x for h,x in prior['observations'].items()if h not in p['procedures']})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
