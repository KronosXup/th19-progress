from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path.cwd();r=reference();symbol='??0debug_memory_resource@@QAE@XZ';root=0x401d60;record={};refs={};pk=lambda x:struct.pack('<I',x&0xffffffff);space=0x4210000;obj=space+0x1000;sp=space+0x2000;end=space+0x3000
for l in ('original','ordered/A','ordered/B'):
 original=l=='original';im=r if original else Image(q/l,'battle',l[-1]);ep=root if original else im.symbols[symbol];vt=0x5a7220 if original else im.symbols['??_7debug_memory_resource@@6B@'];assert rtti(im,vt)=='.?AVdebug_memory_resource@@';assert ep+2 in im.reloc and im.ptr(ep+2)==vt
 raw=bytearray(r.read(root,16));raw[2:6]=pk(vt);assert raw==im.read(ep,16)
 if not original:assert im.procs[ep]==[('debug_memory_resource::debug_memory_resource',9)] and min(x-ep for x in im.starts if x>ep)==16
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(space,0x4000);seen=set();u.hook_add(UC_HOOK_CODE,lambda m,a,k,d:seen.update(range(a-ep,a-ep+k)),begin=ep,end=ep+8);rng=random.Random((root)^PROBE_SEED);h=hashlib.sha256()
 for j in range(256):
  before=rng.randbytes(64);u.mem_write(obj-24,before);u.mem_write(sp,pk(end));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,obj);u.emu_start(ep,end,count=200);assert u.reg_read(X.UC_X86_REG_ESP)==sp+4 and u.reg_read(X.UC_X86_REG_EAX)==obj and u.reg_read(X.UC_X86_REG_EIP)==end
  state=bytearray(u.mem_read(obj-24,64));assert state[24:28]==pk(vt);state[24:28]=pk(0);assert state[:24]==before[:24] and state[28:]==before[28:]
  if original:refs[j]=state
  else:assert state==refs[j]
  h.update(state)
 assert seen==set(range(9));record[l]=dict(cases=256,span=16,body=9,full_coverage=9,digest=h.hexdigest(),entry=hex(ep),vtable=hex(vt),ref_slot=2,all_adjacent_bytes_preserved=True);print(l,record[l],flush=True)
save(q/'resource-ctor-static-behavior.json',record,replace=True)
