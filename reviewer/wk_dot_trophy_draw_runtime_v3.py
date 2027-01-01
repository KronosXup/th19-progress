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
from unicorn import *
from unicorn.x86_const import *
from collections import Counter
import random,struct
P=0x330100;Q=(P+0xeb4,P+0xf28);I=(P+0x98,P+0x358);H=0x100000;S=0x200000;SP=S+0xe000;HEAP=0x350000;HS=0x20000
W=lambda v:struct.pack('<I',v&0xffffffff)
U=lambda b:struct.unpack('<I',b)[0]
REGS={UC_X86_REG_EBX:0x11883344,UC_X86_REG_ESI:0x44226588,UC_X86_REG_EDI:0x98776655,UC_X86_REG_EBP:0x33664455}
class Trial:
 def __init__(self,tag,mode):
  self.mode=mode;self.tag=tag;R=mode=='R';o=reference()if R else ActualPE(r/tag/mode,mode);sy=o.symbols
  m=self.m=Uc(UC_ARCH_X86,UC_MODE_32)
  for sec in o.pe.sections:
   a=o.base+sec.VirtualAddress;n=max(sec.SizeOfRawData,sec.Misc_VirtualSize)
   if n:m.mem_map(a,(n+4095)&~4095)
   if sec.SizeOfRawData:m.mem_write(a,o.read(a,sec.SizeOfRawData))
  for a,n in [(0,4096),(H,4096),(S,0x10000),(0x330000,0x4000),(HEAP,HS)]:m.mem_map(a,n)
  self.put=lambda a,v:m.mem_write(a,W(v));self.d=lambda a:U(m.mem_read(a,4));put=self.put;d=self.d
  A=lambda x,n:x if R else sy[n]
  self.cookie=A(0x5c3d80,'___security_cookie');put(self.cookie,0x3355aa87)
  self.heapvar=A(0x5d14d8,'___acrt_heap');put(self.heapvar,0x4ff123)
  put(A(0x5d0d58,'___isa_available'),0)
  self.ctor=A(0x432430,'??0NetworkInf@@QAE@XZ')
  self.vt=A(0x5a9e94,'??_7NetworkInf@@6B@')
  col=o.ptr(self.vt-4) if not R else U(o.read(self.vt-4,4))
  ptr=lambda x:U(o.read(x,4))
  string=lambda p:o.read(p,128).split(b'\0',1)[0].decode()
  assert ptr(col)==0 and ptr(col+4)==0 and ptr(col+8)==0
  ch=ptr(col+16);assert ptr(ch+8)==2
  types=[]
  for i in range(2):
   desc=ptr(ptr(ch+12)+4*i);types.append(string(ptr(desc)+8))
  assert types==['.?AVNetworkInf@@','.?AVTaskInf@@'],types
  self.rtti=dict(vtable=hex(self.vt),col=hex(col),types=types,slots=[hex(ptr(self.vt+4*i)) for i in range(3)])
  self.original_constructor_writes=[]
  self.full_write_counts=[]
  self.push=A(0x40ae00,'?enqueue@NetworkCommandQueue@@QAEXH@Z')
  self.destroy=A(0x40ab50,'??1?$deque@HV?$polymorphic_allocator@H@pmr@std@@@std@@QAE@XZ')
  self.reset_input=A(0x402310,'?reset@Input@@QAEPAU1@XZ')
  self.default_resource=A(0x4628f6,'__Aligned_get_default_resource')
  self.ctorlen=1365 if R else o.procs[self.ctor][0][1];self.pushlen=143 if R else o.procs[self.push][0][1];self.dlen=206 if R else o.procs[self.destroy][0][1]
  self.coverage={k:set()for k in ('ctor','push','destroy')};self.visits=Counter();self.events=[];self.writes=[];self.live={};self.next=0;self.incase=False;self.ctor_writes=[]
  def blocks(vm,p,n,_):
   for name,a,k in [('ctor',self.ctor,self.ctorlen),('push',self.push,self.pushlen),('destroy',self.destroy,self.dlen)]:
    if a<=p and p+n<=a+k:self.coverage[name].update(range(p-a,p-a+n))
  m.hook_add(UC_HOOK_BLOCK,blocks)
  def wr(vm,k,p,n,val,_):
   if not self.incase:return
   if P<=p and p+n<=P+0x1204:self.writes.append(('object',p-P,n,val&((1<<(8*n))-1)))
   elif HEAP<=p and p+n<=HEAP+HS:self.writes.append(('heap',p-HEAP,n,val&((1<<(8*n))-1)))
  m.hook_add(UC_HOOK_MEM_WRITE,wr)
  def api(vm,p,n,label):
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:d(sp+4*i);ret=arg(0);rv=0;pop=0;self.visits[label]+=1
   if label=='HeapAlloc':
    assert (arg(1),arg(2))==(0x4ff123,0);size=arg(3);assert 0<size<HS
    rv=HEAP+self.next;self.next+=(size+15)&~15;assert self.next<=HS and rv not in self.live;self.live[rv]=size;self.events.append(('alloc',rv-HEAP,size));pop=3
   elif label=='HeapFree':
    assert (arg(1),arg(2))==(0x4ff123,0);q=arg(3);assert q in self.live,(self.tag,self.mode,q,self.live)
    size=self.live.pop(q);self.events.append(('free',q-HEAP,size));rv=1;pop=3
   elif label=='GetLastError':rv=0x3312
   elif label=='SetLastError':pop=1
   else:raise AssertionError(label)
   vm.reg_write(UC_X86_REG_EAX,rv);vm.reg_write(UC_X86_REG_ESP,sp+4+4*pop);vm.reg_write(UC_X86_REG_EIP,ret)
  for j,k in enumerate(('HeapAlloc','HeapFree','GetLastError','SetLastError')):
   q=[a for a,t in o.imports.items()if t==('kernel32.dll',k)]
   if not q and k in ('GetLastError','SetLastError'):continue
   assert len(q)==1,(mode,k,q);p=H+0x100+j*16;put(q[0],p);m.hook_add(UC_HOOK_CODE,api,k,begin=p,end=p)
  put(0,0xffffffff);self.res=self.call(self.default_resource,0)
 def call(self,addr,receiver,args=(),pop=0):
  m=self.m;put=self.put;put(SP,H)
  for i,z in enumerate(args):put(SP+4+4*i,z)
  m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,receiver);m.reg_write(UC_X86_REG_EDX,0x55aa3344);m.reg_write(UC_X86_REG_EFLAGS,2);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
  for k,v in REGS.items():m.reg_write(k,v)
  self.visits['call_'+hex(addr)]+=1
  try:m.emu_start(addr,H,count=4000000)
  except UcError as e:raise RuntimeError((self.tag,self.mode,hex(addr),hex(m.reg_read(UC_X86_REG_EIP)),self.events[-8:]))from e
  assert m.reg_read(UC_X86_REG_EIP)==H and m.reg_read(UC_X86_REG_ESP)==SP+4+4*pop and all(m.reg_read(k)==v for k,v in REGS.items()) and self.d(0)==0xffffffff
  return m.reg_read(UC_X86_REG_EAX)
 def qstate(self,q):
  d=self.d;assert d(q)==self.res
  return tuple(d(q+i)for i in range(4,24,4))
 def values(self,q):
  d=self.d;proxy,table,n,begin,count=self.qstate(q)
  if not count:return []
  assert n>0 and not n&(n-1) and table!=0
  return [d(d(table+4*((begin+j)//4&(n-1)))+4*((begin+j)&3)) for j in range(count)]
 def state(self):
  m=self.m
  return (tuple(self.qstate(p)for p in Q),bytes(m.mem_read(HEAP,self.next)),tuple(sorted(self.live.items())),tuple(self.events),tuple(bytes(m.mem_read(p,0x2c0))for p in I))
 def run(self,j,initial,sequences,shift):
  m=self.m;self.incase=False;self.live.clear();self.events.clear();self.writes.clear();self.next=0;m.mem_write(P,initial);m.mem_write(HEAP,b'\xa5'*HS);self.put(0,0xffffffff)
  self.incase=True
  assert self.call(self.ctor,P)==P
  assert self.d(P)==self.vt
  assert bytes(m.mem_read(P+0xe21,3))==initial[0xe21:0xe24]
  written={i for kind,p,n,v in self.writes if kind=='object' for i in range(p,p+n)}
  self.full_write_counts.append(dict(total=len(self.writes),distinct=len(written),untouched=sorted(set(range(0x1204))-written)))
  normalized=bytearray(m.mem_read(P,0x1204))
  normalized[:4]=b'Vt__'
  for q in Q:
   self.qstate(q)
   normalized[q-P:q-P+4]=b'PmR_'
  assert normalized[0xe21:0xe24]==initial[0xe21:0xe24]
  if j==0:
   self.ctor_writes=[(k,p,n,0 if k=='object' and p in (0,0xeb4,0xf28) else v) for k,p,n,v in self.writes]
  constructor_state=bytes(normalized)
  self.incase=False
  for p in Q:
   proxy,table,n,begin,count=self.qstate(p);assert proxy in self.live and self.live[proxy]==8 and self.d(proxy)==p+4 and self.d(proxy+4)==0 and (table,n,begin,count)==(0,0,0,0)
  initial_state=self.state();self.writes.clear();self.incase=True
  for k,(q,vals) in enumerate(zip(Q,sequences)):
   cut=0
   for z,value in enumerate(vals):
    self.call(self.push,q,(value,),1)
    # Seed a separate valid existing queue state after preceding legitimate pushes:
    # pop_front on 32-bit deque leaves allocated blocks and advances Myoff.
    if shift and z==15:
     self.put(q+0x10,5);self.put(q+0x14,11);cut=5
    assert self.values(q)==[x&0xffffffff for x in vals[cut:z+1]],(self.tag,j,k,z,self.values(q))
  middle_state=self.state();push_writes=list(self.writes);self.writes.clear()
  for q in reversed(Q):self.call(self.destroy,q)
  self.incase=False
  assert not self.live and all(self.qstate(p)==(0,0,0,0,0)for p in Q)
  ending=self.state()
  return constructor_state,initial_state,middle_state,ending,tuple(push_writes),tuple(self.writes)
from struct import pack,unpack
MAN=0x10000000;BANK=0x18010000;TASKQ=0x18100000;NEIGH=(TASKQ+0x100,TASKQ+0x180);WORLD=0x4200000;REC=WORLD+0x2e868
DATA=0x3601000;SURF=0x360a000;FACE=0x360b000;TEXVT=BANK+0x6000;SURFVT=0x360c000
QFREE=MAN+0x64c076c;SLOT0=MAN+0x754;SLOT55=MAN+0x64c0780+55*4;TRACK=8
class TrophyMachine(Trial):
 def __init__(self,tag,mode):
  super().__init__(tag,mode)
  R=mode=='R';im=reference()if R else ActualPE(r/tag/mode,mode);sy=im.symbols;m=self.m
  A=lambda a,s:a if R else sy[s]
  self.own=A(0x5d1c24,'_trophy_panel');self.ani=A(0x5d19bc,'_animation');self.taskq=A(0x5d1a24,'_chain_manager')
  self.world=A(0x5d1c00,'_network_world');self.status=A(0x62cdf8,'_record_status');self.rng=A(0x5c6638,'_rng4')
  self.notice=A(0x625440,'_notice');self.rec_base=A(0x5d1c34,'_trophy_records');self.name=A(0x638f10,'_trophy_name')
  self.speed=A(0x5c6418,'_game_speed');self.speed_slots=A(0x596da0,'_speed_slots');self.mag=A(0x62eeb0,'_magnification');self.views=A(0x62ce48,'_view_offsets')
  self.vt=A(0x5a9d94,'??_7TrophyInf@@6B@');self.basevt=A(0x5a7290,'??_7TaskInf@@6B@')
  self.scalar=self.d(self.vt);self.cb=A(0x55bf40,'_trophy_step');self.draw=A(0x55bf30,'?f_55bf30@@YAHPAX@Z')
  self.factory=A(0x55c820,'?announce_trophy@@YIPAVTrophyInf@@H@Z');self.init=A(0x55c2b0,'?initialize@TrophyInf@@QAEHH@Z')
  self.step=A(0x55bf60,'?step@TrophyInf@@QAEHXZ');self.transition=A(0x431b60,'?transition@TrophyInf@@QAEXH@Z')
  self.pop=A(0x40a8e0,'?dequeue@NetworkCommandQueue@@QAEHH@Z')
  self.decode=A(0x55be50,'?decodeName@TrophyRecord@@QBEPBDXZ')
  self.ctor0=None if R else sy.get('??0TrophyInf@@QAE@XZ')
  self.locks=(A(0x62ad48,'_allocation_guard'),A(0x62ad18,'_chain_lock'),A(0x62aef8,'_stream_guard'),A(0x62aec8,'_creation_guard'))
  for a,n in [(MAN,0x10000),(MAN+0x64c0000,0x10000),(MAN+0x8200000,0x2000),(BANK,0x10000),(TASKQ,0x1000),(WORLD,0x70000)]:m.mem_map(a,n)
  col=self.d(self.vt-4);ch=self.d(col+16);arr=self.d(ch+12)
  types=[bytes(m.mem_read(self.d(self.d(arr+4*i))+8,120)).split(b'\0')[0].decode()for i in range(self.d(ch+8))]
  assert types==['.?AVTrophyInf@@','.?AVTaskInf@@']
  self.rtti=dict(vtable=hex(self.vt),types=types,slots=[hex(self.d(self.vt+4*i))for i in range(3)],scalar_symbol=''if R else [k for k,v in sy.items()if v==self.scalar and 'TrophyInf' in k])
  self.held=[];self.trace=[];self.trophy_calls=[];self.handles=[];self.cover={}
  self.native_writes=[];self.capture=False
  def win(vm,p,n,name):
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:self.d(sp+4*i);ret=arg(0);rv=0;pop=0
   self.visits[name]+=1
   if name=='GetCurrentThreadId':rv=0x318
   else:
    p=arg(1);k=self.locks.index(p-8);old=self.d(p);pop=1
    if name in ('AcquireSRWLockExclusive','TryAcquireSRWLockExclusive'):
     assert old==0;self.put(p,1);self.held.append(k);rv=int(name=='TryAcquireSRWLockExclusive')
    elif name=='ReleaseSRWLockExclusive':
     assert old==1 and self.held and self.held.pop()==k;self.put(p,0)
    if self.capture:self.trace.append((name,k))
   vm.reg_write(UC_X86_REG_EAX,rv);vm.reg_write(UC_X86_REG_ESP,sp+4+4*pop);vm.reg_write(UC_X86_REG_EIP,ret)
  for j,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','TryAcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
   cells=[a for a,t in im.imports.items()if t==('kernel32.dll',name)];assert len(cells)==1
   p=H+0x300+16*j;self.put(cells[0],p);m.hook_add(UC_HOOK_CODE,win,name,begin=p,end=p)
  self.locale=A(0x5c3ed8,'___acrt_initial_locale_data');self.mb=0x5c4188 if R else self.d(sy['___acrt_initial_locale_pointers']+4)
  self.fls=A(0x5c3ed4,'___acrt_flsindex');self.loc_global=A(0x5d1050,'___acrt_current_locale_data');self.mb_global=A(0x5d14b4,'___acrt_current_multibyte_data')
  self.pt=0x3500000;m.mem_map(self.pt,4096)
  self.cache=0x5d0fc8+32*4
  if not R:
   fun=next(v for k,v in sy.items()if k.startswith('?try_get_function@@') and im.units[k].endswith('winapi_thunks.obj'))
   xx=next(x for x in dis.disasm(im.read(fun,64),fun)if x.mnemonic=='lea'and '[eax*4 + 'in x.op_str)
   self.cache=int(xx.op_str.split('+ ')[1][:-1],16)+5*4
   op=next(v for k,v in sy.items()if k.startswith('?_OptionsStorage@?1??__local_stdio_printf_options'))
   self.put(op,0);self.put(op+4,0)
  c=self.d(self.cookie);shift=c&31;v=0xffffffff;self.put(self.cache,(((v<<shift)|(v>>(32-shift)))&0xffffffff)^c)
  self.put(self.fls,7);self.put(self.loc_global,self.locale);self.put(self.mb_global,self.mb)
  def fls(vm,p,n,k):
   sp=vm.reg_read(UC_X86_REG_ESP);assert self.d(sp+4)==7
   self.visits[k]+=1;vm.reg_write(UC_X86_REG_EAX,self.pt);vm.reg_write(UC_X86_REG_EIP,self.d(sp));vm.reg_write(UC_X86_REG_ESP,sp+8)
  for j,k in enumerate(('FlsGetValue','TlsGetValue')):
   cells=[a for a,t in im.imports.items()if t==('kernel32.dll',k)]
   if not cells:continue
   assert len(cells)==1;p=H+0x400+j*16;self.put(cells[0],p);m.hook_add(UC_HOOK_CODE,fls,k,begin=p,end=p)
  self.caption=A(0x4cd2e0,'_trophy_text');self.raster=A(0x4b2a50,'_raster_animation_caption')
  self.fmt=A(0x472bf7,'___stdio_common_vsprintf_s')
  m.mem_map(DATA-0x1000,0x10000)
  self.glyph=A(0x5c6420,'_glyph_surface');self.baseline=A(0x62cdec,'_font_baseline')
  self.faces={name:address for name,address in zip(['primary_font','family1','family2','family3','family4','family5','family6','family7','large_font','default_font','family10','family11','family12','family13'],[0x62b09c,0x62cdc0,0x62cdc4,0x62cdc8,0x62cdcc,0x62cdd0,0x62cdd4,0x62cdd8,0x62b098,0x623e3c,0x62cddc,0x62cde0,0x62cde4,0x62cde8])}if R else {n:sy['_'+n] for n in ['primary_font','family1','family2','family3','family4','family5','family6','family7','large_font','default_font','family10','family11','family12','family13']}
  def service(vm,pc,n,k):
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:self.d(sp+4*i);take=0;rv=0
   sign=lambda x:x if x<0x80000000 else x-0x100000000
   if k=='convert':
    code,flags,src,length,dest,capacity=[arg(i)for i in range(1,7)]
    assert (code,flags,length,capacity)==(932,0,0xffffffff,256)
    raw=bytes(vm.mem_read(src,256)).split(b'\0')[0];word=raw.decode('cp932');wide=(word+'\0').encode('utf-16-le')
    assert len(wide)<=512;vm.mem_write(dest,wide);self.trophy_calls.append((k,word));rv=len(wide)//2;take=24
   elif k=='select':
    assert arg(1)==FACE;rv=self.selected;self.selected=arg(2);self.trophy_calls.append((k,self.selected));take=8
   elif k=='background':
    assert arg(1)==FACE;self.trophy_calls.append((k,arg(2)));rv=1;take=8
   elif k=='color':
    assert arg(1)==FACE;self.color=arg(2);self.trophy_calls.append((k,self.color));take=8
   elif k=='drawtext':
    dc,x,y,p,count=[arg(i)for i in range(1,6)];x,y=sign(x),sign(y);assert dc==FACE and count<=256
    word=bytes(vm.mem_read(p,count*2)).decode('utf-16-le');self.trophy_calls.append((k,x,y,word,self.color))
    for i,ch in enumerate(word):
     col=x+i;row=y
     if 0<=col<self.width and 0<=row<self.height:
      value=self.color^(ord(ch)&0xff)
      if self.bpp==2:value=((value>>20)&15)<<8|((value>>12)&15)<<4|(value>>4)&15 if self.fmt_code==26 else ((value>>19)&31)<<10|((value>>11)&31)<<5|(value>>3)&31
      vm.mem_write(DATA+(row*self.width+col)*self.bpp,value.to_bytes(self.bpp,'little'))
    rv=1;take=20
   elif k=='surface':
    assert arg(1)in [BANK+0x5000+32*i for i in range(6)] and arg(2)==0
    self.put(arg(3),0 if self.no_surface else SURF);self.trophy_calls.append((k,arg(1),not self.no_surface));take=12
   elif k=='upload':
    surf,pal,rect,bits,fmt,stride,pal2,box,filt,key=[arg(i)for i in range(1,11)]
    assert surf==(0 if self.no_surface else SURF) and(bits,fmt,stride,pal,pal2,filt,key)==(DATA,self.fmt_code,self.width*self.bpp,0,0,1,0)
    self.trophy_calls.append((k,bytes(vm.mem_read(rect,16)).hex(),bytes(vm.mem_read(box,16)).hex(),sha(bytes(vm.mem_read(DATA,self.length)))));take=40
   elif k=='release':
    assert arg(1)==SURF;self.trophy_calls.append((k,));take=4
   else:raise AssertionError(k)
   self.visits['modeled_'+k]+=1
   vm.reg_write(UC_X86_REG_EAX,rv);vm.reg_write(UC_X86_REG_EIP,arg(0));vm.reg_write(UC_X86_REG_ESP,sp+4+take)
  funcs={'convert':A(0x57b0e8,'_convert_text'),'select':A(0x57b034,'_select_object'),'background':A(0x57b024,'_set_background_mode'),'color':A(0x57b020,'_set_text_color'),'drawtext':A(0x57b018,'_text_out'),'upload':A(0x57b3b8,'_upload_font')}
  for i,(k,p)in enumerate(funcs.items()):
   x=H+0x500+i*16;self.put(p,x);m.hook_add(UC_HOOK_CODE,service,k,begin=x,end=x)
  for i,k in enumerate(('surface','release')):
   x=H+0x580+i*16;m.hook_add(UC_HOOK_CODE,service,k,begin=x,end=x)
  def raster(vm,p,n,_):
   self.visits['true_raster']+=1
  m.hook_add(UC_HOOK_CODE,raster,begin=self.raster,end=self.raster)
  self.raster_helpers={'alpha':A(0x4b3690,'?support_4b3690@@YG_NHH@Z'),'convolution':A(0x4b3760,'?support_4b3760@@YG_NH@Z'),'edge':A(0x4b3930,'?support_4b3930@@YG_NI@Z')}
  for k,p in self.raster_helpers.items():
   m.hook_add(UC_HOOK_CODE,lambda vm,p,n,k:self.visits.update(['true_'+k]),k,begin=p,end=p)
  def fmt(vm,p,n,_):
   self.visits['real_crt_printf']+=1
  m.hook_add(UC_HOOK_CODE,fmt,begin=self.fmt,end=self.fmt)
  # Actual separate root addresses and true child calls. The text raster path
  # is intentionally fail-closed if a fixture unintentionally enters it.
  roots={'announce':(self.factory,511),'init':(self.init,354),'callback':(self.cb,12),'step':(self.step,493),'pop':(self.pop,128),'decode':(self.decode,44),
         'caption':(self.caption,407),'raster':(self.raster,1100),'scalar':(self.scalar,273),'transition':(self.transition,84),'draw':(self.draw,6)}
  for k,(p,n)in roots.items():
   if not R:n=im.procs[p][0][1]
   self.cover[k]=set()
   m.hook_add(UC_HOOK_CODE,lambda vm,a,s,extra:extra[1].update(range(a-extra[0],a-extra[0]+s)),(p,self.cover[k]),begin=p,end=p+n-1)
  def obs(vm,p,n,k):
   if not self.capture:return
   self.visits['true_'+k]+=1
   sp=vm.reg_read(UC_X86_REG_ESP);arg=lambda i:self.d(sp+4*i);cx=vm.reg_read(UC_X86_REG_ECX)
   if k=='spawn':
    assert cx==BANK
    out,unused,scr,at,angle,layer,flags,direct=(arg(i)for i in range(1,9))
    assert scr in (0,7,8) and (at,angle,layer,flags,direct)==(0,0,0xffffffff,4,0),(self.tag,self.mode,scr,at,angle,layer,flags,direct)
    self.trophy_calls.append((k,scr,at,angle,layer,flags,direct))
   elif k=='consume':
    assert cx==self.d(self.own)+0x14
    self.trophy_calls.append((k,))
   elif k=='new_task':
    assert arg(1)==self.cb
    self.trophy_calls.append((k,))
   elif k in ('update','draw_task'):
    assert arg(2)==(17 if k=='update'else 91);self.trophy_calls.append((k,arg(1)-HEAP,arg(2)))
   elif k=='real_lookup':
    self.trophy_calls.append((k,arg(1)))
   elif k=='real_dispose':
    self.trophy_calls.append((k,self.d(cx)))
   elif k=='text':
    assert (arg(1),arg(3),arg(4),arg(5),arg(6))==(MAN,0x80c0c0,0,9,0) and (arg(2)==0 or arg(2) in [SLOT0+k*0x64c for k in range(1,TRACK+1)]),(self.mode,[hex(arg(i))for i in range(1,9)])
    fmt=bytes(vm.mem_read(arg(7),100)).split(b'\0')[0]
    # This narrow real renderer service is unresolved; observe exact bytes of
    # its original/candidate arguments but do not perform host rendering.
    name=bytes(vm.mem_read(arg(8),256)).split(b'\0')[0] if R and arg(7)==0x5a2068 else None
    if not R and arg(7)==sy['?trophy_title_format@@3QBDB']:name=bytes(vm.mem_read(arg(8),256)).split(b'\0')[0]
    self.trophy_calls.append((k,arg(2),fmt.hex(),None if name is None else name.hex()))
   elif k=='decode':
    self.trophy_calls.append((k,(cx-self.rec_base)//0x704))
   elif k=='notice':
    assert cx==self.notice and arg(1)==79 and arg(2)==0;self.trophy_calls.append((k,))
   elif k=='scalar':
    self.trophy_calls.append((k,arg(1)))
   else:self.trophy_calls.append((k,))
  for k,p in [('spawn',A(0x4cb960,'?support_4cb960@Bank@@QAEPAUHandle@@PAU2@HHPBUVec@@MHIPAPAUObject@@@Z')),('consume',self.pop),('new_task',A(0x4d5a60,'?support_4d5a60@@YGPAUFrameTask@@P6AHPAX@Z@Z')),
              ('update',A(0x4d5c70,'?support_4d5c70@@YGHPAUFrameTask@@H@Z')),('draw_task',A(0x4d5bb0,'?support_4d5bb0@@YGHPAUFrameTask@@H@Z')),
              ('real_lookup',A(0x4cb8b0,'?lookup@Manager@@QAEPAUObject@@UHandle@@@Z')),('real_dispose',A(0x4cb3d0,'?dispose@Handle@@QAEXXZ')),('decode',self.decode),('text',A(0x4cd2e0,'_trophy_text')),('notice',A(0x4bb8d0,'?enqueue@Notice@@QAEXHH@Z')),('scalar',self.scalar)]:
   m.hook_add(UC_HOOK_CODE,obs,k,begin=p,end=p)
  def wr(vm,k,p,n,val,_):
   if not self.capture:return
   if REC<=p and p+n<=REC+0x311:self.native_writes.append(('record',p-REC,n,val&((1<<(8*n))-1)))
   elif p in (self.rng+4,self.rng+20):self.native_writes.append(('rng',p-self.rng,n,val&0xffffffff))
   elif p==self.status:self.native_writes.append(('status',n,val&0xffffffff))
  m.hook_add(UC_HOOK_MEM_WRITE,wr)
 def reset_fixture(self,j,seed):
  m=self.m;d=self.d;w=self.put;rr=random.Random(seed);self.capture=False
  self.next=0;self.live.clear();self.events.clear();self.writes.clear();self.native_writes.clear();self.trace.clear();self.trophy_calls.clear();self.held.clear()
  m.mem_write(HEAP,b'\xa5'*HS);m.mem_write(MAN,bytes(0x10000));m.mem_write(MAN+0x64c0000,bytes(0x10000));m.mem_write(BANK,bytes(0x10000));m.mem_write(TASKQ,bytes(0x1000));m.mem_write(WORLD,bytes(0x70000))
  w(self.own,0);w(self.ani,MAN);w(self.taskq,TASKQ);w(self.world,WORLD);w(self.status,0);w(0,0xffffffff)
  for lk in self.locks:
   m.mem_write(lk,bytes(48));w(lk,0x102);w(lk+40,0xffffffff)
  w(self.speed,0x3f800000);w(self.speed_slots,self.speed);w(self.mag,0x3f800000);m.mem_write(self.views,bytes(16))
  m.mem_write(REC,rr.randbytes(0x311))
  ids=(j%5,(j%5)+7)
  for k in ids:m.mem_write(REC+0xac+k,b'\0')
  total=sum(m.mem_read(REC+0xa4,0x24b))&255;m.mem_write(REC+0x2f0,bytes([(total+int(j%3==0))&255]))
  m.mem_write(self.rng,pack('<6I',0,rr.randrange(1,0x7fffffff),0,0,0xffff00,0))
  m.mem_write(self.notice,bytes(0x22f4))
  for k in range(12):w(self.notice+28+520*k,0xffffffff)
  for i,ne in enumerate(NEIGH):
   root=TASKQ+i*0x28;head=root+0x14;link=ne+0x14
   w(head,root);w(head+4,link);w(head+8,0);w(head+12,0)
   w(link,ne);w(link+4,0);w(link+8,head);w(link+12,0)
   w(ne,[0,16,17,89,90,91][(j+i)%6])
  w(BANK,55);w(BANK+0x210,BANK+0x8000);w(SLOT55,BANK)
  nodes=[SLOT0+(k+1)*0x64c+0x634 for k in range(TRACK)]
  for i,z in enumerate([0,nodes[0],0,QFREE,nodes[-1]]):w(QFREE+4*i,z)
  for k,n in enumerate(nodes):
   p=n-0x634
   for i,z in enumerate([p,nodes[k+1]if k<TRACK-1 else 0,nodes[k-1]if k else QFREE,QFREE,0,k+1]):w(n+4*i,z)
   w(p+0x4d8,0);w(p+0x644,0);w(p+0x648,k+1)
  for k in range(12):
   tpl=BANK+0x8000+0x634*k
   for i,z in enumerate([5,55,55,j%6,k,0xffffffff]):w(tpl+0x18+4*i,z)
   w(tpl+0x4bc,0x40 if j&1 else 0);m.mem_write(tpl+0x4b4,b'\x01')
  w(BANK+0x220,BANK+0x2000);w(BANK+0x224,0);w(BANK+0x228,BANK+0x4000)
  w(MAN+0x8200f7c,j)
  for id in ids:
   plain=('synthetic trophy %d-%d'%(j,id)).encode()+b'\0';key=0x77;delta=7;out=bytearray()
   for x in plain:out.append(x^key);key=(key+delta)&255;delta=(delta+0x10)&255
   m.mem_write(self.rec_base+id*0x704,bytes(out)+bytes(0x704-len(out)))
  m.mem_write(self.name,bytes(256))
  m.mem_write(self.pt,bytes(4096))
  for off,val in [(0x4c,self.locale),(0x48,self.mb),(0x18,1),(0x350,1),(0x6c,0x43),(0x172,0x43),(0x10,0x1234)]:w(self.pt+off,val)
  for k in range(6):
   p=BANK+0x2000+0x58*k;w(p+8,(55<<8)|k)
   m.mem_write(p+0xc,pack('<4f',*(rr.uniform(-8,150)for i in range(4))))
   m.mem_write(p+0x4c,pack('<f',rr.uniform(20,180)))
   w(BANK+0x4000+24*k,BANK+0x5000+32*k)
  self.setup_raster(j)
  return ids
 def setup_raster(self,j):
  m=self.m;w=self.put
  self.selected=FACE+0xf0;self.color=0;self.no_surface=j%7==0
  self.fmt_code=[21,25,26,22][j%4];self.bpp=2 if self.fmt_code in (25,26)else 4
  self.width=64;self.height=96;self.length=self.width*self.height*self.bpp
  m.mem_write(DATA-16,b'X'*16+bytes([0x83])*self.length+b'Y'*16)
  for off,val in zip(range(0x100,0x124,4),[self.fmt_code,self.width,self.height,self.length,self.width*self.bpp,FACE,FACE+0xf0,FACE+0xe0,DATA]):w(self.glyph+off,val)
  w(self.baseline,(j//4)&1)
  for k,ptr in enumerate(self.faces.values()):w(ptr,FACE+4+4*k)
  for k in range(6):w(BANK+0x5000+32*k,TEXVT)
  w(TEXVT+72,H+0x580);w(SURF,SURFVT);w(SURFVT+8,H+0x590)
 def raster_state(self):
  assert bytes(self.m.mem_read(DATA-16,16))==b'X'*16 and bytes(self.m.mem_read(DATA+self.length,16))==b'Y'*16
  return self.selected,sha(bytes(self.m.mem_read(DATA,self.length)))
 def state(self,owner):
  m=self.m;d=self.d;raw=bytearray(m.mem_read(HEAP,self.next))
  if owner:
   p=owner-HEAP
   for off,roles in [(0,{self.vt:0x5a9d94,self.basevt:0x5a7290}),(0x14,{self.res:0x5aa000})]:
    v=U(raw[p+off:p+off+4]);assert v in roles,(self.tag,self.mode,off,hex(v));raw[p+off:p+off+4]=W(roles[v])
   for k in (8,12):
    ptr=d(owner+k)
    if ptr:
     z=ptr-HEAP+8
     v=U(raw[z:z+4])
     if v in (self.cb,self.draw):raw[z:z+4]=W(0x55bf40 if v==self.cb else 0x55bf30)
  return (bytes(raw),tuple(sorted(self.live.items())),tuple(self.events),bytes(m.mem_read(REC,0x311)),bytes(m.mem_read(self.rng,24)),d(self.status),d(self.own),
          bytes(m.mem_read(TASKQ,0x200)),bytes(m.mem_read(self.notice,0x22f4)),bytes(m.mem_read(self.name,256)),bytes(m.mem_read(MAN+0x714,64)),
          bytes(m.mem_read(QFREE,20)),tuple(bytes(m.mem_read(SLOT0+k*0x64c,0x64c))for k in range(1,TRACK+1)),d(MAN+0x8200f7c),d(BANK+0x238),self.raster_state())
 def case(self,j,seed):
  ids=self.reset_fixture(j,seed);m=self.m;d=self.d;w=self.put;self.capture=True
  owner=self.call(self.factory,ids[0]);assert owner and d(self.own)==owner and self.live[owner]==0x58 and d(owner)==self.vt
  assert d(owner+0x10)==BANK and d(owner+0x28)==1 and d(owner+0x30)==0
  assert self.call(self.factory,ids[0])==0
  assert self.call(self.factory,ids[1])==owner and d(owner+0x28)==2
  states=[self.state(owner)]
  up=d(owner+8);assert d(up+8)==self.cb and d(up+0x24)==owner
  # The actual registered task callback is executed, not a test shim.
  for phase in range(2):
   assert self.call(d(up+8),0,(owner,))==1 and d(owner+0x30)==1
   assert d(owner+0x28)==1-phase
   states.append(self.state(owner))
   w(owner+0x3c,239);m.mem_write(owner+0x40,pack('<f',239.0))
   assert self.call(d(up+8),0,(owner,))==1 and d(owner+0x3c)==240
   assert self.call(d(up+8),0,(owner,))==1 and d(owner+0x30)==(0 if phase==0 else 2)
   states.append(self.state(owner))
  assert self.call(d(up+8),0,(owner,))==1
  assert not d(self.own) and not self.live,(self.tag,self.mode,self.live)
  states.append(self.state(owner));self.capture=False
  return tuple(states),tuple(self.trophy_calls),tuple(self.native_writes),tuple(self.trace)
