"""Actual original and compiler-native ItemInf vtable slot1, three owned task pointers."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4146d0;BASE_OFF=0x402440;BASE_ON=0x402460
TABLE=0x5a8628;BASE_TABLE=0x5a7290;O=DATA+0x1800;T=(DATA+0x1900,DATA+0x1940,DATA+0x1980)
def table_identity(c):
 t=c.addr[TABLE];b=c.addr[BASE_TABLE]
 check(native_identity.rtti(c.img,t)=='.?AVItemInf@@' and native_identity.rtti(c.img,b)=='.?AVTaskInf@@','actual original and linked class names')
 for tb,s,h in ((t,1,ROOT),(t,2,BASE_ON),(b,1,BASE_OFF),(b,2,BASE_ON)):
  check(c.img.ptr(tb+4*s)==c.addr[h]and tb+4*s in c.img.reloc,'actual direct native table slot')
 return t,b
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};wd={m:hashlib.sha256()for m in cs};cov={m:set()for m in cs};counts={m:Counter()for m in cs};paths=Counter();fail=[]
 for m,c in cs.items():
  table_identity(c);root=c.addr[ROOT]
  def step(v,a,k,u):cov[u].update(range(a-root0[u],a-root0[u]+k))
  root0={m:c.addr[ROOT]for m,c in cs.items()};c.v.hook_add(UC_HOOK_CODE,step,m,begin=root,end=root+33)
 for j in range(n):
  rng=keyed(seed,'item-native-three-task/'+str(j));raw=rng.randbytes(0x40);items=[rng.randbytes(0x40)for _ in T];mask=j%8;alias=(j//8)%5
  positions=((0,1,2),(0,0,0),(0,1,0),(2,1,1),(2,0,1))[alias];ptr=[T[x] if mask&(1<<k) else 0 for k,x in enumerate(positions)]
  for k in range(3):items[k]=paint(items[k],4,(0,1,2,3,0x80000000,MASK,rng.getrandbits(32))[(j//40+k)%7])
  for m,c in cs.items():
   t,b=table_identity(c);c.write(O,paint(raw,0,t))
   for k,a in enumerate(T):c.write(a,items[k])
   for k,off in enumerate((8,12,20)):c.write(O+off,word(ptr[k]))
   initial=paint(c.read(O,64),0,TABLE);trace=[]
   def w(v,_k,a,n,val,_):trace.append((a,n,val&((1<<(8*n))-1)))
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,w,None,begin=T[0],end=T[-1]+63)
   rets=[];expected=[bytearray(x)for x in items];expected_writes=[]
   # Actual native derived pause then inherited two-task resume, then derived pause again.
   for slot,h,indices,on in ((1,ROOT,(0,1,2),True),(2,BASE_ON,(0,1),False),(1,ROOT,(0,1,2),True)):
    check(get(c.read(O,4))==t and c.img.ptr(t+slot*4)==c.addr[h],'actual current object direct virtual target')
    rets.append(c.call(h,ecx=O,clobber=j));counts[m][hex(h)]+=1
    for i in indices:
     if ptr[i]:
      k=T.index(ptr[i]);z=get(expected[k],4);z=z|2 if on else z&~2;put(expected[k],4,z);expected_writes.append((ptr[i]+4,4,z))
    check([c.read(a,64)for a in T]==[bytes(x)for x in expected] and trace==expected_writes and paint(c.read(O,64),0,TABLE)==initial,'whole native owner and all actual writes')
   c.v.hook_del(wh)
   sample=initial+b''.join(c.read(a,64)for a in T)+b''.join(word(x)for x in rets)
   dig[m].update(sample);wd[m].update(repr(trace).encode())
   if m=='R':ref=(sample,trace);paths[str((mask,alias))]+=1
   elif ref!=(sample,trace):fail.append((m,j))
 blocks={m:dict(body=34,covered=len(x),offsets=sorted(x))for m,x in cov.items()}
 check(len({x.hexdigest()for x in wd.values()})==1 and all(v['covered']==34 and v['offsets']==list(range(34))for v in blocks.values()),'actual complete34 body and ordered writes')
 hashes={m:x.hexdigest()for m,x in dig.items()}
 return dict(summary=dict(roots=1,cases=n,invocations=9*n,failures=len(fail)),observations={hex(ROOT):dict(cases=n,failures=len(fail),same_observed_blocks=True,hashes=hashes,expected=hashes['R'],blocks=blocks,models=[],writes={m:x.hexdigest()for m,x in wd.items()},paths=dict(paths))},differences={hex(ROOT):fail}if fail else{},actual_slot_calls={m:dict(v)for m,v in counts.items()})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
