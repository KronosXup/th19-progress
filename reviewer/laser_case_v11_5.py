from laser_behavior_runtime_v11 import *
from native_identity import rtti
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from laser_behavior_runtime_v11 import TracedUc as Uc
from unicorn import x86_const as X
import math,struct,random,hashlib
q=Path.cwd();r=reference();base=0x4200000;ob=base+0x1000;pt=base+0x4000;sp=base+0x6000;end=base+0x8000;pk=lambda x:struct.pack('<I',x&0xffffffff);pf=lambda x:struct.pack('<f',x);bits=lambda x:int.from_bytes(pf(x),'little')
out={};static={}
for l in ['original','ordered/A','ordered/B']:
 ref=l=='original';im=r if ref else Image(q/l,'battle',l[-1]);vt=0x5a87cc if ref else im.symbols['??_7LaserCurveInf@@6B@'];assert rtti(im,vt)=='.?AVLaserCurveInf@@';ep=im.ptr(vt+19*4);assert vt+19*4 in im.reloc and (not ref or ep==0x523f70)
 def target(a,p):return a+p+4+int.from_bytes(im.read(a+p,4),'little',signed=True)
 rot=target(ep,84);rawrot=im.read(rot,92)
 fields=[(13,'rel32',0x402780,'?clear@Vec@@QAEPAU1@XZ'),(21,'rel32',0x402780,'?clear@Vec@@QAEPAU1@XZ'),(41,'rel32',0x403b00,'??GVec@@QBE?AU0@ABU0@@Z'),(73,'abs32',0x5aa690,None),(84,'rel32',0x4d5db0,'?rotate_xy@@YAXPAUVec@@PBU1@M@Z'),(177,'abs32',0x5aa280,None),(214,'abs32',0x5aa690,None),(222,'abs32',0x5aa280,None)]
 # Both actual trig calls inside the real rotation helper are independently matched below.
 from capstone import Cs,CS_ARCH_X86,CS_MODE_32
 md=Cs(CS_ARCH_X86,CS_MODE_32);calls=[(i.address-rot+1,int(i.op_str,16))for i in md.disasm(rawrot,rot)if i.mnemonic=='call'];assert len(calls)==2
 if not ref:
  sym='?point_overlap@LaserCurveInf@@UAEHPBUVec@@M@Z';assert im.symbols[sym]==ep and im.procs[ep]==[('LaserCurveInf::point_overlap',247)] and im.units[sym]=='beam_legacy.obj' and min(x-ep for x in im.starts if x>ep)==256
  expect=bytearray(r.read(0x523f70,256));records=[]
  for p,k,a,nm in fields:
   if k=='rel32':
    assert r.read(0x523f70+p-1,1)==im.read(ep+p-1,1)==b'\xe8';dst=im.symbols[nm];assert dst==target(ep,p);z=dst-ep-p-4
   else:
    assert 0x523f70+p in r.reloc and ep+p in im.reloc and r.ptr(0x523f70+p)==a
    dst=im.ptr(ep+p);assert r.read(a,16 if a==0x5aa690 else 4)==im.read(dst,16 if a==0x5aa690 else 4);z=dst
   expect[p:p+4]=pk(z);records.append((p,k,hex(a),nm,hex(dst)))
  assert expect==im.read(ep,256)
  for a,addr,size,nm in [(0x402780,target(ep,13),32,'Vec::clear'),(0x403b00,target(ep,41),64,'Vec::operator-')]:
   assert r.read(a,size)==im.read(addr,size)
  old=bytearray(r.read(0x4d5db0,96))
  for p,dst in calls:old[p:p+4]=pk(dst-rot-p-4)
  assert old==im.read(rot,96)
  static[l]=dict(entry=hex(ep),slot=19,body=247,span=256,successor='0x524070',unit='beam_legacy.obj',fields=records,helpers=['0x402780','0x403b00','0x4d5db0'],different=0)
 u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(base,0xa000)
 seen=set();rot_seen=set();u.hook_add(UC_HOOK_CODE,lambda _,a,n,d:seen.update(range(a-ep,a-ep+n)),begin=ep,end=ep+246);u.hook_add(UC_HOOK_CODE,lambda _,a,n,d:rot_seen.update(range(a-rot,a-rot+n)),begin=rot,end=rot+91)
 events=[]
 def trig(u,a,n,func):
  esp=u.reg_read(X.UC_X86_REG_ESP);raw=u.reg_read(X.UC_X86_REG_XMM0)&0xffffffff;v=struct.unpack('<f',pk(raw))[0];events.append((func,raw));z=math.sin(v)if func=='sin'else math.cos(v)
  u.reg_write(X.UC_X86_REG_XMM0,bits(z));u.reg_write(X.UC_X86_REG_EIP,int.from_bytes(u.mem_read(esp,4),'little'));u.reg_write(X.UC_X86_REG_ESP,esp+4)
 for (_,f),fn in zip(calls,['sin','cos']):u.hook_add(UC_HOOK_CODE,trig,fn,begin=f,end=f)
 writes=[];u.hook_add(UC_HOOK_MEM_WRITE,lambda _,t,a,n,v,d:writes.append((a-ob,n,v)),begin=ob,end=ob+0x19af)
 rng=random.Random((0x523f70)^PROBE_SEED);dg=hashlib.sha256();hit=0
 for j in range(768):
  state=bytearray(rng.randbytes(0x19b0));x=rng.randrange(-20,21);y=rng.randrange(-20,21);z=rng.randrange(-40,41);u.mem_write(ob,bytes(state));u.mem_write(ob+0x60,pf(x)+pf(y)+pf(z));heading=[0.,-0.,.2,-.3,math.pi/4,-math.pi/2,2.5,-2.2,9.][j%9];extent=[0.,1.,4.,12.,40.,100.][(j//9)%6];width=[0.,1.,3.,10.,40.][(j//54)%5];radius=[0.,1.,3.,5.][(j//7)%4];u.mem_write(ob+0x78,pf(heading)+pf(extent)+pf(width))
  targetpoint=pf(x+rng.randrange(-15,16))+pf(y+rng.randrange(-15,16))+pf(rng.randrange(-40,41));u.mem_write(pt,targetpoint);initial=bytes(u.mem_read(ob,0x19b0))
  events.clear();writes.clear();u.mem_write(sp,pk(end)+pk(pt)+pf(radius));u.reg_write(X.UC_X86_REG_ESP,sp);u.reg_write(X.UC_X86_REG_ECX,ob);u.reg_write(X.UC_X86_REG_EFLAGS,2);u.reg_write(X.UC_X86_REG_MXCSR,0x1f80)
  u.emu_start(ep,end,count=10000);rv=u.reg_read(X.UC_X86_REG_EAX);assert u.reg_read(X.UC_X86_REG_ESP)==sp+12 and rv in (0,2) and len(events)==2 and not writes and initial==u.mem_read(ob,0x19b0) and targetpoint==u.mem_read(pt,12)
  hit+=rv==2;dg.update(initial);dg.update(targetpoint);dg.update(repr((events,rv)).encode())
 assert len(seen)==247 and len(rot_seen)==92
 out[l]=dict(cases=768,coverage=len(seen),rotation_coverage=len(rot_seen),hit=hit,digest=dg.hexdigest());print(l,out[l],flush=True)
assert len({z['digest']for z in out.values()})==1
save(q/'curve-point-static.json',static,replace=True);save(q/'curve-point-replay.json',out,replace=True)
