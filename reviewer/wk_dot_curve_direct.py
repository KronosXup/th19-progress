"""Independent actual upward update slot, finite and exceptional input bit patterns, actual trajectory writes."""
import sys,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
A=0x54a960
def direct(seed,n):
 p,cs=start();slot=DATA+0x2500;cov={m:set()for m in cs};hashes={m:hashlib.sha256()for m in cs};wr={m:hashlib.sha256()for m in cs};paths=Counter();errors=[]
 seeds=[0x80000000,0,1,0x80000001,fbits(.2),fbits(.95),fbits(1.15)-1,fbits(1.15),fbits(1.15)+1,fbits(-2.25),0x7fc12345,0xff800000,0x7f800000,fbits(71.5),fbits(-998.),fbits(998.),0xffc12345,0x7fa12345]
 times=[-(1<<31),-1,0,18,19,20,21,118,119,120,121,129,130,(1<<31)-1]
 for m,c in cs.items():
  vt=0x5a0400 if m=='R'else c.img.symbols['_shot_updates']
  check(vt+14*4 in c.img.reloc and c.img.ptr(vt+14*4)==c.addr[A],'actual real update table')
  c.writes=[]
  def observe(v,k,a,w,val,c):
   if STACK-65536<=a and a+w<=STACK:return
   check(slot<=a and a+w<=slot+0x128,'actual guarded state write')
   c.writes.append((a-slot,w,val&0xffffffff))
  c.v.hook_add(UC_HOOK_MEM_WRITE,observe,c)
 for j in range(n):
  rng=keyed(seed,'upward-curve/'+str(j));raw=bytearray(rng.randbytes(0x128+32));off=16
  put(raw,off+0x1c,times[(j//len(seeds))%len(times)]);active=[1,0,2,0xffffffff][j//(len(seeds)*len(times))%4];put(raw,off+0x9c,active);put(raw,off+0x6c,seeds[j%len(seeds)]);put(raw,off+0x70,seeds[(j//7)%len(seeds)]);put(raw,off+0x54,[fbits(-193.),fbits(193.),fbits(-192.),fbits(192.),fbits(192.)-1,fbits(-192.)+1,0x7fc12345][j%7]);raw=bytes(raw)
  paths[hex(active)]+=1
  for m,c in cs.items():
   c.write(slot-off,raw);c.blocks.clear();c.writes.clear();ans=c.call(A,ecx=slot,clobber=j);state=c.read(slot-off,len(raw));obs=(ans,state,c.writes[:]);hashes[m].update(word(ans)+state);wr[m].update(repr(c.writes).encode());cov[m].update(c.blocks)
   check(ans==0 and state[:off+0x6c]==raw[:off+0x6c]and state[off+0x74:]==raw[off+0x74:],'actual full surrounding state and return')
   check([(a,w)for a,w,v in c.writes]==([(0x6c,4),(0x70,4)]if active==1 else []),'actual speed then heading writes')
   if m=='R':ref=obs
   elif ref!=obs:errors.append([m,j])
 b={}
 for m,c in cs.items():
  c.blocks=cov[m];b[m]=c.seen(A,160)
 hs={m:v.hexdigest()for m,v in hashes.items()}
 o=dict(cases=n,failures=len(errors),models=[],paths=dict(paths),blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],expected=hs['R'],hashes=hs,writes={m:v.hexdigest()for m,v in wr.items()})
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(errors)),observations={hex(A):o},differences={hex(A):errors}if errors else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
