import sys,json,struct,random,collections,hashlib
sys.path[:0]=['/judge','/libpy']
from inspect_module import Image,load,mapped,check
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_BLOCK,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import *
PLAN=load('plan')
def images():
    return [Image(Path('/reference/original.exe'))]+[Image(Path('/artifacts/trial'+m),'battle',m)for m in 'AB']
def va(im,h):return h if im.mode=='R'else mapped(im,PLAN)[1][h]
def track(obj,im,entry,length):
    obj.calls=0;obj.blocks=set();obj.digest=hashlib.sha256();obj.length=length
    def block(m,a,n,_):obj.blocks.add((a-entry,n))
    obj.m.hook_add(UC_HOOK_BLOCK,block,begin=entry,end=entry+length-1)
    # Code is read/execute; modeled services only write the test buffers and
    # their declared data/IAT slots, not original or compiled instructions.
    lo=im.code_start;extent=(im.code_end-lo+4095)&~4095
    obj.m.mem_protect(lo,extent,UC_PROT_READ|UC_PROT_EXEC)
def output(eng,root,count,paths,detail,models):
    key=hex(root);d={e.tag[1] if hasattr(e,'tag')else e.k[1]:e.digest.hexdigest()for e in eng}
    b={e.tag[1] if hasattr(e,'tag')else e.k[1]:dict(body=e.length,blocks=sorted(e.blocks),covered=len({i for a,n in e.blocks for i in range(a,min(e.length,a+n))}))for e in eng}
    c={e.tag[1]if hasattr(e,'tag')else e.k[1]:e.calls for e in eng}
    check(set(c.values())=={count}and set(d.values())=={d['R']},'direct counters or state')
    return dict(observations={key:dict(cases=count,hashes=d,expected=d['R'],paths=paths,detail=detail,models=models,blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],measured_calls=c,failures=0)},summary=dict(roots=1,cases=count,invocations=sum(c.values()),failures=0),differences={})
pk=lambda x:struct.pack('<I',x&0xffffffff)
S=0x230000;stk=S+0x3800;mem=0x310000;length=0x9000;bank=mem+0x90;chunk=mem+0x1100;table=mem+0x2500;mgr=mem+0x3600;data=mem+0x4600;H=0x110000;stubs=[H+0x20,H+0x40,H+0x60]
class E:
 def __init__(self,im,t,mode):
  self.tag=(t,mode);self.m=m=Uc(UC_ARCH_X86,UC_MODE_32);o=self.orig=(mode=='R');sy=im.symbols
  for sec in im.pe.sections:
   raw=sec.SizeOfRawData;extent=max(raw,sec.Misc_VirtualSize);mapped_va=im.base+sec.VirtualAddress
   if extent:m.mem_map(mapped_va,(extent+4095)&~4095)
   if raw:m.mem_write(mapped_va,im.read(mapped_va,raw))
  for a,n in [(S,16384),(mem,length),(H,4096)]:m.mem_map(a,n)
  self.g=[0x62b06c,0x5966d4,0x596710,0x596738] if o else [sy[n] for n in ['_resource_log','_null_resource','_version_mismatch','_texture_missing']]
  self.entry=va(im,0x4ce770)
  if o: pcs=[0x403ae0,0x4d6760,0x4d6ce0];c=0x5c3d80
  else:
   pcs=stubs;c=sy['___security_cookie']
   for k,v in zip(['_format_resource_args','_read_encoded_file','_write_resource_args'],pcs):m.mem_write(sy[k],pk(v))
  m.mem_write(c,pk(0x3abfce66))
  def st(a):return bytes(m.mem_read(a,96)).split(b'\0')[0]
  def hook(emu,pc,sz,kind):
   sp=m.reg_read(UC_X86_REG_ESP);ret,p1,p2,p3,p4=struct.unpack('<5I',m.mem_read(sp,20));result=0
   if kind==0:
    if o:dst,fmt,arg=p1,p2,p3
    else:dst,fmt,arg=p1,p3,struct.unpack('<I',m.mem_read(p4,4))[0];assert p2==260
    assert st(fmt)==b'%s';name=st(arg);m.mem_write(dst,name+b'\0');self.log.append(('format',name));result=len(name)
   if kind==1:
    if o:path,szptr,mode=m.reg_read(UC_X86_REG_ECX),m.reg_read(UC_X86_REG_EDX),p1
    else:path,szptr,mode=p1,p2,p3
    assert mode==1;name=st(path);self.log.append(('read',name,mode));result=0 if self.fail else self.data
    m.mem_write(szptr,pk(self.n))
   if kind==2:
    assert p1==self.g[0];k=self.g.index(p2);arg=st(p3 if o else struct.unpack('<I',m.mem_read(p3,4))[0])if k==3 else None
    self.log.append(('note',k,arg))
   m.reg_write(UC_X86_REG_EAX,result);m.reg_write(UC_X86_REG_EIP,ret);m.reg_write(UC_X86_REG_ESP,sp+4)
  for i,f in enumerate(pcs):m.hook_add(UC_HOOK_CODE,hook,user_data=i,begin=f,end=f)
  track(self,im,self.entry,256)
 def run(self,blob,idx,h,fail,n,d):
  self.calls+=1; m=self.m;self.fail=fail;self.n=n;self.data=d;self.log=[];m.mem_write(mem,bytes(blob));m.mem_write(stk,b''.join(pk(x)for x in [H,bank,idx,h]));m.reg_write(UC_X86_REG_ECX,mgr);m.reg_write(UC_X86_REG_ESP,stk)
  for rg in [UC_X86_REG_EBX,UC_X86_REG_EBP,UC_X86_REG_EDI,UC_X86_REG_ESI]:m.reg_write(rg,0x16555326)
  m.emu_start(self.entry,H,count=3500);assert m.reg_read(UC_X86_REG_EIP)==H and m.reg_read(UC_X86_REG_ESP)==stk+16
  assert all(m.reg_read(rg)==0x16555326 for rg in [UC_X86_REG_EBX,UC_X86_REG_EBP,UC_X86_REG_EDI,UC_X86_REG_ESI])
  result=(m.reg_read(UC_X86_REG_EAX),self.log,bytes(m.mem_read(mem,length)));self.digest.update(repr(result).encode());return result
def direct(seed):
 eng=[E(im,"fixture",im.mode)for im in images()]
 rng=random.Random(seed+"/preload");kinds=collections.Counter()
 for i in range(420):
  x=bytearray(rng.randbytes(length));mode=i%7;idx=rng.randrange(12);offset=rng.randrange(65,175);name=(b'@R' if mode==2 else b'@scene' if mode==3 else ('sprites/part%d.png'%i).encode());x[chunk-mem:chunk-mem+4]=pk(7 if mode==1 else 8);x[chunk-mem+0x10:chunk-mem+0x14]=pk(offset);x[chunk-mem+0x20]=int(mode==4);x[chunk+offset-mem:chunk+offset-mem+len(name)+1]=name+b'\0';x[bank+0x228-mem:bank+0x22c-mem]=pk(table)
  h=0 if mode==0 else chunk;n=rng.randrange(1,95000);d=data+rng.randrange(0,512);fail=(mode==5)
  want=None
  for e in eng:
   o=e.run(x,idx,h,fail,n,d)
   if want is None:want=o
   else:assert o==want,(i,e.tag,o[:2],want[:2],[(j,v,w)for j,(v,w)in enumerate(zip(o[2],want[2]))if v!=w][:9])
  rv,trace,arr=want
  if mode in [0,1,5]:assert rv==0xffffffff and trace[-1]==('note',{0:1,1:2,5:3}[mode],name if mode==5 else None)
  else:assert rv==1
  if mode==6:
   assert struct.unpack_from('<II',arr,table+24*idx+4-mem)==(d,n) and trace==[('format',name),('read',name,1)]
  elif mode in (2,3,4):assert not trace
  if mode!=6:assert arr==bytes(x)
  kinds[mode]+=1
 res=dict(population=420,images=len(eng),native_runs=len(eng)*420,per_track=dict(kinds),compared='all 36 KiB, formatted resource key, memory/length, preservation, native return and every typed service call; renderer and storage never opened')
 return output(eng,0x4ce770,420,dict(kinds),res,["bounded formatting, file-byte return, logging; no real storage or device"] )
if __name__=='__main__':print(json.dumps(direct(sys.argv[1])))
