"""Real original/linked laser task wrapper and parent, followed by native slot9 and independently observed release boundary."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
from native_identity import rtti
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
from wk_dot_laser_contact_roots import SPECS,fill,snapshot,OBJ,OWNER
LO=0x4100000;CTR=LO+0x200;PAUSE=LO+0x400;AN=LO+0x900;FIRST=LO+0x3000;STEP=0x2400;STK=0x320e000;HALT=LO+0x1f00
class Run:
 def __init__(self,mode):
  self.mode=mode;R=mode=='R';im=self.im=Image(Path('/reference/original.exe')) if R else Image(Path('/artifacts/trial'+mode),'battle',mode)
  self.u=u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(im.base,(len(im.data)+4095)&~4095);u.mem_write(im.base,im.data);u.mem_map(LO,0x18000);u.mem_map(STK-0xe000,0x10000)
  sig=lambda a,n:a if R else im.symbols[n]
  self.tables=[sig(t,'??_7'+n+'@@6B@')for h,n,t in SPECS];self.roots=[im.ptr(v+36)for v in self.tables]
  for (root,n,t),vt,pc in zip(SPECS,self.tables,self.roots):
   check(rtti(im,vt)=='.?AV'+n+'@@'and vt+36 in im.reloc,'actual true original and linked native tables')
   if R:check(pc==root,'actual original root slot')
   else:check(pc==im.symbols[load('plan')['native_entries'][hex(root)]['symbol']],'actual true compiled native root')
  self.wrap=sig(0x5305e0,'_update_field_lasers');self.parent=sig(0x530760,'?update_lasers@LaserInf@@QAEHXZ')
  self.w=lambda a,v:u.mem_write(a,word(v));self.d=lambda a:get(u.mem_read(a,4))
  speed=sig(0x5c6418,'_game_speed');self.w(sig(0x5d1a54,'_pause_state'),PAUSE);self.w(sig(0x5d19bc,'_animation'),AN);self.w(sig(0x596da0,'_speed_slots'),speed);self.w(speed,0x3f800000)
  self.guard=sig(0x62ad48,'_allocation_guard');self.w(self.guard+44,2)
  self.cover=[set(),set()];self.count=Counter();self.events=[];self.written=[];self.kin=[];self.allocated=[]
  def hook(v,a,n,z):
   if z=='parent':self.count['actual_parent']+=1;return
   if isinstance(z,tuple):
    k,i=z;obj=v.reg_read(CX);j=(obj-FIRST)//STEP;check(obj==FIRST+j*STEP and 0<=j<len(self.kin) and self.kin[j]==i,'actual genuine native receiver and slot')
    if k=='end':
     root=self.roots[i]
     if a==root:self.events.append(('end',j,i));self.count['actual_slot'+str(i)]+=1
     self.cover[i].update(range(a-root,a-root+n));return
    self.events.append(('destructor',j,i));self.count['observed_destroy']+=1;check(self.d(v.reg_read(SP)+4)==0,'actual virtual destructor flag0');pop=4;ret=obj
   else:
    a=self.d(v.reg_read(SP)+4)
    if z=='free':check(a in self.allocated,'actual allocated laser');self.events.append(('free',(a-FIRST)//STEP))
    else:check(a==self.guard,'actual allocator ownership lock');self.events.append((z,))
    ret=0;pop=0
   sp=v.reg_read(SP);v.reg_write(AX,ret);v.reg_write(SP,sp+4+pop);v.reg_write(IP,self.d(sp))
  u.hook_add(UC_HOOK_CODE,hook,'parent',begin=self.parent,end=self.parent)
  for i,v in enumerate(self.tables):
   e=self.roots[i];d=im.ptr(v+136);u.hook_add(UC_HOOK_CODE,hook,('end',i),begin=e,end=e+2);u.hook_add(UC_HOOK_CODE,hook,('destroy',i),begin=d,end=d)
  for a,n in [(sig(0x46230c,'_enter'),'lock'),(sig(0x46231d,'_leave'),'unlock'),(sig(0x4633ed,'_release_actor_record'),'free')]:u.hook_add(UC_HOOK_CODE,hook,n,begin=a,end=a)
  u.hook_add(UC_HOOK_MEM_WRITE,lambda v,t,a,n,val,d:self.written.append((a-LO,n,val&((1<<(8*n))-1))),begin=CTR,end=LO+0x12000)
 def case(self,j,objects):
  u=self.u;w=self.w;number=len(objects);self.allocated=[FIRST+k*STEP for k in range(number)];self.kin=[(j+k)%2 for k in range(number)];pauseflags=(0,0,2,4,0x800,0)[(j//6)%6];self.count['scenes']+=1;self.count['paused']+=bool(pauseflags&0x805)
  # Legitimate list initialization with actual owner/link identities, independent random object bytes.
  u.mem_write(CTR,bytes(0x80))
  for a,v in ((CTR+16,CTR),(CTR+20,FIRST+8 if number else 0),(CTR+32,self.allocated[-1]+8 if number else CTR+16),(CTR+56,number),(CTR+52,j%4),(CTR+96,j%2),(PAUSE+0x140,pauseflags)):w(a,v)
  for k,o in enumerate(self.allocated):
   u.mem_write(o,objects[k])
   for a,v in ((o,self.tables[self.kin[k]]),(o+8,o),(o+12,self.allocated[k+1]+8 if k+1<number else 0),(o+16,self.allocated[k-1]+8 if k else CTR+16),(o+20,CTR+16),(o+24,((j+k)%3)*2),(o+28,1)):w(a,v)
  w(STK,HALT);w(STK+4,CTR)
  for reg,val in zip(SAVED,(0x12340011,0x789a0022,0xba980033,0x54320044)):u.reg_write(reg,val)
  for reg,val in ((SP,STK),(CX,0),(AX,0x11112222),(DX,0x33334444),(x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_FPCW,0x37f)):u.reg_write(reg,val)
  self.events=[];self.written=[];old=self.count['actual_parent'];u.emu_start(self.wrap,HALT,count=40000)
  check(u.reg_read(IP)==HALT and u.reg_read(AX)==1 and self.count['actual_parent']==old+int(not pauseflags&0x805),'actual wrapper really reaches original and linked parent and returns')
  check([u.reg_read(reg)for reg in SAVED]==[0x12340011,0x789a0022,0xba980033,0x54320044],'actual parent ABI callee registers')
  want=[] if pauseflags&0x805 else [v for k in range(number)for v in [('end',k,self.kin[k]),('destructor',k,self.kin[k]),('lock',),('free',k),('unlock',)]]
  check(self.events==want,'actual original parent native slot invocation and release order')
  return (self.d(CTR+56),bytes(u.mem_read(CTR+16,0x38-16)),self.events.copy(),self.written.copy(),[bytes(u.mem_read(o+4,STEP-4))for o in self.allocated],u.reg_read(SP)-STK)
def base_distinction(seed,n):
 plan,cs=start();r={}
 for m,c in cs.items():
  tab=0x5a88ec if m=='R' else c.img.symbols['??_7LaserDataInf@@6B@'];pc=c.img.ptr(tab+36);check(rtti(c.img,tab)=='.?AVLaserDataInf@@' and tab+36 in c.img.reloc,'actual original and linked base virtual slot distinct')
  c.addr[0x4161a0]=pc;c.write_events=[]
  c.v.hook_add(UC_HOOK_MEM_WRITE,lambda v,k,p,z,val,c:c.write_events.append((p-OBJ,z,val&((1<<(z*8))-1))),c,begin=OBJ,end=OWNER+32);r[m]=dict(writes=0,changed=0,return_zero=0)
 rng=keyed(seed,'actual base negative returns zero but detaches real hook')
 for j in range(n):
  data=rng.randbytes(0x2ac0);got=[]
  for m,c in cs.items():
   tab=0x5a88ec if m=='R'else c.img.symbols['??_7LaserDataInf@@6B@'];fill(c,data,j,tab);before=snapshot(c,tab);c.write_events.clear();ret=c.call(0x4161a0,ecx=OBJ,clobber=j);after=snapshot(c,tab)
   check(ret==0 and c.write_events,'actual real base negative even returns zero but writes')
   r[m]['writes']+=len(c.write_events);r[m]['changed']+=before!=after;r[m]['return_zero']+=1
   got.append((after,c.write_events.copy(),ret))
  check(got[0]==got[1]==got[2],'actual true base negative behavior same three real images')
 return r
def test(seed,n,nn):
 es=[Run(m)for m in 'RAB'];rng=keyed(seed,'actual real laser parent dispatch');dig={e.mode:hashlib.sha256()for e in es}
 for j in range(n):
  o=[rng.randbytes(STEP)for _ in range(j%6)];z=[e.case(j,o)for e in es];check(z[0]==z[1]==z[2],'actual complete original and compiled parent state, events and ordered writes')
  for e,v in zip(es,z):dig[e.mode].update(hashlib.sha256(repr(v).encode()).digest())
 parents={e.mode:dict(counts=dict(e.count),covered=list(map(len,e.cover)),digest=dig[e.mode].hexdigest())for e in es};check(parents['R']==parents['A']==parents['B']and parents['R']['covered']==[3,3],'actual parent reaches both complete native roots')
 negative=base_distinction(seed,nn);check(negative['R']==negative['A']==negative['B']and negative['R']['changed']>0,'actual base zero-return is a negative control with real changes')
 return dict(summary=dict(roots=2,cases=n+nn,invocations=3*(n+nn),failures=0),parents=parents,base_negative=negative,differences={},scope='Actual original and compiled real laser task wrapper and live controller, both native slot9 methods; virtual destructor, allocator release and lock/unlock only observation boundaries; base negative real bytecode and write effects.')
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
