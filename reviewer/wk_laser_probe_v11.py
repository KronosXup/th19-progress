import sys,json,runpy,hashlib,contextlib
sys.path[:0]=['/judge','/libpy']
from laser_behavior_runtime_v11 import PLANS,TRACES,SAVES
from gate133 import check
for j in range(10):
 with contextlib.redirect_stdout(sys.stderr):runpy.run_path('/judge/laser_case_v11_'+str(j)+'.py')
paths={
'0x523de0':('laser-unified-beam-birth-replay.json','17'),'0x523e50':('laser-unified-beam-birth-replay.json','5'),
'0x415c60':('laser-unified-curve-segment-append-replay.json',None),'0x414d30':('laser-unified-curve-return-replay.json',None),'0x525270':('laser-unified-curve-sections-replay.json',None),'0x523f70':('curve-point-replay.json',None),
'0x401d60':('resource-ctor-static-behavior.json',None),'0x401dc0':('memory-resource-allocate-static-behavior.json',None),'0x401a50':('empty-tuple-static-behavior.json',None)}
for h in ['0x414b00','0x414b70','0x414be0','0x414c50']:paths[h]=('laser-unified-factory-behavior-diagnostic.json','per_root/'+h)
for h in ['0x414d80','0x414e50','0x414f00','0x414fb0','0x401f40']:paths[h]=('allocator-create-and-unwind-replay.json',h)
check(set(paths)==set(PLANS),'complete 18 actual behavior roots')
out={};cases=0;covered=0;aux=0
for h,(p,key) in paths.items():
 rows={};traces={};n=PLANS[h]['procedures'][h]['length']
 for m,l in [('R','original'),('A','ordered/A'),('B','ordered/B')]:
  data=SAVES[p][l]
  if 'factory' in p:check(not data['bad'],'actual factory behavior mismatch')
  for k in key.split('/') if key else []:data=data[k]
  check(not data.get('mismatches',[]),'actual beam behavior mismatch')
  trace=TRACES[m][h];count=data.get('cases',data.get('create_cases'))
  check(count==len(trace),'root invocation count mismatch')
  cov=len({b for v in trace for a,s in v for b in range(a,a+s)});check(0<cov<=n,'actual root trace coverage')
  row={'cases':count,'digest':data.get('digest',data.get('create_digest')),'covered':cov,'trace':hashlib.sha256(repr(trace).encode()).hexdigest()}
  if 'unwind_digest'in data:row.update(unwind_digest=data['unwind_digest'],unwind_cases=data['actual_unwind_funclet_cases'],unwind_normal=data['unwind_normal'],unwind_null=data['unwind_null_guard'],unwind_errors=data['unwind_errors'])
  rows[m]=row;traces[m]=trace
 check(rows['R']==rows['A']==rows['B'] and traces['R']==traces['A']==traces['B'],'actual root state or exact path mismatch')
 out[h]=dict(actual_state_detail=rows,body=n,cases=rows['R']['cases'],failures=0,expected=rows['R']['digest'],hashes={m:v['digest']for m,v in rows.items()},same_observed_blocks=True,instruction_paths={m:v['trace']for m,v in rows.items()},blocks={m:dict(body=n,covered=v['covered'])for m,v in rows.items()},models=PLANS[h]['procedures'][h]['details']['models']);cases+=rows['R']['cases'];covered+=rows['R']['covered'];aux+=rows['R'].get('unwind_cases',0)
print(json.dumps(dict(summary=dict(roots=18,cases=cases,invocations=cases*3,failures=0,covered=covered,actual_unwind_aux_invocations=aux*3),observations=out,differences={})))
