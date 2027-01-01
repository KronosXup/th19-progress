from wk_dot_replay_runtime_context import *
QUEUE=D+0x2000;TASKS=(D+0x2200,D+0x2300,D+0x2400);NEIGH=D+0x2500;CHAN=D+0x2800;LQ=D+0x2900;PREV=D+0x2a00;NEXT=D+0x2b00;CTL=D+0x3000
class Lifecycle(Run):
 def __init__(self,tag,mode):
  super().__init__(tag,mode);R=mode=='R';im=self.image;sy=im.symbols;m=self.m
  N=lambda a,s:a if R else sy[s if s in sy else next(k for k in sy if k.startswith(s))]
  self.create=N(0x4300b0,'?create_replay@@');self.factory=N(0x5510b0,'?load_replay@@');self.scalar=N(0x430230,'??_GReplayInf@@');self.cc=N(0x430200,'??0ReplayChannel@@');self.cd=N(0x430280,'??1ReplayChannel@@');self.deact=N(0x430260,'?deactivate@ReplayInf@@');self.active=N(0x54fd10,'?activate@ReplayInf@@');self.vt_replay=N(0x5a99a4,'??_7ReplayInf@@6B@');self.vt_base=N(0x5a7290,'??_7TaskInf@@6B@');self.replay=N(0x5d1bfc,'_timing_replay');self.queue=N(0x5d1a24,'_chain_manager');self.chain_lock=N(0x62ad18,'_chain_lock');self.locks[self.chain_lock]='chain'
  plan=load('plan')
  if R:
   assert all(getattr(self,k)==a for k,a in [('scalar',0x430230),('deact',0x430260),('cd',0x430280)])
  else:
   _,loc=identify(im,plan,O)
   assert all(getattr(self,k)==loc[a]for k,a in [('scalar',0x430230),('deact',0x430260),('cd',0x430280)])
  self.root_writes=[]
  def actual_root_writes(v,a,p,n,val,_):
   ip=v.reg_read(UC_X86_REG_EIP)
   for name,extent in (('scalar',38),('deact',26),('cd',80)):
    start=getattr(self,name)
    if start<=ip<start+extent and not S<=p<S+0x10000:self.root_writes.append((name,ip-start,p,n,val&((1<<(8*n))-1)))
  m.hook_add(UC_HOOK_MEM_WRITE,actual_root_writes)
  self.cover2={k:set()for k in ('create','factory','scalar','cc','cd','deact','active')}
  lens=(332,121,38,48,80,26,582)if R else tuple(im.procs[getattr(self,k)][0][1]for k in self.cover2)
  for k,n in zip(self.cover2,lens):
   a=getattr(self,k);m.hook_add(UC_HOOK_CODE,lambda u,p,n,k:self.cover2[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),k,begin=a,end=a+n-1)
  assert [self.d(self.vt_replay+4*i)for i in range(3)]==[self.scalar,self.active,self.deact]
  for k,a,s in [('native-factory',0x4300b0,'?create_replay@@'),('native-dtor',0x550a60,'??1ReplayInf@@'),('channel-ctor',0x430200,'??0ReplayChannel@@'),('channel-dtor',0x430280,'??1ReplayChannel@@'),('scalar-delete',0x430230,'??_GReplayInf@@'),('remove-task',0x4d5990,'?remove@TaskQueue@@')]:
   p=N(a,s);m.hook_add(UC_HOOK_CODE,lambda m,p,n,k:self.visits.update([k]),k,begin=p,end=p)
 def reset(self,f):
  super().reset(f);self.root_writes=[];self.w(self.replay,0);self.w(self.queue,QUEUE)
 def normobj(self,ptr):
  raw=bytearray(self.m.mem_read(ptr,0x2e4));v=unpack('<I',raw[:4])[0]
  assert v in (self.vt_replay,self.vt_base),(self.mode,hex(v),hex(self.vt_replay),hex(self.vt_base))
  raw[:4]=pk(0x5a99a4 if v==self.vt_replay else 0x5a7290)
  return raw.hex()
 def create_case(self,i):
  self.reset(fixture(i,'file'));ptr=self.call(self.create,NAME,(NAME,),1);assert ptr==ALLOC0 and self.d(ptr)==self.vt_replay and self.live=={ptr:0x2e4}
  initial=self.normobj(ptr)
  for j in range(7):
   p=ptr+0xb4+0x28*j;assert self.d(p+0x18)==p and self.d(p+0x1c)==self.d(p+0x20)==self.d(p+0x24)==0
  self.w(self.replay,ptr if i%2 else 0)
  # Test actual three optional tasks in the destructor, with real scheduler and unlink operation.
  for j in range(3):
   q=TASKS[j];w=self.w;link=q+0x14;draw=j==2;head=QUEUE+0x3c if draw else QUEUE+0x14
   w(q+4,0 if i%2 else 1);w(link,q);w(link+4,0);w(link+8,head if j!=1 else TASKS[0]+0x14);w(link+12,0)
   w(ptr+(8 if j==0 else 0x1d8 if j==1 else 0xc),q if i%4 else 0)
  if i%4:
   self.w(QUEUE+0x14,QUEUE);self.w(QUEUE+0x18,TASKS[0]+0x14);self.w(TASKS[0]+0x18,TASKS[1]+0x14)
   self.w(QUEUE+0x3c,QUEUE+0x28);self.w(QUEUE+0x40,TASKS[2]+0x14);self.w(QUEUE+0x50,TASKS[i%3]+0x14 if i%3 else 0)
   if i%2==0:
    for q in TASKS:self.live[q]=40
  # Owning intrusive lists and separate stage allocations initialized from actual constructor; no invented helper calls.
  for j in range(3):
   rec=ALLOC0+(j+1)*ALLOCSTEP;self.live[rec]=0x18b4;self.m.mem_write(rec,bytes(0x18b4));link=rec+0x18a4;list_head=ptr+0x3c+16*j
   self.w(link,rec);self.w(link+4,0);self.w(link+8,list_head);self.w(link+12,0);self.w(list_head+4,link)
  self.w(ptr+0x18,ALLOC0+4*ALLOCSTEP);self.live[ALLOC0+4*ALLOCSTEP]=36
  self.w(ptr+0x1c,ALLOC0+5*ALLOCSTEP);self.live[ALLOC0+5*ALLOCSTEP]=0x140
  self.w(ptr+0x20+4*(i%7),ALLOC0+6*ALLOCSTEP);self.live[ALLOC0+6*ALLOCSTEP]=64
  flag=i&1;rv=self.call(self.d(self.vt_replay),ptr,(flag,),1);assert rv==ptr and self.d(ptr)==self.vt_base and self.d(self.replay)==0
  assert self.live==({} if flag else {ptr:0x2e4}),self.live
  return (initial,self.normobj(ptr),bytes(self.m.mem_read(QUEUE,0x700)).hex(),dict(self.live),self.events.copy())
 def channel_case(self,i):
  self.reset(fixture(i,'file'));self.m.mem_write(CHAN,b'\xa5'*40);rv=self.call(self.cc,CHAN)
  assert rv==CHAN and self.d(CHAN+0x18)==CHAN and all(self.d(CHAN+o)==0 for o in range(0,40,4)if o!=0x18)
  before=bytes(self.m.mem_read(CHAN,40));w=self.w
  w(CHAN+0x1c,PREV if i&1 else 0);w(CHAN+0x20,NEXT if i&2 else 0);w(CHAN+0x24,LQ if i&4 else 0);w(LQ+0x10,CHAN+0x18 if i&8 else PREV);w(PREV+8,CHAN+0x18);w(NEXT+4,CHAN+0x18)
  self.call(self.cd,CHAN);assert all(self.d(CHAN+o)==0 for o in (0x1c,0x20,0x24))
  return before,bytes(self.m.mem_read(CHAN,0x400))
 def slots_case(self,i):
  self.reset(fixture(i,'file'));ptr=self.call(self.create,NAME,(NAME,),1);w=self.w;w(ptr+0x10,2 if i%2 else 0)
  for j,q in enumerate(TASKS):
   w(q+4,0x100+i+j);w(ptr+(8 if j==0 else 0x1d8 if j==1 else 0xc),q if (i>>j)&1 else 0)
  self.call(self.d(self.vt_replay+4),ptr);active=[self.d(q+4)for q in TASKS]
  self.call(self.d(self.vt_replay+8),ptr);after=[self.d(q+4)for q in TASKS]
  for j,q in enumerate(TASKS):
   expected=0x100+i+j;expected=expected|2 if (i>>j)&1 else expected
   assert active[j]==expected
   assert after[j]==(expected&~2 if j!=0 and (i>>j)&1 else expected)
  w(ptr+8,0);w(ptr+0xc,0);w(ptr+0x1d8,0);self.call(self.d(self.vt_replay),ptr,(1,),1)
  assert not self.live
  return (active,after,self.normobj(ptr),self.events.copy())
 def factory_case(self,i,kind):
  f=fixture(i,kind);self.reset(f);p=self.call(self.factory,NAME);ok=kind in ('file','archive')
  assert p==(ALLOC0 if ok else 0)
  before=self.normobj(ALLOC0)
  if ok:
   assert self.d(p+0x10)==2 and bytes(self.m.mem_read(self.d(p+0x1cc),len(f['raw'])))==f['raw']
   assert self.call(self.d(self.vt_replay),p,(1,),1)==p
  assert not self.live,(self.mode,i,kind,self.live)
  return (p,before,self.normobj(ALLOC0),self.events.copy(),self.d(self.handle),sha(bytes(self.m.mem_read(self.dictionary,8192))))
