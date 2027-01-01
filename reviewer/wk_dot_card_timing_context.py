import sys,json,hashlib,math,random,collections,struct
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,check
from vendor_map_narrow_image_v2 import NarrowVendorMapImage
from unicorn import *
from unicorn.x86_const import *
from struct import pack,unpack
ORIG=Image(Path('/reference/original.exe'))
OBJ=0x330100;PAUSE=0x340000;REPLAY=0x350000;SERIES=0x360000;H=0x100000;STACK=0x200000;SP=STACK+0xe000
REGS={UC_X86_REG_EBX:0x11883344,UC_X86_REG_ESI:0x44226588,UC_X86_REG_EDI:0x98776655,UC_X86_REG_EBP:0x33664455}
def signed(x):return (x+0x80000000)%0x100000000-0x80000000
def enc(a,b):return (((b+22+a)*1000+(a+66)-math.trunc((a+66)/1000)*1000)*100+(b+33)-math.trunc((b+33)/100)*100)&0xffffffff
class TimingMachine:
 def __init__(self,tag,mode):
  self.mode=mode;self.tag=tag;R=mode=='R';im=ORIG if R else NarrowVendorMapImage(Path('/artifacts/trial'+mode),'battle',mode);sy=im.symbols
  self.image=im;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
  for sec in im.pe.sections:
   a=im.base+sec.VirtualAddress;n=max(sec.SizeOfRawData,sec.Misc_VirtualSize)
   if n:m.mem_map(a,(n+4095)&~4095)
   if sec.SizeOfRawData:m.mem_write(a,im.read(a,sec.SizeOfRawData))
  for a,n in [(0,4096),(H,4096),(STACK,0x10000),(OBJ&~0xfff,0x1000),(PAUSE,0x1000),(REPLAY,0x1000),(SERIES,0x10000)]:m.mem_map(a,n)
  self.put=lambda a,v:m.mem_write(a,pack('<I',v&0xffffffff));self.d=lambda a:unpack('<I',m.mem_read(a,4))[0];w=self.put
  self.putd=lambda a,v:m.mem_write(a,pack('<d',v));self.getd=lambda a:unpack('<d',m.mem_read(a,8))[0];self.putq=lambda a,v:m.mem_write(a,pack('<Q',v&0xffffffffffffffff))
  w(0,0xffffffff)
  A=lambda a,n:a if R else sy[n]
  N=lambda a,n:a if R else sy[next(k for k in sy if k.startswith(n))]
  self.root=N(0x4f6c60,'?settleTiming@CardInf@@');self.encoder=N(0x40e550,'?encodeTiming@CardInf@@');self.clock=N(0x4b5920,'?sample@FrameClock@@')
  self.floor=A(0x47a510,'_floor');self.fmod=A(0x47a060,'_fmod');self.converter=A(0x56c010,'__ltod3')
  self.lock=A(0x62ae08,'_timer_lock');self.freq=A(0x62ce68,'_counter_frequency');self.start=A(0x62ce70,'_counter_start');self.base=A(0x62eed0,'_time_base');self.pause=A(0x5d1a54,'_pause_state');self.replay=A(0x5d1bfc,'_timing_replay');self.cfg=A(0x62ba88,'_cfg_global')
  self.sse2=A(0x639150,'___use_sse2_mathfcns')
  w(A(0x5c3d80,'___security_cookie'),0x3355aa87);w(A(0x5d0d58,'___isa_available'),0)
  if not R:w(sy['___isa_inverted'],0xffffffff)
  self.cov={k:set() for k in ('root','encoder','clock')}
  sizes={'root':552,'encoder':67,'clock':283}if R else {k:im.procs[getattr(self,k)][0][1]for k in self.cov}
  self.events=[];self.writes=[];self.held=False;self.tick=0;self.capture=False;self.conversions=0;self.encoder_blocks=set()
  def addblock(vm,a,n,_):self.encoder_blocks.add((a-self.encoder,n))
  m.hook_add(UC_HOOK_BLOCK,addblock,begin=self.encoder,end=self.encoder+66)
  def conversion(vm,a,n,_):self.conversions+=1
  m.hook_add(UC_HOOK_CODE,conversion,begin=self.converter,end=self.converter)
  def coverage(vm,a,n,k):self.cov[k].update(range(a-getattr(self,k),a-getattr(self,k)+n))
  for k,n in sizes.items():m.hook_add(UC_HOOK_CODE,coverage,k,begin=getattr(self,k),end=getattr(self,k)+n-1)
  def event(vm,a,n,k):
   if not self.capture:return
   sp=vm.reg_read(UC_X86_REG_ESP);cx=vm.reg_read(UC_X86_REG_ECX)
   if k=='clock':v=()
   elif k=='encoder':v=(cx,signed(self.d(sp+4)),signed(self.d(sp+8)))
   elif k=='floor':v=(bytes(m.mem_read(sp+4,8)).hex(),)
   else:v=(bytes(m.mem_read(sp+4,8)).hex(),bytes(m.mem_read(sp+12,8)).hex())
   self.events.append((k,*v))
  for k in ('clock','encoder','floor','fmod'):
   a=getattr(self,k);m.hook_add(UC_HOOK_CODE,event,k,begin=a,end=a)
  def wr(vm,k,a,n,v,_):
   if not self.capture:return
   if OBJ<=a and a+n<=OBJ+0xc8:self.writes.append(('object',a-OBJ,n,v&((1<<(8*n))-1)))
   elif self.cfg<=a and a+n<=self.cfg+4:self.writes.append(('cfg',a-self.cfg,n,v&((1<<(8*n))-1)))
   elif self.base<=a and a+n<=self.base+8:self.writes.append(('base',a-self.base,n,v&((1<<(8*n))-1)))
  m.hook_add(UC_HOOK_MEM_WRITE,wr)
  def api(vm,a,n,k):
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:self.d(sp+4*i);pop=0;rv=0
   if k=='GetCurrentThreadId':rv=0x318
   elif k in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive'):
    ptr=arg(1);assert ptr==self.lock+8,(k,hex(ptr),hex(self.lock));pop=1
    if k=='ReleaseSRWLockExclusive':assert self.held;self.held=False;w(ptr,0)
    else:assert not self.held;self.held=True;w(ptr,1);rv=int(k=='TryAcquireSRWLockExclusive')
   elif k=='QueryPerformanceCounter':self.putq(arg(1),self.tick);rv=1;pop=1
   elif k=='timeGetTime':rv=self.tick&0xffffffff
   else:raise AssertionError(k)
   if self.capture:self.events.append(('os',k,self.tick if k in ('QueryPerformanceCounter','timeGetTime')else None))
   vm.reg_write(UC_X86_REG_EAX,rv);vm.reg_write(UC_X86_REG_ESP,sp+4+4*pop);vm.reg_write(UC_X86_REG_EIP,arg(0))
  for i,(dll,k)in enumerate((('kernel32.dll','GetCurrentThreadId'),('kernel32.dll','AcquireSRWLockExclusive'),('kernel32.dll','ReleaseSRWLockExclusive'),('kernel32.dll','TryAcquireSRWLockExclusive'),('kernel32.dll','QueryPerformanceCounter'),('winmm.dll','timeGetTime'))):
   addrs=[a for a,v in im.imports.items()if v==(dll,k)];assert len(addrs)==1,(tag,mode,k,addrs)
   a=H+0x100+i*16;w(addrs[0],a);m.hook_add(UC_HOOK_CODE,api,k,begin=a,end=a)
 def call(self,addr,args=(),pop=0):
  m=self.m;w=self.put;w(SP,H)
  for i,x in enumerate(args):w(SP+4+4*i,x)
  m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,OBJ);m.reg_write(UC_X86_REG_EDX,0x55aa3344);m.reg_write(UC_X86_REG_EFLAGS,2);m.reg_write(UC_X86_REG_MXCSR,0x1f80);m.reg_write(UC_X86_REG_FPCW,0x037f);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_FPSW,0)
  for k,v in REGS.items():m.reg_write(k,v)
  try:m.emu_start(addr,H,count=4000000)
  except UcError as e:raise RuntimeError((self.tag,self.mode,hex(addr),hex(m.reg_read(UC_X86_REG_EIP)),self.events[-8:],str(e)))from e
  assert m.reg_read(UC_X86_REG_EIP)==H and m.reg_read(UC_X86_REG_ESP)==SP+4+4*pop and all(m.reg_read(k)==v for k,v in REGS.items())
 def clean(self,seed):
  rr=random.Random(seed);m=self.m;self.capture=False;m.mem_write(OBJ,rr.randbytes(0xc8));m.mem_write(self.lock,bytes(48));self.put(self.lock,0x102);self.put(self.lock+40,0xffffffff);self.held=False
  self.events.clear();self.writes.clear()
 def encode(self,a,b,seed):
  self.clean(seed);self.capture=True;old=bytes(self.m.mem_read(OBJ,0xc8));self.call(self.encoder,(a,b),2);self.capture=False;state=bytes(self.m.mem_read(OBJ,0xc8))
  assert state[:0xa8]==old[:0xa8]and state[0xac:]==old[0xac:] and self.d(OBJ+0xa8)==enc(a,b)
  return (state.hex(),self.writes.copy(),self.events.copy())
 def run(self,j,seed):
  self.clean(seed);rr=random.Random(seed);m=self.m;w=self.put;self.putq(self.freq,0 if j%9==4 else 1000000);self.putq(self.start,100000);self.putd(self.base,0.)
  target=[0.,0.004,0.00835,0.01669,0.0167,0.018,0.111,0.99991,1.50,12.34567,999.999,1000.25,-0.01,-1.5,0.5][j%15]
  kind=(j//15)%8;active=kind==0 or kind==1;tracked=kind!=0 and kind!=2
  flags=(rr.getrandbits(16)&~0x41)|(1 if active else 0)|(0x40 if tracked else 0)
  w(OBJ+0x7c,flags);w(OBJ+0x90,rr.randrange(1500));idx=j%20;w(OBJ+0x8c,idx);w(self.sse2,j&1)
  if j%9==4:self.tick=7000+int(target*1000)
  else:self.tick=2100000+int(target*1000000)
  self.putd(OBJ+0x98,7. if j%9==4 else 2.)
  self.putd(OBJ+0xa0,13.25)
  w(self.pause,PAUSE);w(self.replay,REPLAY);cfg=-5 if j%7==0 else j%7;w(self.cfg,cfg)
  use=kind in (5,6,7);w(PAUSE+0x160,int(use))
  for k in range(7):
   tb=SERIES+k*0x1000;w(REPLAY+0xb4+0x28*k+0x10,tb)
   for i in range(20):w(tb+0x1c+4*i,enc(50+i,2+k))
  tb=SERIES+max(0,cfg)*0x1000
  if use and kind==6:w(tb+0x1c+4*idx,(enc(50+idx,2+max(0,cfg))+1)&0xffffffff)
  if use and kind==7:w(tb+0x1c+4*idx,0)
  self.capture=True;self.call(self.root);self.capture=False
  assert not self.held and self.d(self.lock+44)==0 and self.d(self.lock+40)==0xffffffff
  result=dict(object=bytes(m.mem_read(OBJ,0xc8)).hex(),config=self.d(self.cfg),base=bytes(m.mem_read(self.base,8)).hex(),lock=bytes(m.mem_read(self.lock,48)).hex())
  return result,list(self.writes),list(self.events)

 def timer(self,tick,start,freq,base):
  self.clean(0);self.tick=tick;self.putq(self.freq,freq);self.putq(self.start,start);self.putd(self.base,base)
  self.capture=True;before=self.conversions;self.call(self.clock);self.capture=False
  check(not self.held and self.d(self.lock+44)==0 and self.d(self.lock+40)==0xffffffff,'actual clock lock balanced')
  check(self.conversions==before+(2 if freq else 0),'actual original converter invocations')
  out=(self.m.reg_read(UC_X86_REG_XMM0)&((1<<64)-1)).to_bytes(8,'little')+bytes(self.m.mem_read(self.base,8))
  return out
