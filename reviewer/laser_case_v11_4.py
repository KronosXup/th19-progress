from laser_behavior_runtime_v11 import *
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import pefile,struct,random,re,hashlib
q=Path('.');r=reference();base=0x4200000;pool=base+0x1000;outobj=base+0x2000;sp=base+0x6000;end=base+0x7000;desc=base+0x7100;pk=lambda x:struct.pack('<I',x&0xffffffff);refs={};result={}
roots=(0x414b00,0x414b70,0x414be0,0x414c50,0x4160c0);tys=('LaserInf','LaserInfiniteInf','LaserBeamInf','LaserCurveInf','LaserLineInf');sizes=(0x68,0x1978,0x2320,0x19b0,0x1f88);names=('?allocate_manager@LaserPool@@QAEPAVLaserInf@@PBD@Z','?infinite@LaserPool@@QAEPAVLaserDataInf@@PBD@Z','?beam@LaserPool@@QAEPAVLaserDataInf@@PBD@Z','?curve@LaserPool@@QAEPAVLaserDataInf@@PBD@Z','_field_new_line@4')
for l in ('original','ordered/A','ordered/B'):
 ref=l=='original'
 if ref:imgbase=r.base;data=r.data;ep=roots;alloc=0x4d6b50;vt=(0x5a897c,0x5a873c,0x5a86ac,0x5a87cc,0x5a885c)
 else:
  im=Image(q/l,'battle',l[-1]);imgbase=im.base;data=im.data
  def sym(n):return im.symbols[n]
  ep=tuple(sym(n) for n in names);alloc=sym('?do_allocate@debug_memory_resource@@UAEPAXII@Z');vt=tuple(sym('??_7'+t+'@@6B@')for t in tys)
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(imgbase,(len(data)+4095)&~4095);u.mem_write(imgbase,data);u.mem_map(base,0x8000);u.mem_map(0,4096);put=lambda a,x:u.mem_write(a,pk(x));get=lambda a:int.from_bytes(u.mem_read(a,4),'little')
 u.mem_write(desc,b'laser\0');u.hook_add(UC_HOOK_MEM_INVALID,lambda _,t,a,k,v,d:(print('fault',l,j,hex(a),hex(u.reg_read(X.UC_X86_REG_EIP)),flush=True),False)[1])
 def allocate(m,a,k,d):
  esp=m.reg_read(X.UC_X86_REG_ESP);sz=get(esp+4);align=get(esp+8);events.append((sz,align));assert sz==sizes[j%5]
  m.reg_write(X.UC_X86_REG_EAX,outobj);m.reg_write(X.UC_X86_REG_EIP,get(esp));m.reg_write(X.UC_X86_REG_ESP,esp+12)
 u.hook_add(UC_HOOK_CODE,allocate,begin=alloc,end=alloc)
 rng=random.Random((0x414b00)^PROBE_SEED);bad={};dig=hashlib.sha256();hist={};per=[hashlib.sha256() for _ in roots]
 for j in range(80):
  t=j%5;u.mem_write(outobj,rng.randbytes(sizes[t]));put(0,-1);events=[];u.mem_write(sp,pk(end)+pk(pool if t==4 else desc));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,pool);u.reg_write(X.UC_X86_REG_FPCW,0x37f);u.reg_write(X.UC_X86_REG_FPTAG,0xffff);u.reg_write(X.UC_X86_REG_FPSW,0);u.emu_start(ep[t],end,count=300000);assert u.reg_read(X.UC_X86_REG_EIP)==end and u.reg_read(X.UC_X86_REG_ESP)==sp+8 and u.reg_read(X.UC_X86_REG_EAX)==outobj
  # Normalize only the real derived vtable pointer, preserving other initialized state.
  state=bytearray(u.mem_read(outobj,sizes[t]));final_vt=int.from_bytes(state[:4],'little');assert final_vt==vt[t],(l,j,hex(final_vt),hex(vt[t]));state[:4]=pk(0);snapshot=(bytes(state),events)
  if ref:refs[j]=snapshot
  elif snapshot!=refs[j]:bad.setdefault(tys[t],[]).append(dict(case=j,alloc=events,original_alloc=refs[j][1],first=[(hex(i),a,b) for i,(a,b) in enumerate(zip(refs[j][0],snapshot[0]))if a!=b][:20],different=sum(a!=b for a,b in zip(refs[j][0],snapshot[0]))))
  dig.update(state);dig.update(repr(events).encode());per[t].update(state);per[t].update(repr(events).encode());hist[tys[t]]=events
 result[l]=dict(cases=80,bad={t:len(v)for t,v in bad.items()},first={t:v[0]for t,v in bad.items()},alloc=hist,digest=dig.hexdigest(),per_root={hex(a):dict(cases=16,digest=p.hexdigest()) for a,p in zip(roots,per)});print(l,result[l],flush=True)
save(q/'laser-unified-factory-behavior-diagnostic.json',result,replace=True)
