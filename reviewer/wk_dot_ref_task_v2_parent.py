"""Actual AbilityInf placement constructor followed by original inherited virtual slots.
Only the ordinary constructor and task flags are asserted; the unrelated derived
destructor and renderer remain outside this narrowly declared behavior boundary."""
import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
C=0x407cd0;TABLE=0x5a738c;H=(0x402440,0x402460);OBJ=DATA+0x5000;STORE=DATA+0x4000;TASK=DATA+0x7000
def run(seed,n):
 p,cs=start();hashes={m:hashlib.sha256()for m in cs};bad=[];cov={m:{h:set()for h in H}for m in cs};cnt=Counter()
 for m,c in cs.items():
  c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));a=c.addr[0x5c3d80];c.v.mem_protect(a&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(a,word(0xbb40e64e))
  for h,i in zip(H,(1,2)):
   t=c.addr[TABLE];a=c.addr[h];check(t+4*i in c.img.reloc and c.img.ptr(t+4*i)==a,'actual derived inherited slot')
   def hit(v,pc,k,data):
    mode,h0,base=data;cov[mode][h0].update(range(pc-base,pc-base+k))
   c.v.hook_add(UC_HOOK_CODE,hit,(m,h,a),begin=a,end=a+22)
 for j in range(n):
  rng=keyed(seed,'real-ability-owner/'+str(j));garbage=rng.randbytes(0x1008);raw=rng.randbytes(0x80);ptr=[(0,0),(TASK,0),(0,TASK+64),(TASK,TASK+64),(TASK,TASK)][j%5]
  for m,c in cs.items():
   c.write(OBJ,garbage);c.write(STORE,word(OBJ));c.blocks.clear();ret=c.call(C,ecx=STORE,clobber=j,limit=450000)
   check(ret==OBJ and get(c.read(OBJ,4))==c.addr[TABLE],'actual constructed AbilityInf derived table')
   made=paint(c.read(OBJ,0x1008),0,TABLE);state=bytearray(0x1008);put(state,0,TABLE);put(state,4,2);put(state,0x1c,OBJ)
   check(made==bytes(state),'actual full construction state '+str(mismatch(made,state)))
   raw_work=raw;c.write(TASK,raw_work);c.write(OBJ+8,word(ptr[0])+word(ptr[1]));before=paint(c.read(OBJ,0x1008),0,TABLE)
   for h in H:
    c.call(h,ecx=OBJ,clobber=j);check(paint(c.read(OBJ,0x1008),0,TABLE)==before,'unchanged actual owner')
    st=c.read(TASK,0x80);expected=bytearray(raw_work)
    for z in ptr:
     if z:
      k=z-TASK+4;val=get(expected,k);put(expected,k,val|2 if h==H[0]else val&~2)
    check(st==bytes(expected),'actual two virtual task flags')
    raw_work=bytes(expected)
   sample=made+before+c.read(TASK,0x80);hashes[m].update(sample)
   if m=='R':ref=sample;cnt['actual_constructor']+=1;cnt['actual_inherited_dispatches']+=2
   elif ref!=sample:bad.append([m,j,mismatch(ref,sample)])
 c={m:{hex(h):len(v)for h,v in z.items()}for m,z in cov.items()};check(all(y=={'0x402440':23,'0x402460':23}for y in c.values()),'actual derived complete inherited body')
 return dict(summary=dict(roots=2,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),differences={str(k):v for k,v in enumerate(bad)},counts=dict(cnt),hashes={m:x.hexdigest()for m,x in hashes.items()},expected=hashes['R'].hexdigest(),coverage=c)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
