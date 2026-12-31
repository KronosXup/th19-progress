"""Reuse prior independently sealed scheduler trial, then call native ItemInf and TaskInf slots on actual registered task objects."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from wk_dot_ref_item_probe import *
import wk_dot_reward_scheduler_probe as sched
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};fail=[];counts={}
 for m,c in cs.items():sched.initialize(c);table_identity(c);counts[m]=Counter()
 for j in range(n):
  for m,c in cs.items():
   result,case,alloc,events=sched.trial(c,seed,j,True)
   counts[m]['allocated']+=alloc;counts[m]['actual_scheduler']+=1;counts[m]['published_callbacks']+=3
   t,b=table_identity(c);p=sched.POOL;ptrs=[get(c.read(p+i,4))for i in (8,12,20)];check(ptrs==[sched.HEAP+48*k for k in range(3)],'actual registered task pointers')
   c.v.mem_write(p,word(t));before=paint(c.read(p,sched.PLEN),0,TABLE);tasks0=bytearray(c.read(sched.HEAP,144));trace=[]
   def observe(v,_k,a,n,val,_):trace.append((a,n,val&((1<<(8*n))-1)))
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,observe,None,begin=sched.HEAP,end=sched.HEAP+143)
   for slot,h,indices,on in ((1,ROOT,(0,1,2),True),(2,BASE_ON,(0,1),False)):
    check(c.img.ptr(t+slot*4)==c.addr[h],'actual native registered owner virtual')
    c.call(h,ecx=p,clobber=j);counts[m]['actual_native_slots']+=1
   c.v.hook_del(wh);expected=[(a+4,4,get(tasks0,k*48+4)|2)for k,a in enumerate(ptrs)]+[(a+4,4,get(tasks0,k*48+4)&~2)for k,a in enumerate(ptrs[:2])]
   check(trace==expected and paint(c.read(p,sched.PLEN),0,TABLE)==before,'actual task owner state remains and exact toggle write order')
   tasks=bytearray(c.read(sched.HEAP,144));expect_tasks=tasks0;put(expect_tasks,2*48+4,get(expect_tasks,2*48+4)|2);check(tasks==expect_tasks,'only real third draw task remains paused')
   for k,a in enumerate(sched.CALLBACKS):put(tasks,k*48+8,a)
   check(get(before,0xff904)==c.addr[sched.SIDE]+60*case[0],'actual registered side owner points to same real side');canonical=paint(before,0xff904,sched.SIDE+60*case[0]);sample=result+canonical+bytes(tasks)+repr(trace).encode();dig[m].update(sample);writes[m].update(repr(trace).encode())
   if m=='R':ref=(sample,trace)
   elif ref!=(sample,trace):fail.append((m,j,mismatch(ref[0],sample),len(ref[0]),len(sample),ref[1]==trace))
 return dict(summary=dict(roots=1,cases=n,invocations=18*n,failures=len(fail)),hashes={m:x.hexdigest()for m,x in dig.items()},expected=dig['R'].hexdigest(),writes={m:x.hexdigest()for m,x in writes.items()},differences={hex(ROOT):fail}if fail else{},counts={m:dict(x)for m,x in counts.items()})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
