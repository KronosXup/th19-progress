from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import random,struct,hashlib
q=Path('.');r=reference();base=0x4200000;ob=base+0x1000;positions=base+0x4000;arena=base+0x7000;manager=base+0x7400;marks=base+0x8000;speed=base+0x9000;sp=base+0xc000;end=base+0xe000;pk=lambda x:struct.pack('<I',x&0xffffffff);pf=lambda x:struct.pack('<f',x)
out={};refstates={}
for l in ['original','ordered/A','ordered/B']:
 ref=l=='original';im=r if ref else Image(q/l,'battle',l[-1]);vt=0x5a87cc if ref else im.symbols['??_7LaserCurveInf@@6B@'];assert rtti(im,vt)=='.?AVLaserCurveInf@@';ep=im.ptr(vt+14*4);assert vt+14*4 in im.reloc and (not ref or ep==0x525270)
 child=0x530df0 if ref else im.symbols['?create@LaserInf@@QAEHHPAX@Z'];n=972 if ref else im.procs[ep][0][1]
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(base,0x10000)
 put=lambda a,x:u.mem_write(a,pk(x));get=lambda a:int.from_bytes(u.mem_read(a,4),'little')
 put(arena+0x14,manager);speedtab=0x596da0 if ref else im.symbols['_speed_slots']
 seen=set();u.hook_add(UC_HOOK_CODE,lambda _,a,k,d:seen.update(range(a-ep,a-ep+k)),begin=ep,end=ep+n-1)
 calls=[];writes=[]
 def create(u,a,k,d):
  esp=u.reg_read(X.UC_X86_REG_ESP);assert u.reg_read(X.UC_X86_REG_ECX)==manager and get(esp+4)==2
  data=bytes(u.mem_read(get(esp+8),0x46c));assert int.from_bytes(data[0x458:0x45c],'little')==ob+0x1970
  calls.append(data.hex());u.reg_write(X.UC_X86_REG_EAX,0x10000+len(calls));u.reg_write(X.UC_X86_REG_EIP,get(esp));u.reg_write(X.UC_X86_REG_ESP,esp+12)
 u.hook_add(UC_HOOK_CODE,create,begin=child,end=child)
 u.hook_add(UC_HOOK_MEM_WRITE,lambda _,t,a,k,v,d:writes.append((a-ob,k,v)),begin=ob,end=ob+0x19af)
 rng=random.Random((0x525270)^PROBE_SEED);dg=hashlib.sha256();children=0;shrunk=0;early=0
 for j in range(512):
  u.mem_write(ob,rng.randbytes(0x19b0));sample=rng.randbytes(32*64);u.mem_write(positions,sample)
  count=[0,1,3,4,7,8,16,31,63][j%9];mode=(j//9)%2
  pattern=[0,1,2,3,4,5,6,7][(j//18)%8]
  if pattern==0:ms=bytes([0])*count
  elif pattern==1:ms=bytes([1])*count
  elif pattern==2:ms=bytes(i<3 for i in range(count))
  elif pattern==3:ms=bytes(i>=3 for i in range(count))
  elif pattern==4:ms=bytes(i%4==0 for i in range(count))
  elif pattern==5:ms=bytes(i%9 in (2,3,4)for i in range(count))
  elif pattern==6:ms=bytes((i//5)%2 for i in range(count))
  else:ms=bytes(rng.randrange(2)for i in range(count))
  u.mem_write(marks,ms+bytes(512-count));put(ob,vt);put(ob+0x8a8,count);put(ob+0x1964,mode);put(ob+0x1968,positions);put(ob+0x880,arena)
  put(ob+0x4c,7);put(ob+0x50,9);u.mem_write(ob+0x54,pf(9.5));put(ob+0x58,(j//72)%3);put(ob+0x5c,1)
  u.mem_write(speed,pf([0.5,1.,2.][j%3]));put(speedtab,speed if j%2 else 0)
  calls.clear();writes.clear();u.mem_write(sp,pk(end)+pk(marks)+pk(count));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,ob);u.reg_write(X.UC_X86_REG_EFLAGS,2);u.reg_write(X.UC_X86_REG_MXCSR,0x1f80)
  u.emu_start(ep,end,count=200000);rv=u.reg_read(X.UC_X86_REG_EAX);assert u.reg_read(X.UC_X86_REG_ESP)==sp+12 and rv in [0,1]
  state=bytearray(u.mem_read(ob,0x19b0));struct.pack_into('<I',state,0,0);packet=bytes(u.mem_read(positions,32*64));mask=bytes(u.mem_read(marks,512))
  evidence=(bytes(state),packet,mask,rv,tuple(calls),tuple(writes))
  if ref:refstates[j]=evidence
  else:
   original=refstates[j]
   if original!=evidence:
    print('first mismatch',l,j,count,mode,pattern,[(i,[(k,x,y)for k,(x,y)in enumerate(zip(z,evidence[i]))if x!=y][:15])if isinstance(z,bytes) else (i,z,evidence[i])for i,z in enumerate(original)if z!=evidence[i]],flush=True);raise AssertionError((l,j))
  dg.update(state);dg.update(packet);dg.update(mask);dg.update(repr((rv,calls,writes)).encode());children+=len(calls);shrunk+=get(ob+0x8a8)!=count;early+=rv
 out[l]=dict(entry=hex(ep),body=n,coverage=len(seen),cases=512,children=children,shrunk=shrunk,early_return=early,digest=dg.hexdigest());print(l,out[l],flush=True)
assert len({z['digest']for z in out.values()})==1
save(q/'laser-unified-curve-sections-replay.json',out,replace=True)
