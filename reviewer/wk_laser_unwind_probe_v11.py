import sys,json,runpy,contextlib
sys.path[:0]=['/judge','/libpy']
from laser_behavior_runtime_v11 import SAVES
from gate133 import check
with contextlib.redirect_stdout(sys.stderr):runpy.run_path('/judge/laser_case_v11_6.py')
z=SAVES['allocator-create-and-unwind-replay.json'];rows={}
for h in ('0x414d80','0x414e50','0x414f00','0x414fb0'):
 v={m:{k:d[h][k] for k in ['actual_unwind_funclet_cases','unwind_normal','unwind_null_guard','unwind_errors','unwind_digest']}for m,d in z.items()};r=v['original'];check(all(x==r for x in v.values())and r['actual_unwind_funclet_cases']==256 and sum(r[k]for k in ('unwind_normal','unwind_null_guard','unwind_errors'))==256,'actual EH funclet state and path inventory');rows[h]={'cases':256,'results':v,'failures':0,'boundary':'actual compiler EH funclet, not full runtime unwind; real shared deallocation virtual method, modeled OS lock, heap and error endpoints'}
print(json.dumps(dict(summary=dict(roots=4,cases=1024,invocations=3072,failures=0),observations=rows,differences={})))
