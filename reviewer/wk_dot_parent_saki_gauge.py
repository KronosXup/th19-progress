import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
INPUT_SEED="independent-next-owners"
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

def work():
 truth={};out={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;R=m=='R';vt=0x5a938c if R else im.symbols['??_7EXSakiInf@@6B@'];sides=0x5d1a60 if R else im.symbols['_drop_sides'];level=0x62b250 if R else im.symbols['_score']+0x190;bonus=0x62ba80 if R else im.symbols['_award_multiplier'];a,b=im.ptr(vt+4),im.ptr(vt+16)
  check((a,b)==((0x423e40,0x423f80)if R else(native(im,'?initialize@EXSakiInf'),native(im,'?begin_spell@EXSakiInf'))),'exact direct slot');c.addr.update({0x423e40:a,0x423f80:b});counts=Counter();seen=[set(),set()];digest=hashlib.sha256();meter=M+0x8000
  for p in {level&~4095,bonus&~4095,sides&~4095,(sides+119)&~4095}:v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
  for j in range(192):
   K=keyed(INPUT_SEED+'|native-saki-gauge',str(j));side=j%2;lev=(-8,0,1,2,3)[j//2%5];mode=(-2,0,1,2,3,6)[j//10%6];bb=(-5,0,1,24,999,1002)[j//30%6];boost=(-2,0,1)[j//4%3]
   p=bytearray(K.randbytes(0xec));put(p,0,vt);put(p,0xdc,boost);c.write(O,p);before=bytearray(K.randbytes(0x1e0));c.write(meter,before);v.mem_write(sides+side*60+0x38,word(meter));v.mem_write(level,word(lev)+word(mode));v.mem_write(bonus,word(bb));c.blocks.clear()
   ret=c.call(0x423e40,ecx=O,args=[side],pop=1,clobber=j);check(ret==0,'initialize returns zero');seen[0].update(x-a for lo,n in c.blocks for x in range(lo,lo+n) if a<=x<a+152);expect=bytearray(before);newmode=max(0,min(3,mode));newb=max(0,min(999,bb))if newmode==0 else bb
   put(expect,0x38,[12,15,17,20][max(0,lev)]+(2*newb if not newmode else 0));put(expect,0x40,240)
   check(c.read(meter,len(before))==expect and bytes(v.mem_read(level,8))==word(max(0,lev))+word(newmode) and bytes(v.mem_read(bonus,4))==word(newb),'entire role gauge, timer and two tracked global writes '+str((m,j)))
   initial=bytearray(c.read(O,0xec));check(get(initial,0xd0)==sides+60*side and get(initial,0xb0)==0 and get(initial,0xb4)==1 and get(initial,0xdc)==boost&MASK,'side and retained cast state')
   if j%2==0:
    c.write(O+0x98,word(get(initial,0x98)&~1));put(initial,0x98,get(initial,0x98)&~1)
   c.blocks.clear();ret=c.call(0x423f80,ecx=O,clobber=j);seen[1].update(x-b for lo,n in c.blocks for x in range(lo,lo+n) if b<=x<b+118);state=bytearray(c.read(O,0xec));expectp=bytearray(initial)
   if boost==0:
    if not get(expectp,0x98)&1:put(expectp,0x94,0);put(expectp,0x98,get(expectp,0x98)|1)
    put(expectp,0xdc,1);put(expectp,0x88,-1);put(expectp,0x8c,0);put(expectp,0x90,0);put(expectp,0xd8,11);counts['casts']+=1;check(ret==0,'cast'); 
   else:counts['busy']+=1;check(ret==MASK,'rejected active cast')
   check(state==expectp and c.read(meter,len(before))==expect,'actual cast changes only timer/phase/pattern');put(initial,0,0);put(initial,0xd0,side);put(state,0,0);put(state,0xd0,side);result=bytes(initial+state+expect)+word(newb)+word(ret)
   if R:truth[j]=result
   else:check(truth[j]==result,'whole normalized original and actual native source')
   digest.update(result)
  out[m]=dict(full_body_coverage=[len(z)for z in seen],offsets=[sorted(z)for z in seen],cases=192,counts=counts,sha256=digest.hexdigest())
 return dict(root_calls=1152,modes=out,scope='Real Saki owner slots 1 and 4, 236-byte owner, full 480B meter, true original mode and award multiplier, both player sides, difficulty domain 0..3 and negative clamped, repeated spell branch.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
