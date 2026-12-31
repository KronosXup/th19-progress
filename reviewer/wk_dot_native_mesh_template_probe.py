import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped
from inspect_module import Image,load,check,sha,ORIGINAL
from pathlib import Path
from native_identity_v3 import identify
from unicorn import *
from unicorn.x86_const import *
import struct,random,collections
W=0x1100000;M=W+0x1000;A=W+0x17000;S=W+0x16400;ST=0x310800;END=0x320000;G=W+0x26400
def pk(v):return struct.pack('<I',v&0xffffffff)
def slot(i):return M+0x754+0x64c*i
class CPU:
 def __init__(self,mode,plan,seed):
  self.name=mode;self.seed=seed;self.orig=o=mode=='R';ref=Image(Path('/reference/original.exe'));check(sha(Path('/reference/original.exe').read_bytes())==ORIGINAL==plan['reference'],'pinned retail');im=ref if o else Image(Path('/artifacts/trial'+mode),'battle',mode);self.image=im;local={int(h,16):int(h,16)for h in plan['procedures']|plan['anchors']}if o else identify(im,plan,ref)[1];u=self.u=Uc(UC_ARCH_X86,UC_MODE_32)
  def mp(a,n):
   for p in range(a&~4095,(a+n+4095)&~4095,4096):
    if not any(l<=p<=h for l,h,_ in u.mem_regions()):u.mem_map(p,4096)
  for sec in im.pe.sections:
   a=im.base+sec.VirtualAddress;sz=sec.SizeOfRawData;mp(a,max(sz,sec.Misc_VirtualSize))
   if sz:u.mem_write(a,im.read(a,sz))
  for a,n in ((0,4096),(ST-65536,131072),(END,4096),(W,0x52000)):mp(a,n)
  self.rd=rd=lambda a:struct.unpack('<I',u.mem_read(a,4))[0];self.w=lambda a,x:u.mem_write(a,pk(x));sy=lambda key:im.symbols[key]
  self.roots=[local[h]for h in (0x40c450,0x506510)]
  self.outer=local[0x40c380]
  self.consumer=0x504233 if o else sy('?initialize_if_visible@MeshAttachment@@QAEXXZ')
  self.storage=0x5d1a20 if o else sy('_storage');self.w(0,0xffffffff)
  new=0x4633bd if o else sy('??2@YAPAXI@Z');u.hook_add(UC_HOOK_CODE,self.service,'new',begin=new,end=new)
  if o:u.hook_add(UC_HOOK_CODE,lambda U,x,z,k:U.emu_stop(),begin=0x505234,end=0x505234)
  self.draw_pc=local[0x506920]
  self.manager=0x5d19bc if o else sy('_animation');self.flag=0x62bcdc if o else sy('_segments_enabled');self.side=0x5d1a60 if o else sy('_drop_sides');self.width=0x62ee90 if o else sy('_display_width');self.guard=0x62ad48 if o else sy('_allocation_guard')
  self.counts=collections.Counter();self.cv=[set(),set(),set()];self.rootblocks=set();self.actual_roots=0;self.root_child=0
  def root_hit(U,x,n,k):
   self.rootblocks.add((x-self.roots[0],n));self.actual_roots+=int(x==self.roots[0])
  u.hook_add(UC_HOOK_CODE,root_hit,None,begin=self.roots[0],end=self.roots[0]+39)
  u.hook_add(UC_HOOK_CODE,lambda U,x,n,k:setattr(self,'root_child',self.root_child+1),None,begin=self.roots[1],end=self.roots[1])
  for i,p in enumerate(self.roots+[self.outer]):
   n=([40,1040,121][i]if o else im.procs[p][0][1]);u.hook_add(UC_HOOK_CODE,lambda U,x,z,idx:self.cv[idx].update(range(x-(self.roots+[self.outer])[idx],x-(self.roots+[self.outer])[idx]+z)),i,begin=p,end=p+n-1)
  for key,p in [('enter',0x46230c if o else sy('_enter')),('leave',0x46231d if o else sy('_leave')),('reserve',0x47a4d0 if o else sy('_reserve')),('fixed',0x534860 if o else local[0x534860]),('custom',0x534920 if o else local[0x534920])]:u.hook_add(UC_HOOK_CODE,self.service,key,begin=p,end=p)
  if o:
   for p in (0x4eb075,0x4eb0ce):u.hook_add(UC_HOOK_CODE,self.site,None,begin=p,end=p)
 def site(self,u,p,n,unused):
  sp=u.reg_read(UC_X86_REG_ESP);self.siteargs=(self.rd(sp),*[self.rd(self.rd(sp+4+4*k))for k in range(4)]);self.counts[hex(p)]+=1
 def service(self,u,x,n,key):
  sp=u.reg_read(UC_X86_REG_ESP);rd=self.rd;w=self.w;arg=lambda k:rd(sp+4+4*k);v=0;pops=0
  if key=='new':
   assert arg(0)==36;v=S;self.trace.append(('new',36))
  elif key=='reserve':
   k=len(self.alloc);v=A+0x2400*k;self.alloc.append(arg(0));self.trace.append(('reserve',arg(0)))
  elif key in ('enter','leave'):
   assert arg(0)==self.guard
   w(self.guard+44,int(key=='enter'));self.trace.append((key,0))
  else:
   idx=self.emits+1;self.emits+=1;special=(idx+self.j)%3==1;token=((0x1440+idx)<<16)|(65535 if special else idx)
   w(slot(idx)+0x4d8,token);u.mem_write(slot(idx)+0x644,b'\1')
   if special:
    anchor=M+0x714+32*((self.j+idx)&1)+8*(((self.j+idx)//2)&1);link=G+idx*16;w(link,slot(idx));w(link+4,rd(anchor));w(anchor,link)
   if idx==1 and self.j%5:
    w(slot(1)+0x540,G+0x600);w(G+0x600,slot(20));w(G+0x604,G+0x610);w(G+0x610,slot(21))
    if self.j%3:w(slot(20)+0x540,G+0x650);w(G+0x650,slot(22))
   self.trace.append((key,arg(1),105 if key=='fixed'else arg(2),token));v=arg(0);w(v,token);pops=12
  u.reg_write(UC_X86_REG_EAX,v);u.reg_write(UC_X86_REG_EIP,rd(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pops)
 def run(self,j):
  u=self.u;w=self.w;rd=self.rd;self.j=j;rows=(1,2,5,9,17)[j%5];columns=(2,3,7,11,17)[(j//2)%5];mode=(j//3)%2;owner=(j//7)%2;width=(640,960,1280,1920)[(j//2)%4];enabled=j%9!=0
  consumer=j%3!=0
  if consumer:rows=17;columns=17;mode=0
  self.alloc=[];self.trace=[];self.emits=0
  u.mem_write(W,bytes(0x29000));u.mem_write(A,bytes([0x31+(j%119)])*0x9000);u.mem_write(S,bytes([0x22+((j*7)%155)])*44);u.mem_write(self.guard,bytes(48));w(self.guard,0x101);w(self.manager,M);w(self.flag,int(enabled));w(self.width,width)
  for k in range(1,23):
   for off in (0x4b5,0x4bb,0x4cd):u.mem_write(slot(k)+off,b'\x9d')
  vals=[rows,columns,mode,owner];fp=ST+0x300;refs=[W+0x16000+i*8 for i in range(4)]
  for p,v in zip(refs,vals):w(p,v)
  for reg in (UC_X86_REG_EBX,UC_X86_REG_EDI,UC_X86_REG_ESI,UC_X86_REG_EBP):u.reg_write(reg,0xefe117)
  device=W+0x41000;w(self.storage,W+0x40200);w(0,0xffffffff);w(device+0x55cc,0x87654321);w(device+0x5638,owner);u.mem_write(ST,pk(END));u.reg_write(UC_X86_REG_ESP,ST)
  if consumer:
   bits=[0xbf800000,0x80000000,0,0x7fc00009,0x3f800000,0x7f800000,0x00000001][(j//3+j%3)%7];w(device+0x55d4,bits)
   u.reg_write(UC_X86_REG_EDI if self.orig else UC_X86_REG_ECX,device)
   u.emu_start(self.consumer,0x50426a if self.orig else END,count=1000000)
   if bits not in (0x3f800000,0x7f800000,1):
    assert not self.trace and rd(device+0x55cc)==0x87654321 and not self.alloc and not self.emits;self.counts['skips']+=1;return ('skipped',)
   assert rd(device+0x55cc)==S;self.counts['accepted_requests']+=1
  else:
   u.mem_write(ST,pk(END)+pk(W+0x40100)+b''.join(pk(v)for v in vals));u.reg_write(UC_X86_REG_ECX,rd(self.storage));u.emu_start(self.outer,END,count=1000000)
   assert u.reg_read(UC_X86_REG_EAX)==S and u.reg_read(UC_X86_REG_ESP)==ST+24;self.counts['direct_requests']+=1
  assert self.trace[:3]==[('enter',0),('new',36),('leave',0)] and rd(0)==0xffffffff,self.trace
  if enabled:assert self.emits==rows and self.alloc==[4*rows-1,4*rows-1,28*rows*columns,12*rows*columns]
  else:assert not self.alloc and not self.emits
  state=list(struct.unpack('<9I',u.mem_read(S,36)));state[-1]=state[-1]-self.side if enabled else state[-1];assert state[-1]==owner*60 if enabled else state==[0]*9
  if enabled:
   image=u.mem_read(S,36);src=A+0x4800;rng=random.Random(hashlib.sha256((self.seed+'/actual grid vertex/'+str(j)).encode()).digest())
   data=rng.randbytes(rows*columns*28);u.mem_write(src,data)
   basebuffer=W+0x2a000
   u.mem_write(basebuffer,b'\x8c'*(0x400*rows))
   for k in range(rows-1):w(slot(k+2)+0x570,basebuffer+0x400*k)
   u.mem_write(ST,pk(END)+pk(slot(1)));u.reg_write(UC_X86_REG_ESP,ST);u.emu_start(self.draw_pc,END,count=1000000)
   assert u.reg_read(UC_X86_REG_EIP)==END and u.reg_read(UC_X86_REG_EAX)==0
   for k in range(rows-1):
    words=[]
    for col in range(columns):
     n=(k*columns+col)*28;words.extend((data[n:n+28],data[n+columns*28:n+columns*28+28]))
    span=56*columns;read=bytes(u.mem_read(basebuffer+0x400*k,0x400));assert read==b''.join(words)+b'\x8c'*(0x400-span)
   assert bytes(u.mem_read(src,len(data)))==data and u.mem_read(S,36)==image
   self.counts['native_interleave']+=1;self.counts['written_bytes']+=(rows-1)*columns*56
  for key,*t in self.trace:self.counts[key]+=1
  return (tuple(self.trace),state,bytes(u.mem_read(S+36,8)),bytes(u.mem_read(M,0x12000)),bytes(u.mem_read(A,0x9000)))
def direct(seed,n,selected=None):
 plan=load('plan');imgs={m:CPU(m,plan,seed)for m in ('R',selected)if selected}if selected else {m:CPU(m,plan,seed)for m in 'RAB'}
 dig={m:hashlib.sha256()for m in imgs};negative=[]
 for j in range(n):
  expected=imgs['R'].run(j)
  for m,img in imgs.items():
   value=expected if m=='R'else img.run(j)
   if value!=expected:negative.append((m,j));continue
   for v in value:dig[m].update(v if isinstance(v,bytes)else repr(v).encode())
 check(not negative,'actual construction and mesh bytes: '+str(negative[:10]))
 hashes={m:v.hexdigest()for m,v in dig.items()};blocks={m:dict(body=40,covered=len(v.cv[0]),coverage=sorted(v.cv[0]),instructions=sorted(v.rootblocks))for m,v in imgs.items()}
 counts={m:dict(v.counts)for m,v in imgs.items()};roots={m:v.actual_roots for m,v in imgs.items()};children={m:v.root_child for m,v in imgs.items()}
 check(set(hashes.values())=={hashes['R']}and all(v['coverage']==list(range(40)) for v in blocks.values())and len({tuple(tuple(y)for y in v['instructions'])for v in blocks.values()})==1,'entire constructor template execution and exact blocks')
 check(all(v.actual_roots==v.root_child==v.counts['accepted_requests']+v.counts['direct_requests'] for v in imgs.values()),'actual path invokes native template and true constructor once')
 check(all(v.counts['native_interleave']>0 for v in imgs.values()),'real constructor to strip creation and rendering')
 obs=dict(cases=n,expected=hashes['R'],hashes=hashes,blocks=blocks,same_observed_blocks=True,failures=0,models=['outer resource object allocation and reservation','operating-system guard calls','fixed/custom animation allocation and initial handles; live recursive lookups, hide, construct and strip rendering execute'],events=counts,actual_template_entries=roots,actual_constructor_entries=children,other_observed_body={m:list(map(len,v.cv[1:]))for m,v in imgs.items()})
 return dict(summary=dict(roots=1,cases=n,invocations=n*len(imgs),failures=0),observations={'0x40c450':obs},differences={})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]),sys.argv[3]if len(sys.argv)>3 else None)))
