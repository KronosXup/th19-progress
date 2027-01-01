"""Synthetic file, settings, and timer tests. Real code in the three independent images.
Win32 files, directory switches, display commands and mixer notification are intercepted."""
import collections,hashlib,json,random,sys,struct
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from struct import pack,unpack
from gate133 import Image,sha,check,dis
from vendor_map_settings_image_v6 import SettingsVendorMapImage
from native_identity_v3 import identify
from inspect_module import load
from unicorn import *
from unicorn.x86_const import *
O=Image(Path('/reference/original.exe'))
H=0x100000;S=0x200000;SP=S+0xe000;PT=0x320000;D=0x300000;OBJ=D+0x100;NAME=D+0x1000;ROWS=D+0x1400;NAMES=D+0x1600;STREAM=D+0x1900;MSG=D+0x1a00;STORE_DATA=0x340000;ALLOC0=0x1000000;ALLOCSTEP=0x20000;HANDLE=0x7a2351
pk=lambda v:pack('<I',v&0xffffffff);REGS=(UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
def fixture(i,kind='file'):
 # Reproduce the old synthetic RNG stream up to the scratch allocation.
 rr=random.Random(0x550250+i)
 stages=[0,1,2,3,5,6,7][i%7]
 ids=list(range(7));rr.shuffle(ids)
 for _ in range(min(6,stages)):
  n=1+rr.randrange(48);size=n*6+rr.randrange(0,18)
  rr.randrange(1000);rr.randbytes(36);rr.randbytes(size)
 dictionary=rr.randbytes(8192)
 return dict(i=i,kind='file',dictionary=dictionary,name=b'fixture.rpy',scratch=rr.randbytes(0x8000))
class Run:
 def __init__(self,tag,mode):
  self.tag=tag;self.mode=mode;R=mode=='R';im=O if R else SettingsVendorMapImage(Path('/artifacts/trial'+mode),'battle',mode);self.image=im;sy=im.symbols;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
  for s in im.pe.sections:
   n=s.SizeOfRawData
   if n:m.mem_map(im.base+s.VirtualAddress,(max(n,s.Misc_VirtualSize)+4095)&~4095);m.mem_write(im.base+s.VirtualAddress,im.read(im.base+s.VirtualAddress,n))
  for a,n in [(0,4096),(H,4096),(S,0x10000),(D,0x10000),(PT,4096),(STORE_DATA,0x20000),(ALLOC0,0x400000)]:m.mem_map(a,n)
  self.w=lambda a,v:m.mem_write(a,pk(v));self.d=lambda a:unpack('<I',m.mem_read(a,4))[0];w=self.w;d=self.d;self.st=lambda a:bytes(m.mem_read(a,256)).split(b'\0')[0]
  N=lambda a,s:a if R else sy[s if s in sy else next(k for k in sy if k.startswith(s))]
  self.entry=N(0x552360,'?save_score_archive@@');self.close=N(0x4d5330,'_close_current_file');self.scratch=N(0x62f4f0,'_archive_cipher_scratch');self.dictionary=N(0x609e30,'_archive_sliding_window');self.tree=N(0x60be30,'_compression_tree')
  self.read_lock=N(0x62ad78,'_read_guard');self.alloc_lock=N(0x62ad48,'_allocation_guard');self.log_lock=N(0x62ada8,'_logging_guard');self.logvt=N(0x5a7220,'??_7debug_memory_resource@@6B@');self.locks={self.read_lock:'read',self.alloc_lock:'alloc',self.log_lock:'log'};self.status=N(0x62cdf8,'_record_status');self.handle=N(0x5c6414,'_capture_file');self.cwd=N(0x62ce79,'_captureDirectory');self.restore=N(0x62de79,'_restoreDirectory');self.logger=N(0x62b06c,'_resource_log')
  self.compressor=N(0x55d2d0,'?compress_archive@@');self.encryption=N(0x4d5750,'_encrypt_payload')
  self.cookie=N(0x5c3d80,'___security_cookie');w(self.cookie,0x2e76487b);w(N(0x5d14d8,'___acrt_heap'),0x4ff123)
  w(N(0x5c3ed4,'?__acrt_flsindex@@3KA'),7);w(PT+0x4c,PT+0x400);w(N(0x5d1050,'___acrt_current_locale_data'),PT+0x400);w(PT+0x408,0)
  # Select the genuine UCRT FlsGetValue thunk rather than the independent VC runtime thunk.
  thunk=N(0x47eb40,'___acrt_FlsGetValue@4')
  code=list(dis.disasm(im.read(thunk,36),thunk))
  j=next(i for i,x in enumerate(code)if x.mnemonic=='call')
  entry,number=code[j-2:j]
  check(entry.mnemonic==number.mnemonic=='push' and im.read(entry.operands[0].imm,12)==b'FlsGetValue\0','wrong runtime provider')
  check(number.operands[0].imm==32,'unexpected UCRT table index')
  a=code[j].operands[0].imm
  ins=next(x for x in dis.disasm(im.read(a,64),a)if x.mnemonic=='lea' and 'eax*4 +'in x.op_str)
  table=ins.operands[1].mem.disp
  check((R and table==0x5d0fc8) or (not R and not im.code(table) and ins.address+ins.disp_offset in im.reloc),'true runtime function table')
  cache=table+number.operands[0].imm*4
  w(cache,0xffffffff^d(self.cookie));self.visits=collections.Counter();self.cover={k:set()for k in ('entry','compressor')}
  for k,ln in zip(self.cover,(433,1184)if R else tuple(im.procs[getattr(self,k)][0][1]for k in self.cover)):
   p=getattr(self,k)
   if k=='entry':m.hook_add(UC_HOOK_CODE,lambda u,p,n,k:self.cover[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),k,begin=p,end=p+ln-1)
  def trace(m,pc,n,k):
   self.visits.update([k]);sp=m.reg_read(UC_X86_REG_ESP)
   if k in ('lock','unlock'):
    p=d(sp+4);assert p in self.locks;self.events.append((k,self.locks[p],d(p+44)))
   elif k=='diagnostic':self.events.append((k,self.st(d(sp+4)).hex(),self.st(d(sp+8)).hex()))
  for k,a,s in (('lock',0x46230c,'__Mtx_lock'),('unlock',0x46231d,'__Mtx_unlock'),('compressor',0x55d2d0,'?compress_archive@@'),('checksum',0x430620,'?sum@ScoreChunkHeader@@'),('encrypt',0x4d5750,'_encrypt_payload')):
   p=N(a,s);m.hook_add(UC_HOOK_CODE,trace,k,begin=p,end=p)
  def diagnostic(m,pc,n,kind):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp)
   if kind=='trace':
    fmt=self.st(d(sp+4));name=self.st(d(sp+8))
    if fmt.count(b'%s')==2:assert d(sp+12)==MSG
    self.events.append(('diag',fmt.hex(),name.hex()))
   else:
    assert d(sp+4)==self.logger
    self.events.append(('failure',self.st(d(sp+8)).hex()))
   return
  for k,a,s in (('trace',0x4d18a0,'_trace_capture_output'),('failure',0x4d6ce0,'?note_resource_failure@@')):
   p=N(a,s);m.hook_add(UC_HOOK_CODE,diagnostic,k,begin=p,end=p)
  def cwd(m,pc,n,_):
   sp=m.reg_read(UC_X86_REG_ESP);p=d(sp+4);assert p in (self.cwd,self.restore);self.events.append(('cwd','open'if p==self.cwd else 'restore'));m.reg_write(UC_X86_REG_EAX,0xffffffff if self.kind=='cwd-fail' else 0);m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,d(sp))
  q=N(0x46dbd9,'__chdir');m.hook_add(UC_HOOK_CODE,cwd,begin=q,end=q)
  def api(m,pc,n,k):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp);arg=lambda j:d(sp+4*j);rv=0;pop=0;self.visits.update([k]);self.service_order.append(k)
   if k=='GetCurrentThreadId':rv=0x318
   elif k=='GetLastError':rv=self.error
   elif k=='SetLastError':self.error=arg(1);pop=1
   elif k=='TlsGetValue':assert arg(1)==7;rv=PT;pop=1
   elif k in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive'):
    p=arg(1);assert p-8 in self.locks;pop=1;old=d(p)
    if k=='AcquireSRWLockExclusive':assert old==0;w(p,1)
    elif k=='ReleaseSRWLockExclusive':assert old==1;w(p,0)
    else:rv=int(old==0);w(p,1)
   elif k=='HeapAlloc':
    assert arg(1)==0x4ff123 and arg(2)==0 and d(self.alloc_lock+44) in (0,1);size=arg(3);pop=3
    rv=ALLOC0+self.alloc_count*ALLOCSTEP;self.alloc_count+=1;self.events.append(('alloc',size,rv if not self.fail_alloc else 0))
    if self.fail_alloc:rv=0;self.error=8
    else:self.live[rv]=size
   elif k=='HeapFree':
    p=arg(3);assert arg(1)==0x4ff123 and arg(2)==0 and d(self.alloc_lock+44) in (0,1) and p in self.live
    self.events.append(('free',p));del self.live[p];rv=1;pop=3
   elif k=='MultiByteToWideChar':
    code,flags,src,count,dst,room=unpack('<6I',m.mem_read(sp+4,24));assert (code,flags,count)==(932,0,0xffffffff) and room in (260,8000);assert room==8000 or bytes(m.mem_read(dst,522))==bytes(522)
    text=bytes(m.mem_read(src,8192)).split(b'\0',1)[0];utf=text.decode('cp932').encode('utf-16-le')+b'\0\0';assert len(utf)//2<=room;rv=len(utf)//2;m.mem_write(dst,utf);self.events.append(('convert',text.hex()));pop=6
   elif k=='CreateFileW':
    p,*args=unpack('<7I',m.mem_read(sp+4,28));assert args==[0x40000000,1,0,2,0x80,0];raw=bytes(m.mem_read(p,522));end=next(j for j in range(0,522,2)if raw[j:j+2]==b'\0\0');text=raw[:end].decode('utf-16-le');self.opens+=1
    rv=0xffffffff if self.kind=='open-fail'else HANDLE
    self.events.append(('open',text,rv));pop=7
   elif k=='WriteFile':
    h,p,n,out,over=unpack('<5I',m.mem_read(sp+4,20));assert h==HANDLE and over==0 and d(self.read_lock+44)==1
    written=max(0,n-1) if self.kind in ('partial','false-short') else n;raw=bytes(m.mem_read(p,n));self.blobs.append(raw);w(out,written);rv=int(self.kind not in ('false-full','false-short'));self.events.append(('write',n,written,rv));pop=5
   elif k=='MessageBoxW':
    hwnd,ptr,title,style=unpack('<4I',m.mem_read(sp+4,16));assert hwnd==0 and style==0x10 and bytes(m.mem_read(title,8))=='log\0'.encode('utf-16-le')
    raw=bytes(m.mem_read(ptr,16000));end=next(j for j in range(0,len(raw),2)if raw[j:j+2]==b'\0\0');text=raw[:end].decode('utf-16-le');self.dialogs.append(text);self.events.append(('MessageBoxW',text,style));rv=1;pop=4
   elif k=='CloseHandle':assert arg(1)==HANDLE;rv=1;pop=1;self.events.append(('close',))
   elif k=='FormatMessageW':
    assert [arg(j)for j in (1,2,4,6,7)]==[0x1300,0,0x400,0,0];m.mem_write(MSG,'fixture error'.encode('utf-16-le')+b'\0\0');w(arg(5),MSG);rv=13;pop=7;self.events.append(('error-text',arg(3)))
   elif k=='LocalFree':assert arg(1)==MSG;rv=0;pop=1;self.events.append(('local-free',))
   else:raise AssertionError(k)
   m.reg_write(UC_X86_REG_EAX,rv);m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EIP,ret)
  for j,k in enumerate(('GetCurrentThreadId','GetLastError','SetLastError','TlsGetValue','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive','HeapAlloc','HeapFree','MultiByteToWideChar','CreateFileW','WriteFile','MessageBoxW','CloseHandle','FormatMessageW','LocalFree')):
   cells=[q for q,v in im.imports.items()if v==('user32.dll' if k=='MessageBoxW' else 'kernel32.dll',k)];assert len(cells)==1,(mode,k,cells);p=H+0x100+j*0x10;w(cells[0],p);m.hook_add(UC_HOOK_CODE,api,k,begin=p,end=p)
 def reset(self,f):
  self.f=f;self.i=f['i'];self.kind=f['kind'];self.opens=0;self.p=0;self.fail_alloc=self.kind=='alloc-fail';self.alloc_count=0;self.live={};self.events=[];self.blobs=[];self.error=0x122;m=self.m;w=self.w;self.visits.clear();self.service_order=[]
  m.mem_write(D,bytes(0x10000));m.mem_write(ALLOC0,b'\xa5'*0x400000);m.mem_write(S,bytes(0x10000));w(0,0xffffffff);w(PT+0x10,0x1122)
  for p in self.locks:w(p,0x102);w(p+8,0);w(p+40,0xffffffff);w(p+44,0)
  w(self.status,0xfffffffe if self.kind=='disabled' else 0);w(self.handle,0xffffffff);m.mem_write(NAME,f['name']+b'\0');m.mem_write(self.cwd,b'data\0');m.mem_write(self.restore,b'old\0');m.mem_write(self.scratch,f['scratch']);m.mem_write(self.dictionary,f['dictionary']);m.mem_write(self.tree,bytes(8193*12));w(D+0xb000,self.logvt);m.mem_write(self.logger,bytes(32));w(self.logger,D+0xb000);w(self.logger+4,D+0xc000);w(self.logger+24,255)
 def call(self,addr,ecx,args=(),pop=0):
  m=self.m;w=self.w;m.mem_write(SP,b''.join(pk(x)for x in (H,*args)));m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,ecx);m.reg_write(UC_X86_REG_EDX,0x314159);m.reg_write(UC_X86_REG_MXCSR,0x1f80);m.reg_write(UC_X86_REG_FPCW,0x37f);m.reg_write(UC_X86_REG_EFLAGS,2)
  for k in REGS:m.reg_write(k,0x51ab39c5)
  try:m.emu_start(addr,H,count=110000000)
  except UcError as e:raise RuntimeError((self.tag,self.mode,hex(addr),hex(m.reg_read(UC_X86_REG_EIP)),self.events[-20:]))from e
  assert (m.reg_read(UC_X86_REG_EIP),m.reg_read(UC_X86_REG_ESP))==(H,SP+4+4*pop)and all(m.reg_read(k)==0x51ab39c5 for k in REGS)
  assert self.d(0)==0xffffffff and all(self.d(p+44)==0 and self.d(p+40)==0xffffffff and self.d(p+8)==0 for p in self.locks)
  return m.reg_read(UC_X86_REG_EAX)

FMT=D+0x200;TEXT=D+0x1000
class Logger(Run):
 def __init__(self,t,m):
  super().__init__(t,m);R=m=='R';sy=self.image.symbols
  self.init=0x401310 if R else sy['??__Eresource_log@@YAXXZ']
  self.destroy=0x579dc0 if R else sy['??__Fresource_log@@YAXXZ']
  self.note=0x4d6ce0 if R else next(v for n,v in sy.items()if n.startswith('?note_resource_failure@@'))
  self.report=0x4d6be0 if R else next(v for n,v in sy.items()if n.startswith('?report_resource_failure@@'))
  self.append=0x4071d0 if R else next(v for n,v in sy.items()if n.startswith('?append@?$basic_string@DU?$char_traits@D@std@@V?$polymorphic_allocator@D@pmr@'))
  self.default=0x4628f6 if R else sy['__Aligned_get_default_resource']
  self.atexit=0x463177 if R else sy['_atexit']
  self.registrations=[];self.actual_writes=[];self.capturing=False;self.covers={k:set()for k in ('init','destroy','note','report','append')}
  self.resource=None
  def atexit(m,pc,sz,_):
   p=m.reg_read(UC_X86_REG_ESP);cb=self.d(p+4)
   assert cb==self.destroy,(self.tag,self.mode,hex(cb),hex(self.destroy))
   self.registrations.append('destroy');m.reg_write(UC_X86_REG_EAX,0);m.reg_write(UC_X86_REG_ESP,p+4);m.reg_write(UC_X86_REG_EIP,self.d(p))
  self.m.hook_add(UC_HOOK_CODE,atexit,begin=self.atexit,end=self.atexit)
  def write(m,access,p,n,v,_):
   if self.capturing and self.logger<=p<self.logger+32:
    self.actual_writes.append((p-self.logger,n,'default'if p==self.logger and n==4 else v&((1<<(8*n))-1)))
  self.m.hook_add(UC_HOOK_MEM_WRITE,write)
  for name,count in zip(self.covers,(66,114,256,252,372)if R else tuple(self.image.procs[getattr(self,k)][0][1]for k in self.covers)):
   addr=getattr(self,name)
   self.m.hook_add(UC_HOOK_CODE,lambda m,p,n,k:self.covers[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),name,begin=addr,end=addr+count-1)
 def state(self):
  m=self.m;size=self.d(self.logger+20);cap=self.d(self.logger+24);ptr=self.logger+4 if cap<=15 else self.d(self.logger+4)
  assert size<=cap and m.mem_read(ptr+size,1)[0]==0
  text=bytes(m.mem_read(ptr,size));dirty=m.mem_read(self.logger+28,1)[0]
  return dict(size=size,cap=cap,text=text.hex(),dirty=dirty,resource=self.d(self.logger)==self.resource,live=sorted(self.live.items()))
DATA=D+0x4000;MAN=D+0x6000;MENU=D+0x7000;TU=D+0x7500;TD=D+0x7580
class Config(Logger):
 def __init__(self,t,m):
  super().__init__(t,m);R=m=='R';sy=self.image.symbols
  self.fixed=0x4d6df0 if R else sy['?write_configuration_file@@YAHPBDPBXI@Z'];self.show=0x4d6f70 if R else sy['?show_resource_log@@YAXXZ'];self.savecfg=0x534650 if R else sy['?save_configuration@@YAHXZ'];self.pathcfg=0x401ba0 if R else next(v for q,v in sy.items()if q.startswith('?write_configuration_at_directory@@'))
  self.cfg=0x62bd14 if R else sy['_configuration_record'];self.manager=0x5d1a24 if R else sy['_chain_manager'];self.option=0x5d1bf4 if R else sy['_option_menu'];self.chain=0x62ad18 if R else sy['_chain_lock'];self.locks[self.chain]='chain'
  self.menu_dtor=0x537480 if R else sy['??1OptionTaskInf@@UAE@XZ'];self.vt_option=0x5a89dc if R else sy['??_7OptionTaskInf@@6B@'];self.vt_base=0x5a7290 if R else sy['??_7TaskInf@@6B@']
  self.dialogs=[];self.covers_extra={k:set()for k in ('fixed','show','savecfg','pathcfg','menu_dtor')}
  for k,ln in zip(self.covers_extra,(370,142,85,104,242)if R else tuple(self.image.procs[getattr(self,q)][0][1]for q in self.covers_extra)):
   p=getattr(self,k);self.m.hook_add(UC_HOOK_CODE,lambda m,p,n,k:self.covers_extra[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),k,begin=p,end=p+ln-1)
 def prepare(self,i,kind,data):
  f=fixture(i,'file');f['kind']=kind;self.reset(f);self.dialogs.clear();self.registrations.clear();m=self.m;self.resource=self.call(self.default,0);m.mem_write(self.logger,bytes(32));self.call(self.init,0);self.events.clear()
  m.mem_write(DATA,data);m.mem_write(self.cfg,data);m.mem_write(self.cwd,b'fixture\\dir\\\0')
 def fast(self,addr,ecx,edx):
  m=self.m;m.mem_write(SP,pk(H));m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,ecx);m.reg_write(UC_X86_REG_EDX,edx);m.reg_write(UC_X86_REG_EFLAGS,2)
  for k in REGS:m.reg_write(k,0x51ab39c5)
  m.emu_start(addr,H,count=5000000);assert m.reg_read(UC_X86_REG_EIP)==H and m.reg_read(UC_X86_REG_ESP)==SP+4 and all(m.reg_read(k)==0x51ab39c5 for k in REGS)
  assert all(self.d(p+44)==0 for p in self.locks)
  return m.reg_read(UC_X86_REG_EAX)
 def file_case(self,i,kind,data,root):
  self.prepare(i,kind,data);m=self.m
  path=('fixture.cfg','表ソ.cfg','folder\\test.cfg','short.cfg')[i%4].encode('cp932');m.mem_write(NAME,path+b'\0')
  if root=='fixed':rv=self.fast(self.fixed,NAME,DATA)
  elif root=='save':rv=self.call(self.savecfg,0)
  else:rv=self.fast(self.pathcfg,DATA,0)
  expected=0xffffffff if kind=='open-fail' or(root=='save'and kind in ('partial','false-short'))else 0xfffffffe if kind in ('partial','false-short')else 0
  assert rv==expected,(self.tag,self.mode,kind,root,rv,expected,self.events)
  assert self.blobs==([] if kind=='open-fail'else [data])
  assert bytes(m.mem_read(DATA,256))==data and bytes(m.mem_read(self.cfg,256))==data
  expected_path=(path.decode('cp932')if root=='fixed'else 'th19.cfg'if root=='save'else 'fixture\\dir\\th19.cfg')
  assert any(x[0]=='open' and x[1]==expected_path for x in self.events),(self.events,expected_path)
  st=self.state();assert st['dirty']==int(root=='save' and rv!=0)
  return dict(rv=rv,events=self.events.copy(),log=st,blobs=[sha(v)for v in self.blobs])
 def dialog_case(self,i,raw,dirty):
  self.prepare(i,'ok',bytes(256));m=self.m
  if raw:m.mem_write(TEXT,raw+b'\0');self.call(self.append,self.logger,(TEXT,len(raw)),2)
  if dirty:
   m.mem_write(FMT,b'%s\0');m.mem_write(TEXT,b'\0');self.call(self.note,0,(self.logger,FMT,TEXT))
  before=self.state();self.events.clear();self.call(self.show,0);after=self.state()
  expected=raw+(b'-'*58+b' \r\n' if raw else b'')
  assert bytes.fromhex(after['text'])==expected and after['dirty']==dirty,(i,after['text'],expected.hex())
  assert self.dialogs==([expected.decode('cp932')]if raw and dirty else []),(i,self.tag,self.mode,self.dialogs)
  self.call(self.destroy,0);assert not self.live
  return dict(before=before,after=after,dialogs=self.dialogs.copy(),events=self.events.copy())
 def menu_case(self,i,data,kind):
  self.prepare(i,kind,data);m=self.m;w=self.w
  m.mem_write(MAN,bytes(0x100));m.mem_write(MENU,bytes(0x13c));m.mem_write(TU,bytes(0x100))
  w(self.manager,MAN);w(self.option,MENU);w(MENU,self.vt_option)
  chosen=(i%2!=0,i%3!=0)
  for no,(p,active) in enumerate(zip((TU,TD),chosen)):
   if active:
    sentinel=MAN+no*0x28+0x14;link=p+0x14
    w(sentinel,MAN+no*0x28);w(sentinel+4,link);w(link,p);w(link+8,sentinel);w(p+8,H);w(MENU+8+no*4,p)
  if chosen[0]:w(MAN+0x50,TU+0x14)
  self.call(self.menu_dtor,MENU)
  assert self.d(self.option)==0 and self.d(MENU)==self.vt_base
  for no,(p,active) in enumerate(zip((TU,TD),chosen)):
   if active:assert self.d(MAN+no*0x28+0x18)==0 and self.d(p+8)==0
  assert self.blobs==([] if kind=='open-fail'else [data]);assert self.state()['dirty']==int(kind in ('open-fail','partial','false-short'))
  return dict(menu=sha(bytes(m.mem_read(MENU+4,0x138))),queue=sha(bytes(m.mem_read(MAN,0x100))),tasks=sha(bytes(m.mem_read(TU,0x100))),log=self.state(),events=self.events.copy(),blobs=[sha(v)for v in self.blobs])
"""CPU-only menu behavior. Disk, dialog, mixer output, key settings entry and display change are controlled services."""
from struct import pack_into
import struct
def float_bits(n):return unpack('<I',pack('<f',n))[0]
KEYS=D+0x7700
class OptionClient(Config):
 def __init__(self,t,m):
    super().__init__(t,m)
    self.ref=m=='R';im=self.image;sy=im.symbols
    def addr(n,key):return n if self.ref else sy[key]
    self.update=addr(0x536d60,'?update_menu@OptionTaskInf@@QAEHXZ')
    self.volume=addr(0x536cd0,'?update_volume@@YAXXZ')
    self.mix=addr(0x62ad0c,'_mixer')
    self.audio=addr(0x625440,'_menu_audio')
    self.sounds=addr(0x5c4e00,'_option_sounds')
    self.keys=addr(0x5d19a8,'_option_controls')
    self.block=addr(0x5d1be0,'_menu_blocked')
    self.flags=addr(0x62ee7c,'_display_flags')
    self.slot=addr(0x596da0,'_speed_slots')
    plan=load('plan')
    self.at={int(k,16):int(k,16)for k in plan['procedures']} if self.ref else identify(self.image,plan,O)[1]
    for root,linked in ((0x401ba0,self.pathcfg),(0x534650,self.savecfg),(0x536cd0,self.volume)):
        check(self.at[root]==linked,'real settings root identity')
    self.task_table=addr(0x5a7290,'??_7TaskInf@@6B@')
    for slot,h in ((1,0x402440),(2,0x402460)):
        cell=self.task_table+slot*4
        check(cell in self.image.reloc and self.d(cell)==self.at[h],'real task pointer')
    self.write_trace=[];self.watching=False
    self.counts=collections.Counter()
    self.volume_coverage=set()
    def report(m,pc,n,k):
        sp=m.reg_read(UC_X86_REG_ESP);arg=lambda j:self.d(sp+4*j)
        ret=arg(0);pop=0;ecx=m.reg_read(UC_X86_REG_ECX);edx=m.reg_read(UC_X86_REG_EDX)
        self.counts[k]+=1
        if k=='notify':
            assert ecx==self.audio and (arg(1),arg(2))==(8,0)
            assert self.st(arg(3))==b'SetVol'
            self.events.append((k,self.d(self.mix),self.d(self.mix+4)));pop=3
        elif k=='display':
            if self.ref:values=[ecx,edx,arg(1),arg(2),arg(4),arg(5)]
            else:values=[arg(j)for j in (1,2,3,4,6,7)]
            assert values==[9,10,0,0,103,2],(self.mode,values)
            self.events.append((k,*values))
        elif k=='bindings':
            assert ecx==MENU+0x100
            self.events.append((k,bytes(m.mem_read(ecx,12)).hex()))
        else:raise AssertionError(k)
        m.reg_write(UC_X86_REG_EAX,0);m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EIP,ret)
    for key,pc in [('notify',addr(0x4babe0,'?notify@MenuAudio@@QAEXHHPBD@Z')),('bindings',addr(0x5238a0,'@enter_key_settings@4')),('display',addr(0x4b9f00,'_display_effect'))]:
        self.m.hook_add(UC_HOOK_CODE,report,key,begin=pc,end=pc)
    def mark(m,pc,n,key):
        if key=='volume':self.volume_coverage.update(range(pc-self.volume,pc-self.volume+n))
        if pc==self.volume or key=='path' or key=='save':self.counts[key]+=1
    self.m.hook_add(UC_HOOK_CODE,mark,'volume',begin=self.volume,end=self.volume+129)
    for key,pc in [('path',self.pathcfg),('save',self.savecfg)]:self.m.hook_add(UC_HOOK_CODE,mark,key,begin=pc,end=pc)
    def write(m,access,p,n,v,key):
        if self.watching:self.write_trace.append((key,p-(self.mix if key=='mixer'else self.cfg),n,v&((1<<(n*8))-1)))
    for key,p,n in [('mixer',self.mix,12),('configuration',self.cfg,256)]:self.m.hook_add(UC_HOOK_MEM_WRITE,write,key,begin=p,end=p+n-1)
 def test_volume(self,level,fx):
    m=self.m
    m.mem_write(self.mix,bytes([0xaf])*12)
    m.mem_write(self.cfg+202,bytes((level,fx)))
    self.events=[];self.write_trace=[];self.watching=True
    self.call(self.volume,0);self.watching=False
    status=unpack('<iii',m.mem_read(self.mix,12))
    assert status[0]==level and status[1]==fx and len(self.events)==1 and self.events[0][0]=='notify'
    if not fx:assert status[2]==-10000
    return status,self.events,self.write_trace
 def menu(self,i,t):
    phase,age,choice,button,held,music,sfx,mode,pref,block,active,alternate,kind=t
    data=bytearray(256)
    data[202]=music;data[203]=sfx;data[206]=pref
    self.prepare(i,kind,bytes(data));m=self.m;w=self.w
    m.mem_write(MAN,bytes(0x100));m.mem_write(MENU,bytes(0x13c));m.mem_write(KEYS,bytes(32))
    w(self.manager,MAN);w(self.option,MENU);w(MENU,self.vt_option)
    w(MENU+0x14,choice);w(MENU+0x1c,6);w(MENU+0x14+0xd0,1)
    w(MENU+0x134,alternate);w(MENU+0x138,phase)
    w(self.block,block);w(self.flags,(mode<<2)|0x9aae1001)
    w(self.keys,KEYS if active else 0);w(KEYS+16,button);w(KEYS+8,held)
    w(self.slot,KEYS+24);w(KEYS+24,float_bits(1.0))
    for base,count in ((0xec,age),(0x10c,i%8),(0x120,i%5)):
        w(MENU+base,count-1);w(MENU+base+4,count);w(MENU+base+8,float_bits(count))
        w(MENU+base+16,1)
    m.mem_write(self.audio,bytes(0x22f4));m.mem_write(self.mix,bytes(12))
    for j in range(12):w(self.audio+28+j*0x208,-1)
    for j in (2,7,9,10):m.mem_write(self.sounds+j*20+10,pack('<h',j*3))
    self.live[MENU]=0x13c;self.write_trace=[];self.watching=True;self.counts.clear()
    rv=self.call(self.update,MENU)
    self.watching=False
    assert rv==1
    closed=not block and phase==5 and age>=10
    assert (MENU not in self.live)==closed and (self.d(self.option)==0)==closed
    assert self.counts['path']==self.counts['save']==int(closed)
    if closed:
        assert self.blobs==([] if kind=='open-fail'else [bytes(data),bytes(data)])
    return dict(returned=rv,menu=sha(bytes(m.mem_read(MENU+4,0x138))),phase=self.d(MENU+0x138),choice=self.d(MENU+0x14),
       timer=self.d(MENU+0xf0),audio=sha(bytes(m.mem_read(self.audio,0x22f4))),device=self.d(self.flags),
       volume=bytes(m.mem_read(self.mix,12)).hex(),config=sha(bytes(m.mem_read(self.cfg,256))),
       events=list(self.events),services=list(self.service_order),calls=dict(self.counts),stores=list(self.write_trace),
       files=[sha(b)for b in self.blobs],live=sorted(self.live.items()),log=self.state())
def plans(seed,random_count):
    rr=random.Random(seed)
    for level in [0,4,5,95,98,100]:
        for cursor in (1,2):
            for key in (0x40,0x80,0xc0):yield (2,60,cursor,key,0,level,level,0,1,0,1,0,'ok')
    for key in (0x40,0x80):
        for mode in range(11):
            for pref in (range(7)if mode in (2,8,9)else (2,)):
                yield (2,5,0,key,0,25,80,mode,pref,0,1,0,'ok')
    for k in (1,2,4,16,32,256,0x80000,0):
        for p in range(6):yield (2,1,p,k,0,80,75,3,2,0,1,p%2,'ok')
    for phase in (0,1,2,3,4,5,6):
        for age in (0,3,4,6,7,9,10,30,31):
            yield (phase,age,3,0,0,80,75,0,0,0,1,0,('ok','open-fail','partial','false-full','false-short','cwd-fail')[age%6])
    for j in range(random_count):
        yield (rr.randrange(6),rr.randrange(90),rr.randrange(6),rr.randrange(512),rr.choice((0,0x40,0x80,32,16)),rr.randrange(101),rr.randrange(101),rr.randrange(10),rr.randrange(6),j%11==0,j%15!=0,rr.randrange(2),rr.choice(('ok','partial','open-fail')))
def menu_tests(es,seed,n=96):
    rows=[];problems=[];total=collections.Counter()
    for e in es:e.prepare(0,"ok",bytes(256))
    for level in range(101):
        for effects in (0,1,80,100):
            values=[e.test_volume(level,effects)for e in es]
            assert all(x==values[0]for x in values),('level',level,effects,values)
            rows.append(values[0])
    assert all(len(e.volume_coverage)==130 for e in es)
    menu=[]
    for i,t in enumerate(plans(seed,n)):
        vals=[]
        for e in es:
            try:vals.append(e.menu(i,t))
            except Exception as exc:raise RuntimeError((e.mode,i,t,repr(exc)))from exc
        diff=[[j,[k for k in x if vals[0][k]!=x[k]]]for j,x in enumerate(vals[1:],1)if x!=vals[0]]
        if diff:
            keys=diff[0][1];problems.append([i,t,diff,{k:[v[k]for v in vals[:2]]for k in keys}])
        total.update(vals[0]['calls']);menu.append((t,vals[0]))
    return dict(coverage=[len(e.volume_coverage)for e in es],direct=len(rows),scenes=len(menu),calls=dict(total),failures=problems,volume_digest=sha(repr(rows).encode()),scene_digest=sha(repr(menu).encode()))
