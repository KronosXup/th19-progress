from laser_behavior_runtime_v11 import *
from capstone import *
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path('.');r=reference();base=0x4200000;ob=base+0x1000;sample=base+0x2000;sp=base+0x4000;end=base+0x5000;pk=lambda x:struct.pack('<I',x&0xffffffff);refs={};out={};stat={}
for l in ['original','ordered/A','ordered/B']:
 ref=l=='original';im=r if ref else Image(q/l,'battle',l[-1]);ep=0x414d30 if ref else im.symbols['?return_sample@CurveAllocator@@QAEXPAUCurveSample@@@Z'];mu=0x62ad18 if ref else im.symbols['_curve_slot_mutexes'];lock=mu+48;sel=0x401890 if ref else im.symbols['?select@CurveMutexSet@@QAEPAULock@@I@Z'];acq=0x401850 if ref else im.symbols['?acquire@CurveSlotGuard@@QAEPAU1@PAULock@@@Z'];finish=0x4018b0 if ref else im.symbols['?finish@CurveSlotGuard@@QAEXXZ'];enter=0x46230c if ref else im.symbols['_enter'];leave=0x46231d if ref else im.symbols['_leave'];delete=0x47a4db if ref else im.symbols['??3@YAXPAX@Z'];err=0x4627e2 if ref else im.symbols['?_Throw_Cpp_error@std@@YAXH@Z']
 if not ref:
  assert im.procs[ep][0][1]==65 and min(x-ep for x in im.starts if x>ep)==80
  data=bytearray(r.read(0x414d30,80))
  fields=[(0x14,'abs',0x62ad18,mu),(0x19,'rel',0x401890,sel),(0x22,'rel',0x401850,acq),(0x2b,'rel',0x4633ed,delete),(0x36,'rel',0x4018b0,finish)]
  for o,k,a,b in fields:
   if k=='abs':assert 0x414d30+o in r.reloc and ep+o in im.reloc and r.ptr(0x414d30+o)==a;value=b
   else:assert r.read(0x414d30+o-1,1)==im.read(ep+o-1,1)==b'\xe8';value=b-ep-o-4
   data[o:o+4]=pk(value)
  assert bytes(data)==im.read(ep,80)
  assert r.read(0x401890,32)==im.read(sel,32)
  old=bytearray(r.read(0x4018b0,16));old[3:7]=pk(leave-finish-7);assert bytes(old)==im.read(finish,16)
  stat[l]=dict(body=65,span=80,different=0,refs=fields,select_exact=True,finish_mapped_exact=True,guard_constructor='actual code, separate body mismatch')
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(base,0x6000);get=lambda a:int.from_bytes(u.mem_read(a,4),'little');put=lambda a,v:u.mem_write(a,pk(v))
 seen=set();u.hook_add(UC_HOOK_CODE,lambda _,a,k,d:seen.update(range(a-ep,a-ep+k)),begin=ep,end=ep+64)
 def boundary(m,a,k,tag):
  esp=m.reg_read(X.UC_X86_REG_ESP);arg=get(esp+4);ret=0
  if tag=='enter':
   assert arg==lock;events.append((tag,get(lock+44)));ret=entercode
  elif tag=='leave':
   assert arg==lock;events.append((tag,get(lock+44)))
  elif tag=='delete':
   assert arg==sample;events.append((tag,bytes(m.mem_read(sample,60)).hex()))
  else:
   events.append((tag,arg));m.reg_write(X.UC_X86_REG_EIP,end);m.emu_stop();return
  m.reg_write(X.UC_X86_REG_EAX,ret);m.reg_write(X.UC_X86_REG_EIP,get(esp));m.reg_write(X.UC_X86_REG_ESP,esp+4)
 for a,t in [(enter,'enter'),(leave,'leave'),(delete,'delete'),(err,'error')]:u.hook_add(UC_HOOK_CODE,boundary,t,begin=a,end=a)
 rng=random.Random((0x414d30)^PROBE_SEED);dg=hashlib.sha256();errors=normal=empty=0
 for j in range(256):
  arg=0 if j%7==0 else sample;entercode=2 if j%5==0 else 0;depth=0x7fffffff if j%11==0 else (j%3)+1
  u.mem_write(mu,rng.randbytes(96));put(lock+44,depth);u.mem_write(sample,rng.randbytes(60));events=[];u.mem_write(sp,pk(end)+pk(arg));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,ob);u.emu_start(ep,end,count=10000);assert u.reg_read(X.UC_X86_REG_EIP)==end
  error=bool(events and events[-1][0]=='error')
  if not error:assert u.reg_read(X.UC_X86_REG_ESP)==sp+8
  snapshot=(events,bytes(u.mem_read(mu,96)),bytes(u.mem_read(sample,60)),error)
  if ref:refs[j]=snapshot
  else:assert snapshot==refs[j],(l,j,snapshot[0],refs[j][0])
  dg.update(repr(snapshot).encode());errors+=error;empty+=arg==0;normal+=bool(arg and not error)
 out[l]=dict(body_coverage=len(seen),cases=256,normal=normal,errors=errors,null=empty,digest=dg.hexdigest());print(l,out[l],flush=True)
save(q/'laser-unified-curve-return-static.json',stat,replace=True);save(q/'laser-unified-curve-return-replay.json',out,replace=True)
