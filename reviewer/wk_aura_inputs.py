"""Pinned stimulus generation and semantic expectations from submission 114. No CPU interceptors."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import spawn_check as spawn
OWNER=DATA+0x8000;TASKS=DATA+0x8100;SIDE=DATA+0x8300;SELECT=DATA+0x8400;ROLE=DATA+0x8500;STATE=DATA+0x9000
def fl(x):return single(fbits(x))
def obj(i):return spawn.mark(i)
def link(i):return spawn.ptr(i)+0x54c
def indicator_fixture(seed,j):
 r=keyed(seed,'indicator.'+str(j));base,gs,_,_,_=spawn.seed_state(seed,j,spawn.CREATE);base=list(map(bytearray,base));owner=bytearray(r.randbytes(0xd0));id_=(5,10,100,-3,30)[j%5]
 high=(0,250,600,1000,2200)[(j//5)%5];low=high+r.choice([0,250,520,1800]);low=min(2500,low)
 value=(high-1,high,high+1,low-1,low,low+1,0,2500,-5,3000)[(j//2)%10];state=(0,1,2,3,4,1,2,3)[j%8]
 put(owner,0x94,high);put(owner,0xa4,low);token=((0x3420+4)<<16)|4;put(owner,0xb8,token)
 b=base[0]
 for i in range(4,9):
  p=obj(i);put(b,p+0x4d8,((0x3420+i)<<16)|i);b[p+0x644]=1
  struct.pack_into('<h',b,p+0x45c,-99)
  for o,z in [(0x53c,spawn.ptr(i)),(0x540,0),(0x544,0),(0x548,0),(0x54c,spawn.ptr(i)),(0x550,0),(0x554,0),(0x558,0)]:put(b,p+o,z)
  put(b,p+0x604,r.choice([0,1,2])if i in (6,7)else 0)
  put(b,p+0x454,r.randint(0,10));put(b,p+0x614,fbits(r.uniform(-2000,2000)))
 struct.pack_into('<h',b,obj(6)+0x45c,id_);struct.pack_into('<h',b,obj(7)+0x45c,id_+1)
 # Actual nested child search or direct sibling traversal.
 put(b,obj(4)+0x540,link(5));put(b,obj(5)+0x554,spawn.ptr(4)+0x53c)
 if j%3:
  put(b,obj(5)+0x550,link(6));put(b,obj(6)+0x554,link(5))
 else:
  put(b,obj(5)+0x540,link(6));put(b,obj(6)+0x554,spawn.ptr(5)+0x53c)
  put(b,obj(5)+0x550,link(8));put(b,obj(8)+0x554,link(5))
 put(b,obj(6)+0x550,link(7));put(b,obj(7)+0x554,link(6))
 return list(map(bytes,base)),gs,bytes(owner),word(state),dict(j=j,id=id_,high=high,low=low,value=value,old=state,nested=j%3==0)
def indicator_expected(f,z):
 base,gs,owner,state,k=f;out,lookups,events,writes=z
 value=k['value'];state=3 if value<=k['high'] else 2 if value<=k['low']else 1
 expect=fl(fl(fl(float(value)*224.)/2500.)-112.)
 check(get(out[10],0)==state,'state')
 check(out[9]==owner,'controller unchanged')
 for i in (6,7):
  p=obj(i);check(get(out[0],p+0x614)==fbits(expect),'marker x')
  old=get(base[0],p+0x454);new=(2 if state==3 else 3 if state==2 else 5)if state!=k['old'] else old
  check(get(out[0],p+0x454)==new,'actual indicator interrupt')
 check(('0x4caed0',OWNER+0xb8,k['id'],0)in events and ('0x4caed0',OWNER+0xb8,k['id']+1,0)in events,'actual direct child search')
 expected=[]
 if state!=k['old']:
  for i in (6,7):
   a=get(base[0],obj(i)+0x604);code=2 if state==3 else 3 if state==2 else 5
   if code==5:expected.append(('fixed',spawn.ptr(i),5))
   if a:expected.append(('action','0x4dbe90'if a==1 else '0x4da890',spawn.ptr(i),code))
 check(tuple(t for t in events if t[0] in ('action','fixed'))==tuple(expected),'signal callback order '+repr(events))
def initial_fixture(seed,j,invalid=False):
 r=keyed(seed,'aura.init.'+str(j));base,gs,_,_,k0=spawn.seed_state(seed,j,spawn.CREATE);base=list(map(bytearray,base))
 bank=base[3];n=k0['chosen'];o=spawn.ORIGINALS-spawn.ORIGIN+n*spawn.WIDTH;d=spawn.ORIGINALS-spawn.ORIGIN
 bank[d:d+spawn.WIDTH]=bank[o:o+spawn.WIDTH]
 put(bank,d+0x28,0);put(bank,d+0x2c,0)
 for k in (0x5f4,0x5f8,0x600,0x604,0x608,0x60c,0x564,0x568):put(bank,d+k,0)
 # Real script: pause at start, then event4 writes a known integer and pauses.
 q=spawn.Script();q.emit(3,0);q.emit(5,0,0,4);q.emit(100,0,1,10000,777+j);q.emit(3,0);code=q.finish()
 put(bank,spawn.SCRIPTS-spawn.ORIGIN,spawn.CODE);bank[spawn.CODE-spawn.ORIGIN:spawn.CODE-spawn.ORIGIN+len(code)]=code
 # Fixed sane speed and no unsupported positional modes.
 base[6][:]=word(fbits(1.))
 owner=bytearray(r.randbytes(0xd0));tasks=bytearray(r.randbytes(0x80));side=bytearray(r.randbytes(60));sel=bytearray(r.randbytes(0x30));role=bytes(r.randbytes(0x40))
 idx=j%2;choice=(-3,-1,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18)[j%21];choice=22 if invalid else choice
 put(owner,8,TASKS);put(owner,0xc,TASKS+0x40);put(owner,0x10,spawn.ORIGIN);put(owner,0xc8,idx);put(owner,0xcc,SIDE);put(side,0x2c,SELECT);put(sel,0xc,choice)
 # Each previously initialized flag has an independent branch; actual slot preserved if valid.
 for i in range(4):
  k=0x14+20*i;put(owner,k+16,(r.getrandbits(32)&~1)|((j>>i)&1))
 return list(map(bytes,base)),gs,(bytes(owner),bytes(tasks),bytes(side),bytes(sel),role),dict(j=j,side=idx,role=choice,fail=j%11==0,invalid=invalid,initflags=[get(owner,0x14+20*i+16)for i in range(4)])
def initial_expected(f,z):
 base,gs,extra,k=f;out,lookups,events,writes=z
 owner,tasks,side,sel,role=out[9:14];role_index=min(19,max(0,k['role']))
 check(get(sel,0xc)==role_index,'clamped actual role')
 check(get(owner,0x8c)==(0 if k['fail']else ROLE),'factory result')
 check(get(tasks,4)==(get(extra[1],4)|2)and get(tasks,0x44)==(get(extra[1],0x44)|2),'task flags')
 for i in range(4):
  p=0x14+20*i;check(get(owner,p)==MASK and get(owner,p+4)==0 and get(owner,p+8)==0 and get(owner,p+16)==(k['initflags'][i]|1),'clock initialization')
  check(get(owner,p+12)==(get(extra[0],p+12)if k['initflags'][i]&1 else 0),'clock initial slot')
 check(owner[0xa8:0xb8]==bytes(16)and get(out[0],0x710)==k['side'],'controller reset and actual manager pool')
 h=get(owner,0xb8);check(h!=0,'real allocated animation handle')
 expected=[('role-constructor',role_index,k['side'])]
 if k['fail']:expected.append(('logger',True,'8f898afa89bb82c582ab82dc82b982f10a00'))
 expected.extend([('refresh',0 if k['fail']else ROLE,h),('signal',h,4)])
 check(tuple(expected)==events,'service order '+repr(events))
 check(any(t[0]=='create' for t in lookups)and sum(t[0]=='run'for t in lookups)>=2,'actual allocation and event execution')
 x=164. if k['side']==0 else 476.
 obj=spawn.mark(4);check(out[0][obj+0x614:obj+0x620]==struct.pack('<3f',x,456.,0.),'actual new animation world')
 # The event script executed in the same physical object; integer variables live near +0x460.
 check(get(out[0],obj+0x460)==777+k['j'],'actual signal4 script value')
