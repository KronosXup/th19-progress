from laser_behavior_runtime_v11 import *
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path.cwd();r=reference();s='??$forward_as_tuple@$$V@std@@YA?AV?$tuple@$$V@0@XZ';root=0x401a50;space=0x4200000;obj=space+0x1000;sp=space+0x2000;end=space+0x3000;pk=lambda x:struct.pack('<I',x&0xffffffff);refs={};out={}
for l in ('original','ordered/A','ordered/B'):
 orig=l=='original';im=r if orig else Image(q/l,'battle',l[-1]);ep=root if orig else im.symbols[s];assert im.read(ep,16)==r.read(root,16)
 if not orig:assert im.procs[ep]==[('std::forward_as_tuple<>',3)] and min(x-ep for x in im.starts if x>ep)==16
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(space,0x4000);rng=random.Random((root)^PROBE_SEED);dg=hashlib.sha256();visited=set();u.hook_add(UC_HOOK_CODE,lambda m,a,k,d:visited.update(range(a-ep,a-ep+k)),begin=ep,end=ep+2)
 for j in range(256):
  raw=rng.randbytes(64);p=obj+(j%32);u.mem_write(obj,raw);u.mem_write(sp,pk(end));u.reg_write(X.UC_X86_REG_ECX,p);u.reg_write(X.UC_X86_REG_ESP,sp);u.emu_start(ep,end,count=32);assert u.reg_read(X.UC_X86_REG_EIP)==end and u.reg_read(X.UC_X86_REG_ESP)==sp+4 and u.reg_read(X.UC_X86_REG_EAX)==p and bytes(u.mem_read(obj,64))==raw;dg.update(raw+pk(p))
 assert visited==set(range(3));out[l]=dict(body=3,span=16,cases=256,all3_covered=True,digest=dg.hexdigest(),entry=hex(ep));print(l,out[l],flush=True)
save(q/'empty-tuple-static-behavior.json',out,replace=True)
