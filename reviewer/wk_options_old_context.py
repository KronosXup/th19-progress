"""Independent synthetic native tree and compression stream execution. Actual original and linked game/compiler runtime; only Windows APIs modeled."""
import sys,collections,random,hashlib,json
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from struct import pack,unpack,pack_into
from gate133 import Image,check,sha,dis
from unicorn import *
from unicorn.x86_const import *
from vendor_map_settings_image_v6 import SettingsVendorMapImage
from native_identity_v3 import identify
from inspect_module import load
O=Image(Path('/reference/original.exe'))
H=0x100000;S=0x200000;SP=S+0xe000;D=0x300000;PT=0x320000;SRC=D+0x1000;OUTSIZE=D+0xf000;ALLOC=0x1000000;TREEBYTES=8193*12
REGS=(UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
ROOTS={'erase':(0x431c40,117,'?eraseCompressionNode@@YIXI@Z'),'splice':(0x431cc0,83,'?spliceCompressionBranch@@YIXII@Z'),'replace':(0x431d20,121,'?replaceCompressionNode@@YIXII@Z')}
def pk(x):return pack('<I',x&0xffffffff)
def random_for(seed,label):return random.Random(int.from_bytes(hashlib.sha256((seed+'|tree|'+label).encode()).digest(),'little'))
def decode(data):
 pos=0;ring=bytearray(8192);cursor=1;out=bytearray()
 def field(n):
  nonlocal pos
  value=0
  for j in range(n):
   value=(value<<1)|((data[pos//8]>>(7-pos%8))&1 if pos//8<len(data)else 0);pos+=1
  return value
 while 1:
  if field(1):
   z=field(8);out.append(z);ring[cursor]=z;cursor=(cursor+1)&8191
  else:
   at=field(13)
   if at==0:return bytes(out)
   n=field(4)+3
   for j in range(n):
    z=ring[(at+j)&8191];out.append(z);ring[cursor]=z;cursor=(cursor+1)&8191
  assert len(out)<=0x10000,'synthetic stream bound'
def create_tree(rr,i):
 # Independent deterministic set: sentinel root and naturally formed binary search tree. Forced ascending/descending and mixed shapes.
 ids=rr.sample(range(1,8192),2+rr.randrange(58))
 if i%9==0:ids.sort()
 elif i%9==1:ids.sort(reverse=True)
 nodes={h:[0,0,0]for h in ids};nodes[0]=[0,0,0];nodes[8192]=[0,0,ids[0]];nodes[ids[0]][0]=8192
 for h in ids[1:]:
  at=ids[0]
  while True:
   side=1 if h<at else 2
   if nodes[at][side]:at=nodes[at][side];continue
   nodes[at][side]=h;nodes[h][0]=at;break
 raw=bytearray(TREEBYTES)
 for h,v in nodes.items():pack_into('<3I',raw,h*12,*v)
 return ids,nodes,bytes(raw)
class Run:
 def __init__(self,mode):
  self.mode=mode;R=mode=='R';im=O if R else SettingsVendorMapImage(Path('/artifacts/trial'+mode),'battle',mode);self.image=im;sy=im.symbols;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
  for s in im.pe.sections:
   n=s.SizeOfRawData
   if n:m.mem_map(im.base+s.VirtualAddress,(max(n,s.Misc_VirtualSize)+4095)&~4095);m.mem_write(im.base+s.VirtualAddress,im.read(im.base+s.VirtualAddress,n))
  for a,n in ((0,4096),(H,4096),(S,0x10000),(D,0x10000),(PT,4096),(ALLOC,0x100000)):m.mem_map(a,n)
  self.w=lambda a,v:m.mem_write(a,pk(v));self.d=lambda a:unpack('<I',m.mem_read(a,4))[0];w=self.w;d=self.d
  def N(a,s):return a if R else sy[s]
  self.tree=N(0x60be30,'_compression_tree');self.ring=N(0x609e30,'_archive_sliding_window');self.lock=N(0x62ad48,'_allocation_guard')
  self.names={k:N(a,s)for k,(a,n,s)in ROOTS.items()}
  if not R:
   names,loc=identify(im,load('plan'),O);assert all(self.names[k]==loc[a]for k,(a,n,s)in ROOTS.items())
  self.parent=N(0x55d2d0,'?compress_archive@@YAPAEPBEHPAI@Z');self.allocate=N(0x4d7440,'_allocate_resource_bytes@8');self.free=N(0x4d74a0,'_free_resource_bytes@4')
  cookie=N(0x5c3d80,'___security_cookie');w(cookie,0x2e76487b);w(N(0x5d14d8,'___acrt_heap'),0x4ff123);w(N(0x5c3ed4,'?__acrt_flsindex@@3KA'),7);w(PT+0x4c,PT+0x400);w(N(0x5d1050,'___acrt_current_locale_data'),PT+0x400);w(PT+0x408,0)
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
  w(cache,0xffffffff^d(cookie));self.cover={k:set()for k in ROOTS};self.calls=collections.Counter();self.trace_writes=False;self.writes=[];self.visits=collections.Counter();self.cover_hooks=[]
  for k,(a,n,s)in ROOTS.items():
   pc=self.names[k]
   self.cover_hooks.append(m.hook_add(UC_HOOK_CODE,lambda u,p,z,k:self.cover[k].update(range(p-self.names[k],p-self.names[k]+z)),k,begin=pc,end=pc+n-1))
   m.hook_add(UC_HOOK_CODE,lambda u,p,z,k:self.calls.update([k]),k,begin=pc,end=pc)
  for k,a,s in (('lock',0x46230c,'__Mtx_lock'),('unlock',0x46231d,'__Mtx_unlock')):
   p=N(a,s)
   def trace(m,pc,n,k):
    assert d(m.reg_read(UC_X86_REG_ESP)+4)==self.lock
    self.events.append((k,d(self.lock+44)))
   m.hook_add(UC_HOOK_CODE,trace,k,begin=p,end=p)
  def ordered(m,op,a,n,v,_):
   if self.trace_writes and self.tree<=a<self.tree+TREEBYTES:self.writes.append((a-self.tree,n,v&((1<<(8*n))-1)))
  self.write_hook=m.hook_add(UC_HOOK_MEM_WRITE,ordered)
  def api(m,pc,n,k):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp);arg=lambda j:d(sp+4*j);rv=0;pop=0;self.visits.update([k]);self.services.append(k)
   if k=='GetCurrentThreadId':rv=0x318
   elif k=='GetLastError':rv=self.error
   elif k=='SetLastError':self.error=arg(1);pop=1
   elif k=='TlsGetValue':assert arg(1)==7;rv=PT;pop=1
   elif k in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive'):
    p=arg(1);assert p==self.lock+8;pop=1;v=d(p)
    if k=='AcquireSRWLockExclusive':assert v==0;w(p,1)
    elif k=='ReleaseSRWLockExclusive':assert v==1;w(p,0)
    else:rv=int(v==0);w(p,1)
   elif k=='HeapAlloc':
    assert arg(1)==0x4ff123 and arg(2)==0 and d(self.lock+44)==1;size=arg(3);pop=3;assert not self.live
    rv=0 if self.fail else ALLOC;self.events.append(('alloc',size,rv))
    if self.fail:self.error=8
    else:self.live[rv]=size
   elif k=='HeapFree':
    p=arg(3);assert arg(1)==0x4ff123 and arg(2)==0 and d(self.lock+44)==1 and p in self.live
    self.events.append(('free',p));del self.live[p];rv=1;pop=3
   else:raise AssertionError(k)
   m.reg_write(UC_X86_REG_EAX,rv);m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EIP,ret)
  for j,k in enumerate(('GetCurrentThreadId','GetLastError','SetLastError','TlsGetValue','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive','HeapAlloc','HeapFree')):
   cells=[a for a,v in im.imports.items()if v==('kernel32.dll',k)];assert len(cells)==1,(mode,k);p=H+0x100+j*0x10;w(cells[0],p);m.hook_add(UC_HOOK_CODE,api,k,begin=p,end=p)
  self.reset()
 def reset(self):
  m=self.m;self.events=[];self.services=[];self.error=0x122;self.fail=False;self.live={};self.calls.clear();self.trace_writes=False
  m.mem_write(D,bytes(0x10000));m.mem_write(ALLOC,b'\xa5'*0x100000);m.mem_write(S,bytes(0x10000));self.w(0,0xffffffff);self.w(PT+0x10,0x1122)
  for o,v in ((0,0x102),(8,0),(40,0xffffffff),(44,0)):self.w(self.lock+o,v)
 def invoke(self,a,c,b,args=(),pop=0):
  m=self.m;m.mem_write(SP,b''.join(pk(x)for x in (H,*args)));m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,c);m.reg_write(UC_X86_REG_EDX,b);m.reg_write(UC_X86_REG_MXCSR,0x1f80);m.reg_write(UC_X86_REG_FPCW,0x37f);m.reg_write(UC_X86_REG_EFLAGS,2)
  for k in REGS:m.reg_write(k,0x51ab39c5)
  try:m.emu_start(a,H,count=80000000)
  except UcError as e:raise RuntimeError((self.mode,hex(a),hex(m.reg_read(UC_X86_REG_EIP)),self.events[-8:],str(e)))from e
  assert (m.reg_read(UC_X86_REG_EIP),m.reg_read(UC_X86_REG_ESP))==(H,SP+4+4*pop)and all(m.reg_read(k)==0x51ab39c5 for k in REGS),(self.mode,hex(a),hex(m.reg_read(UC_X86_REG_EIP)),hex(m.reg_read(UC_X86_REG_ESP)))
  assert self.d(0)==0xffffffff and self.d(self.lock+8)==0 and self.d(self.lock+40)==0xffffffff and self.d(self.lock+44)==0
  return m.reg_read(UC_X86_REG_EAX)
 def node_case(self,k,removed,replacement,raw):
  m=self.m;m.mem_write(self.tree,raw);self.events=[];self.writes=[];self.calls.clear()
  before=bytes(m.mem_read(self.tree-4,4)),bytes(m.mem_read(self.tree+TREEBYTES,4));self.trace_writes=True
  self.invoke(self.names[k],removed,replacement);self.trace_writes=False
  after=bytes(m.mem_read(self.tree-4,4)),bytes(m.mem_read(self.tree+TREEBYTES,4))
  assert before==after and not self.events
  return bytes(m.mem_read(self.tree,TREEBYTES)),self.writes.copy(),dict(self.calls)
 def disable_instruction_hooks(self):
  for h in self.cover_hooks:self.m.hook_del(h)
  self.cover_hooks.clear();self.m.hook_del(self.write_hook)
 def compression(self,data):
  self.reset();m=self.m;m.mem_write(SRC,data);self.w(OUTSIZE,0x91919191)
  pointer=self.invoke(self.parent,SRC,len(data),(OUTSIZE,),0);n=self.d(OUTSIZE)
  assert pointer==ALLOC and self.live=={pointer:len(data)*2} and 0<n<=len(data)*2
  stream=bytes(m.mem_read(pointer,n));assert decode(stream)==data and bytes(m.mem_read(SRC,len(data)))==data
  # Actual stream final partial-byte is defined by original routine; only reported stream length is treated as output.
  result=(stream,bytes(m.mem_read(self.ring,8192)),bytes(m.mem_read(self.tree,TREEBYTES)),self.events.copy())
  return result
 def allocator_case(self,i,n):
  self.reset()
  if i%4==0:self.invoke(self.free,0,0,(0,),1)
  q=self.invoke(self.allocate,0,0,(n,0),2);assert q==ALLOC and self.live=={q:n}
  self.invoke(self.free,0,0,(q,),1);assert not self.live
  return self.events.copy()
 def allocation_failure(self,n):
  self.reset();self.fail=True;self.w(OUTSIZE,0x7319)
  q=self.invoke(self.parent,SRC,n,(OUTSIZE,),0);assert q==0 and self.d(OUTSIZE)==0x7319 and not self.live
  return self.events.copy()
