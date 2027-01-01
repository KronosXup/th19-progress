import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
INPUT_SEED='independent-ran-sanae-aun'
from unicorn import UC_HOOK_CODE
from wk_dot_owner_seven_nazrin_wave import setup_real_rng
from collections import Counter
O=DATA+0x9000;CH=DATA+0x17000;M=DATA+0x40000;Q=0x417280;H=0x418bb0;G=0x5d19bc;P=0x4c50f0
def native(img,needle):
 return next(a for n,a in img.symbols.items()if needle in n)
class Run(Raw):
 def __init__(self,m):
  self.mode=m;im=self.img=Image(Path('/reference/original.exe'))if m=='R'else Image(Path('/artifacts/trial'+m),'battle',m)
  self.vt=0x5a8d10 if m=='R' else im.symbols['??_7EXRanExtraInf@@6B@']
  self.basevt=0x5a8b70 if m=='R' else im.symbols['??_7ExtraAttackBaseInf@@6B@']
  self.addr={n:n for n in (Q,H,P,G)}if m=='R'else {Q:native(im,'?support_417280@ExtraAttackCharaBaseInf'),H:im.ptr(self.vt+16),P:native(im,'?show@Manager'),G:im.symbols['_animation']}
  self.calls=0;v=self.v=Uc(UC_ARCH_X86,UC_MODE_32);v.mem_map(im.base,(len(im.data)+4095)&~4095,UC_PROT_READ);v.mem_write(im.base,im.data);v.mem_protect(im.code_start,(im.code_end-im.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
  v.mem_map(DATA,LIMIT,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(STACK-65536,65536,UC_PROT_READ|UC_PROT_WRITE);v.mem_protect(self.addr[G]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(self.addr[G],word(M));self.write(M,bytes(0x1a00))
  self.blocks=set();self.events=[];v.hook_add(UC_HOOK_BLOCK,self._block)
  def watch(v,pc,size,which):
   cx=v.reg_read(CX);ev=(which,cx)if which!='submit' else (which,cx,get(self.read(v.reg_read(SP)+4,4)));self.events.append(ev)
  for n,tag in ((Q,'parent'),(H,'member'),(P,'submit')):v.hook_add(UC_HOOK_CODE,watch,tag,begin=self.addr[n],end=self.addr[n])

CTX=DATA+0x4500;METER=DATA+0x7000;PLAYER=DATA+0x30000;SPAWNER=DATA+0x2a000;VT=DATA+0x29000;RATE=DATA+0x28000
def work():
 truth={};outs={}
 for m in 'RAB':
  c=Run(m);im=c.img;v=c.v;R=m=='R';sc=0x62b250 if R else im.symbols['_score']+0x190;rg=0x5c6620 if R else im.symbols['_rng1'];spds=0x596da0 if R else im.symbols['_speed_slots'];shot=0x54f990 if R else native(im,'?support_54f990@');gen=0x53eeb0 if R else native(im,'?generate@EXAunInf@@');generic=0x50d640 if R else native(im,'?support_50d640@ExtraAttackCharaBaseInf')
  root=0x53eb60;c.addr[root]=root if R else native(im,'?advance_wave@EXAunInf@@')
  ownvt=0x5a8de8 if R else im.symbols['??_7EXAunInf@@6B@'];check(im.ptr(ownvt+44)==c.addr[root] and im.ptr(ownvt+40)==gen,'actual direct wave/generator true native vtable')
  for p in (sc,rg,spds):v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  rng_boot,rng_finish=setup_real_rng(c,rg);v.mem_write(spds,word(RATE));c.write(SPAWNER,word(ownvt));c.write(CTX+4,word(PLAYER));c.write(CTX+0x38,word(METER))
  counters=Counter();dig=hashlib.sha256();stream=[];ev=[];cons=[];steps=[];covered=set()
  def obs(v,pc,n,k):
   sp=v.reg_read(SP);cx=v.reg_read(CX);rv=0;pop=0
   if k=='base':steps.append(cx);return
   if k=='rng':
    check(cx==rg and get(c.read(rg+4,4))==(seed0 if not cons else stream[len(cons)-1]),'actual native RNG receiver/seed');cons.append(stream[len(cons)]);return
   elif k=='spawn':
    arg=get(c.read(sp+4,4));check(cx==SPAWNER,'gauge owner');ev.append((k,c.read(arg,84)));pop=4
   else:
    vals=tuple(get(c.read(sp+4+4*i,4))for i in range(3));ev.append((k,vals));check(cx==PLAYER+0x22f8,'real actor shot unit');pop=12
   v.reg_write(AX,rv);v.reg_write(SP,sp+4+pop);v.reg_write(IP,get(c.read(sp,4)))
  dr=0x402540 if R else native(im,'?next@Rng')
  for x,t in ((dr,'rng'),(gen,'spawn'),(shot,'shot'),(generic,'base')):v.hook_add(UC_HOOK_CODE,obs,t,begin=x,end=x)
  for j in range(256):
   K=keyed(INPUT_SEED+'|Aun-actual-rng-wave',str(j));table=[50,45,45,40];level=[-2,0,1,2,3][j%5];price=table[max(0,level)];charge=[0,price-1,price,2*price+5,5*price+3][(j//2)%5];number,cap=((j//8)%3,(j//5)%4);time=(-1,0,28,29,30,39,40,41,88,89,90,99,100,101)[j%14];boost=(j//2)%2;group=K.randrange(7,19);side=j%2
   v.mem_write(sc,word(level));v.mem_write(rg+16,word(0x7fffffff));c.write(RATE,struct.pack('<f',(0.,.5,1.,1.5,2.)[(j//14)%5]));seed0=K.randrange(1,0x7fffffff);xi=seed0;stream[:]=[]
   for _ in range(12):xi=xi*48271%0x7fffffff;stream.append(xi)
   rng_boot(seed0);ev.clear();cons.clear();steps.clear()
   owner=bytearray(K.randbytes(0xdc));owner[0x60:0x88]=bytes(40);put(owner,0x70,O+0x60);put(owner,0x88,time-1);put(owner,0x8c,time);put(owner,0x90,fbits(float(time)));put(owner,0x94,j%3);put(owner,0x98,[0,1,0x81][j%3]);put(owner,0xcc,side);put(owner,0xd0,CTX);put(owner,0xd4,group);put(owner,0xd8,boost);put(owner,0,ownvt);c.write(O,owner)
   gauge=bytearray(K.randbytes(0x1e0));put(gauge,0x18,SPAWNER);put(gauge,0x1c,charge);put(gauge,0x38,cap);put(gauge,0x3c,number);gauge[0x1d4:0x1e0]=struct.pack('<fff',K.uniform(-140,140),K.uniform(0,320),3.);c.write(METER,gauge)
   c.blocks.clear();ret=c.call(root,ecx=O,clobber=j,limit=130000);n=0
   while charge>=price:
    charge-=price
    if number>=cap:break
    number+=1;n+=1
   final=c.read(O,len(owner));meter=c.read(METER,len(gauge));check(ret==0 and get(v.mem_read(sc,4))==max(0,level) and get(meter,0x1c)==charge and get(meter,0x3c)==number and steps==[O],'charge/cap/base')
   spawns=[v for k,v in ev if k=='spawn'];shots=[v for k,v in ev if k=='shot'];check(len(spawns)==n and len(cons)==n*2 and len(shots)==int(0<=time<(90 if boost else 30)),'slot/shot count')
   check(not shots or shots==[(time,0,group)],'phase shot parameters')
   for i,p in enumerate(spawns):
    F=lambda n:single(fbits(n));x=F(F(F(F(stream[2*i+1])/F(F(F(0x7fffffff)/2.)-1.))-1.)*160.);y=F(F(F(stream[2*i])/F(F(0x7fffffff)-1.))*60.);expected=bytearray(84);expected[:12]=gauge[0x1d4:0x1e0];expected[12:24]=struct.pack('<fff',x,y,0.);put(expected,0x3c,side);put(expected,0x44,1);check(p==bytes(expected),'complete request')
   rng_state=rng_finish(seed0,stream,len(cons));states=(bytes(4)+final[4:],meter,tuple(ev),tuple(cons),rng_state);dig.update(repr(states).encode());counters['generated']+=n;counters['shots']+=len(shots);counters['reset']+=int(time>=0 and get(final,0x8c)==MASK);counters['base_calls']+=len(steps)
   if R:truth[j]=states
   else:check(states==truth[j],str((m,j,'states',[(i,mismatch(a,b))for i,(a,b)in enumerate(zip(states[:2],truth[j][:2]))if a!=b])))
   codesize=751;covered.update(p-c.addr[root]for a,b in c.blocks for p in range(a,a+b)if c.addr[root]<=p<c.addr[root]+codesize)
  outs[m]=dict(counts=counters,root_covered=len(covered),offsets=sorted(covered),sha256=dig.hexdigest())
 return dict(cases=256,executions=768,results=outs,scope='Real wave meter, clock and empty-child base tick; quota callback and world shot manager are observed endpoints. Actual original and native RNG machine code with balanced lock and final state; actual caller addresses and real class table; uncredited generation, player shot and power-refresh calls audited at real argument boundary. No audio or graphics.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
