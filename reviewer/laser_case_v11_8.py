from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,random,hashlib
q=Path.cwd();r=reference();symbol='?allocate@memory_resource@pmr@std@@QAEPAXII@Z';root=0x401dc0;space=0x4200000;obj=space+0x1000;sp=space+0x2000;end=space+0x3000;result={};refs={};pk=lambda x:struct.pack('<I',x&0xffffffff)
for l in ('original','ordered/A','ordered/B'):
 original=l=='original';im=r if original else Image(q/l,'battle',l[-1]);ep=root if original else im.symbols[symbol];vt=0x5a7220 if original else im.symbols['??_7debug_memory_resource@@6B@'];da=0x4d6b50 if original else im.symbols['?do_allocate@debug_memory_resource@@UAEPAXII@Z'];lock=0x62ad48 if original else im.symbols['_curve_slot_mutexes']+48;assert rtti(im,vt)=='.?AVdebug_memory_resource@@' and vt+4 in im.reloc and im.ptr(vt+4)==da;assert im.read(ep,16)==r.read(root,16)
 if not original:assert im.procs[ep]==[('std::pmr::memory_resource::allocate',9)] and min(x-ep for x in im.starts if x>ep)==16
 en=0x46230c if original else im.symbols['_enter'];le=0x46231d if original else im.symbols['_leave'];err=0x4627e2 if original else im.symbols['_raise_error'];new=0x4633bd if original else im.symbols['??2@YAPAXI@Z'];u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(0,4096);u.mem_map(space,0x4000);get=lambda a:int.from_bytes(u.mem_read(a,4),'little');put=lambda a,v:u.mem_write(a,pk(v));seen=set();u.hook_add(UC_HOOK_CODE,lambda m,a,k,d:seen.update(range(a-ep,a-ep+k)),begin=ep,end=ep+8)
 def real_alloc(m,a,k,d):
  esp=m.reg_read(X.UC_X86_REG_ESP);assert m.reg_read(X.UC_X86_REG_ECX)==obj and get(esp+4)==n and get(esp+8)==alignment;events.append(('virtual_allocate',n,alignment))
 u.hook_add(UC_HOOK_CODE,real_alloc,begin=da,end=da)
 def boundary(m,a,k,tag):
  esp=m.reg_read(X.UC_X86_REG_ESP);arg=get(esp+4);val=0
  if tag=='enter':assert arg==lock;events.append(('enter',get(lock+44)));val=entercode
  elif tag=='leave':assert arg==lock;events.append(('leave',get(lock+44)))
  elif tag=='new':assert arg==n;events.append(('operator_new',n));val=space+0x3500
  else:assert arg in (5,6);events.append(('error',arg));m.reg_write(X.UC_X86_REG_EIP,end);m.emu_stop();return
  m.reg_write(X.UC_X86_REG_EIP,get(esp));m.reg_write(X.UC_X86_REG_ESP,esp+4);m.reg_write(X.UC_X86_REG_EAX,val)
 for a,t in ((en,'enter'),(le,'leave'),(new,'new'),(err,'error')):u.hook_add(UC_HOOK_CODE,boundary,t,begin=a,end=a)
 rng=random.Random((root)^PROBE_SEED);h=hashlib.sha256();errors=0;normal=0
 for j in range(256):
  n=rng.choice([4,16,52,64,104,6520,8992,6576,8072,4096]);alignment=rng.choice([1,2,4,8,16,32]);entercode=3 if j%7==0 else 0;put(lock+44,0x7fffffff if j%11==0 else j%4);put(obj,vt);put(0,-1);events=[];u.mem_write(sp,pk(end)+pk(n)+pk(alignment));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,obj);u.emu_start(ep,end,count=10000);assert u.reg_read(X.UC_X86_REG_EIP)==end
  iserr=events[-1][0]=='error';errors+=iserr;normal+=not iserr
  if not iserr:assert u.reg_read(X.UC_X86_REG_ESP)==sp+12 and u.reg_read(X.UC_X86_REG_EAX)==space+0x3500
  snap=(get(lock+44),tuple(events),iserr)
  if original:refs[j]=snap
  else:assert refs[j]==snap,(l,j,snap,refs[j])
  h.update(repr(snap).encode())
 assert seen==set(range(9));result[l]=dict(body=9,span=16,pdb=None if original else 9,different=0,coverage=9,cases=256,normal=normal,errors=errors,digest=h.hexdigest(),entry=hex(ep),actual_virtual_target=hex(da));print(l,result[l],flush=True)
save(q/'memory-resource-allocate-static-behavior.json',result,replace=True)
