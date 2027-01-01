from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path('.');r=reference();base=0x4400000;obj=base+0x1000;packet=base+0x5000;sp=base+0x8000;end=base+0x9000;pk=lambda x:struct.pack('<I',x&0xffffffff)
out={};first=None;reference_states={}
for label in ['original','ordered/A','ordered/B']:
 ref=label=='original';im=r if ref else Image(q/label,'battle',label[-1]);vt=0x5a86ac if ref else im.symbols['??_7LaserBeamInf@@6B@'];assert rtti(im,vt)=='.?AVLaserBeamInf@@';side=0x5d1a60 if ref else im.symbols['_drop_sides']
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(base,0xb000);put=lambda a,x:u.mem_write(a,pk(x));get=lambda a:int.from_bytes(u.mem_read(a,4),'little')
 out[label]={}
 for slot,origin,body,span,nargs in [(3,0x415980,29,32,1),(5,0x523e50,284,288,1),(17,0x523de0,39,48,2)]:
  ep=im.ptr(vt+slot*4);assert vt+slot*4 in im.reloc and (not ref or ep==origin);sz=body if ref else im.procs[ep][0][1]; seen=set();h=u.hook_add(UC_HOOK_CODE,lambda _,a,n,d:seen.update(range(a-ep,a-ep+n)),begin=ep,end=ep+sz-1)
  rng=random.Random((0x523e50+slot)^PROBE_SEED);dg=hashlib.sha256();mismatch=[]
  for j in range(128):
   raw=rng.randbytes(0x2320); u.mem_write(obj,raw);data=rng.randbytes(0x460);u.mem_write(packet,data);put(packet+0x45c,j%2)
   if slot==5: argv=[packet]
   else: argv=[rng.getrandbits(32) for _ in range(nargs)]
   if slot==17:argv[1]=0 if j%2==0 else argv[1]
   u.mem_write(sp,pk(end)+b''.join(pk(x)for x in argv));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,obj);u.reg_write(X.UC_X86_REG_EAX,0);u.reg_write(X.UC_X86_REG_EFLAGS,2)
   u.emu_start(ep,end,count=20000)
   assert u.reg_read(X.UC_X86_REG_EIP)==end and u.reg_read(X.UC_X86_REG_ESP)==sp+4*(nargs+1),(label,j,slot)
   b=bytearray(u.mem_read(obj,len(raw)))
   if slot==5:
    # fields tied to the image layout are semantic pointer identities
    assert get(obj+0x880)==side+60*(j%2);struct.pack_into('<I',b,0x880,60*(j%2))
   if not ref and b!=reference_states[slot][j]:
    dif=[(i,x,y)for i,(x,y)in enumerate(zip(reference_states[slot][j],b))if x!=y]
    if len(mismatch)<3:mismatch.append((j,dif[:40],len(dif)))
   if ref: reference_states.setdefault(slot,[]).append(b)
   dg.update(b)
  u.hook_del(h);out[label][str(slot)]=dict(origin=hex(origin),entry=hex(ep),body=sz,span=span,coverage=len(seen),original_body=body,cases=128,digest=dg.hexdigest(),mismatches=mismatch,raw_differences=sum(x!=y for x,y in zip(im.read(ep,span),r.read(origin,span))))
 print(label,out[label],flush=True)
save(q/'laser-unified-beam-birth-replay.json',out,replace=True)
