"""Actual original versus pinned stock linked Trophy lifecycle; only host primitives modeled.
Observer derived from the actual prior native fixtures, retaining their checks.
Input random seed is supplied by the independent formal reviewer.
"""
import sys,json,struct,random,hashlib
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,check,sha,dis,ORIGINAL
from vendor_map_image_v1 import VendorMapImage
def reference():
    p=Path('/reference/original.exe');check(sha(p.read_bytes())==ORIGINAL,'actual original pin');return Image(p)
def ActualPE(_path,mode):
    z=VendorMapImage(Path('/artifacts/trial'+mode),'battle',mode)
    check(z.vendor_map_observation['non_scoring_records']==117,'actual identified exact MAP records only')
    return z
r=Path('/artifacts')
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_BLOCK
from unicorn.x86_const import *
from collections import Counter
import random,struct
P=0x330100;T0=0x330500;T1=0x330580;BANK=0x334000;MAN=0x340000;SLOT=MAN+0x64c0780+4*55;PT=0x3500000;LOG=0x3501000;STACK=0x220800;HALT=0x100000
W=lambda n:struct.pack('<I',n&0xffffffff);U=lambda b:struct.unpack('<I',b)[0]
REGS={UC_X86_REG_EBX:0x35971624,UC_X86_REG_EBP:0x46212788,UC_X86_REG_ESI:0x258a354b,UC_X86_REG_EDI:0x091234ab}
class Engine:
 def __init__(self,im,mode):
  self.mode=mode;R=mode=='R';sy=im.symbols;m=self.m=Uc(UC_ARCH_X86,UC_MODE_32)
  for sec in im.pe.sections:
   if sec.SizeOfRawData:
    a=im.base+sec.VirtualAddress;n=sec.SizeOfRawData;m.mem_map(a,(n+4095)&~4095);m.mem_write(a,im.read(a,n))
  for a,n in [(0,4096),(HALT,4096),((STACK&~4095)-0x10000,0x12000),(0x330000,0x6000),(MAN,4096),(SLOT&~4095,4096),(PT,8192)]:m.mem_map(a,n)
  def put(a,v):
   if not any(lo<=a and a+4<=hi+1 for lo,hi,f in m.mem_regions()):m.mem_map(a&~4095,4096)
   m.mem_write(a,W(v))
  self.put=put;A=lambda old,name:old if R else sy[name];self.addr=A;self.root=A(0x55c2b0,'?initialize@TrophyInf@@QAEHH@Z')
  self.preload=A(0x4ce870,'?support_4ce870@@YGPAUBank@@HPBD@Z');self.open=A(0x4ce900,'?open_bank@Manager@@QAEPAUBank@@HPBD@Z')
  self.stop=A(0x413a10,'?stopDetached@ThreadOwner@@QAEXXZ');self.detach=A(0x410760,'?detachIfJoinable@ThreadOwner@@QAEXXZ')
  self.log=A(0x4d6be0,'?report_resource_failure@@YAPBDPAUResourceLog@@PBDZZ');self.fmt=A(0x401a80,'_resource_vformat');self.printf=A(0x472bf7,'___stdio_common_vsprintf_s')
  self.pan=A(0x5d1c24,'_trophy_panel');self.ani=A(0x5d19bc,'_animation');self.g=A(0x62bb40,'_graphics');self.thread=self.g+0xbac
  self.logaddr=A(0x62b06c,'_resource_log');self.locks=(A(0x62ae38,'_capture_guard'),A(0x62ada8,'_logging_guard'));self.cookie=A(0x5c3d80,'___security_cookie')
  self.name=A(0x5a1f50,'?trophy_archive_name@@3QBDB');self.msg=A(0x5a1f5c,'?trophy_archive_failure@@3QBDB')
  self.vt=A(0x5a9d94,'??_7TrophyInf@@6B@')
  self.locale=A(0x5c3ed8,'___acrt_initial_locale_data');self.mb=0x5c4188 if R else U(m.mem_read(sy['___acrt_initial_locale_pointers']+4,4))
  self.fls=A(0x5c3ed4,'___acrt_flsindex');self.loc_global=A(0x5d1050,'___acrt_current_locale_data');self.mb_global=A(0x5d14b4,'___acrt_current_multibyte_data')
  self.locks+=(A(0x62ad48,'_allocation_guard'),A(0x62ad78,'_read_guard'));self.catalog=A(0x62b05c,'_packed_store');self.rows=0x334400;self.keys=0x334800;self.heap=A(0x5d14d8,'___acrt_heap');put(self.heap,0x4ff123);self.cache=0x5d0fc8+32*4
  if not R:
   fun=next(v for k,v in sy.items()if k.startswith('?try_get_function@@') and im.units[k].endswith('winapi_thunks.obj'))
   xx=next(x for x in dis.disasm(im.read(fun,64),fun)if x.mnemonic=='lea'and '[eax*4 + 'in x.op_str)
   self.cache=int(xx.op_str.split('+ ')[1][:-1],16)+5*4
  put(self.cookie,0x221abee5);c=U(m.mem_read(self.cookie,4));shift=c&31;v=0xffffffff;put(self.cache,(((v<<shift)|(v>>(32-shift)))&0xffffffff)^c)
  if not R:
   op=next(v for k,v in sy.items()if k.startswith('?_OptionsStorage@?1??__local_stdio_printf_options'))
   put(op,0);put(op+4,0)
  put(self.fls,7);put(self.loc_global,self.locale);put(self.mb_global,self.mb);put(A(0x5d0d58,'___isa_available'),0)
  self.events=[];self.writes=[];self.cov=set();self.visits=Counter();self.closed=[];self.held=[];self.in_case=False;self.boundary=None;self.last_error=0x1234
  gd=A(0x4628f6,'__Aligned_get_default_resource');put(STACK,HALT);m.reg_write(UC_X86_REG_ESP,STACK)
  m.emu_start(gd,HALT,count=3000);self.resource=m.reg_read(UC_X86_REG_EAX)
  check(self.resource!=0,'real resource pointer')
  def observe(vm,pc,n,k):
   if not self.in_case:return
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda j:U(vm.mem_read(sp+4*j,4));cx=vm.reg_read(UC_X86_REG_ECX);self.visits[k]+=1
   if k=='preload':
    assert arg(1)==55 and arg(2)==self.name;self.events.append((k,55))
   elif k=='open':
    assert cx==MAN and arg(1)==55 and arg(2)==self.name
    self.events.append(('actual_open_entry',47))
   elif k=='read-native':
    name=bytes(vm.mem_read(cx,64)).split(b'\0')[0]
    assert name==bytes(vm.mem_read(self.name,32)).split(b'\0')[0] and (vm.reg_read(UC_X86_REG_EDX),arg(1))==(0,0)
    self.events.append((k,name))
   elif k=='size-of':
    assert cx==self.catalog and bytes(vm.mem_read(arg(1),32)).split(b'\0')[0]==bytes(vm.mem_read(self.name,32)).split(b'\0')[0]
    self.events.append((k,))
   elif k=='stricmp':
    self.events.append((k,bytes(vm.mem_read(arg(1),32)).split(b'\0')[0],bytes(vm.mem_read(arg(2),32)).split(b'\0')[0]))
   elif k=='archive':
    assert cx==BANK and arg(1)==self.name;self.events.append((k,55))
    assert U(vm.mem_read(SLOT,4))==BANK and bytes(vm.mem_read(BANK,0x240))==W(55)+bytes(0x23c)
   elif k=='bank-clear':
    assert cx==BANK and U(vm.mem_read(BANK+0x20c,4))==0;self.events.append((k,))
   elif k=='allocate':
    assert arg(1)==0x240 and arg(2)==4;self.events.append((k,0x240,4))
   elif k=='archive-fmt':
    assert arg(3)==self.name and bytes(vm.mem_read(arg(2),3))==b'%s\0';self.events.append((k,))
   elif k in ('stop','detach'):
    assert cx==self.thread;self.events.append((k,U(vm.mem_read(self.thread+8,4))))
   elif k=='trace':
    assert arg(2)==self.name;self.events.append((k,))
   elif k=='log':
    assert arg(1)==self.logaddr and arg(2)==self.msg;self.events.append((k,))
   elif k in ('fmt','printf'):self.events.append((k,))
   elif k in ('lock','unlock'):
    lk=self.locks.index(arg(1));self.events.append((k,lk,U(vm.mem_read(self.locks[lk]+44,4))))
  for k,p in [('preload',self.preload),('open',self.open),('read-native',A(0x4d6760,'?read@Store@@SAPAEPBDPAIH@Z')),('size-of',A(0x55e690,'?size_of@PackedStore@@QBEIPBD@Z')),('stricmp',A(0x47d37c,'__stricmp')),('archive',A(0x4ceb00,'?open_archive@Bank@@QAEHPBD@Z')),('archive-fmt',A(0x403ae0,'_format_resource_path')),('bank-clear',A(0x4cd920,'?clear@Bank@@QAEXXZ')),('allocate',A(0x4d6b50,'?do_allocate@debug_memory_resource@@UAEPAXII@Z')),('stop',self.stop),('detach',self.detach),('trace',A(0x4cac30,'_trace_archive_open')),('log',self.log),('fmt',self.fmt),('printf',self.printf),('lock',A(0x46230c,'__Mtx_lock')),('unlock',A(0x46231d,'__Mtx_unlock'))]:
   m.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
  def bb(vm,pc,n,_):
   if self.root<=pc and pc+n<=self.root+354:self.cov.update(range(pc-self.root,pc-self.root+n))
  m.hook_add(UC_HOOK_BLOCK,bb)
  def wr(vm,k,p,n,x,_):
   if not self.in_case:return
   for base,length,name in [(BANK,0x240,'bank'),(SLOT,4,'slot'),(P,0x1c0,'panel'),(T0,40,'update'),(T1,40,'draw'),(self.thread,12,'thread'),(self.logaddr+20,12,'log-size'),(LOG,1024,'logbytes')]:
    if base<=p and p+n<=base+length:
     self.writes.append((name,p-base,n,x&((1<<(8*n))-1)));return
  m.hook_add(UC_HOOK_MEM_WRITE,wr)
  def primitive(vm,pc,n,k):
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:U(vm.mem_read(sp+4*i,4));ret=arg(0);pop=0;rv=0
   self.visits[k]+=1
   if k=='GetCurrentThreadId':rv=0x318
   elif k=='GetLastError':rv=self.last_error
   elif k=='SetLastError':self.last_error=arg(1);pop=1
   elif k=='HeapAlloc':
    assert (arg(1),arg(2),arg(3))==(0x4ff123,0,0x240) and self.held[-1:]==[2] and not self.allocated;self.allocated=True;self.events.append((k,BANK,arg(3)));pop=3;rv=BANK
   elif k=='HeapFree':
    assert (arg(1),arg(2),arg(3))==(0x4ff123,0,BANK) and self.allocated and not self.freed and self.held[-1:]==[2];self.freed=True;self.events.append((k,BANK));pop=3;rv=1
   elif k=='CloseHandle':
    assert arg(1)==self.handle and self.handle and self.handle not in self.closed;self.closed.append(self.handle);self.events.append((k,self.handle));pop=1;rv=1
   elif k in ('FlsGetValue','TlsGetValue'):assert arg(1)==7;pop=1;rv=PT
   elif k in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive'):
    lk=self.locks.index(arg(1)-8);p=arg(1);old=U(vm.mem_read(p,4));pop=1
    if k!='ReleaseSRWLockExclusive':
     assert old==0;put(p,1);self.held.append(lk);rv=int(k=='TryAcquireSRWLockExclusive')
    else:assert old==1 and self.held.pop()==lk;put(p,0)
    self.events.append((k,lk))
   else:raise ValueError(k)
   vm.reg_write(UC_X86_REG_EAX,rv);vm.reg_write(UC_X86_REG_ESP,sp+4+4*pop);vm.reg_write(UC_X86_REG_EIP,ret)
  for i,k in enumerate(('GetCurrentThreadId','GetLastError','SetLastError','CloseHandle','FlsGetValue','TlsGetValue','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive','HeapAlloc','HeapFree')):
   cells=[a for a,t in im.imports.items()if t==('kernel32.dll',k)]
   if not cells and k in ('FlsGetValue','TlsGetValue'):continue
   assert len(cells)==1,(mode,k,cells)
   p=HALT+0x100+i*16;put(cells[0],p);m.hook_add(UC_HOOK_CODE,primitive,k,begin=p,end=p)
 def run(self,j,kind,state,handle,prefix,dirty):
  m=self.m;put=self.put;self.in_case=False;self.events.clear();self.writes.clear();self.closed.clear();self.held.clear();self.boundary=None;self.handle=handle;self.allocated=False;self.freed=False; m.mem_write(BANK,state[:0x100]+state[:0x100]+state[:0x40])
  put(0,0xffffffff);put(self.pan,P);put(self.ani,MAN);m.mem_write(P,state[:0x1c0]);m.mem_write(T0,state[0x1c0:0x1c0+40]);m.mem_write(T1,state[0x1c0+40:])
  put(P,self.vt);put(P+8,T0);put(P+12,T1);put(SLOT,BANK if kind=='cached'else 0);put(self.thread,handle);put(self.thread+4,0x1200+j if handle else 0);put(self.thread+8,j%3)
  for i in range(0,16,4):put(self.catalog+i,0)
  m.mem_write(self.rows,bytes(80));m.mem_write(self.keys,bytes(256))
  count=(j%6)-1
  if count>=0:
   put(self.catalog,self.rows);put(self.catalog+4,count)
   for i in range(count):
    nm=('other-%02d-%02d.anm'%(j%97,i)).encode()
    m.mem_write(self.keys+32*i,nm+b'\0');put(self.rows+i*16,self.keys+32*i);put(self.rows+i*16+4,40*i);put(self.rows+i*16+8,100+i)
   if j%11==0 and count>0:
    # Matching original identifier with a zero decoded length also returns before extraction.
    m.mem_write(self.keys,bytes(m.mem_read(self.name,64)).split(b'\0')[0].swapcase()+b'\0');put(self.rows+8,0)
  catalog_snapshot=bytes(m.mem_read(self.catalog,16))+bytes(m.mem_read(self.rows,80))+bytes(m.mem_read(self.keys,256))
  for lk in self.locks:
   for n in range(0,48,4):put(lk+n,0)
   put(lk,0x102);put(lk+40,0xffffffff)
  m.mem_write(PT,bytes(4096));put(PT+0x4c,self.locale);put(PT+0x48,self.mb);put(PT+0x18,1);put(PT+0x350,1);put(PT+0x6c,0x43);put(PT+0x172,0x43);put(PT+0x10,0x1234)
  m.mem_write(LOG,bytes([0xa5])*1024);m.mem_write(LOG,prefix+b'\0')
  for i in range(0,32,4):put(self.logaddr+i,0)
  put(self.logaddr,self.resource);put(self.logaddr+4,LOG);put(self.logaddr+20,len(prefix));put(self.logaddr+24,1023);m.mem_write(self.logaddr+28,bytes([dirty]))
  put(STACK,HALT);put(STACK+4,j%20);m.reg_write(UC_X86_REG_ESP,STACK);m.reg_write(UC_X86_REG_EAX,0 if kind=='error-suffix'else 0x74541287);m.reg_write(UC_X86_REG_ECX,P);m.reg_write(UC_X86_REG_EFLAGS,2);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
  for k,v in REGS.items():m.reg_write(k,v)
  self.in_case=True
  try:m.emu_start(self.root,HALT,count=100000)
  except Exception as e:raise RuntimeError((self.mode,j,kind,hex(m.reg_read(UC_X86_REG_EIP)),self.events))from e
  self.in_case=False
  if True:
   assert m.reg_read(UC_X86_REG_EIP)==HALT and m.reg_read(UC_X86_REG_ESP)==STACK+8 and m.reg_read(UC_X86_REG_EAX)==0xffffffff and all(m.reg_read(k)==v for k,v in REGS.items())
  assert bytes(m.mem_read(self.catalog,16))+bytes(m.mem_read(self.rows,80))+bytes(m.mem_read(self.keys,256))==catalog_snapshot
  assert not self.held and U(m.mem_read(0,4))==0xffffffff and all(U(m.mem_read(l+44,4))==0 for l in self.locks)
  loglen=U(m.mem_read(self.logaddr+20,4));cap=U(m.mem_read(self.logaddr+24,4));assert cap==1023 and U(m.mem_read(self.logaddr+4,4))==LOG
  text=bytes(m.mem_read(LOG,loglen));assert bytes(m.mem_read(self.logaddr+28,1))==bytes([dirty])
  if kind=='cached':
   assert U(m.mem_read(P+0x12c,4))==BANK and U(m.mem_read(T0+4,4))&2 and U(m.mem_read(T1+4,4))&2 and U(m.mem_read(self.thread+8,4))==1 and text==prefix
  if kind=='miss-full':
   assert self.allocated and self.freed and U(m.mem_read(SLOT,4))==BANK and bytes(m.mem_read(BANK,0x240))==W(55)+bytes(0x23c)
   assert U(m.mem_read(P+0x10,4))==0 and text==prefix+bytes(m.mem_read(self.msg,200)).split(b'\0')[0] and not self.closed
  if kind=='error-suffix':
   assert U(m.mem_read(P+0x10,4))==0 and text==prefix+bytes(m.mem_read(self.msg,200)).split(b'\0')[0] and not self.closed
  snap=bytes(m.mem_read(P+4,0x1bc))+bytes(m.mem_read(T0,40))+bytes(m.mem_read(T1,40))+bytes(m.mem_read(self.thread,12))
  return snap+bytes(m.mem_read(BANK,0x240))+bytes(m.mem_read(SLOT,4)),text,tuple(self.events),tuple(self.writes),tuple(self.closed)

