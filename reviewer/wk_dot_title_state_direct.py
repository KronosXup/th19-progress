"""Actual original mode-transition receiver, full state and ordered writes, repeated transitions."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4316b0;OBJ=DATA+0x1000;N=0x61ec
def run(seed,n):
 plan,cpu=start();hashes={m:hashlib.sha256()for m in cpu};count=Counter()
 for m,c in cpu.items():
  c.writes=[];c.outside=[]
  def watch(v,k,a,size,val,ctx):
   if STACK-65536<=a and a+size<=STACK:return
   if OBJ<=a and a+size<=OBJ+N:ctx.writes.append((a-OBJ,size,val&MASK))
   else:ctx.outside.append((a,size,val&MASK))
  c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
 modes=(-2147483648,-100,-1,0,1,2,3,4,9,2147483647)
 for j in range(n):
  r=keyed(seed,'actual-title-mode-'+str(j));state=bytearray(r.randbytes(N));put(state,0,0x77553311);put(state,0x624,(get(state,0x624)&~1)|(j&1));put(state,0x18,modes[j%len(modes)]);put(state,0x1c,r.getrandbits(32));put(state,0x20,r.getrandbits(32));nxt=modes[(j*7+3)%len(modes)]
  for turn in range(2 if j%4==0 else 1):
   if turn:nxt^=0x80000000;count['repeated']+=1
   else:count['initialized'if get(state,0x624)&1 else'fresh']+=1
   expected=bytearray(state);events=[]
   def wr(off,val):put(expected,off,val);events.append((off,4,val&MASK))
   wr(0x1c,get(state,0x18));wr(0x18,nxt);wr(0x20,0)
   flags=get(state,0x624)
   if not flags&1:
    for off in (0x618,0x61c,0x620):wr(off,0)
    wr(0x624,flags|1)
   for off,v in ((0x618,0),(0x61c,0),(0x614,MASK)):wr(off,v)
   for m,c in cpu.items():
    c.write(OBJ,bytes(state));c.writes.clear();c.outside.clear();c.call(ROOT,OBJ,args=(nxt,),clobber=j+turn)
    out=c.read(OBJ,N);check(not c.outside and out==bytes(expected)and c.writes==events,'actual title transition state/write order mismatch '+str((m,j,turn,c.writes,events)))
    hashes[m].update(out+repr(events).encode())
   state=expected
 blocks={m:c.seen(ROOT,108)for m,c in cpu.items()};digests={m:x.hexdigest()for m,x in hashes.items()};cases=sum(count.values())
 check(blocks['R']==blocks['A']==blocks['B']and all(v['covered']==108 for v in blocks.values())and len(set(digests.values()))==1,'actual full real title root and three observed states')
 obs=dict(cases=cases,models=[],paths=dict(count),failures=0,hashes=digests,expected=digests['R'],blocks=blocks,same_observed_blocks=True)
 return dict(summary=dict(roots=1,cases=cases,invocations=3*cases,failures=0),observations={hex(ROOT):obs},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
