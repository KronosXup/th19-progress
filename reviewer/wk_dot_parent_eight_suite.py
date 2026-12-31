"""Eight unique parent roots; shared Saki/PL14 original slot counted once.
The actual four separate native tables, original identities and old scoped complete helpers
are verified by the independent static review. Runtime uses genuine CPU data/queues.
"""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import load,check
import wk_dot_parent_pl16_targets as targets,wk_dot_parent_pl16_retire as retire,wk_dot_parent_pl16_factory as pf,wk_dot_parent_suika_phase as suika,wk_dot_parent_suika_factory as sf,wk_dot_parent_saki_gauge as saki,wk_dot_parent_pl14_gauge as pl14,wk_dot_parent_pl14_wave as wave
def blocks(indices,size):
 idx=sorted(set(indices));ranges=[]
 for k in idx:
  if ranges and ranges[-1][0]+ranges[-1][1]==k:ranges[-1][1]+=1
  else:ranges.append([k,1])
 return dict(blocks=ranges,covered=len(idx),body=size)
def obs(plan,h,cases,paths,values,offsets):
 row=plan['procedures'][h];hs={m:hashlib.sha256(repr(values[m]).encode()).hexdigest()for m in 'RAB'};bs={m:blocks(offsets[m],row['length'])for m in 'RAB'}
 check(set(hs.values())=={hs['R']}and bs['R']==bs['A']==bs['B']and bs['R']['covered']==row['length'],'actual complete equal behavioral root '+h)
 return dict(cases=cases,failures=0,models=row['details']['models'],paths=paths,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=True)
def run(seed):
 plan=load('plan');res={};t=targets.evaluate(seed);r=retire.evaluate(seed);s=suika.evaluate(seed);g=saki.evaluate(seed);p=pl14.evaluate(seed);w=wave.evaluate(seed);factories=[pf.evaluate(seed),sf.evaluate(seed)]
 a=t['modes']
 for h,j in [('0x423ef0',0),('0x423ee0',1)]:
  res[h]=obs(plan,h,t['cases'],a['R']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['offsets'][j]for m in 'RAB'})
 h='0x41a140';a=r['states'];res[h]=obs(plan,h,r['scenarios'],a['R']['roles']['PL16']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['roles']['PL16']['offsets']for m in 'RAB'})
 for h in ('0x426a40','0x426b00'):
  res[h]=obs(plan,h,2*s['cases'],s['counts'],s['digest'],s['coverage'][h])
 h='0x423e40';a=g['modes'];res[h]=obs(plan,h,a['R']['cases'],a['R']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['offsets'][0]for m in 'RAB'})
 h='0x423f80';b=p['modes'];res[h]=obs(plan,h,a['R']['cases']+b['R']['cases'],{'saki':a['R']['counts'],'pl14':b['R']['counts']},{m:(a[m]['sha256'],b[m]['sha256'])for m in 'RAB'},{m:a[m]['offsets'][1]+b[m]['offsets'][1]for m in 'RAB'})
 h='0x428730';a=w['results'];res[h]=obs(plan,h,w['cases'],a['R']['counts'],{m:a[m]['sha256']for m in 'RAB'},{m:a[m]['offsets']for m in 'RAB'})
 n=sum(x['cases']for x in res.values());total=t['root_calls']+r['executions']+s['calls']+g['root_calls']+p['root_calls']+w['executions'] -3*b['R']['cases'];check(3*n==total,'actual eight-root counts excluding the old PL14 initialization slot')
 check(all(f['modes']['R']==f['modes']['A']==f['modes']['B']for f in factories),'actual separate concrete role factories')
 check(all(b[m]['full_body_coverage'][0]==152 and b[m]['full_body_coverage'][1]==118 for m in 'RAB'),'actual old PL14 initialization and shared cast fully executed')
 return dict(summary=dict(roots=len(res),cases=n,invocations=total,failures=0),observations=res,differences={},pl16_targets=t,pl16_retirement=r,suika=s,saki_gauge=g,pl14_gauge=p,pl14_wave=w,old_pl14_initializer_invocations=3*b['R']['cases'],factories=factories)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
