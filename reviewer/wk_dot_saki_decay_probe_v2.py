"""Independent actual AuraSakiInf frame callback: real native slot, actual trigonometric code and motion, full scalar/clock and animation lookup helpers; complete guarded state and write/event traces. No GPU, allocation, or copied parent code."""
import sys,json,hashlib,struct
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
H=0x423540;TABLE=0x5a935c;BASE=DATA+0x800;OBJ=DATA+0x1000;CTX=DATA+0x2000;PLAYER=DATA+0x4000;POOL=DATA+0x9000;SIZE=0xc800
WIDTH=0xdc;STRIDE=0x64c
def slot(n):return POOL+0x754+n*STRIDE
def fixture(seed,j):
 rng=keyed(seed,'independent Saki complete frame/'+str(j));b=bytearray(rng.randbytes(SIZE))
 def wr(a,*v):
  for i,w in enumerate(v):put(b,a-BASE+4*i,w)
 def fp(a,*v):wr(a,*map(fbits,v))
 b[OBJ-BASE:OBJ-BASE+WIDTH]=bytes(WIDTH)
 jh=j%6;steer=[-1.,-.1,.0,.1,.5,1.][(j//6)%6]
 angles=[-12.,-7.,-3.1415927,-.2,0.,.25,3.1415927,7.,12.,-.75,-244.,244.,-500.,500.,-1000.,1000.];bearing=angles[(j//36)%len(angles)]
 speed=[.5,1.,1.25,1.5][(j//3)%4];side=(j//2)%2
 wr(OBJ+4,j-1,j,fbits(float(j)),0,1);wr(OBJ+0x64,side,CTX);wr(CTX+4,PLAYER)
 fp(PLAYER+0x68c,rng.randrange(-128,128)/8.,rng.randrange(15,340)/2.,rng.randrange(-16,16)/8.);fp(PLAYER+0x20f4,steer)
 fp(OBJ+0xd8,bearing)
 # The actual activation uses scalar easing mode4, with two distinct real durations and targets.
 phase=(j//12)%4;frames=[10,10,10,0][phase];now=[0,3,9,10][phase];bonus=[50,100,200][(j//8)%3]
 for off,target in ((0x6c,bonus*96./100.),(0x9c,bonus*32./100.)):
  fp(OBJ+off,1.,target,0.,0.,1.);wr(OBJ+off+20,now-1,now,fbits(float(now)),0,1,frames,4)
 # Original placed Aura movement has mode0, zero speed and all remaining fields initialized.
 key=(rng.randrange(1,30000)<<16)|2
 wr(OBJ+0x60,0 if jh==0 else (key&0xffff0000|0xffff)if jh in (4,5)else key)
 for off in (0x714,0x71c,0x734,0x73c):wr(POOL+off,0)
 for k in (1,2,3):
  wr(slot(k)+0x540,0);wr(slot(k)+0x4d8,key if k==2 else 0);wr(slot(k)+0x578,0);b[slot(k)+0x644-BASE]=int(k==2 and jh!=3)
 if jh==2:wr(slot(2)+0x4d8,key^0x10000)
 if jh==4:
  lk=POOL+0x100;wr(POOL+0x714,lk);wr(lk,slot(2),0);wr(slot(2)+0x4d8,(key&0xffff0000)|0xffff)
 return bytes(b),fbits(speed),dict(handle=jh,steer=steer,bearing=bearing,phase=phase,bonus=bonus,side=side)
def run(seed,n):
 q,cs=start();paths=Counter();hashes={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};fail={};counts={m:Counter()for m in cs};covers={m:set()for m in cs};constructors={}
 for m,c in cs.items():
  t=c.addr[TABLE];check(ni.rtti(c.img,t)=='.?AVAuraSakiInf@@'and t+12 in c.img.reloc and c.img.ptr(t+12)==c.addr[H],'actual native Saki slot3')
  if m!='R':
   c.addr[0x7ffe0001]=c.img.symbols['_place_saki_aura'];c.write(OBJ,bytes([0x76])*WIDTH);rv=c.call(0x7ffe0001,args=(OBJ,1),pop=0);check(rv==OBJ and get(c.read(OBJ,4))==t and get(c.read(OBJ+0x64,4))==1,'actual native class construction');constructors[m]=dict(type='.?AVAuraSakiInf@@',side=1)
  c.calls=0;c.v.hook_del(c.hook);c.events=[];c.wr=[];c.outside=[];c.nested=[]
  for k in (0x5d19bc,0x596da0,0x5c6418):
   at=c.addr[k];c.v.mem_protect(at&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  c.v.mem_write(c.addr[0x5d19bc],word(POOL));c.v.mem_write(c.addr[0x596da0],word(c.addr[0x5c6418]))
  def cov(v,a,n,m):covers[m].update(range(a-cs[m].addr[H],a-cs[m].addr[H]+n))
  def wr(v,t,a,k,value,c):
   if STACK-65536<=a and a+k<=STACK:return
   if BASE<=a and a+k<=BASE+SIZE:
    ip=v.reg_read(IP);which='root'if c.addr[H]<=ip<c.addr[H]+971 else 'helper';c.wr.append((which,a-BASE,k,value&((1<<(k*8))-1)))
   else:c.outside.append((hex(a),k))
  def call(v,at,n,data):
   c,k=data;sp=v.reg_read(SP);ra=get(c.read(sp,4));cx=v.reg_read(CX)
   if k in (0x47a070,0x47a0c0):arg=c.read(sp+4,8).hex()
   elif k==0x4cb8b0:arg=(cx,get(c.read(sp+4,4)))
   else:arg=cx
   if c.addr[H]<=ra<c.addr[H]+971:c.events.append((k,arg))
   else:c.nested.append(k)
  c.v.hook_add(UC_HOOK_MEM_WRITE,wr,c);c.v.hook_add(UC_HOOK_CODE,cov,m,begin=c.addr[H],end=c.addr[H]+970)
  for k in (0x47a070,0x47a0c0,0x402c30,0x4cb8b0,0x4d4dc0,0x4d4a00,0x4026c0):
   at=c.addr[k];c.v.hook_add(UC_HOOK_CODE,call,(c,k),begin=at,end=at)
 for j in range(n):
  source,rate,info=fixture(seed,j);paths[str(info['handle'])+'/'+str(info['steer'])]+=1
  for m,c in cs.items():
   b=paint(source,OBJ-BASE,c.addr[TABLE]);c.write(BASE,b);c.v.mem_write(c.addr[0x5c6418],word(rate));c.events.clear();c.wr.clear();c.outside.clear();c.nested.clear()
   try:ret=c.call(H,ecx=OBJ,clobber=j,limit=250000)
   except Exception as e:raise RuntimeError((m,j,info,str(e)))from e
   state=paint(c.read(BASE,SIZE),OBJ-BASE,TABLE)
   # Actual root int return, all nine real root calls and whole memory (including inactive/sparse handles), root/helper writes and explicit argument order.
   actual=(state,ret,list(c.events),list(c.wr),list(c.outside))
   if m=='R':ref=actual
   elif actual!=ref:
    x=fail.setdefault(hex(H),{}).setdefault(m,dict(n=0,case=j,info=info,first=mismatch(ref[0],state),events=[ref[2],actual[2]],writes=[ref[3],actual[3]],outside=actual[4],ret=[ref[1],ret]));x['n']+=1
   hashes[m].update(state+word(ret)+repr(actual[2:]).encode());writes[m].update(repr(c.wr).encode())
   counts[m].update(hex(x[0])for x in c.events);counts[m]['nested']+=len(c.nested);counts[m]['root_writes']+=sum(1 for x in c.wr if x[0]=='root')
   check(not c.outside and ret==0 and c.read(c.addr[0x5c6418],4)==word(rate),'actual return and guarded no out-of-scope writes')
 blocks={m:dict(body=971,covered=len(z),offsets=sorted(z))for m,z in covers.items()};d={m:x.hexdigest()for m,x in hashes.items()};fails=sum(x['n']for x in fail.get(hex(H),{}).values())
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=fails),observations={hex(H):dict(cases=n,failures=fails,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,hashes=d,expected=d['R'],writes={m:x.hexdigest()for m,x in writes.items()},models=q['procedures'][hex(H)]['details']['models'],paths=dict(paths),counts=counts)},differences=fail,constructors=constructors,scope='Real Saki mode0, two mode4 tweens, finite signed angle and threshold/branch extremes, six native animation handle outcomes. Actual compiled motion and trig routines; no full renderer.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
