from wk_dot_replay_runtime_context import *
OWNER=0x380000;SIZE=0x2eb80
class Score(Run):
 def __init__(self,t,m):
  super().__init__(t,m);R=m=='R';sy=self.image.symbols
  self.sum=0x430620 if R else sy['?sum@ScoreChunkHeader@@QBEIH@Z'];self.parent=0x551c00 if R else sy['?load_score_archive@@YGHPAUScoreContainer@@@Z'];self.ck=0x408130 if R else sy['?network_checksum@NetworkInputRecord@@QBEEXZ']
  self.m.mem_map(OWNER,0x40000);self.sums=[];self.cksum_calls=0;self.trace=False;self.reads=[];self.writes=[];self.cover_sum=set();self.cover_parent=set()
  def sumcall(m,p,n,_):self.sums.append(self.d(m.reg_read(UC_X86_REG_ESP)+4))
  self.m.hook_add(UC_HOOK_CODE,sumcall,begin=self.sum,end=self.sum)
  self.m.hook_add(UC_HOOK_CODE,lambda *a:setattr(self,'cksum_calls',self.cksum_calls+1),begin=self.ck,end=self.ck)
  for a,n,c in ((self.sum,238 if R else self.image.procs[self.sum][0][1],self.cover_sum),(self.parent,465 if R else self.image.procs[self.parent][0][1],self.cover_parent)):
   self.m.hook_add(UC_HOOK_CODE,lambda m,p,n,ac:ac[1].update(range(p-ac[0],p-ac[0]+n)),(a,c),begin=a,end=a+n-1)
  def rd(m,a,p,n,v,_):
   if self.trace and not S<=p<S+0x10000:self.reads.append((p,n))
  def wr(m,a,p,n,v,_):
   if self.trace and not S<=p<S+0x10000:self.writes.append((p,n,v))
  self.m.hook_add(UC_HOOK_MEM_READ,rd);self.m.hook_add(UC_HOOK_MEM_WRITE,wr)
 def direct(self,i,size,initial):
  f=fixture(0,'file');self.reset(f);p=D+0x100+(i%16);self.m.mem_write(p-16,initial);self.reads.clear();self.writes.clear();self.trace=True
  got=self.call(self.sum,p,(size,),1);self.trace=False
  # Negative and <=8 sizes read no body bytes. No other data accesses or writes.
  n=max(0,size-8);target=set(range(p+8,p+8+n));actual={q+j for q,w in self.reads for j in range(w)}
  assert actual==target and not self.writes and bytes(self.m.mem_read(p-16,len(initial)))==initial,(i,self.mode,size,sorted(actual^target)[:10],self.writes)
  assert got==(sum(initial[24:24+n])&0xffffffff),(i,self.mode,got,size)
  return got,len(actual)
 def load(self,i,f,header,raw,initial):
  self.reset(f);m=self.m;self.sums.clear();self.cksum_calls=0
  m.mem_write(OWNER,initial);self.w(OWNER+4,0);self.w(OWNER,0)
  if header is not None:
   m.mem_write(ALLOC0,header);self.w(OWNER,ALLOC0);self.live[ALLOC0]=len(header);self.alloc_count=1
  got=self.call(self.parent,OWNER,(OWNER,),1);assert got==0
  ef=self.d(OWNER);de=self.d(OWNER+4)
  if raw is not None:
   assert ef==ALLOC0 and de!=0 and bytes(m.mem_read(de,len(raw)))==raw,(i,self.mode,hex(ef),hex(de))
  else:
   assert ef and de==0 and bytes(m.mem_read(ef,24))==pack('<IIHHIII',0x54483139,0,2,0,0x110,0,0)
  return dict(owner=bytes(m.mem_read(OWNER,SIZE)),alloc=sorted(self.live.items()),files={p:sha(bytes(m.mem_read(p,n)))for p,n in self.live.items()},events=self.events,checks=self.sums.copy(),inner=self.cksum_calls,raw=raw)
def chunks(i,kind,rr):
 def cr(index,bad=False,badver=False):
  b=bytearray(rr.randbytes(0x2538));b[:16]=pack('<HHIII',0x5243,2 if badver else 3,0,0x2538,index)
  b[4:8]=pk(sum(b[8:])+(1 if bad else 0));return bytes(b)
 def st(outer=False,inner=False):
  b=bytearray(rr.randbytes(0x318));b[:12]=pack('<HHII',0x5453,4,0,0x318);b[0x2f0]=(sum(b[0xa4:0x2ef])+(1 if inner else 0))&255;b[4:8]=pk(sum(b[8:])+(1 if outer else 0));return bytes(b)
 j=i%20;goods=cr(j);rec=st()
 if kind==3:return goods,{j:goods},None
 if kind==4:return cr(j,bad=True),{},None
 if kind==5:return rec,{},rec
 if kind==6:return st(outer=True),{},None
 if kind==7:return st(inner=True),{},None
 if kind==8:return goods+rec,{j:goods},rec
 if kind==9:return cr(j,badver=True)+rec,{},rec
 if kind==10:return pack('<HHII',0x1234,3,0,12)+rec,{},None
 return rec+goods,{j:goods},rec