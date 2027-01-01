from laser_behavior_runtime_v11 import *
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path('.');r=reference();base=0x4100000;ob=base+0x1000;nodes=base+0x4000;fresh=base+0x6000;sp=base+0x8000;end=base+0x9000;p=lambda v:struct.pack("<I",v&0xffffffff);f=lambda v:struct.pack("<f",v);rd=lambda m,x:int.from_bytes(m.mem_read(x,4),"little");out={};refs={};static={}
for lab in ["original","ordered/A","ordered/B"]:
 ref=lab=="original";im=r if ref else Image(q/lab,"battle",lab[-1]);a=lambda v,s:v if ref else im.symbols[s];ctor=a(0x415d20,"??0CurveSample@@QAE@XZ");ep=a(0x415c60,"?append_segment@LaserCurveInf@@QAEPAUCurveSample@@M@Z");alloc=a(0x4d6b50,"?do_allocate@debug_memory_resource@@UAEPAXII@Z");n=146 if ref else im.procs[ep][0][1]
 if not ref:
  assert im.procs[ctor]==[("CurveSample::CurveSample",107)] and min(x-ctor for x in im.starts if x>ctor)==112 and im.read(ctor,112)==r.read(0x415d20,112);static[lab]=dict(body=107,span=112,different=0,address=hex(ctor),unit=im.units["??0CurveSample@@QAE@XZ"])
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(base,0x10000);u.mem_map(0,4096);put=lambda a,v:u.mem_write(a,p(v));put(0,-1);seen=set();cs=set();u.hook_add(UC_HOOK_CODE,lambda _,a,k,d:seen.update(range(a-ep,a-ep+k)),begin=ep,end=ep+n-1);u.hook_add(UC_HOOK_CODE,lambda _,a,k,d:cs.update(range(a-ctor,a-ctor+k)),begin=ctor,end=ctor+106)
 def allocate(m,a,k,d):
  esp=m.reg_read(X.UC_X86_REG_ESP);args=[rd(m,esp+4),rd(m,esp+8)];assert args==[60,4],(lab,j,args);events.append(args);m.reg_write(X.UC_X86_REG_EAX,fresh);m.reg_write(X.UC_X86_REG_EIP,rd(m,esp));m.reg_write(X.UC_X86_REG_ESP,esp+12)
 u.hook_add(UC_HOOK_CODE,allocate,begin=alloc,end=alloc)
 rng=random.Random((0x415d20)^PROBE_SEED);digest=hashlib.sha256()
 for j in range(256):
  u.mem_write(fresh,rng.randbytes(64));u.mem_write(sp,p(end));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,fresh);u.emu_start(ctor,end,count=1000);assert u.reg_read(X.UC_X86_REG_EAX)==fresh and u.reg_read(X.UC_X86_REG_ESP)==sp+4 and bytes(u.mem_read(fresh,60))==bytes(60)
  u.mem_write(ob,rng.randbytes(0x19b0));u.mem_write(nodes,rng.randbytes(8*64));u.mem_write(fresh,rng.randbytes(64));count=j%8;sentinel=ob+0x1970;put(sentinel,nodes if count else 0)
  for k in range(count):put(nodes+k*64,nodes+(k+1)*64 if k+1<count else 0);put(nodes+k*64+4,nodes+(k-1)*64 if k else sentinel)
  before=bytes(u.mem_read(fresh,64));time=[0.,.5,-2.5,100.,1e6][j%5];events=[];u.mem_write(sp,p(end));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,ob);u.reg_write(X.UC_X86_REG_XMM0,int.from_bytes(f(time),"little"));u.reg_write(X.UC_X86_REG_XMM1,int.from_bytes(f(time),"little"));u.emu_start(ep,end,count=20000);assert u.reg_read(X.UC_X86_REG_EIP)==end and u.reg_read(X.UC_X86_REG_ESP)==sp+4 and u.reg_read(X.UC_X86_REG_EAX)==fresh and rd(u,0)==0xffffffff and events==[[60,4]]
  last=nodes+(count-1)*64 if count else sentinel;assert rd(u,last)==fresh and rd(u,fresh+4)==last and rd(u,last+12)==rd(u,fresh+8)==int.from_bytes(f(time),"little") and bytes(u.mem_read(fresh+60,4))==before[60:]
  st=bytes(u.mem_read(ob,0x19b0))+bytes(u.mem_read(nodes,8*64))+bytes(u.mem_read(fresh,64));digest.update(st)
  if ref:refs[j]=st
  else:assert refs[j]==st,(lab,j)
 out[lab]=dict(append_body=n,append_coverage=len(seen),ctor_coverage=len(cs),cases=256,allocations=256,digest=digest.hexdigest());print(lab,out[lab],flush=True)
save(q/"laser-unified-curve-segment-append-replay.json",out,replace=True);save(q/"laser-unified-curve-segment-ctor-static.json",static,replace=True)
