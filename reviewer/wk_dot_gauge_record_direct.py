"""Real integer record queue behavior, with exceptional machine observation separate from valid C++ domain."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
ROOT=0x537aa0;GLOBAL=0x62b0c0;N=0x9b8;COUNT=0x9b4;START=0x1b4
def run(seed,n,exception=0):
 p,cpu=start();counts={'normal':0};hashes={m:hashlib.sha256()for m in 'RAB'};ed={m:hashlib.sha256()for m in 'RAB'}
 for m,c in cpu.items():
  c.writes=[];c.outside=[];c.receiver=0;g=c.addr[GLOBAL];b=g&~4095;c.v.mem_protect(b,((g+N+4095)&~4095)-b,UC_PROT_READ|UC_PROT_WRITE)
  def hook(v,k,at,size,val,ctx):
   if STACK-65536<=at and at+size<=STACK:return
   if ctx.receiver<=at and at+size<=ctx.receiver+N:ctx.writes.append((at-ctx.receiver,size,val&MASK))
   else:ctx.outside.append((at,size,val&MASK))
  c.v.hook_add(UC_HOOK_MEM_WRITE,hook,c)
 for j in range(n+exception):
  r=keyed(seed,'independent-record-queue-'+str(j));state=bytearray(r.randbytes(N))
  if j<n:
   count=(0,1,2,17,128,253,254,255)[j%8]if j<n//2 else r.randrange(0,256)
   times=(-2147483648,-1,0,1,2,3,255,256,1024,2147483647)[(j//8)%10]if j<n//2 else r.randrange(-8,512);counts['normal']+=1
  else:count=256;times=1+j%4
  value=r.getrandbits(32);put(state,COUNT,count);expected=bytearray(state);writes=[];idx=count
  if j<n:
   if times>0:
    for _ in range(min(times,256-count)):
     off=START+idx*4;put(expected,off,value);writes.append((off,4,value));idx+=1
   put(expected,COUNT,idx);writes.append((COUNT,4,idx))
  else:
   # Separate actual original instruction observation: first full-queue write reaches a neighboring array;
   # not a supported C++ input and not part of credited behavior coverage/case count.
   put(expected,START+256*4,value);writes.append((START+256*4,4,value));put(expected,COUNT,257);writes.append((COUNT,4,257))
  for m,c in cpu.items():
   c.receiver=c.addr[GLOBAL]if j%2 else DATA+0x9000;c.v.mem_write(c.receiver,bytes(state));c.writes.clear();c.outside.clear();c.call(ROOT,c.receiver,args=(value,times),limit=20000,clobber=j)
   out=c.read(c.receiver,N);check(not c.outside and out==bytes(expected)and c.writes==writes,'actual integer meter ordered state mismatch '+str((j,m,count,times)))
   (hashes if j<n else ed)[m].update(out+repr(c.writes).encode())
  if j+1==n:
   blocks={m:c.seen(ROOT,78)for m,c in cpu.items()};check(all(v['covered']==78 for v in blocks.values())and blocks['R']==blocks['A']==blocks['B'],'actual entire valid-input original body and block coverage')
 digests={m:x.hexdigest()for m,x in hashes.items()};check(len(set(digests.values()))==1,'actual matching complete state hashes')
 o=dict(cases=n,models=[],paths=counts,failures=0,hashes=digests,expected=digests['R'],blocks=blocks,same_observed_blocks=True)
 z=dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(ROOT):o},differences={})
 if exception:
  diag={m:x.hexdigest()for m,x in ed.items()};check(len(set(diag.values()))==1,'actual separate full-queue machine observations')
  z['out_of_domain_machine_evidence']=dict(cases=exception,invocations=3*exception,hashes=diag,legal_input_claim=False)
 return z
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else 0)))
