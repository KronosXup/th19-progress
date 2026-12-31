"""Independent one-entry Nazrin allocation and charge. Real animation/VM and three existing named OS boundaries."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from spawn_check import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
ROOT=0x41aba0;TABLE=0x5a8ef4;ROLE=DATA+0x48000;ENV=DATA+0x36000;PROFILE=ENV+0x80;PLAYER=DATA+0x21000;TEMPLATES=DATA+0x12000;RELEASE=0x4cb3d0;RGS=0xa0;PS=0x14c48;ES=0x600
def init_case(seed,j):
 base,gl,param,ret,info=seed_state(seed,j,CREATE);rng=keyed(seed,'independent Nazrin activation/'+str(j));ob,fr,gen,bank,*rest=base;ob=bytearray(ob);bank=bytearray(bank)
 put(ob,mark(5)+0x540,0);records=bytearray(WIDTH*11);chosen=info['chosen'];off=ORIGINALS-ORIGIN+chosen*WIDTH
 records[10*WIDTH:11*WIDTH]=bank[off:off+WIDTH];put(records,10*WIDTH+0x28,10);put(bank,0x210,TEMPLATES);put(bank,SCRIPTS-ORIGIN+4*10,CODE)
 player=bytearray(rng.randbytes(PS));side=bytearray(rng.randbytes(ES));role=bytearray(rng.randbytes(RGS));put(player,0x44,ORIGIN);pos=[fbits(rng.uniform(-256.,256.))for _ in range(3)]
 for k,v in enumerate(pos):put(player,0x68c+4*k,v)
 put(side,4,PLAYER);put(side,0x2c,PROFILE);strength=(-130,-1,0,1,63,99,199,200,201,300)[j%10];put(side,PROFILE-ENV+0x8c,strength)
 handle=(0,0x87650005,0x65430005)[j//10%3];put(role,0x60,handle);put(role,0x64,j%2);put(role,0x68,ENV);flags=((j//30)%2,(j//60)%2)
 for off,flag in zip((4,0x80),flags):
  t=1+j%31;put(role,off,t-1);put(role,off+4,t);put(role,off+8,fbits(float(t)));put(role,off+12,0x8 if j%2 else 0x10);put(role,off+16,flag)
 for o,v in ((0x6c,fbits(4.)),(0x70,fbits(25.5)),(0x74,0),(0x78,0),(0x7c,0),(0x94,0),(0x98,0)):put(role,o,v)
 return (bytes(ob),fr,gen,bytes(bank),*rest),gl,bytes(player),bytes(side),bytes(records),bytes(role),dict(strength=strength,handle=handle,flags=flags,pos=pos)
def run(seed,n):
 plan,cs=start();counts={m:Counter()for m in cs};dig={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};paths=Counter();failures={};ctor={}
 for m,c in cs.items():
  t=c.addr[TABLE];check(ni.rtti(c.img,t)=='.?AVAuraNazrinInf@@'and t+8 in c.img.reloc and c.img.ptr(t+8)==c.addr[ROOT],'actual native slot2')
  if m!='R':
   c.addr[0x7ffe0010]=c.img.symbols['_place_nazrin_aura'];c.write(ROLE,bytes([0x75])*RGS);r=c.call(0x7ffe0010,args=(ROLE,1),pop=0)
   check(r==ROLE and get(c.read(ROLE,4))==t and get(c.read(ROLE+0x64,4))==1,'actual native construction and bound side');ctor[m]=dict(type='.?AVAuraNazrinInf@@',calls=1,side=1);c.calls=0
  setup(c);c.regions.extend([(PLAYER,PS),(ENV,ES),(TEMPLATES,WIDTH*11),(ROLE,RGS)]);c.events=[];c.wrs=[]
  def coverage(v,a,k,ctx):covers[ctx].update(range(a-cs[ctx].addr[ROOT],a-cs[ctx].addr[ROOT]+k))
  c.v.hook_add(UC_HOOK_CODE,coverage,m,begin=c.addr[ROOT],end=c.addr[ROOT]+348)
  def release(v,a,k,ctx):ctx.events.append(('release',v.reg_read(CX)))
  c.v.hook_add(UC_HOOK_CODE,release,c,begin=c.addr[RELEASE],end=c.addr[RELEASE])
  def store(v,k,a,s,val,ctx):
   if ROLE<=a and a+s<=ROLE+RGS:ctx.wrs.append(('role',a-ROLE,s,val&((1<<(s*8))-1)))
   elif a==PROFILE+0x8c:ctx.wrs.append(('profile',0x8c,s,val&((1<<(s*8))-1)))
  c.v.hook_add(UC_HOOK_MEM_WRITE,store,c)
 for j in range(n):
  b,g,player,side,records,role,info=init_case(seed,j);strength=max(0,min(200,info['strength']));paths[str((info['strength'],info['handle'],info['flags']))]+=1
  for m,c in cs.items():
   t=c.addr[TABLE];start_frame(c,(*b,player,side,records,paint(role,0,t)),g);c.events.clear();c.wrs.clear();c.os.clear();ret0=c.calls
   try:out,trace,ret=perform(c,dict(addr=ROOT,ecx=ROLE,clobber=j,limit=350000),1)
   except Exception as err:raise RuntimeError((m,j,str(err)))from err
   final=out[-1]
   check(c.calls==ret0+1 and ret==0 and get(final,0)==t and get(final,0x94)==30 and get(final,0x98)==6 and get(final,0x6c)==fbits(1.) and get(final,0x70)==fbits(single(fbits(float(strength)*32.))/100.) and get(final,0x80)==MASK and get(final,4)==MASK and final[0x18:0x24]==player[0x68c:0x698] and get(out[-3],PROFILE-ENV+0x8c)==strength,'actual clamp, charge, age, and position')
   check(c.events==[('release',ROLE+0x60)] and len([x for x in trace if x[0]=='create'])==1 and len([x for x in trace if x[0]=='run'])==1 and get(final,0x60)!=0,'actual old release, real creation and VM')
   norm=(*out[:-1],paint(final,0,TABLE));record0=(norm,trace,ret,tuple(c.events),tuple(c.wrs))
   dig[m].update(b''.join(norm)+repr(record0[1:]).encode());writes[m].update(repr(c.wrs).encode());counts[m]['activation']+=1;counts[m]['create']+=1;counts[m]['release']+=1;counts[m]['vm']+=1
   if m=='R':ref=record0
   elif ref!=record0:failures.setdefault(hex(ROOT),[]).append((m,j))
 b={m:dict(body=349,covered=len(v),offsets=sorted(v))for m,v in covers.items()};check(all(x['offsets']==list(range(349))for x in b.values())and all(c.calls==n for c in cs.values()),'all actual original349 byte instructions and one call each')
 d={m:v.hexdigest()for m,v in dig.items()};w={m:v.hexdigest()for m,v in writes.items()};num=sum(len(v)for v in failures.values())
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=num),observations={hex(ROOT):dict(cases=n,failures=num,same_observed_blocks=True,hashes=d,expected=d['R'],blocks=b,models=['Reference OS GetCurrentThreadId and SRW acquire/release only; original and candidate real animation pool, VM and release execute.'],writes=w,paths=dict(paths),counts=counts,constructor=ctor)},differences=failures)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
