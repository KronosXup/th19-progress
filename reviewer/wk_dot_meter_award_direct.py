"""Real original meter leaf: exact modulo-32-bit accumulation and bit-preserving world point copy."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x50dd00;OBJ=DATA+0x10000;POINT=DATA+0x12000
def run(seed,n):
 plan,cpu=start();h=hex(ROOT);digest={m:hashlib.sha256()for m in cpu};expected=hashlib.sha256();writes={m:[]for m in cpu};stats=Counter()
 r=keyed(seed,'actual-raw-meter-value-position')
 for m,c in cpu.items():
  def watch(v,kind,a,w,val,mode):
   if OBJ<=a<OBJ+0x1fc or POINT<=a<POINT+64:writes[mode].append((a,w,val))
  c.v.hook_add(UC_HOOK_MEM_WRITE,watch,m)
 for j in range(n):
  initial=bytearray(r.randbytes(0x1fc));amount=r.choice([0,1,MASK,0x80000000,0x7fffffff,r.randrange(1<<32)]);charge=r.choice([0,1,MASK,0x80000000,0x7fffffff,r.randrange(1<<32)])
  p=r.randbytes(24);ptr=POINT+(j%4);alias=(j%8)==0;put(initial,0x1c,charge)
  if alias:ptr=OBJ+0x1d4;point=bytes(initial[0x1d4:0x1e0])
  else:point=p[j%4:j%4+12]
  end=bytearray(initial);put(end,0x1c,charge+amount);end[0x1d4:0x1e0]=point
  seq=[(OBJ+0x1c,4,(charge+amount)&MASK),(OBJ+0x1d4,8,int.from_bytes(point[:8],'little')),(OBJ+0x1dc,4,get(point,8))]
  want=(bytes(end),p,seq);expected.update(repr(want).encode());stats['alias']+=alias;stats['modulo_wrap']+=int(charge+amount>MASK);stats['unaligned']+=int(not alias and ptr%4!=0)
  for m,c in cpu.items():
   c.write(OBJ,initial);c.write(POINT,p);writes[m].clear()
   c.call(ROOT,ecx=OBJ,args=(amount,ptr),clobber=j)
   # Unicorn's scalar write value can be sign-extended for an eight-byte register store; retain exactly the width written.
   observed=[(a,w,v&((1<<(w*8))-1))for a,w,v in writes[m]]
   actual=(c.read(OBJ,len(initial)),c.read(POINT,len(p)),observed)
   check(actual==want,'actual meter amount/point write order '+m)
   digest[m].update(repr(actual).encode())
 seen={m:c.seen(ROOT,37)for m,c in cpu.items()};hashes={m:v.hexdigest()for m,v in digest.items()};check(set(hashes.values())=={expected.hexdigest()}and seen['R']==seen['A']==seen['B']and seen['R']['covered']==37,'actual all37 original and compiled instruction bytes')
 row=dict(cases=n,failures=0,models=[],paths=stats,expected=expected.hexdigest(),hashes=hashes,blocks=seen,same_observed_blocks=True)
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={h:row},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
