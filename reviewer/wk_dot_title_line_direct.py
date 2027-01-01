"""Actual legacy x86 caller-clean line copy, real bounded helper within valid terminated domain."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x555150;COPY=0x46d433;SRC=DATA+0x1800;DST=DATA+0x4000;LEFT=DATA+0x5000;SN=256;DN=96
def run(seed,n):
 p,cpu=start();hashes={m:hashlib.sha256()for m in cpu};stats=Counter()
 for m,c in cpu.items():
  c.calls0=[];c.events=[];c.outside=[]
  def see(v,a,size,ctx):
   sp=v.reg_read(SP);x=tuple(get(ctx.read(sp+4*j,4))for j in (1,2,3));check(x==(DST+16,64,SRC+8),'actual bounded-copy ABI');ctx.calls0.append(ctx.read(x[2],64).split(b'\0')[0].hex())
  c.v.hook_add(UC_HOOK_CODE,see,c,begin=c.addr[COPY],end=c.addr[COPY])
  def write(v,k,a,size,val,ctx):
   if STACK-65536<=a and a+size<=STACK:return
   for t,b,l in (('src',SRC,SN),('dst',DST,DN),('left',LEFT,4)):
    if b<=a and a+size<=b+l:ctx.events.append((t,a-b,size,val&((1<<(8*size))-1)));return
   ctx.outside.append((a,size))
  c.v.hook_add(UC_HOOK_MEM_WRITE,write,c)
 for j in range(n):
  r=keyed(seed,'actual-title-line-byte-'+str(j));src=bytearray(r.randbytes(SN));dst=bytearray(r.randbytes(DN));case=j%10
  if case==0:text=b'';nleft=0
  elif case==1:text=b'\r\n\r\nA';nleft=len(text)
  elif case==2:text=b'A'*63+b'\r\n';nleft=len(text)
  elif case==3:text=b'AB\0CD\nQ';nleft=len(text)
  elif case==4:text=b'Q'*83;nleft=83
  elif case==5:text=b'\n';nleft=1
  else:
   text=bytes(r.choice([0,65,66,67,12,0x80,0xff,0x20])for _ in range(r.randrange(64)))+bytes(r.choice([10,13])for _ in range(1+r.randrange(8)))+bytes(r.choice([0,67,90,0xa0])for _ in range(r.randrange(10)))
   nleft=r.randrange(len(text)+1)if case%2 else len(text)
  src[8:8+len(text)]=text;src[8+nleft]=r.choice([0,10,13,65,0xff,12]);source=bytes(src);target=bytes(dst);left=nleft;pos=8;events=[];copies=[]
  while left and src[pos] not in (10,13):pos+=1;left-=1;events.append(('left',0,4,left))
  if left:
   src[pos]=0;events.append(('src',pos,1,0));z=bytes(src[8:pos+1]).split(b'\0')[0]+b'\0';check(len(z)<=64,'actual defined bounded input')
   copies.append(z[:-1].hex())
   for i,b in enumerate(z):dst[16+i]=b;events.append(('dst',16+i,1,b))
   pos+=1;left-=1;events.append(('left',0,4,left))
   while left and src[pos]in (10,13):pos+=1;left-=1;events.append(('left',0,4,left))
  stats['copy'if copies else'exhausted']+=1
  if 0 in source[8:8+nleft]:stats['embedded_zero']+=1
  for m,c in cpu.items():
   c.write(SRC,source);c.write(DST,target);c.write(LEFT,word(nleft));c.calls0.clear();c.events.clear();c.outside.clear()
   a=c.call(ROOT,ecx=DST+16,edx=SRC+8,args=(LEFT,),pop=0,limit=40000,clobber=j)
   observed=(c.read(SRC,SN),c.read(DST,DN),get(c.read(LEFT,4)),a-SRC,c.events,c.calls0)
   expected=(bytes(src),bytes(dst),left,pos,events,copies)
   check(not c.outside and observed==expected,'actual line cursor/debit/copy/write mismatch '+str((m,j,nleft,observed[2:],expected[2:])))
   hashes[m].update(observed[0]+observed[1]+repr(observed[2:]).encode())
 blocks={}
 for m,c in cpu.items():
  a=c.addr[ROOT];c.blocks={(i,k)for i,k in c.blocks if a<=i<a+92};blocks[m]=c.seen(ROOT,92)
 digests={m:x.hexdigest()for m,x in hashes.items()};check(blocks['R']==blocks['A']==blocks['B']and all(v['covered']==92 for v in blocks.values())and len(set(digests.values()))==1,'actual full original line body and state')
 obs=dict(cases=n,models=p['procedures'][hex(ROOT)]['details']['models'],paths=dict(stats),failures=0,hashes=digests,expected=digests['R'],blocks=blocks,same_observed_blocks=True)
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(ROOT):obs},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
