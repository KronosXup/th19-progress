"""Run all prior calls first. Count both explicit error transfers, without exception unwinding."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_live_launch_suite import through_launch
from wk_shot_reclaim_errors import run as errors
def merge(free,error):
    check(not free['failures']and not error['summary']['failures']and not error['differences'],'retire outcomes')
    check(free['same_instruction_report']and free['same_observed_blocks']and free['ranges']['R']['unexecuted_throw']==[264,288],'retire extent')
    blocks={};hashes={}
    for m in 'RAB':
        normal=free['blocks'][m];fault=error['blocks'][m]
        check(normal['body']==fault['body']==288 and normal['covered']==264,'retire branches')
        rows=sorted(set(map(tuple,normal['blocks']+fault['blocks'])))
        check({j for i,n in rows for j in range(i,i+n)}==set(range(288)),'unobserved branch')
        blocks[m]=dict(blocks=rows,covered=288,body=288)
        hashes[m]=hashlib.sha256(bytes.fromhex(free['hashes'][m]+error['hashes'][m])).hexdigest()
    digest=hashlib.sha256(bytes.fromhex(free['expected']+error['expected'])).hexdigest()
    check(set(hashes.values())=={digest}and blocks['A']==blocks['B']==blocks['R'],'release blocks')
    return dict(cases=free['cases']+error['summary']['cases'],failures=0,blocks=blocks,same_observed_blocks=True,
      hashes=hashes,expected=digest,paths=free['paths']|error['paths'],normal=free['ranges'],models=[
      'Normal and failure transfer up to the C++ exception entry. OS thread queries, mutex and free endpoints are modeled. Lock implementation writes are verified separately. No unwinding or concurrent workers.'])
def run(seed,*params):
    prior=through_launch(seed,*params[:-1]);error=errors(seed,params[-1])
    h='0x54f020';obs=dict(prior['observations']);obs[h]=merge(obs[h],error)
    total=dict(prior['summary'])
    for k in ('cases','invocations','failures'):total[k]+=error['summary'][k]
    check(obs.keys()==load('plan')['procedures'].keys()and total['roots']==len(obs)and sum(t['cases']for t in obs.values())==total['cases'],'entry union')
    return dict(prior=prior,errors=error,summary=total,observations=obs,differences=prior['differences']|error['differences'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
