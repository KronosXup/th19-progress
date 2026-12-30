import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
H=0x4f55c0; F=0x4100000;M=DATA;OWNER=DATA+0x1600;ALERT=DATA+0x2500;PLAYER=DATA+0x20000;SH=DATA+0x12000;PROFILE=DATA+0x3000
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
R4=0x5c6638; GUARD=0x62aef8; PORT=0x3500000; SYS=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
ROLE=DATA+0xd000;VT=DATA+0xe000
TABLES=(0x5a8e38,0x5a935c)
TYPES=('AunFieldAura','SakiFieldAura')
METHODS=(0x41a830,0x423910)
PERSIST=(0x401f20,)*3
LOCK=word(0x101)+bytes(36)+word(-1)+word(0)
def prepare(c):
 vm=c.v
 for h,n in ((GUARD,48),(R4,24)):
  p=c.addr[h]; check(p>=c.img.code_end,'expected mutable data');vm.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
 vm.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);vm.mem_write(0x24,word(41));vm.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
 def api(vm,p,n,i):
  sp=vm.reg_read(SP);ret=get(c.read(sp,4));check(c.img.code(ret),'unrecognized OS return')
  if i:
   check(get(c.read(sp+4,4))==c.addr[GUARD]+8 and c.lock==(i==2),'unexpected lock');c.lock=i==1
  vm.reg_write(AX,41 if not i else 0);vm.reg_write(SP,sp+4+4*int(i>0));vm.reg_write(IP,ret)
 if c.mode=='R':
  for i,name in enumerate(SYS):
   (ptr,)=[p for p,v in c.img.imports.items()if v==('kernel32.dll',name)]
   addr=PORT+i*32;vm.mem_write(ptr,word(addr));vm.hook_add(UC_HOOK_CODE,api,i,begin=addr,end=addr)

def one(c,j):
 vm=c.v;w=lambda p,buf:vm.mem_write(p,bytes(buf));wi=lambda p,n:w(p,word(n));wf=lambda p,n:wi(p,fbits(n))
 w(SH,bytes(0x1090));w(PLAYER,bytes(0x14c48));w(OWNER,bytes(0xa0));w(ALERT,bytes(0x90));w(PROFILE,bytes(0x100))
 wi(c.addr[0x5d19bc],M);wf(c.addr[0x5c6418],[1.,.75,1.5][j%3]);wi(c.addr[0x596da0],c.addr[0x5c6418]);wi(c.addr[0x5d1a50],0)
 wi(SH+0x1084,OWNER);wi(OWNER,F);wi(OWNER+4,PLAYER);wi(OWNER+0x18,ALERT);wi(OWNER+0x4c,PROFILE);wi(F+0x815718,j%2)
 wi(SH+0x10,0x400|2|(0x40 if j%3==0 else 0));wi(SH+0x1044,1+j%2)
 wf(SH+0x674,4.);wf(SH+0x678,6.);wf(SH+0xfd4,1.5);wf(SH+0x650,120.);wf(SH+0x654,180.)
 wf(PLAYER+0x68c,130.);wf(PLAYER+0x690,181.)
 wi(SH+0x104c,8 if j%4 else 7)
 for k in [0xfd8,0xfec,0x1000,0x101c]:
  b=(j*9+k)%16
  ci=(0 if j%2 else b) if k==0xfec else (58+j%4 if k==0x1000 else 7)
  wi(SH+k,0x42420000+j);wi(SH+k+4,ci);wf(SH+k+8,ci+.5);wi(SH+k+12,j%3);wi(SH+k+16,j%4)
 wi(SH+0x1018,0)
 wi(SH+0x1014,12)
 wi(SH+0xfec+4,[0,1,55,57,106,130][j%6]);wf(SH+0xfec+8,float([0,1,55,57,106,130][j%6]))
 rng=(0,0x3502+j*911,0,0xffff00,0x7fffffff,j)
 w(c.addr[R4],b''.join(word(x)for x in rng));w(c.addr[GUARD],LOCK);wi(0,0xffffffff);c.lock=False
 w(SH+0x4de,b'\xcc');w(SH+0x48,word(fbits(4.))+word(fbits(5.))+word(fbits(6.)))
 # Full native retail vptr; A/B tables contain the two real compiled C++ methods under observation.
 role=j%2;kind=TYPES[role];vt=TABLES[role] if c.mode=='R' else VT
 if c.mode=='R':
  target=METHODS[role];persist=PERSIST[role]
  check(get(c.read(vt+7*4,4))==target and get(c.read(vt+9*4,4))==persist,'original RTTI slots')
 else:
  target=c.img.symbols['?point_contact@'+kind+'@@UAEHPBUVec@@M@Z']
  persist=c.img.symbols['?persists@'+'RemoteAura'+'@@UBE_NXZ']
  wi(vt+7*4,target);wi(vt+9*4,persist)
 c.addr[METHODS[role]]=target;c.addr[PERSIST[role]]=persist
 wi(ROLE,vt);wi(ALERT+0x8c,ROLE);wi(ALERT+0x18,(-1,0,1,3)[j//3%4]);wi(SH+0x1044,1);wi(SH+0x104c,8);wi(SH+0x10,0x400|2)
 wf(PLAYER+0x68c,240.);wf(PLAYER+0x690,400.);wf(SH+0x650,100.);wf(SH+0x654,80.)
 flag=j//2%2; wi(ALERT+0x18,(0,1)[flag])
 axes=((5.,13.),(13.,5.),(10.,10.),(2.,.5),(.25,.75))[j//4%5]
 orientation=(0.,.63,-1.57079637)[j//20%3]
 sample=j//60;dx,dy=((0.,0.),(12.,0.),(0.,12.),(6.,4.),(4.,8.),(18.,0.),(0.,18.),(2.,.5),(100.,100.),(float('nan'),1.))[sample]
 wf(ROLE+0x18,100.+dx);wf(ROLE+0x1c,80.+dy)
 wf(ROLE+0xcc,axes[0]);wf(ROLE+0xd0,axes[1]);wf(ROLE+0xd8,orientation)
 # Send the size-reset directive through the real shot interpreter before contact.
 import struct
 typ=(j*19+j//48)%48;w(SH+0x1078,struct.pack('<h',typ))
 wi(SH+0x6c4+0x20,0x20000000);wi(SH+0x6c4+0x24,1);wf(SH+0x6c4,(-1.,5.,12.,-2.)[j%4]);wi(SH+0x6bc,-1)
 c.addr[0x4f1460]=0x4f1460 if c.mode=='R' else c.img.symbols['?start_directives@FieldShot@@QAEXXZ']
 c.call(0x4f1460,ecx=SH,clobber=j,limit=50000)
 rr=struct.unpack('<f',c.read(SH+0x674,4))[0]
 check(c.read(SH+0x674,4)==c.read(SH+0x678,4),'per-kind radius on both axes')
 contact=c.call(METHODS[role],ecx=ROLE,args=(SH+0x650,fbits(rr)),clobber=j,limit=80000)
 persistent=c.call(PERSIST[role],ecx=ROLE,clobber=j)&255
 value=c.call(H,ecx=SH,clobber=j,limit=80000)
 check(not c.lock and c.read(c.addr[GUARD],48)==LOCK and get(c.read(0,4))==0xffffffff,'lock/SEH state')
 return value,c.read(SH,0x1090),c.read(PLAYER,0x14c48),c.read(c.addr[R4],24),contact,persistent
def run():
 _,cs=start();seen=Counter();first={};bad=0
 for c in cs.values():c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE);prepare(c)
 for j in range(600):
  out=[]
  for m,c in cs.items():
   try:o=one(c,j)
   except Exception as ex:o=None;seen[m+' errors']+=1;first.setdefault(m+' error',[j,str(ex)])
   out.append(o)
  if out[0] is not None:
   seen['point '+('Aun','Saki')[j%2]+' '+str(out[0][4])]+=1
   seen['reference applied half speed']+=int(get(out[0][1],0x1024)==fbits(.5))
   seen['reference applied graze tint']+=int(out[0][1][0x4de]==1)
  if out[0] is not None and out[0]==out[1]==out[2]:seen['equal']+=1
  else:
   bad+=1
   if all(v is not None for v in out):
    first.setdefault('first difference',[j,hex(mismatch(out[0][1],out[1][1])or 0),list(out[0][1][0xfec:0xff0]),list(out[1][1][0xfec:0xff0])])
 return dict(n=600,calls=sum(c.calls for c in cs.values()),different=bad,counts=seen,first=first,scope='Two original ellipse vtables; active/inactive, centre, edges, non-finite points, axes exchanged or degenerate, small and large query balls on native field update')

if __name__=='__main__':
    result=run()
    checks=result.get('counts',{})
    errors=result.get('different',0)+checks.get('different',0)+sum(result.get('exceptions',{}).values())+sum(result.get('wrong',{}).values())
    equal=checks.get('equal',result.get('equal',0))
    assert result.get('n',result.get('cases'))==600
    if equal!=600:errors+=1
    print(json.dumps(dict(summary=dict(roots=1,cases=600,invocations=result['calls'],failures=errors),differences=result.get('first',{}) if errors else {},details=result)))
