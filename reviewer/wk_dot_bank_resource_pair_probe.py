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
base=0x300000;size=0xc000;bank=base+0x200;h=base+0x1200;mats=base+0x2800;targets=base+0x3800;programs=base+0x4000;manager=base+0x4400;dev=base+0x4800;tex=base+0x4a00;lev=base+0x4c00;dvtt=base+0x5000;tvtt=base+0x5300;lvtt=base+0x5600;source=base+0x6000
stack=0x220800;halt=0x100000
regs={UC_X86_REG_EBX:0x83561812,UC_X86_REG_EBP:0x23568970,UC_X86_REG_EDI:0x71231460,UC_X86_REG_ESI:0x5335a106}
argsizes={'create':8,'direct':9,'surface':3,'desc':3,'load':9,'release':1,'repair':1,'note':2}
class Engine:
 def __init__(self,im,tag,mode):
  self.k=(tag,mode);self.mode=mode;m=self.m=Uc(UC_ARCH_X86,UC_MODE_32)
  for sec in im.pe.sections:
   raw=sec.SizeOfRawData;extent=max(raw,sec.Misc_VirtualSize);mapped_va=im.base+sec.VirtualAddress
   if extent:m.mem_map(mapped_va,(extent+4095)&~4095)
   if raw:m.mem_write(mapped_va,im.read(mapped_va,raw))
  for a,n in [(halt,4096),(stack&~4095,4096),(base,size)]:m.mem_map(a,n)
  def put(a,n):
   if not any(x<=a<=z for x,z,_ in m.mem_regions()):m.mem_map(a&~4095,4096)
   m.mem_write(a,pk(n))
  self.put=put
  orig=mode=='R';sy=im.symbols
  if orig:self.f=0x4ce490;create,load,note,fringe,gr,view,scale,cookie=0x57b3bc,0x57b39c,0x4d6ce0,0x4cf4e0,0x62bb40,0x62ee90,0x62eeb0,0x5c3d80
  else:
   self.f=va(im,0x4ce490);create,load,note,fringe,gr,view,scale,cookie=[sy[n]for n in ['_d3dx_create_texture','_d3dx_load_surface_memory','_resource_note','?repair_transparent_neighbors@Manager@@QAEXPAUTexture@@@Z','_graphics','_viewport_size','_magnification','___security_cookie']]
  self.view,self.scale,self.gr=view,scale,gr;put(cookie,0x1ca2403e)
  self.stubs={k:halt+16+16*i for i,k in enumerate(argsizes)}
  put(create,self.stubs['create']);put(load,self.stubs['load'])
  if not orig:put(note,self.stubs['note'])
  advance=0x4bd660 if orig else im.symbols['?advance@Record@@QAEHXZ'];clr=0x465370 if orig else im.symbols['_clear_bytes']
  def vm(m,pc,ins,what):
   sp=m.reg_read(UC_X86_REG_ESP);ret=struct.unpack('<I',m.mem_read(sp,4))[0]
   if what=='advance':
    self.hist.append(('program-entry',m.reg_read(UC_X86_REG_ECX)));v=0
   else:
    dst,fill,sz=struct.unpack('<III',m.mem_read(sp+4,12));assert fill==0 and sz==0x634 and base+0x8000<=dst<base+size
    m.mem_write(dst,bytes(sz));v=dst
   m.reg_write(UC_X86_REG_EAX,v);m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,ret)
  for pc,what in [(advance,'advance'),(clr,'clear')]:m.hook_add(UC_HOOK_CODE,vm,user_data=what,begin=pc,end=pc)
  def hook(m,pc,ins,kind):
   sp=m.reg_read(UC_X86_REG_ESP);N=argsizes[kind];w=struct.unpack('<'+'I'*(N+1),m.mem_read(sp,4*(N+1)));ret,*v=w;rv=0;pop=N
   if kind in ('create','direct'):
    D,W,H,levels,usage,fmt,pool,out=v[:8]
    assert D==dev;self.hist.append((kind,W,H,levels,usage,fmt,pool,out));put(out,0 if self.reject else tex);rv=0x80004005 if self.reject else 0
    if kind=='direct':assert v[8]==0
   elif kind=='surface':
    T,l,out=v;assert (T,l)==(tex,0);put(out,lev);self.hist.append((kind,))
   elif kind=='desc':
    T,l,out=v;assert (T,l)==(tex,0);m.mem_write(out,struct.pack('<8I',21,1,0,1,0,0,*self.dims));self.hist.append((kind,))
   elif kind=='load':
    level,pal,dst,mem,n,src,fil,color,info=v;assert (level,pal,color)==(lev,0,0)
    rect=lambda x:struct.unpack('<4i',m.mem_read(x,16))if x else None
    self.hist.append((kind,rect(dst),mem,n,rect(src),fil,bool(info)));rv=0x80004005 if self.badfile else 0
   elif kind=='release':assert v[0]==lev;self.hist.append((kind,))
   elif kind=='repair':assert v[0]==tex;self.hist.append((kind,))
   elif kind=='note':
    if orig:reason={0x596798:1,0x5967d4:2,0x5967f8:3,0x59683c:4}[v[1]]
    else:reason=v[0]
    self.hist.append((kind,reason));pop=0
   m.reg_write(UC_X86_REG_ESP,sp+4+4*pop);m.reg_write(UC_X86_REG_EAX,rv);m.reg_write(UC_X86_REG_EIP,ret)
  for k,s in self.stubs.items():
   pc=fringe if k=='repair' else note if k=='note'and orig else s
   m.hook_add(UC_HOOK_CODE,hook,user_data=k,begin=pc,end=pc)
  track(self,im,self.f,729)
 def run(self,mem,C):
  self.calls+=1; (idx,ss,spid,valid,viewport,scale,dims,reject,badfile)=C;m=self.m;m.mem_write(base,bytes(mem));self.hist=[];self.dims=dims;self.reject=reject;self.badfile=badfile
  self.put(self.gr+8,dev);self.put(self.gr+0xec,21);self.put(self.view,viewport[0]);self.put(self.view+4,viewport[1]);self.put(self.scale,struct.unpack('<I',struct.pack('<f',scale))[0])
  for vtable,slot,k in [(dvtt,23,'direct'),(tvtt,17,'desc'),(tvtt,18,'surface'),(lvtt,2,'release')]:self.put(vtable+4*slot,self.stubs[k])
  args=[bank];m.mem_write(stack,b''.join(pk(n)for n in [halt,*args]));m.reg_write(UC_X86_REG_ECX,manager);m.reg_write(UC_X86_REG_ESP,stack)
  for r,v in regs.items():m.reg_write(r,v)
  m.emu_start(self.f,halt,count=15000)
  assert m.reg_read(UC_X86_REG_EIP)==halt and m.reg_read(UC_X86_REG_ESP)==stack+8 and all(m.reg_read(r)==v for r,v in regs.items()),self.k
  result=(m.reg_read(UC_X86_REG_EAX),self.hist,bytes(m.mem_read(base,size)));self.digest.update(repr(result).encode());return result
def direct(seed):
 eng=[Engine(im,"fixture",im.mode)for im in images()]
 rng=random.Random(seed+"/pump");total=0;end_templates=0;completed=0;service_errors=0;record_modes=collections.Counter()
 for case in range(200):
  x=bytearray(rng.randbytes(size));num=1+case%4;first=base+0x6200;obj=base+0x8000;ss=spid=0
  def put(a,v):struct.pack_into('<I',x,a-base,v)
  def pack(a,fmt,*v):struct.pack_into(fmt,x,a-base,*v)
  def cb(a,v):x[a-base:a-base+len(v)]=v
  for a,v in [(bank,case%64),(bank+0x20c,first),(bank+0x210,obj),(bank+0x220,mats),(bank+0x224,programs),(bank+0x228,targets),(bank+0x22c,1),(bank+0x234,0),(dev,dvtt),(tex,tvtt),(lev,lvtt)]:put(a,v)
  modes=[];starts=[];spr_starts=[]
  for i in range(num):
   q=first+0x500*i;kind=(case//4+i)%4;modes.append(kind);starts.append(spid);spr_starts.append(ss);ns=(case+i)%3;np=(case//7+i)%2;fmt=rng.randrange(9);w,ht=[rng.randrange(16,128)for _ in range(2)];pack(q,'<IHHHHHH',8,ns,np,0,w,ht,fmt);put(q+0x10,0x140);pack(q+0x14,'<hh',rng.randrange(-4,9),rng.randrange(-4,9));put(q+0x1c,0x1c0);x[q-base+0x20]=int(kind==3);x[q-base+0x22]=(case//9)%2;put(q+0x24,0x500 if i+1<num else 0);pack(q+0x28,'<HH',32,60)
   cb(q+0x140,[b'@R',b'@layer',b'image',b'embedded'][kind]+b'\0');pack(q+0x1c0,'<IIhhI',0,fmt,28,36,14)
   for j in range(ns):
    ofs=0x260+0x40*j;put(q+0x40+j*4,ofs);pack(q+ofs,'<I9f',j,*[rng.randrange(-80,120)*.125 for _ in range(9)])
   for j in range(np):pack(q+0x40+ns*4+j*8,'<II',j+100*i,0x400+8*j)
   put(targets+24*i+4,source);put(targets+24*i+8,160+case);ss+=ns;spid+=np
  num_templates=spid+(case%7==0);put(bank+0x218,num_templates);put(programs+spid*4,0)
  for tick,kind in enumerate(modes):
   rb=(kind==3 and case%17==0);bf=(kind==2 and case%13==0);C=(tick,spr_starts[tick],starts[tick],True,(640,480),[.5,1.,1.5,2.,3.][case%5],(320,200),rb,bf);want=None
   for e in eng:
    out=e.run(x,C)
    if want is None:want=out
    elif out!=want:raise AssertionError((case,tick,e.k,out[:2],want[:2],[(hex(i),v,u)for i,(v,u) in enumerate(zip(want[2],out[2]))if v!=u][:15]))
   total+=1;record_modes[str(kind)]+=1
   rv,log,m=want;assert rv==(0 if rb or bf else bank);pending=struct.unpack_from('<I',m,bank-base+0x22c)[0];assert pending==(0 if rb or bf or tick+1==num else tick+2);x=bytearray(m)
   vm=[v[1]for v in log if v[0]=='program-entry']
   if rb or bf:service_errors+=1;assert not vm;break
   if tick+1==num:assert vm==[obj+0x634*j for j in range(num_templates)];completed+=1;end_templates+=len(vm)
   else:assert not vm
 res=dict(cases=200,images=len(eng),ticks=total,total_native_calls=total*len(eng),reached_template_start=end_templates,finished=completed,service_rejections=service_errors,modes=dict(record_modes),comparison='48 KiB after every successful and rejected tick; complete C++ native parent -> native packed ANM decoder -> material population + script offsets -> template setup; D3D/formatted log/memset and exact VM entry are fixed service boundaries. No decode-hook in parent. No GPU/audio.')
 return output(eng,0x4ce490,total,dict(res.get("modes",{})),res,["real parent and C++ decoder; bounded D3D, storage/log, clear and program-entry services; startup bank allocation separately observed"])
if __name__=='__main__':print(json.dumps(direct(sys.argv[1])))
