import sys, struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
F=0x4100000;SH=DATA+0x11000;P=DATA+0x20000;PROF=DATA+0x6000;V=DATA+0xc000;Q=0x625440;E=0x4f1340;S=0x4f3910;L=0x22f4
GUARD=0x62aef8;RNG=0x5c6620;PORT=0x3500000;SYS=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
LOCK=word(0x101)+bytes(36)+word(-1)+word(0)
def init(c):
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(0xffffffff))
 c.v.mem_map((DATA+0x64c0780)&~4095,0x2000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_write(0x24,word(41));c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
 for h in (GUARD,RNG):
  p=c.addr[h];check(p>=c.img.code_end,'rng/guard data');c.v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
 def api(vm,p,n,i):
  sp=vm.reg_read(SP);ret=get(c.read(sp,4));check(c.img.code(ret),'OS return')
  if i:
   check(get(c.read(sp+4,4))==c.addr[GUARD]+8 and c.lock==(i==2),'real RNG lock state');c.lock=i==1
  vm.reg_write(AX,41 if not i else 0);vm.reg_write(SP,sp+4+4*int(i>0));vm.reg_write(IP,ret)
 if c.mode=='R':
  for i,name in enumerate(SYS):
   (ptr,)=[p for p,v in c.img.imports.items() if v==('kernel32.dll',name)]
   ap=PORT+i*32;c.v.mem_write(ptr,word(ap));c.v.hook_add(UC_HOOK_CODE,api,i,begin=ap,end=ap)
 q=c.addr[Q];lo=q&~4095;hi=(q+L+4095)&~4095
 rate=c.addr[0x5c6418]; per={p for p in range(lo,hi,4096)}|{rate&~4095}
 def guard(v,access,a,size,value,_):
  check((q<=a and a+size<=q+L) or (a==rate and size==4) or (c.addr[RNG]<=a and a+size<=c.addr[RNG]+24) or (c.addr[GUARD]<=a and a+size<=c.addr[GUARD]+48),'write outside notice and clock')
 for page in per:
  check(not c.img.code(page) and not c.img.code(page+4095),'data only')
  c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
  c.v.hook_add(UC_HOOK_MEM_WRITE,guard,begin=page,end=page+4095)
 for a,s in ((0x4f1460,'?start_directives@FieldShot@@QAEXXZ'),(0x4efb70,'?reflect_at_bounds@FieldShot@@QAEHXZ')):
  c.addr[a]=a if c.mode=='R' else c.img.symbols[s]
def one(c,j):
 w=lambda p,data:c.v.mem_write(p,bytes(data));wi=lambda p,x:w(p,word(x));wf=lambda p,x:wi(p,fbits(x))
 owner=DATA+0x1600;w(SH,bytes(0x1090));wi(SH+0x1084,owner);wi(owner,F);wi(0,0xffffffff);wi(SH+0x1044,1)
 wf(c.addr[0x5c6418],(.875,1.,1.75)[j%3]);wi(c.addr[0x596da0],c.addr[0x5c6418])
 req=bytearray(L)
 for i in range(12):put(req,28+i*520,-1)
 w(c.addr[Q],req);wi(SH+0x6bc,11 if j%3 else -1)
 group=j//16;mask=j%16|(16 if group%4==2 else 0)|(32 if group%2 else 0)
 a=SH+0x6c4;custom_w,custom_h=(32.,48.) if group%3 else (105.,199.); speed=(2.75,-990.,-989.,-.25)[group%4]
 for k,v in enumerate((speed,custom_w,custom_h,.5)):wf(a+4*k,v)
 for k,v in enumerate((group%5,mask,0,0,64,0)):wi(a+16+4*k,v)
 gw,gh=((0.,0.),(64.,90.),(100.,0.),(-12.,84.))[(group//2)%4]
 if j%4==0:gw=float("nan")
 elif j%4==1:gh=float("nan")
 elif j%4==2:gw=-0.;gh=-0.
 wf(F+0x4c,gw);wf(F+0x50,gh)
 lw,lh=(custom_w,custom_h) if mask&32 else (296.,448.)
 halfw=(gw if gw>0 else lw)/2.;halfh=(gh if gh>0 else lh)/2.
 dx,dy=((0,0),(-1.,0),(1.,0),(0,1.),(0,-1.),(-1.,-1.),(1.,1.),(-1.,1.),(1.,-1.),(-2.,0),(0,-2.),(3.,2.),(-3.,-2.),(-2.,3.))[(group//4)%14]
 k=(0.,-.125,.125,12.)[group%4]
 x=(-200.,0.,200.,-350.)[group%4];y=(-64.,68.,350.,560.)[group//4%4]
 wf(SH+0x650,x);wf(SH+0x654,y);wf(SH+0x658,-4.);wf(SH+0x668,(0.,1.25,4.5,-2.5)[group%4]);wf(SH+0x670,(0.,-0.,.375,-2.5,3.14159274,-3.14159274,5.,-8.)[j//11%8])
 for n,v in enumerate((10.,-9.,2.)):wf(SH+0x65c+n*4,v)
 c.call(0x4f1460,ecx=SH,clobber=j,limit=48000)
 def snap(val):
  return val,c.read(SH,0x1090),c.read(c.addr[Q],L)
 state=[snap(-1)];wpos=SH+0xae8+4*0x50;count=c.read(wpos+0x34,4)
 for i in range(3):
  if not get(c.read(SH+0x6a8,4))&64:break
  val=c.call(0x4efb70,ecx=SH,clobber=j+i,limit=8000);state.append(snap(val))
 return state
