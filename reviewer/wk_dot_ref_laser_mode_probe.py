"""Actual direct Object::enable_mode; complete object, guards, ordered writes and ABI."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity_v3 as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
ROOT=0x407c50;PARENT=0x523e50;TABLE=0x5a86ac;AREA=DATA+0x5000;OBJ=AREA+32;L=0x634;SIZE=L+64
def run(seed,n):
 q,cs=start();digest={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};hooks={};diff={}
 for m,c in cs.items():
  parent=c.addr[PARENT];table=c.addr[TABLE];entry=c.addr[ROOT];offset=0x10d if m=='R'else 0xeb
  check(table+20 in c.img.reloc and c.img.ptr(table+20)==parent and ni.rtti(c.img,table)=='.?AVLaserBeamInf@@','actual linked native direct caller table')
  ni.call_site(c.img,parent,284 if m=='R'else 249,offset,entry)
  def cover(u,a,k,ctx):covers[ctx].update(range(a-cs[ctx].addr[ROOT],a-cs[ctx].addr[ROOT]+k))
  hooks[m]=c.v.hook_add(UC_HOOK_CODE,cover,m,begin=entry,end=entry+7)
 for j in range(n):
  rng=keyed(seed,'actual native object mode/'+str(j));fixture=bytearray(rng.randbytes(SIZE));fixture[32+0x4bb]=j%256;expect=bytes(fixture[:32+0x4bb]+b'\1'+fixture[33+0x4bb:])
  for m,c in cs.items():
   c.write(AREA,fixture);events=[]
   def w(u,k,a,s,val,_):events.append((a-OBJ,s,val&((1<<(s*8))-1)))
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,w,None,begin=AREA,end=AREA+SIZE-1)
   rv=c.call(ROOT,ecx=OBJ,clobber=j);c.v.hook_del(wh);got=c.read(AREA,SIZE)
   check(got==expect and events==[(0x4bb,1,1)] and rv==(0xeebb0000|(j&0xffff)),'actual exact only mode-byte write and unchanged ABI return register')
   digest[m].update(got+word(rv));writes[m].update(repr(events).encode())
   if m=='R':ref=(got,events,rv)
   elif ref!=(got,events,rv):diff.setdefault(hex(ROOT),[]).append((m,j))
 for m,c in cs.items():c.v.hook_del(hooks[m])
 b={m:dict(body=8,covered=len(v),offsets=sorted(v))for m,v in covers.items()};check(all(x['offsets']==list(range(8))for x in b.values())and all(c.calls==n for c in cs.values()),'actual all eight bytes and distinct one-call scenarios')
 d={m:x.hexdigest()for m,x in digest.items()};w={m:x.hexdigest()for m,x in writes.items()};nf=sum(len(v)for v in diff.values())
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=nf),observations={hex(ROOT):dict(cases=n,failures=nf,same_observed_blocks=True,hashes=d,expected=d['R'],blocks=b,models=[],writes=w,initial_values=sorted({j%256 for j in range(n)}))},differences=diff)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
