import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOTS=(0x418190,0x53c510,0x541b10)
TICK,COUNT,FLOAT,LOOK,SIGNAL,SCREEN,STOPNOTICE,NOTICEQ,ERASE,TARGETS,MARKER,ALOOK=(0x4026c0,0x403250,0x402c30,0x4cb8b0,0x4cb830,0x4b9f00,0x4bb7d0,0x4bb8d0,0x4ee770,0x530c60,0x5200f0,0x520240)
SPEED,ANM,NG,SG=0x5c6418,0x5d19bc,0x625440,0x5d1a90
BOMB=DATA+0x1000;PLAYER=DATA+0x3000;METER=DATA+0x6000;MAN=DATA+0x8000;FIELD=DATA+0xe000
POOLS=(DATA+0x10000,DATA+0x18000);RECS=(DATA+0x20000,DATA+0x21000)
TARGET=DATA+0x24000;NODE=DATA+0x25000;OBJ=DATA+0x26000;VT=DATA+0x27000;CALLBACK=0x3500000
REGIONS=[('bomb',BOMB-16,0x140),('player',PLAYER-16,0x20b0),('meter',METER-16,0x40),('animation',MAN,0x3400),('field',FIELD,0x100),
         ('pool0',POOLS[0],0x64a0),('pool1',POOLS[1],0x64a0),('record0',RECS[0],0x500),('record1',RECS[1],0x500),
         ('target',TARGET,0x80),('nodes',NODE,0x100),('objects',OBJ,0x100),('vtable',VT,0x40)]
def rec(side,i):return RECS[side]+i*0x100
def obj(i):return MAN+0x754+0x64c*i
def fl(v):return single(fbits(v))
def clamp(n):return min(2500,max(0,n))
def val(bs,p):
 for (name,a,n),buf in zip(REGIONS,bs):
  if a<=p and p+4<=a+n:return get(buf,p-a)
 raise ValueError('unknown fixture '+hex(p))
def setv(bs,p,z):
 for (name,a,n),buf in zip(REGIONS,bs):
  if a<=p and p+4<=a+n:put(buf,p-a,z);return
 raise ValueError('unknown fixture '+hex(p))
def getbytes(bs,p,n):
 for (name,a,l),buf in zip(REGIONS,bs):
  if a<=p and p+n<=a+l:return bytes(buf[p-a:p-a+n])
 raise ValueError('unknown fixture '+hex(p))
def clock(bs,p,current,frac,flags,slot=0):
 for i,z in enumerate((current-1,current,fbits(frac),slot,flags)):setv(bs,p+i*4,z)
def scalar(bs,p,start,end,frames,method,current,rate,integer=False):
 def v(n):return n if integer else fbits(n)
 for i,z in enumerate((start,end,1,2,start)):setv(bs,p+i*4,v(z))
 clock(bs,p+20,current,float(current),1)
 setv(bs,p+40,frames);setv(bs,p+44,method)
def setup(c):
 c.v.hook_del(c.hook);c.events=[];c.writes=[];c.bad=[];c.abi=[];c.screen=0;c.cancel=0
 c.sidebase=c.addr[SG]-48;c.notice=c.addr[NG]
 c.regions=REGIONS+[('sides',c.sidebase,120),('notice',c.notice,0x22f4),('speed',c.addr[SPEED],4)]
 for p,n in [(c.sidebase,120),(c.notice,0x22f4),(c.addr[SPEED],4),(c.addr[ANM],4)]:
  c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_write(c.addr[ANM],word(MAN));c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK))
 c.v.mem_map(CALLBACK,4096,UC_PROT_READ|UC_PROT_EXEC)
 def normalized_value(v,n):
  if n==4 and c.sidebase<=v<c.sidebase+120:return v-c.sidebase+0x12340000
  return v
 def write(v,k,p,n,z,_):
  if STACK-65536<=p and p+n<=STACK:return
  if p==0 and n==4:return
  for name,a,l in c.regions:
   if a<=p and p+n<=a+l:
    c.writes.append((name,p-a,n,normalized_value(z&((1<<(n*8))-1),n)));return
  c.bad.append((hex(p),n,z))
 c.v.hook_add(UC_HOOK_MEM_WRITE,write)
 def go(v,p,n,a):
  sp=v.reg_read(SP);cx=v.reg_read(CX)
  def arg(j):return get(c.read(sp+4+j*4,4))
  def xfp(i):return v.reg_read(X0+i)&MASK
  def back(k=0,result=0):
   v.reg_write(AX,result);v.reg_write(SP,sp+4+k);v.reg_write(IP,get(c.read(sp,4)))
  if a==TICK:c.events.append(('tick',cx))
  elif a==COUNT:c.events.append(('count',cx))
  elif a==FLOAT:c.events.append(('float',cx))
  elif a==LOOK:c.events.append(('lookup',cx,arg(0)))
  elif a==SIGNAL:c.events.append(('signal',arg(0),arg(1)))
  elif a==SCREEN:
   args=(cx,v.reg_read(DX),*[arg(i)for i in range(5)])if c.mode=='R'else tuple(arg(i)for i in range(7))
   c.abi.append(('screen-raw',args))
   # Original allocator accesses stack+8,+0c,+14,+18; +10 is unused.
   c.events.append(('screen-boundary',*args[:4],*args[5:]));c.screen+=1;back()
  elif a==STOPNOTICE:c.events.append(('stop-notice',arg(0)))
  elif a==NOTICEQ:c.events.append(('notice',arg(0),arg(1)))
  elif a==ERASE:
   c.events.append(('erase-boundary',cx,arg(0),arg(1),arg(2),arg(3),arg(4)));c.cancel+=1;back(20)
  elif a==TARGETS:
   # LTCG may remove fixed integer args; semantic callback trace verifies mode.
   c.events.append(('target-clear',cx,arg(0),xfp(2)))
  elif a==MARKER:
   # Both compiler-generated bodies consume XMM3 as radius and stack+0x10
   # as the extra scalar. The candidate's lifetime and kind are LTCG
   # specialized immediates 1 and 10, independently checked in state.
   radius=xfp(3);other=arg(2)
   c.abi.append(('marker-raw',tuple(arg(i)for i in range(5)),radius))
   c.events.append(('marker',cx,arg(1),radius,other))
  elif a==ALOOK:c.events.append(('actor-lookup',cx,arg(0)))
  elif a==CALLBACK:
   c.events.append(('target-callback',cx,arg(0),arg(1),arg(2),arg(3)))
   back(16,1+((cx-OBJ)//0x40))
 for a in (TICK,COUNT,FLOAT,LOOK,SIGNAL,SCREEN,STOPNOTICE,NOTICEQ,ERASE,TARGETS,MARKER,ALOOK,CALLBACK):
  p=CALLBACK if a==CALLBACK else c.addr[a];c.v.hook_add(UC_HOOK_CODE,go,a,begin=p,end=p)
def sample(seed,j,h):
 r=keyed(seed,hex(h)+'.'+str(j));bs=[bytearray(r.randbytes(n))for _,_,n in REGIONS]
 side=j%2;duration=30+j%11;phase=(j//2)%6
 rate=fl(r.choice([0.,.5,.99,1.,1.01,1.5,2.]))
 cur=[duration-4,duration-1,duration,duration+8,duration+9,duration+12][phase]
 # Exact native age tick; choose 1 speed for boundary equality cases.
 if phase in (1,4):rate=1.
 clock(bs,BOMB+8,cur,float(cur),r.getrandbits(32),r.choice([0,1,5]))
 setv(bs,BOMB+4,duration);setv(bs,BOMB+0xc0,side)
 for i in range(3):
  setv(bs,BOMB+0x30+i*4,fbits(r.uniform(-200,200)));setv(bs,PLAYER+0x68c+i*4,fbits(r.uniform(-200,200)))
 clock(bs,PLAYER+0x2074,r.randrange(100),r.uniform(-20,20),r.getrandbits(32),r.randrange(5))
 charge=r.choice([-3000,-1,0,1,2400,2500,2501,6000])
 scalar(bs,BOMB+0x88,charge,charge,r.choice([0,4,8]),0,r.randrange(0,3),rate,True)
 base=r.choice([-4000,0,1200,2500,2501,5000]);setv(bs,METER+0x28,base)
 for off in (0xc8,0xf8):
  first=fl(r.uniform(-100,100));last=fl(r.uniform(-100,100))
  scalar(bs,BOMB+off,first,last,r.choice([0,0,4,10]),0,r.randrange(0,3),rate)
 for i,off in enumerate((0x78,0x7c)):
  token=((0x1200+i)<<16)|i
  setv(bs,obj(i)+0x4d8,token)
  # Actual signal path, no external animation callbacks in this subset.
  setv(bs,obj(i)+0x604,0);setv(bs,obj(i)+0x540,0)
  for name,a,n in REGIONS:
   if name=='animation':bs[3][obj(i)+0x644-a]=1;break
  hnd=r.choice([token,token,0,token^0x10000]);setv(bs,BOMB+off,hnd)
 # Native preallocated actor pool, valid spare node and live cursor sentinel.
 for s,p in enumerate(POOLS):
  live=p+0x6414;spare=p+0x643c
  for k,z in enumerate((0,0,0,live,live,0,0,0,0,0)):setv(bs,live+k*4,z)
  setv(bs,p+0x6410,(s<<16)|(0xffff if j%5==0 else 1+j%100));setv(bs,p+0x647c,s)
  for i in range(3):
   q=rec(s,i);setv(bs,q,0);setv(bs,q+4,q);setv(bs,q+8,rec(s,i+1)+4 if i<2 else 0);setv(bs,q+12,rec(s,i-1)+4 if i else spare);setv(bs,q+16,spare);setv(bs,q+0x90,0)
  for k,z in enumerate((0,rec(s,0)+4,0,spare,rec(s,2)+4)):setv(bs,spare+k*4,z)
 # Actual target list and callback interface; varied disabled entries.
 count=(j//12)%4;depth=(j//5)%4;busy=(j//11)%2
 setv(bs,TARGET+0x34,depth);setv(bs,TARGET+0x14,NODE if count else 0)
 for i in range(4):setv(bs,TARGET+0x24+i*4,NODE if i!=depth or busy else 0)
 for i in range(3):
  setv(bs,NODE+i*8,OBJ+i*0x40);setv(bs,NODE+i*8+4,NODE+(i+1)*8 if i+1<count else 0)
  setv(bs,OBJ+i*0x40,VT);setv(bs,OBJ+i*0x40+0x1c,1 if (i+j)%3==0 else 0)
 setv(bs,VT+0x30,CALLBACK)
 # The original sound queue is genuine, initialized from independent cases.
 notice=bytearray(r.randbytes(0x22f4))
 for i in range(12):
  k=0x1c+0x208*i;put(notice,k,MASK);put(notice,k+4,0)
 if j%3:
  put(notice,0x1c,49);put(notice,0x20,2)
 if j%5==0:
  k=0x224 if j%3 else 0x1c;put(notice,k,44);put(notice,k+4,1)
 if j%17==0:
  for i in range(12):put(notice,0x1c+0x208*i,60+i);put(notice,0x20+0x208*i,1)
 return tuple(map(bytes,bs)),bytes(notice),dict(side=side,duration=duration,cur=cur,rate=rate,charge=charge,baseline=base,phase=phase)
def run(c,h,fixture,j):
 bs,nt,case=fixture;side=case['side'];bufs=[bytearray(z)for z in bs];setv(bufs,BOMB+0xc4,c.sidebase+60*side)
 sides=bytearray(120)
 for i in (0,1):
  for k,z in [(0,FIELD),(4,PLAYER),(0x14,TARGET),(0x2c,METER),(0x30,POOLS[i])]:put(sides,i*60+k,z)
 for (_,p,_),b in zip(REGIONS,bufs):c.v.mem_write(p,bytes(b))
 c.v.mem_write(c.sidebase,bytes(sides));c.v.mem_write(c.notice,nt);c.v.mem_write(c.addr[SPEED],word(fbits(case['rate'])))
 c.events.clear();c.writes.clear();c.bad.clear();c.abi.clear();c.screen=c.cancel=0
 ret=c.call(h,ecx=BOMB,clobber=j,limit=250000)
 check(not c.bad,'unexpected writes '+repr(c.bad[:8]));check(c.read(0,4)==word(MASK),'FS chain not restored')
 out=[bytearray(c.read(p,n))for _,p,n in c.regions]
 # Canonicalize only actual pointers to each independently linked native side array.
 for i,off in [(0,BOMB+0xc4-REGIONS[0][1]),(7+side,0xc4)]:
  v=get(out[i],off)
  if c.sidebase<=v<c.sidebase+120:put(out[i],off,v-c.sidebase+0x12340000)
 return ret,tuple(map(bytes,out)),tuple(c.events),tuple(c.writes)
def semantic(h,obs,case,fixture):
 ret,out,trace,writes=obs;bs=out[:len(REGIONS)];cur=val(bs,BOMB+0xc);dur=case['duration'];side=case['side']
 check(cur==int(fl(case['cur']+case['rate'])),'age tick')
 check(ret==int(cur>=dur+10),'completion return')
 check(val(bs,METER+0x24)==clamp(case['baseline']if ret else case['charge']),'charge clamp')
 check(val(bs,METER+0x28)==(clamp(case['baseline'])if ret else case['baseline'])&MASK,'baseline clamp')
 if cur<dur:
  check(val(bs,PLAYER+0x2074+4)==40 and val(bs,PLAYER+0x2074)==39,'protection clock')
  check((val(bs,rec(side,0)+0x14)&0x13)==0x13,'marker flag')
  check(val(bs,rec(side,0)+0x90)==val(fixture[0],POOLS[side]+0x6410),'marker token')
  check(val(bs,rec(side,0)+0x18)==val(bs,BOMB+0x128),'marker radius')
  check(val(bs,rec(side,0)+0x20)==0 and val(bs,rec(side,0)+0x80)==1 and val(bs,rec(side,0)+0x98)==10,'actual marker extra/lifetime/kind')
  check(getbytes(bs,rec(side,0)+0x34,12)==getbytes(bs,BOMB+0x30,12),'marker position')
  check(val(bs,POOLS[side]+0x6414+4)==rec(side,0)+4,'real live queue')
  check(val(bs,POOLS[side]+0x643c+4)==rec(side,1)+4,'real spare queue')
  expected=getbytes(fixture[0],PLAYER+0x68c,12)if h==0x53c510 else getbytes(fixture[0],BOMB+0x30,12)
  check(getbytes(bs,BOMB+0x30,12)==expected,'center')
  for i,off in enumerate((0x78,0x7c)):
   token=val(fixture[0],BOMB+off);valid=token==val(fixture[0],obj(i)+0x4d8)
   if valid:
    visual=expected if i==0 or h==0x418190 else getbytes(fixture[0],PLAYER+0x68c,12)
    check(getbytes(bs,obj(i)+0x614,12)==visual,'native animated visual position')
    if i==0:check(val(bs,obj(i)+0x54)==val(bs,BOMB+0x128),'native visual scale')
   else:check(getbytes(bs,obj(i)+0x614,12)==getbytes(fixture[0],obj(i)+0x614,12),'invalid handle touched object')
  check(sum(z[0]=='erase-boundary'for z in trace)==1 and sum(z[0]=='marker'for z in trace)==1,'active external boundaries')
 else:
  check(sum(z[0]=='screen-boundary'for z in trace)==int(cur==dur),'screen once')
  check(sum(z[0]=='marker'for z in trace)==0,'no marker after end')
def main():
 plan,cs=start();seed=sys.argv[1];n=int(sys.argv[2]);out={}
 for c in cs.values():setup(c)
 for h in ROOTS:
  if hex(h)not in plan['procedures']:continue
  q=out[hex(h)]=dict(cases=n,differences={m:0 for m in cs},state_differences={m:0 for m in cs},write_differences={m:0 for m in cs},outside_marker_write_differences={m:0 for m in cs},abi={},first={},first_write={},paths=Counter(),semantics={m:0 for m in cs})
  hs={m:hashlib.sha256()for m in cs};wh={m:hashlib.sha256()for m in cs}
  for j in range(n):
   fixture=sample(seed,j,h);case=fixture[2];results={}
   for m,c in cs.items():
    try:
     obs=run(c,h,fixture,j);results[m]=obs
     if c.abi:q['abi'].setdefault(m,c.abi[:])
     try:semantic(h,obs,case,fixture)
     except Exception as e:
      q['semantics'][m]+=1;q['first'].setdefault(m,dict(j=j,case=case,semantic_error=str(e),trace=obs[2]))
      if m=='R':raise
     hs[m].update(word(obs[0])+b''.join(obs[1])+repr(obs[2]).encode());wh[m].update(repr(obs[3]).encode())
    except Exception as e:
     q['differences'][m]+=1;q['first'].setdefault(m,dict(j=j,case=case,error=str(e),trace=c.events,stray=c.bad[:6]))
     if m=='R':raise
     continue
    if m=='R':
     q['paths'][str(val(obs[1],BOMB+0xc)-case['duration'])]+=1
    else:
     ref=results['R']
     if obs[:3]!=ref[:3]:
      q['differences'][m]+=1
      if obs[:2]!=ref[:2]:q['state_differences'][m]+=1
      diffs=[(cs[m].regions[i][0],mismatch(a,b),a[mismatch(a,b):mismatch(a,b)+12].hex(),b[mismatch(a,b):mismatch(a,b)+12].hex())for i,(a,b)in enumerate(zip(ref[1],obs[1]))if a!=b]
      q['first'].setdefault(m,dict(j=j,case=case,ret=obs[0],reference_ret=ref[0],diffs=diffs,trace=obs[2],reference_trace=ref[2]))
     if obs[3]!=ref[3]:
      q['write_differences'][m]+=1
      wr=lambda w:[z for z in w if not z[0].startswith(('record','pool'))]
      if wr(obs[3])!=wr(ref[3]):q['outside_marker_write_differences'][m]+=1
      q['first_write'].setdefault(m,dict(j=j,case=case,ref=ref[3][:70],trial=obs[3][:70]))
  q['hashes']={m:s.hexdigest()for m,s in hs.items()};q['write_hashes']={m:s.hexdigest()for m,s in wh.items()}
 print(json.dumps(dict(cases=n*len(out),calls=n*len(out)*3,results=out,scope='Actual compiled root, native clock/tween, native animation lookup/signal, Notice queue, target-list traversal, genuine preallocated actor allocation and lookup. Explicitly modeled external screen/cancel and target virtual callback; no claim for those effects or dynamic allocation. Full side-local state and native write sequence.')))
if __name__=='__main__':main()
