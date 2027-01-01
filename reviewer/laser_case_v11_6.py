from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import struct,hashlib,random
q=Path.cwd();r=reference();space=0x4200000;pool=space+0x1000;obj=space+0x1100;target=space+0x3000;sp=space+0x6000;end=space+0x7000;gframe=space+0x6500;pk=lambda x:struct.pack('<I',x&0xffffffff);roots=(0x414e50,0x414f00,0x414fb0,0x414d80);types=('LaserInfiniteInf','LaserBeamInf','LaserCurveInf','LaserInf');sizes=(6520,8992,6576,104);vts=(0x5a873c,0x5a86ac,0x5a87cc,0x5a897c);guards=(0x4152a0,0x415230,0x4151c0,0x415150);out={};refs={}
for l in ('original','ordered/A','ordered/B'):
 orig=l=='original';im=r if orig else Image(q/l,'battle',l[-1]);vt=0x5a7220 if orig else im.symbols['??_7debug_memory_resource@@6B@'];da=0x4d6b50 if orig else im.symbols['?do_allocate@debug_memory_resource@@UAEPAXII@Z'];dd=0x4d6af0 if orig else im.symbols['?do_deallocate@debug_memory_resource@@UAEXPAXII@Z'];de=0x401f40 if orig else im.symbols['?deallocate@memory_resource@pmr@std@@QAEXQAXII@Z'];lock=0x62ad48 if orig else im.symbols['_curve_slot_mutexes']+48;assert rtti(im,vt)=='.?AVdebug_memory_resource@@' and vt+8 in im.reloc and im.ptr(vt+8)==dd;assert im.read(de,16)==r.read(0x401f40,16)
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(0,4096);u.mem_map(space,0x8000);get=lambda a:int.from_bytes(u.mem_read(a,4),'little');put=lambda a,v:u.mem_write(a,pk(v));en=0x46230c if orig else im.symbols['_enter'];le=0x46231d if orig else im.symbols['_leave'];err=0x4627e2 if orig else im.symbols['_raise_error'];delete=0x4633ed if orig else im.symbols['??3@YAXPAX@Z'];results={};de_seen=set();u.hook_add(UC_HOOK_CODE,lambda m,a,k,d:de_seen.update(range(a-de,a-de+k)),begin=de,end=de+8)
 def allocate(m,a,k,d):
  esp=m.reg_read(X.UC_X86_REG_ESP);assert m.reg_read(X.UC_X86_REG_ECX)==obj and get(esp+4)==sizes[i] and get(esp+8)==(4 if i==3 else 8);events.append(('allocate',sizes[i],4 if i==3 else 8));m.reg_write(X.UC_X86_REG_EAX,target);m.reg_write(X.UC_X86_REG_EIP,get(esp));m.reg_write(X.UC_X86_REG_ESP,esp+12)
 u.hook_add(UC_HOOK_CODE,allocate,begin=da,end=da)
 def actual_deallocate(m,a,k,d):
  esp=m.reg_read(X.UC_X86_REG_ESP);assert m.reg_read(X.UC_X86_REG_ECX)==obj and get(esp+4)==target and get(esp+8)==release_size and get(esp+12)==release_alignment;events.append(('deallocate',release_size,release_alignment))
 u.hook_add(UC_HOOK_CODE,actual_deallocate,begin=dd,end=dd)
 def boundary(m,a,k,t):
  esp=m.reg_read(X.UC_X86_REG_ESP);arg=get(esp+4);val=0
  if t=='enter':assert arg==lock;events.append((t,get(lock+44)));val=entercode
  elif t=='leave':assert arg==lock;events.append((t,get(lock+44)))
  elif t=='delete':assert arg==target;events.append((t,))
  else:assert arg in (5,6);events.append(('error',arg));m.reg_write(X.UC_X86_REG_EIP,end);m.emu_stop();return
  m.reg_write(X.UC_X86_REG_EIP,get(esp));m.reg_write(X.UC_X86_REG_ESP,esp+4);m.reg_write(X.UC_X86_REG_EAX,val)
 for a,t in ((en,'enter'),(le,'leave'),(delete,'delete'),(err,'error')):u.hook_add(UC_HOOK_CODE,boundary,t,begin=a,end=a)
 u.hook_add(UC_HOOK_MEM_INVALID,lambda m,k,a,s,v,d:(print('fault',l,i,j,hex(a),hex(m.reg_read(X.UC_X86_REG_EIP)),flush=True),False)[1]);rng=random.Random((0x414e50)^PROBE_SEED)
 for i,(a,t,sz,gv) in enumerate(zip(roots,types,sizes,guards)):
  sym=next(k for k in im.symbols if k.startswith('?create@?$LaserObjectAllocator@V'+t+'@@')) if not orig else None;ep=a if orig else im.symbols[sym];vt2=vts[i] if orig else im.symbols['??_7'+t+'@@6B@'];assert rtti(im,vt2)=='.?AV'+t+'@@';eh=im.ptr(ep+6);fi=im.ptr(eh+20);uw=im.ptr(fi+8);uf=im.ptr(uw+4);visited=set();hnd=u.hook_add(UC_HOOK_CODE,lambda m,a,k,d:visited.update(range(a-ep,a-ep+k)),begin=ep,end=ep+(207 if i==3 else 162));h=hashlib.sha256()
  # Genuine direct create success: all construction operations execute.
  for j in range(256):
   put(0,-1);put(obj,vt);put(pool,obj);u.mem_write(target,rng.randbytes(sz));u.mem_write(sp,pk(end));u.reg_write(X.UC_X86_REG_ECX,pool);u.reg_write(X.UC_X86_REG_ESP,sp);events=[];u.emu_start(ep,end,count=300000);assert u.reg_read(X.UC_X86_REG_EIP)==end and u.reg_read(X.UC_X86_REG_EAX)==target and u.reg_read(X.UC_X86_REG_ESP)==sp+4 and get(target)==vt2 and events==[('allocate',sz,4 if i==3 else 8)];snap=bytes(u.mem_read(target+4,sz-4))
   if orig:refs[i,j]=snap
   else:assert refs[i,j]==snap,(l,i,j)
   h.update(snap)
  u.hook_del(hnd);assert visited==(set(range(208))-set(range(0xa0,0xb7)) if i==3 else set(range(163))-set(range(0x70,0x8a))),sorted(set(range(208 if i==3 else 163))-visited)
  # Actual C++ EH funclet called on prepared original stack context; not claiming runtime unwind injection.
  uh=hashlib.sha256();normal=empty=error=0
  for j in range(256):
   put(0,-1);put(obj,vt);live=j%5!=0;put(gframe-(0x40 if i==3 else 0x24),obj if live else 0);put(gframe-(0x3c if i==3 else 0x20),target);entercode=3 if j%7==0 else 0;put(lock+44,0x7fffffff if j%11==0 else j%4);u.mem_write(sp,pk(end));u.reg_write(X.UC_X86_REG_EBP,gframe);u.reg_write(X.UC_X86_REG_ESP,sp);events=[];release_size=sz;release_alignment=4 if i==3 else 8;u.emu_start(uf,end,count=16000);assert u.reg_read(X.UC_X86_REG_EIP)==end
   iserr=bool(events and events[-1][0]=='error');error+=iserr;empty+=not live;normal+=live and not iserr
   if not iserr:assert u.reg_read(X.UC_X86_REG_ESP)==sp+4
   if not live:assert not events
   snap=(tuple(events),get(lock+44),iserr)
   if orig:refs[i,256+j]=snap
   else:assert refs[i,256+j]==snap,(l,i,j,snap,refs[i,256+j]);
   uh.update(repr(snap).encode())
  results[hex(a)]=dict(create_cases=256,normal_path_covered=len(visited),guard_conditional_unexecuted=sorted(set(range(208 if i==3 else 163))-visited),create_digest=h.hexdigest(),actual_unwind_funclet_cases=256,unwind_normal=normal,unwind_null_guard=empty,unwind_errors=error,unwind_digest=uh.hexdigest(),funclet=hex(uf));print(l,hex(a),results[hex(a)],flush=True)
 # Direct generic PMR release method, real virtual body, arbitrary sizes/alignments.
 h=hashlib.sha256();normal=error=0
 for j in range(256):
  put(0,-1);put(obj,vt);entercode=3 if j%7==0 else 0;put(lock+44,0x7fffffff if j%11==0 else j%4);release_size=rng.randrange(0xffffffff);release_alignment=rng.choice([1,2,4,8,16,32]);u.mem_write(sp,pk(end)+pk(target)+pk(release_size)+pk(release_alignment));u.reg_write(X.UC_X86_REG_ECX,obj);u.reg_write(X.UC_X86_REG_ESP,sp);events=[];u.emu_start(de,end,count=16000);assert u.reg_read(X.UC_X86_REG_EIP)==end;iserr=events[-1][0]=='error';error+=iserr;normal+=not iserr
  if not iserr:assert u.reg_read(X.UC_X86_REG_ESP)==sp+16
  snap=(tuple(events),get(lock+44),iserr)
  if orig:refs['de',j]=snap
  else:assert refs['de',j]==snap,(l,j,snap,refs['de',j]);
  h.update(repr(snap).encode())
 assert de_seen==set(range(9));results['0x401f40']=dict(cases=256,body=9,span=16,covered=9,normal=normal,errors=error,digest=h.hexdigest());print(l,'0x401f40',results['0x401f40'],flush=True);out[l]=results
save(q/'allocator-create-and-unwind-replay.json',out,replace=True)
