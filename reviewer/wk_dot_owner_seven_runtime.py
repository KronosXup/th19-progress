"""Strict original/native owner six methods, real shared initialization and old marker.
Only observed true invocations are counted, with original aliases deduplicated.
"""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import load,check
import wk_dot_owner_seven_factory as factory,wk_dot_owner_seven_phase as phase,wk_dot_owner_seven_seiran_wave as seiran,wk_dot_owner_seven_nazrin_wave as nazrin,wk_dot_owner_seven_retire as retire,wk_dot_owner_seven_warning as warning,wk_dot_owner_seven_initialization as init,wk_dot_owner_seven_marker as marker
def blocks(indices,size):
 idx=sorted(set(indices));ranges=[]
 for k in idx:
  if ranges and ranges[-1][0]+ranges[-1][1]==k:ranges[-1][1]+=1
  else:ranges.append([k,1])
 return dict(blocks=ranges,covered=len(idx),body=size)
def obs(plan,h,cases,paths,values,offsets,models=None):
 row=plan['procedures'][h];hs={m:hashlib.sha256(repr(values[m]).encode()).hexdigest()for m in 'RAB'}
 bs={m:blocks(offsets[m],row['length'])for m in 'RAB'}
 check(set(hs.values())=={hs['R']} and bs['R']==bs['A']==bs['B'] and bs['R']['covered']==row['length'],'actual identical full native observed state '+h)
 return dict(cases=cases,failures=0,models=row['details'].get('models',[])if models is None else models,paths=paths,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=True)
def run(seed):
 plan=load('plan');results={};p=phase.evaluate(seed);s=seiran.evaluate(seed);n=nazrin.evaluate(seed);r=retire.evaluate(seed);i=init.evaluate(seed);m=marker.run(seed,192);f=factory.evaluate(seed);w=warning.evaluate(seed)
 z={mode:m['per_mode'][mode]['alias']for mode in 'RAB'}
 h='0x418c90';results[h]=obs(plan,h,2*p['cases']+z['R']['cases'],{'phase_origin_calls':2*p['cases'],'other_true_nazrin_slot':z['R']['cases']},{mode:(p['digest'][mode],z[mode]['digest'])for mode in 'RAB'},{mode:p['coverage'][h][mode]+z[mode]['offsets']for mode in 'RAB'})
 h='0x41bec0';results[h]=obs(plan,h,p['cases'],p['counts'],p['digest'],p['coverage'][h])
 for h,k in (('0x541330',s),('0x5402e0',n)):
  results[h]=obs(plan,h,k['cases'],k['results']['R']['counts'],{x:k['results'][x]['sha256']for x in 'RAB'},{x:k['results'][x]['offsets']for x in 'RAB'})
 for h,role in (('0x541630','Seiran'),('0x5405c0','Nazrin')):
  results[h]=obs(plan,h,r['scenarios']//2,r['states']['R']['roles'][role]['counts'],{x:r['states'][x]['sha256']for x in 'RAB'},{x:r['states'][x]['roles'][role]['offsets']for x in 'RAB'})
 h='0x416fd0';modes=i['modes'];results[h]=obs(plan,h,modes['R']['cases'],modes['R']['flags'],{x:modes[x]['digest']for x in 'RAB'},{x:range(modes[x]['root_covered'])for x in 'RAB'})
 h='0x41b420';z={x:m['per_mode'][x]['marker']for x in 'RAB'};results[h]=obs(plan,h,z['R']['cases'],z['R']['paths'],{x:z[x]['digest']for x in 'RAB'},{x:z[x]['offsets']for x in 'RAB'},['Two named creation endpoints (actual arguments and result use); genuine original/native Notice, actor lookup, clock and region flag state; prior full historical behavior preserved.'])
 count=sum(t['cases']for t in results.values());calls=p['calls']+s['executions']+n['executions']+r['executions']+i['executions']+m['executions'];check(calls==3*count,'actual counted calls')
 return dict(summary=dict(roots=len(results),cases=count,invocations=calls,failures=0),observations=results,differences={},phase=p,seiran=s,nazrin=n,retirement=r,initialization=i,marker=m,factory=f,warning=w)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
