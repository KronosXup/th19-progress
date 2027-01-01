import math,sys,itertools
sys.path[:0]=['/judge','/libpy']
import wk_dot_guided_field_context as fixture
from wk_dot_guided_field_context import *
from native_identity import rtti
H=0x42c020;N=fixture.N=0x16000;F=B+0x4900-0x8156d4;HEAD=F+0x8156d4
def place(b,at,v):b[at-B:at-B+12]=struct.pack('<3f',*v)
def go(seed,n):
 plan,cs=start();hist=Counter();errors={};hashes={m:hashlib.sha256()for m in cs};rnd=keyed(seed,'PL17 actual rotating contact|field-0')
 for m,c in cs.items():
  init(c,dict(plan,procedures={**plan['procedures'],**{'0x419000':{'length':852},'0x53d9b0':{'length':666},'0x4bb8a0':{'length':36}}}))
  tab=0x5a9794 if m=='R' else c.img.symbols['??_7BombPL17Inf@@6B@'];check(rtti(c.img,tab)=='.?AVBombPL17Inf@@' and c.img.ptr(tab+8)==c.addr[H],'slot 2')
  c.v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  c.hit=set();c.wid=1291 if m=='R'else c.img.procs[c.addr[H]][0][1]
  def block(v,p,size,c):
   c.hit.update(range(p-c.addr[H],p-c.addr[H]+size));c._block(v,p,size,None)
  c.v.hook_add(UC_HOOK_BLOCK,block,c,begin=c.addr[H],end=c.addr[H]+c.wid-1)
  def track(v,p,n,z):
   c,a=z;sp=v.reg_read(SP)
   if a in (0x4ee770,0x530c60,0x5200f0):
    pos=g(c,sp+(8 if a==0x5200f0 else 4));c.trace_field.append((a,c.read(pos,12)))
    if a==0x5200f0:check(g(c,sp+20)==10,'role contact strength')
   elif a==0x4eeb30:c.trace_field.append((a,v.reg_read(CX)))
   elif a in (0x47a070,0x47a0c0):c.trace_field.append((a,c.read(sp+4,8)))
  for a in (0x4ee770,0x530c60,0x5200f0,0x4eeb30,0x47a070,0x47a0c0):c.v.hook_add(UC_HOOK_CODE,track,(c,a),begin=c.addr[a],end=c.addr[a])
 for j in range(n):
  edge=rnd.randbytes(16);data,q,meta=setup_role(rnd,j,RAN,active=(j%4!=0));b=bytearray(data);side=meta['side'];dur=meta['n'];age=meta['i']
  player=(float(j%15-7),180.+j%19,2.5);axis=(-1.,-.1,0.,.1,1.)[j%5];heading=(0.,.125,-.5,3.75,-4.25,.27,217.,-217.,250.,-250.,12.,-12.)[j//3%12]
  b[O+0x30-B:O+0x78-B]=bytes(0x48);place(b,O+0x30,(1.,2.,3.));wr(b,O+0x74,32);wr(b,O+0xfc,fbits(heading));place(b,PLAYER+0x68c,player);wr(b,PLAYER+0x20f4,fbits(axis))
  companions=((0x10000 if j%5 else 0),(0x30002 if j%7 else 0));wr(b,O+0x104,*companions)
  target=(-(math.pi/180.)*7. if f(axis)<f(-.1)else math.pi/180.*7. if f(axis)>f(.1)else 0.)
  theta=f(heading+f(f(f(target)-heading)*f(.1)))
  for _ in range(34):
   if theta>f(math.pi):theta=f(theta-f(2*math.pi))
   elif theta<-f(math.pi):theta=f(theta+f(2*math.pi))
   else:break
  # Around one field per scene, with a second shot deliberately outside all circles.
  arms=[(0.,96.0)];actual_expected=[(player[0]+x*math.cos(theta)-y*math.sin(theta),player[1]+x*math.sin(theta)+y*math.cos(theta),player[2])for x,y in arms]
  wr(b,LOCAL,F);wr(b,F+0x815720,LOCAL);wr(b,HEAD,0,0,0,0,HEAD,0,0,0,0,0);wr(b,F+0x815708,0)
  nodes=B+0x8900;shots=[B+0x9100,B+0xa300];wr(b,HEAD+4,nodes)
  for i,sh in enumerate(shots):
   node=nodes+32*i;wr(b,node,sh,node+32 if not i else 0,0,0,HEAD)
   b[sh-B:sh+0x1088-B]=bytes(0x1088);wr(b,sh+0x18+0x2c,-1);wr(b,sh+0x18+0x4c0,1);wr(b,sh+0x10,0x200);wr(b,sh+0x690,-1,0,5);wr(b,sh+0x1080,side,LOCAL);wr(b,sh+0x1044,2 if j%2 else 1);wr(b,sh+0x14,1 if (j%7==0 and not i)else 0);wr(b,sh+0x674,fbits(.5));wr(b,sh+0x698,88);place(b,sh+0x650,actual_expected[0] if not i else (900.,800.,0.))
  for m,c in cs.items():
   reset(c,bytes(b),q,side,edge);c.trace_field=[];got=fire(c,H,j,edge);writes=list(c.writes);calls=list(c.trace_field);hashes[m].update(hashlib.sha256(repr((got,writes,calls)).encode()).digest())
   if m=='R':
    truth=got;common_writes=writes;orig_calls=calls;active=age<dur
    rd=lambda a:get(got[0],a-B)
    check(got[3]==int(age>=dur+10) and rd(TIMER)==39 and rd(TIMER+4)==40,'protection/finished')
    if active:
     pts=[struct.unpack_from('<3f',got[0],a-B)for a in (O+0x30,)]
     for v,e in zip(pts,actual_expected):check(max(abs(a-b) for a,b in zip(v,e))<.00015,'original rotating center: '+str((j,pts,actual_expected,theta)))
     sel=[(a,v)for a,v in calls if a in (0x4ee770,0x530c60,0x5200f0)]
     check(sel==[(a,struct.pack('<3f',*pos))for pos in pts for a in (0x4ee770,0x530c60,0x5200f0)],'three fields, trace order')
     for handle,pt in zip((meta['main'],),pts):
      if handle in (0x10000,0x20001,0x30002): 
       at=slot(handle&65535);check(got[0][at+0x614-B:at+0x620-B]==struct.pack('<3f',*pt) and rd(at+0x54)==rd(O+0x100) and rd(at+0x58)==fbits(30.),str(('visual center and radius',j,hex(handle),pt,struct.unpack_from('<3f',got[0],at+0x614-B),[hex(rd(t))for t in (at+0x54,O+0x100,at+0x58)])))
     retired=[p for a,p in calls if a==0x4eeb30];check(retired==([] if j%7==0 else shots[:1]),'true circle removal '+str((j,retired)))
     hist['active']+=1;hist['circle_checks']+=1;hist['actual_retirements']+=len(retired);hist['unwrapped-input']+=abs(heading)>math.pi
    else:hist['nonactive']+=1
   else:
    obs=(got[0]!=truth[0],got[1]!=truth[1],got[2:]!=truth[2:],calls!=orig_calls,writes!=common_writes)
    if any(obs):
     stat=errors.setdefault(m,dict(cases=0,changes=[0]*5,first=None));stat['cases']+=1;stat['changes']=[a+int(b)for a,b in zip(stat['changes'],obs)]
     if stat['first'] is None:stat['first']=dict(j=j,buffer=mismatch(truth[0],got[0]),events=(truth[2:]==got[2:]),first_call=next(((i,str(x),str(y)) for i,(x,y) in enumerate(zip(orig_calls,calls))if x!=y),None),call_lengths=[len(orig_calls),len(calls)],first_write=next(((i,x,y)for i,(x,y)in enumerate(zip(common_writes,writes))if x!=y),None),write_lengths=[len(common_writes),len(writes)])

 blocks={m:c.seen(H,c.wid)for m,c in cs.items()};dig={m:x.hexdigest()for m,x in hashes.items()}
 z=dict(cases=n,paths=dict(hist),models=['Actual role native slot2, real circle, region pool and shot retirement; screen flash endpoint only.'],failures=sum(v['cases']for v in errors.values()),expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
 return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=z['failures']),observations={hex(H):z},differences={hex(H):errors}if errors else{})
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]))))
