"""Synthetic serialization client. Actual native output; Windows calls, time and current directory modeled."""
import sys,json,random,collections,hashlib
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,sha,check,dis
from unicorn import *
from unicorn.x86_const import *
from struct import pack,unpack,pack_into
from vendor_map_format22000_image_v5 import FormatVendorMapImage
from native_identity_v3 import identify
from inspect_module import load
O=Image(Path('/reference/original.exe'))
H=0x100000;S=0x200000;SP=S+0xe000;PT=0x320000;D=0x300000;OBJ=D+0x100;NAME=D+0x1000;ROWS=D+0x1400;NAMES=D+0x1600;STREAM=D+0x1900;MSG=D+0x1a00;STORE_DATA=0x340000;ALLOC0=0x1000000;ALLOCSTEP=0x300000;HANDLE=0x7a2351
pk=lambda v:pack('<I',v&0xffffffff);REGS=(UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP)
def fixture(i):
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
  self.tag=tag;self.mode=mode;R=mode=='R';im=O if R else FormatVendorMapImage(Path('/artifacts/trial'+mode),'battle',mode);self.image=im;sy=im.symbols;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
  for s in im.pe.sections:
   n=s.SizeOfRawData
   if n:m.mem_map(im.base+s.VirtualAddress,(max(n,s.Misc_VirtualSize)+4095)&~4095);m.mem_write(im.base+s.VirtualAddress,im.read(im.base+s.VirtualAddress,n))
  for a,n in [(0,4096),(H,4096),(S,0x10000),(D,0x10000),(PT,4096),(STORE_DATA,0x20000),(ALLOC0,0xD00000)]:m.mem_map(a,n)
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
   self.visits.update([k]);self.timeline.append(k);sp=m.reg_read(UC_X86_REG_ESP)
   if k in ('lock','unlock'):
    p=d(sp+4);assert p in self.locks;self.events.append((k,self.locks[p],d(p+44)))
   elif k=='diagnostic':self.events.append((k,self.st(d(sp+4)).hex(),self.st(d(sp+8)).hex()))
  for k,a,s in (('lock',0x46230c,'__Mtx_lock'),('unlock',0x46231d,'__Mtx_unlock'),('compressor',0x55d2d0,'?compress_archive@@'),('checksum',0x430620,'?sum@ScoreChunkHeader@@'),('encrypt',0x4d5750,'_encrypt_payload')):
   p=N(a,s);m.hook_add(UC_HOOK_CODE,trace,k,begin=p,end=p)
  def diagnostic(m,pc,n,kind):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp)
   if kind=='trace':
    fmt=self.st(d(sp+4));name=self.st(d(sp+8))
    if b'write error' in fmt:assert d(sp+12)==MSG
    self.events.append(('diag',fmt.hex(),name.hex()))
   else:
    assert d(sp+4)==self.logger
    self.events.append(('failure',self.st(d(sp+8)).hex()))
   return
  for k,a,s in (('trace',0x4d18a0,'?trace_capture_output@@'),('failure',0x4d6ce0,'?note_resource_failure@@')):
   p=N(a,s);m.hook_add(UC_HOOK_CODE,diagnostic,k,begin=p,end=p)
  def cwd(m,pc,n,_):
   sp=m.reg_read(UC_X86_REG_ESP);p=d(sp+4);assert p in (self.cwd,self.restore);self.timeline.append('cwd');self.events.append(('cwd','open'if p==self.cwd else 'restore'));m.reg_write(UC_X86_REG_EAX,0);m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,d(sp))
  q=N(0x46dbd9,'__chdir');m.hook_add(UC_HOOK_CODE,cwd,begin=q,end=q)
  def api(m,pc,n,k):
   sp=m.reg_read(UC_X86_REG_ESP);ret=d(sp);arg=lambda j:d(sp+4*j);rv=0;pop=0;self.visits.update([k]);self.timeline.append(k)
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
    p=arg(3);assert arg(1)==0x4ff123 and arg(2)==0 and d(self.alloc_lock+44)==1 and p in self.live
    self.events.append(('free',p));del self.live[p];rv=1;pop=3
   elif k=='MultiByteToWideChar':
    code,flags,src,count,dst,room=unpack('<6I',m.mem_read(sp+4,24));assert (code,flags,count,room)==(932,0,0xffffffff,260);assert bytes(m.mem_read(dst,522))==bytes(522)
    text=self.st(src);utf=text.decode('cp932').encode('utf-16-le')+b'\0\0';rv=len(utf)//2;m.mem_write(dst,utf);self.events.append(('convert',text.hex()));pop=6
   elif k=='CreateFileW':
    p,*args=unpack('<7I',m.mem_read(sp+4,28));assert args==[0x40000000,1,0,2,0x80,0];raw=bytes(m.mem_read(p,522));end=next(j for j in range(0,522,2)if raw[j:j+2]==b'\0\0');text=raw[:end].decode('utf-16-le');self.opens+=1
    rv=0xffffffff if self.kind=='open-fail'else HANDLE
    self.events.append(('open',text,rv));pop=7
   elif k=='WriteFile':
    h,p,n,out,over=unpack('<5I',m.mem_read(sp+4,20));assert h==HANDLE and over==0 and d(self.read_lock+44)==1
    written=n if self.kind!='partial' else max(0,n-1);raw=bytes(m.mem_read(p,n));self.blobs.append(raw);w(out,written);rv=1;self.events.append(('write',n,written));pop=5
   elif k=='CloseHandle':assert arg(1)==HANDLE;rv=1;pop=1;self.events.append(('close',))
   elif k=='FormatMessageW':
    assert [arg(j)for j in (1,2,4,6,7)]==[0x1300,0,0x400,0,0];m.mem_write(MSG,'fixture error'.encode('utf-16-le')+b'\0\0');w(arg(5),MSG);rv=13;pop=7;self.events.append(('error-text',arg(3)))
   elif k=='LocalFree':assert arg(1)==MSG;rv=0;pop=1;self.events.append(('local-free',))
   else:raise AssertionError(k)
   m.reg_write(UC_X86_REG_EAX,rv);m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EIP,ret)
  for j,k in enumerate(('GetCurrentThreadId','GetLastError','SetLastError','TlsGetValue','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','TryAcquireSRWLockExclusive','HeapAlloc','HeapFree','MultiByteToWideChar','CreateFileW','WriteFile','CloseHandle','FormatMessageW','LocalFree')):
   cells=[q for q,v in im.imports.items()if v==('kernel32.dll',k)];assert len(cells)==1,(mode,k,cells);p=H+0x100+j*0x10;w(cells[0],p);m.hook_add(UC_HOOK_CODE,api,k,begin=p,end=p)
 def reset(self,f):
  self.f=f;self.i=f['i'];self.kind=f['kind'];self.opens=0;self.p=0;self.fail_alloc=self.kind=='alloc-fail';self.alloc_count=0;self.live={};self.events=[];self.blobs=[];self.error=0x122;m=self.m;w=self.w;self.visits.clear();self.timeline=[];self.formats=[]
  m.mem_write(D,bytes(0x10000));m.mem_write(ALLOC0,b'\xa5'*0xD00000);m.mem_write(S,bytes(0x10000));w(0,0xffffffff);w(PT+0x10,0x1122)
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
ROOT=0x380000;BODY=ROOT+0x1000;HEADER=ROOT+0x2000;STATS=ROOT+0x3000;USER=ROOT+0x4000;STAGE=ROOT+0x5000;EVENT=ROOT+0x18000;EVENTSIZE=0x18b4
class ReplayWriter(Run):
 def __init__(self,t,m):
  super().__init__(t,m);R=m=='R';sy=self.image.symbols;self.m.mem_map(ROOT,0x40000)
  self.replay=0x551130 if R else next(v for n,v in sy.items()if n.startswith('?save_replay_file@@'));self.recordptr=0x5d1bfc if R else sy['_recording_replay'];self.recordstats=0x5d1a4c if R else sy['_recording_stats'];self.score=0x62b0c0 if R else sy['_replay_score']
  self.format=0x401ac0 if R else next(v for n,v in sy.items()if n.startswith('?format_text@@'));self.localtime=0x47bd08 if R else sy['__localtime64_s'];self.replaycover=set()
  p=self.replay;n=2400 if R else self.image.procs[p][0][1]
  self.m.hook_add(UC_HOOK_CODE,lambda m,p,n,_:self.replaycover.update(range(p-self.replay,p-self.replay+n)),begin=p,end=p+n-1)
  def tm(m,pc,n,_):
   sp=m.reg_read(UC_X86_REG_ESP);p=self.d(sp+4);q=self.d(sp+8)
   self.timeline.append('time')
   assert q==BODY+0x10
   assert unpack('<Q',m.mem_read(q,8))[0]==1700000000
   m.mem_write(p,pack('<9i',18,17,16,14,10,123,2,317,0))
   m.reg_write(UC_X86_REG_EAX,0);m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,self.d(sp))
  self.m.hook_add(UC_HOOK_CODE,tm,begin=self.localtime,end=self.localtime)
  plan=load('plan')
  places=identify(self.image,plan,O)[1] if not R else {x:x for x in (0x401ac0,0x401a80,0x401f50,0x472bf7)}
  check(places[0x401ac0]==self.format,'wrong parent format target')
  def watcher(m,pc,n,key):
   self.timeline.append('format:'+hex(key))
   if key==0x401ac0:
    sp=m.reg_read(UC_X86_REG_ESP)
    self.formats.append((self.d(sp+8),self.st(self.d(sp+12)).hex()))
  for key in (0x401ac0,0x401a80,0x401f50,0x472bf7):
   at=places[key]
   self.m.hook_add(UC_HOOK_CODE,watcher,key,begin=at,end=at)
 def make(self,f,seed):
  self.reset(f);m=self.m;w=self.w;rr=random.Random(seed);m.mem_write(ROOT,bytes(0x40000));w(self.recordptr,ROOT);w(self.recordstats,STATS);m.mem_write(self.score,pack('<Q',99910000+seed));w(ROOT+0x18,HEADER);w(ROOT+0x1c,BODY)
  w(HEADER,0x72383174);m.mem_write(HEADER+4,pack('<H',6));m.mem_write(BODY+0x10,pack('<Q',1700000000));w(BODY+0x128,seed%19);w(BODY+0x12c,0);w(BODY+0x130,seed%8);w(BODY+0x134,9 if seed%4==1 else 6)
  m.mem_write(STATS+0x28,pack('<dd',95.0,100.0));m.mem_write(USER,b'Alice\0');m.mem_write(NAME,b'fixture.rpy\0')
  stageids=[seed%6+1] if seed%3==0 else [0,2] if seed%3==1 else [1,3,5]
  count=0;records=[]
  for i,k in enumerate(stageids):
   p=STAGE+i*0x2600;w(ROOT+0x20+4*k,p);w(p,k);link=ROOT+0x3c+k*16
   for j in range(1+(seed+i)%2):
    a=EVENT+count*0x1900;count+=1
    # Actual legal six-byte input records and auxiliary bytes. Data are deliberately repetitive but not all same.
    inputs=(rr.randbytes(12)*6)[:(18+6*((seed+j)%5))]
    aux=rr.randbytes(5+(seed+j)%10)
    if seed%7==3 and i==len(stageids)-1 and j==(seed+i)%2:inputs=(b'\x01\x02\x03\x04\x05\x06'*(0x1512//6))
    m.mem_write(a,inputs);w(a+0x1518,a+len(inputs));m.mem_write(a+0x151c,aux);w(a+0x18a0,a+0x151c+len(aux));w(a+0x18a4,a);w(a+0x18ac,link);w(link+4,a+0x18a4)
    link=a+0x18a4;records.append((k,a,inputs,aux))
   w(p+8,0);w(p+12,0)
  w(ROOT+0xac,records[-1][1]+0x18a4);w(ROOT+0xb0,count);w(ROOT+0x1dc,stageids[-1]);w(ROOT+0x1e0,1 if seed%5==2 else 0)
  if seed%5==2:
   for i,k in enumerate(stageids):
    p=STAGE+i*0x2600;subset=[x for x in records if x[0]==k];w(p+8,sum(len(x[2])//6 for x in subset));w(p+12,sum(len(x[2])+len(x[3])for x in subset))
  return stageids,records
 def try_write(self,i,kind):
  f=fixture(i);f['kind']=kind;self.make(f,i)
  m=self.m;rv=self.call(self.replay,0,(NAME,USER,0,0),4)
  check(rv==0,'unexpected parent status')
  check(len(self.blobs)==(0 if kind=='open-fail'else 4),'unexpected number of file writes')
  if self.blobs:
   hdr,opaque,meta,note=self.blobs
   check(len(opaque)==unpack('<I',hdr[28:32])[0],'payload length')
   for text in (meta,note):
    check(text[:4]==b'USER' and unpack('<I',text[4:8])[0]==len(text),'record header')
  seq=[k for k in self.timeline if k.startswith('format:')]
  order=['format:'+hex(k)for k in (0x401ac0,0x401a80,0x401f50,0x472bf7)]
  check(seq==order*len(self.formats) and len(self.formats)>0,'wrapper order')
  state=dict(rv=rv,blobs=[sha(b)for b in self.blobs],header=bytes(m.mem_read(HEADER,36)).hex(),body=sha(bytes(m.mem_read(BODY,0x140))),events=self.events.copy(),state=sha(bytes(m.mem_read(ROOT,0x40000))),live={x:(v,sha(bytes(m.mem_read(x,v))))for x,v in self.live.items()},ring=sha(bytes(m.mem_read(self.dictionary,8192))),tree=sha(bytes(m.mem_read(self.tree,8193*12))),scratch=sha(bytes(m.mem_read(self.scratch,0x8000))))
  return dict(state=state,chronology=self.timeline,format_arguments=self.formats,error=self.error)

def run(seed,n):
 es=[ReplayWriter('client',m)for m in 'RAB']
 rr=random.Random(seed+'-client')
 rows=[];counts=collections.Counter()
 for j in range(21+n):
  i=j if j<21 else 50+rr.randrange(8000)
  kind='open-fail' if i%7==5 else 'ok'
  vals=[e.try_write(i,kind)for e in es]
  if not vals[0]==vals[1]==vals[2]:
   keys=[k for k,v in vals[0].items()if not v==vals[1][k]==vals[2][k]]
   detail=[(k,[str(x[k])[:140]for x in vals])for k in keys if k!='state']
   fields=[k for k,v in vals[0]['state'].items()if not v==vals[1]['state'][k]==vals[2]['state'][k]]
   raise ValueError(str((i,keys,fields,detail)))
  counts[kind]+=1
  rows.append(dict(index=i,kind=kind,matched=vals[0]))
 return dict(summary=dict(roots=1,cases=len(rows),invocations=3*len(rows),failures=0),outputs=rows,counts=counts,differences={},
   coverage={e.mode:len(e.replaycover)for e in es},scope='Actual file save parent with synthetic inputs. Windows calls, time and current directory modeled. Opaque file contents only. Parent not counted.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
