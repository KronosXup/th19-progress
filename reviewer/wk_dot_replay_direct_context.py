from wk_dot_replay_runtime_context import *
P=D+0x4000;ROW=D+0x5000;N=D+0x6000;KEY=D+0x7800
class Direct(Run):
 def __init__(self,t,m):
  super().__init__(t,m);R=m=='R';sy=self.image.symbols
  self.avatar=0x42fef0 if R else sy['?resetReplaySatellites@AvatarMotion@@QAEXH@Z'];self.ck=0x408130 if R else sy['?network_checksum@NetworkInputRecord@@QBEEXZ'];self.find=0x55e390 if R else sy['?find_entry@PackedStore@@QBEPAUPackedEntry@@PBD@Z'];self.size=0x55e690 if R else sy['?size_of@PackedStore@@QBEIPBD@Z']
  self.trace=False;self.reads=[];self.writes=[];self.cover={k:set()for k in ('avatar','ck','find','size')}
  for k,len_ in zip(self.cover,(132,225,63,68)):
   a=getattr(self,k);self.m.hook_add(UC_HOOK_CODE,lambda m,p,n,k:self.cover[k].update(range(p-getattr(self,k),p-getattr(self,k)+n)),k,begin=a,end=a+len_-1)
  def rd(m,a,p,n,v,_):
   if self.trace and not S<=p<S+0x10000:self.reads.append((p,n))
  def wr(m,a,p,n,v,_):
   if self.trace and not S<=p<S+0x10000:self.writes.append((p,n,v&((1<<(8*n))-1)))
  self.m.hook_add(UC_HOOK_MEM_READ,rd);self.m.hook_add(UC_HOOK_MEM_WRITE,wr)
  self.reset(fixture(0,'file'))
 def reset_avatar(self,initial,i):
  p=OBJ+(i%16);self.m.mem_write(p-16,bytes(initial));self.reads=[];self.writes=[];self.trace=True
  self.call(self.avatar,p,(i,),1);self.trace=False
  writes=[(p+0x800+0x128*j,4,1)for j in range(10)]+[(p+0x1390+0x128*j,4,1)for j in range(12)]
  assert not self.reads and self.writes==writes,(i,self.mode,self.writes[:4],self.reads)
  expect=bytearray(initial)
  for q,n,v in writes:expect[q-p+16:q-p+16+n]=pk(v)
  got=bytes(self.m.mem_read(p-16,len(expect)));assert got==expect
  return got,self.writes
 def checksum(self,initial,i):
  p=OBJ+i%16;self.m.mem_write(p-16,bytes(initial));self.reads=[];self.writes=[];self.trace=True
  v=self.call(self.ck,p)&255;self.trace=False
  want=sum(initial[16+0xa4:16+0x2ef])&255
  readset={q+j for q,n in self.reads for j in range(n)};assert readset==set(range(p+0xa4,p+0x2ef)) and not self.writes and v==want and bytes(self.m.mem_read(p-16,len(initial)))==initial
  return v
 def lookup(self,i,entries,key,form):
  m=self.m;w=self.w;m.mem_write(P,b'\xa5'*0x4000);w(P,ROW if form!=0 else 0);w(P+4,len(entries)if form!=1 else 0)
  for j,(name,sz) in enumerate(entries):
   m.mem_write(N+64*j,name+b'\0');m.mem_write(ROW+16*j,pack('<4I',N+64*j,j*100,sz,0x518))
  m.mem_write(KEY,key+b'\0')
  snapshot=bytes(m.mem_read(P,0x4000))
  want=next((j for j,(n,_)in enumerate(entries)if n.lower()==key.lower()),None) if form==2 else None
  self.trace=False;found=self.call(self.find,P,(KEY,),1);size=self.call(self.size,P,(KEY,),1)
  assert found==(0 if want is None else ROW+16*want) and size==(0 if want is None else entries[want][1]),(self.mode,i,found,size,want)
  assert bytes(m.mem_read(P,0x4000))==snapshot
  return found,size
