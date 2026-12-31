"""One actual original native ItemInf::disable root call per case and image, preserving the ledger's existing case definition."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from wk_dot_ref_item_probe import *
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};wd={m:hashlib.sha256()for m in cs};cov={m:set()for m in cs};paths=Counter();fail={};root0={m:c.addr[ROOT]for m,c in cs.items()}
 for m,c in cs.items():
  table_identity(c)
  def step(v,a,k,u):cov[u].update(range(a-root0[u],a-root0[u]+k))
  c.v.hook_add(UC_HOOK_CODE,step,m,begin=root0[m],end=root0[m]+33)
 for j in range(n):
  rng=keyed(seed,'item-single-native-three-task/'+str(j));raw=rng.randbytes(0x40);items=[rng.randbytes(0x40)for _ in T];mask=j%8;alias=(j//8)%5
  positions=((0,1,2),(0,0,0),(0,1,0),(2,1,1),(2,0,1))[alias];ptr=[T[x]if mask&(1<<k)else 0 for k,x in enumerate(positions)]
  for k in range(3):items[k]=paint(items[k],4,(0,1,2,3,0x80000000,MASK,rng.getrandbits(32))[(j//40+k)%7])
  for m,c in cs.items():
   t,b=table_identity(c);c.write(O,paint(raw,0,t))
   for k,a in enumerate(T):c.write(a,items[k])
   for k,off in enumerate((8,12,20)):c.write(O+off,word(ptr[k]))
   initial=paint(c.read(O,64),0,TABLE);trace=[]
   def w(v,_k,a,n,val,_):trace.append((a,n,val&((1<<(8*n))-1)))
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,w,None,begin=T[0],end=T[-1]+63)
   check(c.img.ptr(t+4)==c.addr[ROOT],'actual current native vtable direct entry')
   rv=c.call(ROOT,ecx=O,clobber=j);c.v.hook_del(wh)
   expected=[bytearray(x)for x in items];exp=[]
   for a in ptr:
    if a:
     k=T.index(a);z=get(expected[k],4)|2;put(expected[k],4,z);exp.append((a+4,4,z))
   check([c.read(a,64)for a in T]==[bytes(x)for x in expected]and trace==exp and paint(c.read(O,64),0,TABLE)==initial,'actual owner and all state/write order')
   sample=initial+b''.join(c.read(a,64)for a in T)+word(rv);dig[m].update(sample);wd[m].update(repr(trace).encode())
   if m=='R':ref=(sample,trace);paths[str((mask,alias))]+=1
   elif ref!=(sample,trace):fail.setdefault(hex(ROOT),[]).append((m,j))
 check(all(c.calls==n for c in cs.values()),'exact one called original root per case in every image')
 blocks={m:dict(body=34,covered=len(x),offsets=sorted(x))for m,x in cov.items()}
 check(len({x.hexdigest()for x in wd.values()})==1 and all(v['covered']==34 and v['offsets']==list(range(34))for v in blocks.values()),'actual complete original34 and ordered writes')
 hashes={m:x.hexdigest()for m,x in dig.items()};failures=sum(len(v)for v in fail.values())
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=failures),observations={hex(ROOT):dict(cases=n,failures=failures,same_observed_blocks=True,hashes=hashes,expected=hashes['R'],blocks=blocks,models=[],writes={m:x.hexdigest()for m,x in wd.items()},paths=dict(paths))},differences=fail)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
