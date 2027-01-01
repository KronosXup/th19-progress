import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_six_bomb_rect_context import *
from native_identity import rtti
import math
from unicorn import UC_HOOK_MEM_READ
F=B+0x4900-0x8156d4; QHEAD=F+0x8156d4; PN=B+0x8900; S0=B+0x9100; S1=B+0xa300; RETIRE=0x4eeb30
H=0x422c60;ERASE=0x4ee500;POOL=0x51f4e0;LC=0x530180
def fround(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def wrap_ref(v):
 pi=fround(math.pi);two=fround(pi*2)
 if v>pi:
  for q in range(34):
   v=fround(v-two)
   if v<=pi:break
 elif v< -pi:
  for q in range(34):
   v=fround(v+two)
   if v>= -pi:break
 return v
def turn_ref(theta,lean):
 t= fround(fround(fround(math.pi)/180.)*7.)*int(lean>.1)-fround(fround(fround(math.pi)/180.)*7.)*int(lean<-.1)
 return wrap_ref(fround(fround(theta)+fround(fround(t-fround(theta))*fround(.1))))
def go(seed,n):
 plan,cc=start();hist=Counter();bad={};total={m:Counter()for m in cc};coverage={};hashes={m:hashlib.sha256()for m in cc}
 for m,c in cc.items():
  widths=dict(plan['procedures']);widths.update({'0x419000':{'length':852},'0x53d9b0':{'length':666},'0x4bb8a0':{'length':36}})
  init(c,dict(plan,procedures=widths));vt=0x5a9320 if m=='R'else c.img.symbols['??_7BombSakiInf@@6B@']
  check(rtti(c.img,vt)=='.?AVBombSakiInf@@' and c.img.ptr(vt+8)==c.addr[H],'identity')
  c.v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.retire_hits=0;c.seenbytes=set();c.reads=[];c.width[H]=1412 if m=='R'else c.img.procs[c.addr[H]][0][1]
  def block(vm,p,size,c):
   ofs=p-c.addr[H];c.seenbytes.update(range(ofs,ofs+size))
  def rx(vm,k,p,size,x,c):
   if c.addr[H]<=vm.reg_read(IP)<c.addr[H]+c.width[H]:
    c.reads.append('manager' if p==c.addr[ANM]else 'emission'if p==O+0x7c else'main')
  c.v.hook_add(UC_HOOK_BLOCK,block,c,begin=c.addr[H],end=c.addr[H]+c.width[H]-1)
  for a in [c.addr[ANM],O+0x78,O+0x7c]:c.v.hook_add(UC_HOOK_MEM_READ,rx,c,begin=a,end=a+3)
  def service(vm,p,size,arg):
   c,h=arg;sp=vm.reg_read(SP);cx=vm.reg_read(CX);garg=lambda i:g(c,sp+4+i*4)
   if h==ERASE:
    check(cx==F and tuple(garg(i)for i in (4,5,6))==(0,99999,0),'field ellipse ABI')
    c.events.append(('ellipse',c.read(garg(0),12),garg(1),garg(2),garg(3)))
   if h==RETIRE:
    check(cx in (S0,S1)and garg(0)==0,'correct shot receives no-item retirement');c.events.append(('retire',cx))
    c.retire_hits+=1  # execute real routine, including animation, sound and timers
   if h==LC:c.events.append(('laser',c.read(garg(0),12),vm.reg_read(X0+2)&MASK,vm.reg_read(X0+3)&MASK,garg(1)))
   if h==POOL:c.events.append(('pool',c.read(garg(1),12),vm.reg_read(X0+3)&MASK,garg(2),garg(3)))
  for a in [ERASE,POOL,LC,RETIRE]:c.v.hook_add(UC_HOOK_CODE,service,(c,a),begin=c.addr[a],end=c.addr[a])
 r=keyed(seed,'actual Saki 2 axis primary-secondary')
 for j in range(n):
  edge=r.randbytes(16);b,q,meta=setup_role(r,j,RAN);b=bytearray(b);i=meta['i'];dur=meta['n']
  # Two original independent FloatLine members. This fixture exercises the actual launch method 1 as well as zero/finished clocks.
  for a,initial,finish in [(O+0xc8,1.,16.+j%23),(O+0xf8,.5,94.+j%31)]:
   wr(b,a,fbits(initial),fbits(finish),0,0,0,i-2,i-1,fbits(float(i-1)),0,1,dur,1)
  a=fbits(float([-1.5,0.,1.25,3.75,-6.3][j%5]));wr(b,O+0x130,a)
  point=struct.pack('<3f',r.uniform(-175,175),r.uniform(20,420),r.uniform(-2,2))
  b[PLAYER+0x68c-B:PLAYER+0x698-B]=point
  # Freeze autonomous motion for the direct turn/follow observation. Both authentic
  # Motion callbacks still execute; lateral input and orientation vary independently.
  b[O+0x30-B:O+0x78-B]=bytes(0x48)
  moving=j%3!=0;speed=(-2.125,.0,1.75,3.25)[j//3%4] if moving else 0.;wr(b,O+0x74,0 if moving else 32);wr(b,O+0x48,fbits(speed));theta=(-920.,-260.,-79.,-14.,-6.4,-1.4,-.15,0.,.25,1.2,6.4,14.,79.,260.,920.)[j%15];wr(b,O+0x12c,fbits(theta))
  lean=([-1.,-.1,0.,.1,1.][j//5%5]);wr(b,PLAYER+0x20f4,fbits(lean))

  wr(b,LOCAL,F);wr(b,F+0x815720,LOCAL);wr(b,QHEAD,0,0,0,0,QHEAD,0,0,0,0,0);wr(b,F+0x815708,0)
  # Two real field-node visits including ignored state, invulnerability and distant vs centred geometry.
  count=j%3
  if count:
   wr(b,QHEAD+4,PN);wr(b,PN,S0,PN+0x20 if count==2 else 0,0,0,QHEAD)
   if count==2:wr(b,PN+0x20,S1,0,0,0,QHEAD)
  for k,sh in enumerate((S0,S1)):
   b[sh-B:sh+0x1088-B]=bytes(0x1088)
   wr(b,sh+0x18+0x2c,-1);wr(b,sh+0x18+0x4c0,1)
   wr(b,sh+0x10,0x200 if j//2%2 else 0)
   wr(b,sh+0x690,-1,0,5);wr(b,sh+0x1080,meta['side'],LOCAL)
   wr(b,sh+0x65c,fbits(.75),fbits(-2.),0)
   wr(b,sh+0x64c,0x30002 if j%4 else 0)

   state=(1,2,4)[(j//3+k)%3];cool=j//11%2;near=((j//5+k)%2==0)
   wr(b,sh+0x1044,state);wr(b,sh+0x14,cool);wr(b,sh+0x674,fbits(.25))
   x,y,z=struct.unpack('<3f',point)
   nat=theta+((math.radians(-7 if lean<-.1 else 7 if lean>.1 else 0))-theta)*.1
   nat=turn_ref(theta,lean);travel=wrap_ref(nat);x+=64.*math.sin(nat)+speed*math.cos(travel);y+=-64.*math.cos(nat)+speed*math.sin(travel)
   wr(b,sh+0x650,fbits(x+(0. if near else 1400.)),fbits(y+(0. if near else 1900.)),0)
   wr(b,sh+0x698,88)

  for m,c in cc.items():
   hits_before=c.retire_hits;reset(c,bytes(b),q,meta['side'],edge);c.reads=[];ret=fire(c,H,j,edge);writes=tuple(c.writes);read=tuple(c.reads);hashes[m].update(hashlib.sha256(repr((ret,writes,read)).encode()).digest())
   if m=='R':
    truth=ret;tw=writes;tr=read;buf,qq,events,status=ret
    check(status==int(i>=dur+10),'end status')
    if i<dur:
     hist['active']+=1
     expected=[sh for k,sh in enumerate((S0,S1)[:count]) if (j//3+k)%3<2 and not j//11%2 and (j//5+k)%2==0];actual=[e[1] for e in events if e[0]=='retire']
     check(expected==actual and get(buf,F+0x815708-B)==len(expected),'original independent rotated hit-set and per-shot retirement')
     check(c.retire_hits-hits_before==len(expected),'real retired method visits')
     for sh in expected:
      check(get(buf,sh+0x1044-B)==4 and get(buf,sh+0x1048+4-B)==0,'retired state and end clock')
      check(get(buf,sh+0x101c+4-B)==1 and get(buf,sh+0x1030+4-B)==1,'actual birth and active clock reset')
      hist['silent-path'if get(b,sh+0x10-B)&0x200 else'notice-path']+=1
     hist['actual-retired']+=len(expected);hist['visited-projectiles']+=count;hist['populated-active']+=int(count>0)
     w=get(buf,O+0x130-B);h=get(buf,O+0x134-B);a=get(buf,O+0x12c-B);pos=buf[O+0x30-B:O+0x3c-B]
     angle=struct.unpack('<f',word(a))[0];natural=theta+((math.radians(-7 if lean<-.1 else 7 if lean>.1 else 0))-theta)*.1
     check(abs(turn_ref(theta,lean)-angle)<3e-5,'original independently bounded angle');hist['large-finite-bound' if abs(theta)>900 else 'normal-or-wrapped']+=1;hist['active-nonzero-motion' if speed else 'zero-or-frozen']+=1
     x,y,z=struct.unpack('<3f',point);xx,yy,zz=struct.unpack('<3f',pos);tol=.0101 if moving else 6e-5;travel=wrap_ref(angle);check(abs(xx-(x+64*math.sin(angle)+speed*math.cos(travel)))<tol and abs(yy-(y-64*math.cos(angle)+speed*math.sin(travel)))<tol and zz==z,'original rotated 64-unit offset plus active grid rounding')
     ev=[e for e in events if e[0] in ('ellipse','laser','pool')]
     check(ev==[(v,pos,h,w,a) for v in ('ellipse','laser','pool')],'three area ledgers')
     check(get(buf,TIMER+4-B)==40,'center/protection')
     if meta['main']==0x20001:
      z=slot(1)-B
      check(get(buf,z+0x54)==w and get(buf,z+0x58)==fbits(30.)and get(buf,z+0x5c)==h and get(buf,z+0x60)==fbits(30.) and get(buf,z+0x44)==a and buf[z+0x4b8]==1,'drawable stretch/angle')
      vpos=struct.unpack_from('<3f',buf,z+0x614)
      check(abs(vpos[0]-(x+64*math.sin(angle)))<6e-5 and abs(vpos[1]-(y-64*math.cos(angle)))<6e-5,'drawable reads pre-motion center')
      hist['live-main-active']+=1
     check(get(buf,RECORD+0x98-B)==10 and get(buf,RECORD+0x14-B)&0x3f ==21,'real pooled ellipse/flags')
    else:hist['expiry-or-end']+=1
   else:
    if ret!=truth:total[m]['final-state-defects']+=1
    if writes!=tw:total[m]['ordered-write-defects']+=1
    if read!=tr:total[m]['caller-read-order-defects']+=1
    if ret!=truth or writes!=tw:
     bad.setdefault(m,dict(j=j,offset=mismatch(truth[0],ret[0]),calls=truth[2]==ret[2],status=ret[3],first=[[i,x,y]for i,(x,y) in enumerate(zip(tw,writes))if x!=y][:4]))
 for m,c in cc.items():coverage[m]=dict(covered=len(c.seenbytes),pdb_or_original=c.width[H],missed=[i for i in range(c.width[H]) if i not in c.seenbytes])
 blocks={m:dict(body=x['pdb_or_original'],covered=x['covered'],missed=x['missed'])for m,x in coverage.items()}
 dig={m:z.hexdigest()for m,z in hashes.items()};check(not bad and not any(total.values())and len(set(dig.values()))==1 and blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==1412,'actual Saki entire code and ordered state')
 obs=dict(cases=n,models=plan['procedures'][hex(H)]['details']['models'],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True,paths=hist)
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(H):obs},differences={})
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]))))
