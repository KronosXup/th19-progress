"""Compare bounded field-frame semantics against retail, with real compiled code/no guest code hooks."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
F=0x4100000; M=DATA+0x8000; P=DATA+0x1000; SHOT=DATA+0x12000
FRAME=0x4f4950; GROUP=0x4f4c30; ONE=0x4f55c0
def setup(c,j,n):
    vm=c.v;w=lambda off,blob:vm.mem_write(off,bytes(blob)); wi=lambda p,val:w(p,word(val))
    for a,g in [(0x5d19bc,M),(0x5d1a54,0 if j%7==0 else P)]:wi(c.addr[a],g)
    wi(c.addr[0x5c6418],fbits([1.,.5,1.5,0.,1.][j%5]));wi(c.addr[0x596da0],0 if j%13==1 else c.addr[0x5c6418])
    wi(P+0x140,[0,0x800,1,4,0x1000,0,0][j%7]);wi(M+0x710,0x8813)
    w(F,bytes(0x48));w(F+0x14,bytes([0xcd])*0x34);w(F+0x8156ac,bytes(0x80))
    wi(F+0x8156d8,SHOT if n else 0);wi(F+0x8156fc,0xffffffff if j%8==0 else j);wi(F+0x81571c,j%2)
    dep=3 if j%7==2 else 1 if j%7==3 else 0;wi(F+0x8156f8,dep)
    if j%9==4:wi(F+0x8156e8+dep*4,SHOT)
    for s in range(max(n,1)):
        a=SHOT+s*0x1100;w(a,bytes([0xcd])*0x1100)
        wi(a,a);wi(a+4,a+0x1100 if s<n-1 else 0)
        wi(a+0x10,0x400|([0,0x200,0x100][(j+s)%3]));wi(a+0x64c,0)
        wi(a+0x1044,[1,2,3,4][(s+j)%4]);wi(a+0x1048,j);wi(a+0x104c,4 if j%4==1 else 8)
        wi(a+0x1050,fbits(4.25 if j%4==1 else 8.25));wi(a+0x1054,3 if j%3==0 else 0)
        wi(a+0x6c0,(s//2+j)%6)


def run(seed,n):
 _,cs=start();paths=Counter();hashes={m:hashlib.sha256()for m in cs};counts={m:0 for m in cs};fails={}
 for c in cs.values():c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 rng=keyed(seed,'field rollback')
 for i in range(n):
  j=rng.randrange(1,10000);k=1+j%4;out={}
  for m,c in cs.items():
   setup(c,j,k)
   c.v.mem_write(c.addr[0x5d1a54],word(P))
   c.write(P+0x140,word(0))
   areas=[(F,0x48),(F+0x8156ac,0x80),(M+0x710,4),(SHOT,0x1100*k),(P+0x140,4)]
   snapshot=[c.read(a,nbytes)for a,nbytes in areas]
   def pack():return b''.join(c.read(a,nbytes)for a,nbytes in areas)
   def restore(skip_count=False):
    for (a,nbytes),d in zip(areas,snapshot):
     if skip_count and a==F+0x8156ac:
      old=c.read(F+0x8156fc,4);d=d[:80]+old+d[84:]
     c.v.mem_write(a,d)
   def frame():return c.call(FRAME,ecx=F,args=(F,),pop=0,limit=60000)
   # Direct corrected pause, then incorrect prediction (one actively
   # advancing frame), restore, and repeat corrected input.
   c.write(P+0x140,word(1))
   direct=word(frame())+pack()
   restore();frame()
   restore();c.write(P+0x140,word(1))
   corrected=word(frame())+pack()
   restore();frame();restore(True);c.write(P+0x140,word(1))
   defect=word(frame())+pack()
   check(corrected==direct,'restored state')
   check(defect!=direct,'negative omission not detected')
   check(get(c.read(F+0x8156fc,4))==(get(snapshot[1],80)+1)&MASK,'actual counter omission')
   out[m]=direct;hashes[m].update(direct);counts[m]+=5
  if not out['R']==out['A']==out['B']:fails[str(i)]='state mismatch'
  paths['restored']+=1;paths['counter_omission_detected']+=1
 dig={m:v.hexdigest()for m,v in hashes.items()};check(sum(c.calls for c in cs.values())==sum(counts.values()),'actual replay count')
 return dict(summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(fails)),differences=fails,history=paths,hashes=dig,expected=dig['R'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
