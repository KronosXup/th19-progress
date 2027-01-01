# Actual original and stock image execution, synthetic archive records only.
import sys,random,collections,hashlib,json
sys.path[:0]=['/judge','/libpy']
from gate133 import Image,check,sha,dis,ORIGINAL
from pathlib import Path
from unicorn import *
from unicorn.x86_const import *
from struct import pack,unpack
from vendor_map_replay_image_v3 import ReplayVendorMapImage
from native_identity_replay_v4 import identify
from inspect_module import load
O=Image(Path('/reference/original.exe'))
ACTIVE_SEED='legacy'
def packed(tokens):
 bits=[]
 for t in tokens:
  if len(t)==1:bits.extend([1]+[int(c)for c in f'{t[0]:08b}'])
  else:bits.extend([0]+[int(c)for c in f'{t[0]:013b}'+f'{t[1]-3:04b}'])
 bits.extend([0]*14)
 while len(bits)%8:bits.append(0)
 return bytes(sum(bits[j+i]<<(7-i)for i in range(8))for j in range(0,len(bits),8))
def model(data,dictionary):
 ring=bytearray(dictionary);p=1;bit=0;output=bytearray()
 def field(n):
  nonlocal bit
  v=0
  for _ in range(n):
   v=(v<<1)|(data[bit//8]>>(7-(bit%8))&1 if bit//8<len(data)else 0);bit+=1
  return v
 while True:
  if field(1):values=(field(8),)
  else:
   start=field(13)
   if start==0:break
   n=field(4)+3
   values=((start+i)&8191 for i in range(n))
   for pos in values:
    v=ring[pos];output.append(v);ring[p]=v;p=(p+1)&8191
   continue
  for v in values:output.append(v);ring[p]=v;p=(p+1)&8191
 return bytes(output),bytes(ring)
schemes=[(0x1b,0x73,0x100,0x3800),(0x12,0x43,0x200,0x3e00),(0x35,0x79,0x400,0x3c00),(0x03,0x91,0x80,0x6400),(0xab,0xdc,0x80,0x7000),(0x51,0x9e,0x100,0x4000),(0xc1,0x15,0x400,0x2c00),(0x99,0x7d,0x80,0x4400)]
def cipher(raw,key,step,block,limit):
 out=bytearray(raw);tail=len(raw)%block;length=(len(raw)&~1)-(tail if tail<block//4 else 0);pos=0
 while length>0 and limit>0:
  n=min(length,block);seq=list(range(pos+n-1,pos-1,-2))+list(range(pos+n-2,pos-1,-2))
  for j,k in enumerate(seq):out[pos+j]=raw[k]^key;key=(key+step)&255
  pos+=n;length-=n;limit-=n
 return bytes(out)
def place(mem,addr,data):mem[addr-D:addr-D+len(data)]=data
def encode_runs(raw,dictionary):
 # Greedy overlapping match tokens against the preceding output byte.
 tokens=[];pos=0;matches=0
 while pos<len(raw):
  n=0
  if pos and raw[pos]==raw[pos-1] and pos&8191:
   while n<18 and pos+n<len(raw) and raw[pos+n]==raw[pos-1]:n+=1
  if n>=3:
   tokens.append((pos&8191,n));matches+=1;pos+=n
  else:tokens.append((raw[pos],));pos+=1
 result=packed(tokens)
 assert model(result,dictionary)[0]==raw
 return result,matches

H=0x100000;S=0x200000;SP=S+0xe000;PT=0x320000;D=0x300000;OBJ=D+0x100;NAME=D+0x1000;ROWS=D+0x1400;NAMES=D+0x1600;STREAM=D+0x1900;MSG=D+0x1a00;STORE_DATA=0x340000;ALLOC0=0x1000000;ALLOCSTEP=0x20000;HANDLE=0x7a2351
pk=lambda v:pack('<I',v&0xffffffff);REGS=(UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
def fixture(i,kind):
 rr=random.Random(0x550250+i if ACTIVE_SEED=="legacy" else int.from_bytes(hashlib.sha256((ACTIVE_SEED+"|replay-synthetic|"+str(i)).encode()).digest(),"little"));name=['td19_000.rpy','th19_001.rpy','表ソ.rpy','folder/test.rpy'][i%4] if kind!='archive'else 'replay.rpy';name=name.encode('cp932')
 stages=[0,1,2,3,5,6,7][i%7];data=bytearray(0x140);pack_into=lambda b,off,fmt,*v:b.__setitem__(slice(off,off+len(pack(fmt,*v))),pack(fmt,*v))
 pack_into(data,0x124,'<i',stages)
 ids=list(range(7));rr.shuffle(ids);layout=[]
 for j in range(min(6,stages)):
  n=1+rr.randrange(48);size=n*6+rr.randrange(0,18);offset=len(data);a=bytearray(0x2558+size);pack_into(a,0,'<4I',ids[j],rr.randrange(1000),n,size)
  a[0x1c:0x1c+36]=rr.randbytes(36);a[0x2558:]=rr.randbytes(size);data+=a;layout.append((ids[j],offset,n,size))
 raw=bytes(data);dict0=rr.randbytes(8192);stream,refs=encode_runs(raw,dict0)
 encrypted=cipher(cipher(stream,0x7d,0x3a,0x100,len(stream)),0x5c,0xe1,0x400,len(stream))
 header=bytearray(36);pack_into(header,0,'<IH',0x72383174 if kind!='magic'else 0x12345678,6 if kind!='version'else 7);pack_into(header,0x1c,'<2I',len(encrypted),len(raw));blob=bytes(header)+encrypted
 return dict(i=i,kind=kind,name=name,raw=raw,stream=stream,blob=blob,layout=layout,dictionary=dict0,scratch=rr.randbytes(0x8000),refs=refs,stages=stages)
class Run:
 def __init__(self,tag,mode):
  self.tag=tag;self.mode=mode;R=mode=='R';im=O if R else ReplayVendorMapImage(Path('/artifacts/trial'+mode),'battle',mode);self.image=im;sy=im.symbols;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
  for s in im.pe.sections:
   n=s.SizeOfRawData
   if n:m.mem_map(im.base+s.VirtualAddress,(max(n,s.Misc_VirtualSize)+4095)&~4095);m.mem_write(im.base+s.VirtualAddress,im.read(im.base+s.VirtualAddress,n))
  for a,n in [(0,4096),(H,4096),(S,0x10000),(D,0x10000),(PT,4096),(STORE_DATA,0x20000),(ALLOC0,0x100000)]:m.mem_map(a,n)
  self.w=lambda a,v:m.mem_write(a,pk(v));self.d=lambda a:unpack('<I',m.mem_read(a,4))[0];w=self.w;d=self.d;self.st=lambda a:bytes(m.mem_read(a,256)).split(b'\0')[0]
  N=lambda a,s:a if R else sy[s if s in sy else next(k for k in sy if k.startswith(s))]
  self.entry=N(0x550250,'?load@ReplayInf@@');self.close=N(0x4d5330,'_close_current_file');self.read=N(0x4d5390,'@read_current_bytes@4');self.store=N(0x62b05c,'_packed_store');self.vt=N(0x5a9df0,'??_7MemFile@Pbg@@6B@');self.scratch=N(0x62f4f0,'_archive_cipher_scratch');self.dictionary=N(0x609e30,'_archive_sliding_window');self.read_lock=N(0x62ad78,'_read_guard');self.alloc_lock=N(0x62ad48,'_allocation_guard');self.locks={self.read_lock:'read',self.alloc_lock:'alloc'};self.flags=N(0x62b0ac,'_runtime_file_flags');self.handle=N(0x5c6414,'_capture_file');self.cwd=N(0x62ce79,'_captureDirectory');self.restore=N(0x62de79,'_restoreDirectory')
  self.cookie=N(0x5c3d80,'___security_cookie');w(self.cookie,0x2e76487b);w(N(0x5d14d8,'___acrt_heap'),0x4ff123)
  w(N(0x5c3ed4,'___acrt_flsindex'),7);w(PT+0x4c,PT+0x400);w(N(0x5d1050,'___acrt_current_locale_data'),PT+0x400);w(PT+0x408,0)
  if R:cache=0x5d0fc8+32*4
  else:
   addr=next(v for n,v in sy.items()if n.startswith('?try_get_function@@')and im.units[n].endswith('winapi_thunks.obj'));ii=next(x for x in dis.disasm(im.read(addr,64),addr)if x.mnemonic=='lea'and '[eax*4 + 'in x.op_str);cache=int(ii.op_str.split('+ ')[1][:-1],16)+5*4
  w(cache,0xffffffff^d(self.cookie));self.visits=collections.Counter();self.cover={k:set()for k in ('entry','close','read')}
  for k,ln in zip(self.cover,(862,86,194)if R else (im.procs[getattr(self,k)][0][1]for k in self.cover)):
   a=getattr(self,k);m.hook_add(UC_HOOK_CODE,lambda u,p,n,k:self.cover[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),k,begin=a,end=a+ln-1)
  def trace(m,pc,n,k):
   self.visits.update([k]);sp=m.reg_read(UC_X86_REG_ESP)
   if k in ('lock','unlock'):
    p=d(sp+4);assert p in self.locks;self.events.append((k,self.locks[p],d(p+44)))
   elif k=='diagnostic':self.events.append((k,self.st(d(sp+4)).hex(),self.st(d(sp+8)).hex()))
  specs=[('lock',0x46230c,'__Mtx_lock'),('unlock',0x46231d,'__Mtx_unlock'),('diagnostic',0x4d18a0,'_trace_file_read'),('decrypt',0x4d5840,'_decrypt_payload'),('decompress',0x55d770,'_decompress_payload'),('format',0x401ac0,'_format_snapshot'),('exists',0x4d7300,'@path_exists@4'),('store-read',0x4d6760,'?read@Store@@'),('actual-extract',0x55e6e0,'?extract@PackedStore@@'),('mem-read',0x55d9e0,'?read@MemFile@Pbg@@'),('read-current',0x4d5390,'@read_current_bytes@4'),('close-current',0x4d5330,'_close_current_file')]
  for k,a,s in specs:
   p=N(a,s);m.hook_add(UC_HOOK_CODE,trace,k,begin=p,end=p)
  def cwd(m,pc,n,_):
   sp=m.reg_read(UC_X86_REG_ESP);p=d(sp+4);assert p in (self.cwd,self.restore);self.events.append(('cwd','open'if p==self.cwd else 'restore'));m.reg_write(UC_X86_REG_EAX,0);m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,d(sp))
  q=N(0x46dbd9,'__chdir');m.hook_add(UC_HOOK_CODE,cwd,begin=q,end=q)
  def api(m,pc,n,k):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp);arg=lambda j:d(sp+4*j);rv=0;pop=0;self.visits.update([k])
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
    assert arg(1)==0x4ff123 and arg(2)==0 and d(self.alloc_lock+44)==1;size=arg(3);pop=3
    rv=ALLOC0+self.alloc_count*ALLOCSTEP;self.alloc_count+=1;self.events.append(('alloc',size,rv if not self.fail_alloc else 0))
    if self.fail_alloc:rv=0;self.error=8
    else:self.live[rv]=size
   elif k=='HeapFree':
    p=arg(3);assert arg(1)==0x4ff123 and arg(2)==0 and p in self.live
    self.events.append(('free',p,d(self.alloc_lock+44)));del self.live[p];rv=1;pop=3
   elif k=='MultiByteToWideChar':
    code,flags,src,count,dst,room=unpack('<6I',m.mem_read(sp+4,24));assert (code,flags,count,room)==(932,0,0xffffffff,260);assert bytes(m.mem_read(dst,522))==bytes(522)
    text=self.st(src);utf=text.decode('cp932').encode('utf-16-le')+b'\0\0';rv=len(utf)//2;m.mem_write(dst,utf);self.events.append(('convert',text.hex()));pop=6
   elif k=='CreateFileW':
    p,*args=unpack('<7I',m.mem_read(sp+4,28));assert args==[0x80000000,1,0,3,0x08000080,0];raw=bytes(m.mem_read(p,522));end=next(j for j in range(0,522,2)if raw[j:j+2]==b'\0\0');text=raw[:end].decode('utf-16-le');self.opens+=1
    rv=0xffffffff if self.kind=='missing' or(self.kind=='open-fail'and self.opens==2)else HANDLE
    self.events.append(('open',text,rv));pop=7
   elif k=='ReadFile':
    h,p,n,out,over=unpack('<5I',m.mem_read(sp+4,20));assert h==HANDLE and over==0 and d(self.read_lock+44)==1
    src=self.blob[self.p:self.p+n];self.p+=len(src);m.mem_write(p,src);w(out,len(src));rv=int(self.i%3!=0);self.events.append(('read',n,len(src),rv));pop=5
   elif k=='CloseHandle':assert arg(1)==HANDLE;rv=1;pop=1;self.events.append(('close',))
   elif k=='FormatMessageW':
    assert [arg(j)for j in (1,2,4,6,7)]==[0x1300,0,0x400,0,0];m.mem_write(MSG,'fixture error'.encode('utf-16-le')+b'\0\0');w(arg(5),MSG);rv=13;pop=7;self.events.append(('error-text',arg(3)))
   elif k=='LocalFree':assert arg(1)==MSG;rv=0;pop=1;self.events.append(('local-free',))
   else:raise AssertionError(k)
   m.reg_write(UC_X86_REG_EAX,rv);m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EIP,ret)
  for j,k in enumerate(('GetCurrentThreadId','GetLastError','SetLastError','TlsGetValue','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive','HeapAlloc','HeapFree','MultiByteToWideChar','CreateFileW','ReadFile','CloseHandle','FormatMessageW','LocalFree')):
   cells=[q for q,v in im.imports.items()if v==('kernel32.dll',k)];assert len(cells)==1,(mode,k,cells);p=H+0x100+j*0x10;w(cells[0],p);m.hook_add(UC_HOOK_CODE,api,k,begin=p,end=p)
 def reset(self,f):
  self.f=f;self.i=f['i'];self.kind=f['kind'];self.blob=f['blob'];self.opens=0;self.p=0;self.fail_alloc=False;self.alloc_count=0;self.live={};self.events=[];self.error=0x122;m=self.m;w=self.w
  m.mem_write(D,bytes(0x10000));m.mem_write(ALLOC0,b'\xa5'*0x100000);m.mem_write(S,bytes(0x10000));w(0,0xffffffff);w(PT+0x10,0x1122)
  for p in self.locks:w(p,0x102);w(p+8,0);w(p+40,0xffffffff);w(p+44,0)
  w(self.flags,0x80 if self.kind=='archive'else 0);w(self.handle,0xffffffff);m.mem_write(NAME,f['name']+b'\0');m.mem_write(self.cwd,b'data\0');m.mem_write(self.restore,b'old\0');m.mem_write(self.scratch,f['scratch']);m.mem_write(self.dictionary,f['dictionary'])
  if self.kind=='archive':
   w(self.store,ROWS);w(self.store+4,1);w(self.store+8,0);w(self.store+12,STREAM);w(STREAM,self.vt);w(STREAM+4,len(self.blob)+0x100);w(STREAM+8,STORE_DATA);w(STREAM+12,STORE_DATA)
   outer=cipher(self.blob,*schemes[sum(f['name'])&7]);m.mem_write(STORE_DATA,bytes(0x100)+outer);m.mem_write(NAMES,f['name']+b'\0');m.mem_write(ROWS,pack('<8I',NAMES,0x100,len(self.blob),0,0,0x100+len(self.blob),0,0))
 def call(self,addr,ecx,args=(),pop=0):
  m=self.m;w=self.w;m.mem_write(SP,b''.join(pk(x)for x in (H,*args)));m.reg_write(UC_X86_REG_ESP,SP);m.reg_write(UC_X86_REG_ECX,ecx);m.reg_write(UC_X86_REG_EDX,0x314159);m.reg_write(UC_X86_REG_MXCSR,0x1f80);m.reg_write(UC_X86_REG_FPCW,0x37f);m.reg_write(UC_X86_REG_EFLAGS,2)
  for k in REGS:m.reg_write(k,0x51ab39c5)
  try:m.emu_start(addr,H,count=7000000)
  except UcError as e:raise RuntimeError((self.tag,self.mode,hex(addr),hex(m.reg_read(UC_X86_REG_EIP)),self.events[-20:]))from e
  assert (m.reg_read(UC_X86_REG_EIP),m.reg_read(UC_X86_REG_ESP))==(H,SP+4+4*pop)and all(m.reg_read(k)==0x51ab39c5 for k in REGS)
  assert self.d(0)==0xffffffff and all(self.d(p+44)==0 and self.d(p+40)==0xffffffff and self.d(p+8)==0 for p in self.locks)
  return m.reg_read(UC_X86_REG_EAX)
 def run(self,f):
  self.reset(f);m=self.m;d=self.d;code=self.call(self.entry,OBJ,(NAME,),1);ok=f['kind']in('file','archive')
  assert code==(0 if ok else 0xffffffff),(self.mode,f['kind'],code,self.events)
  if ok:
   assert bytes(m.mem_read(d(OBJ+0x1cc),len(f['raw'])))==f['raw'],(self.mode,f['kind'],'decoded')
   hdr=d(OBJ+0x1c)
   for id,off,n,size in f['layout']:
    p=OBJ+0xb4+id*0x28;assert (d(p+0x10),d(p),d(p+8))==(hdr+off,hdr+off+0x2558,hdr+off+0x2558+n*6)
  live={p:(n,sha(bytes(m.mem_read(p,n))))for p,n in self.live.items()}
  return dict(result=code,object=bytes(m.mem_read(OBJ,0x2e4)).hex(),live=live,events=self.events,handle=d(self.handle),scratch=sha(bytes(m.mem_read(self.scratch,0x8000))),dictionary=sha(bytes(m.mem_read(self.dictionary,8192))))
 def helpers(self,i):
  self.reset(fixture(i,'file'));self.w(self.handle,HANDLE if i%3 else 0xffffffff);self.fail_alloc=i%4==1
  code=self.call(self.read,36);expected=0 if i%3==0 or self.fail_alloc else ALLOC0
  assert code==expected,(i,self.mode,code,expected)
  if code:assert bytes(self.m.mem_read(code,36))==self.blob[:36]
  old=self.d(self.handle);assert self.call(self.close,0)==0 and self.d(self.handle)==old
  return (code,dict(self.live),list(self.events))
