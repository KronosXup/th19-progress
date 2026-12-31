"""Actual independent 54DEF0 callback and real three launch parents with original dispatch slot 1."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x54def0;TABLE=0x5a0440;SLOT=1;OBJ=DATA+0x4800
def table(c):
 a=c.addr[TABLE]+4*SLOT;check(a in c.img.reloc and c.img.ptr(a)==c.addr[ROOT],'actual original and compiled initializer member table slot1')
def direct(seed,n):
 plan,cs=start();dig={m:hashlib.sha256()for m in cs};wr={m:hashlib.sha256()for m in cs};seen={m:set()for m in cs};paths=Counter()
 for m,c in cs.items():
  table(c);a=c.addr[ROOT]
  def hit(v,pc,k,m):seen[m].update(range(pc-cs[m].addr[ROOT],pc-cs[m].addr[ROOT]+k))
  c.v.hook_add(UC_HOOK_CODE,hit,m,begin=a,end=a+14)
 for j in range(n):
  rng=keyed(seed,'independent homing reset '+str(j));payload=bytearray(rng.randbytes(0x168));target=(0,1,0x10001,0x80000000,0xffffffff,rng.getrandbits(32))[j%6];arg=(0,1,-1,-0x80000000,0x7fffffff,rng.getrandbits(32))[(j//6)%6];put(payload,0x20+0xa0,target);want=bytearray(payload);put(want,0x20+0xa0,0);paths[str(target==0)]+=1
  for m,c in cs.items():
   c.write(OBJ-0x20,payload);events=[]
   def w(v,k,a,n,val,u):events.append((a-OBJ,n,val&((1<<(8*n))-1)))
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,w,None,begin=OBJ-0x20,end=OBJ+0x147)
   try:ans=c.call(ROOT,ecx=OBJ,args=(arg,),clobber=j)
   finally:c.v.hook_del(wh)
   out=c.read(OBJ-0x20,0x168);check(ans==0 and out==bytes(want)and events==[(0xa0,4,0)],'actual original/linked complete target clear and neighboring guards')
   dig[m].update(out);wr[m].update(repr(events).encode())
 b={m:dict(body=15,covered=len(t),offsets=sorted(t))for m,t in seen.items()};x={m:g.hexdigest()for m,g in dig.items()};w={m:g.hexdigest()for m,g in wr.items()};check(all(t==b['R']and t['covered']==15 for t in b.values())and len(set(x.values()))==len(set(w.values()))==1,'whole body and actual write traces')
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(ROOT):dict(cases=n,expected=x['R'],hashes=x,writes=w,blocks=b,same_observed_blocks=True,failures=0,paths=dict(paths),models=['actual direct initializer member slot1; complete 0x128 object and guards, all integer arg and target words'])},differences={})
def parent(seed,n):
 import wk_dot_referenced_shots_parent as base
 plan,cs=start();base.ARC[1]=ROOT;base.TRACK.append(ROOT)
 ccount=Counter();dig={m:hashlib.sha256()for m in cs};live=Counter();coverage={m:set()for m in cs}
 for m,c in cs.items():
  table(c);base.connect(c,plan,{ROOT})
  def after(v,p,k,m):
   this=v.reg_read(CX);check(get(cs[m].read(this+0xa0,4))==0,'actual target field cleared within native initializer');ccount[m]+=1
  c.v.hook_add(UC_HOOK_CODE,after,m,begin=c.addr[ROOT]+10,end=c.addr[ROOT]+10)
 for i,(h,key)in enumerate({base.BEGIN:20,base.SEND:22,base.SCHEDULE:24}.items()):
  for j in range(n):
   st,glob,args,cfg=base.make(seed,j+i*31,h,key);buf=bytearray(st[9]);base.w(buf,base.RULE+0x48,1);base.w(buf,base.SLOT+0xa0,0xdead0000|j);st[9]=bytes(buf);cfg['launcher']=ROOT;t=(st,glob,args,cfg)
   for m,c in cs.items():
    before=ccount[m];sample=base.play(c,t);check(ccount[m]==before+1,'actual real three parent invoked slot1 exactly once');dig[m].update(base.trace_hash(sample))
    if m=='R':old=sample;base.verify(sample,t)
    else:check(old==sample,'complete original and candidate real launch parent state')
    live[m]+=1
 for m,c in cs.items():
  coverage[m]={i for a,n0 in c.covered[ROOT]for i in range(a,a+n0)};check(coverage[m]==set(range(15)),'all root bytes executed from real parent')
 x={m:v.hexdigest()for m,v in dig.items()};check(len(set(x.values()))==1 and all(v==n*3 for v in ccount.values()),'actual real launch state and visit counts')
 return dict(summary=dict(roots=3,cases=n*3,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(hashes=x,visits=dict(ccount),actual_calls={m:c.calls for m,c in cs.items()},body_coverage={m:len(v)for m,v in coverage.items()},contexts=['actual direct, scheduling and event launch parent via original initialized table slot 1']))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))if sys.argv[3]=='direct'else parent(sys.argv[1],int(sys.argv[2]))))
