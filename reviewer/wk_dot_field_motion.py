import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
H=0x4f55c0;M=DATA;SH=DATA+0x12000;B=DATA+0x4000;E=DATA+0x7000;OWNER=DATA+0x1700;F=0x4100000
def init(c):
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(0xffffffff))
 # The original writes only game_speed.rate in its data image. All code stays RX.
 speed=c.addr[0x5c6418];page=speed&~4095
 assert not c.img.code(speed) and not c.img.code(page) and not c.img.code(page+4095)
 c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
 from unicorn import UC_HOOK_MEM_WRITE
 def speed_only(vm,_,address,size,value,user):
  if (address,size)!=(speed,4):raise ValueError('unexpected image mutation')
 c.v.hook_add(UC_HOOK_MEM_WRITE,speed_only,begin=page,end=page+4095)
 c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map((M+0x64c0780)&~4095,0x2000,UC_PROT_READ|UC_PROT_WRITE)
def one(c,j):
 vm=c.v
 w=lambda p,buf:vm.mem_write(p,bytes(buf));wi=lambda p,n:w(p,word(n));wf=lambda p,n:wi(p,fbits(n))
 speed=[1.,.875,1.75][j%3]
 wi(c.addr[0x5d19bc],M);wf(c.addr[0x5c6418],speed);wi(c.addr[0x596da0],c.addr[0x5c6418])
 w(SH,bytes(0x1090));w(F+0x8156ac,bytes(0x80));wi(F+0x8156bc,F+0x8156ac);wi(SH,SH);wi(SH+0x1084,OWNER);wi(OWNER,F)
 wi(SH+0x10,0);wi(SH+0x14,[0,1,2,0xffffffff][j%4])
 state=1;wi(SH+0x1044,state);wi(SH+0x3c,j%2);wi(SH+0x38,j%3);wi(SH+0x478,1 if j%4==1 else 0);wi(SH+0x69c,[0,12,23,24,31][j%5]);wi(SH+0x6c4+0x20+min(j%3,23)*0x2c,0x40000000 if j%4==0 else 0)
 wi(M+0x64c0780+(j%3)*4,B)
 has_sprite=j%11!=0
 if not has_sprite:wi(SH+0x3c,0)
 wi(B+0x220,E if has_sprite else 0)
 for k in range(2):wf(E+0x58*k+0x48,20.+k*4);wf(E+0x58*k+0x4c,24.+k*8)
 sc=[.5,1,2][j%3];wf(SH+0xfd4,sc)
 life=[0,1,-1][(j//3)%3];wi(SH+0x68c,life)
 hw=(24.+(j%2)*8)*sc*.5;hh=(20.+(j%2)*4)*sc*.5
 x,y=float(j%37)-18.5,120.+float(j%41)
 vel=(1.5,-2.,.5) if j%2 else (-1.25,.75,2.)
 # File and script offsets are relative to the full embedded Object at SH+0x18.
 wi(SH+0x18+0x1c,0);wi(SH+0x18+0x28,j%3);wi(M+0x64c0780,B)
 TABLE=DATA+0xa800;PROG=DATA+0xa900
 wi(B+0x224,TABLE);wi(TABLE+4*(j%3),PROG)
 wi(SH+0x18+0x2c,0xffffffff if j%8==0 else 0);wi(SH+0x18+0x4bc,0x200000 if j%8==1 else 0)
 import struct
 op=(2,2,1,-1,316,317,303,304)[j%8]
 if op in (316,317):cmd=struct.pack('<hHhH',op,8,0,0)
 elif op in (303,304):cmd=struct.pack('<hHhHi',op,12,0,0,j%5)
 else:cmd=struct.pack('<hHhH',op,8,0,0)
 w(PROG,cmd+struct.pack('<hHhH',2,8,0,0))
 for k,v in enumerate((x,y,0.,*vel)):wf(SH+0x650+4*k,v)
 for k in [0xfd8,0xfec,0x1000,0x101c,0x1030,0x1048,0x105c]:wi(SH+k+4,7);wf(SH+k+8,7.25);wi(SH+k+12,j%3);wi(SH+k+16,j%4)
 for k in (0x101c,0x1030):
  val=([.5,1.,1.5][j%3] if k==0x101c else [.25,1.,2.][(j//3)%3]);wf(SH+k+8,val)
 age=(-1,0,1,7,15,16,17,18)[j%8]
 wi(SH+0x6a8,1)
 wf(SH+0x668,(0.,1.5,4.75,-.5)[j%4]);wf(SH+0x670,(0.,-0.,.25,-.75,1.25,3.14159274,2.5,6.25)[(j//8)%8])
 wi(SH+0xaec,age);wf(SH+0xaf0,age+(.25 if j%2 else 0.));wi(SH+0xaf4,j%3);wi(SH+0xaf8,1)
 mask=[8,1|8,1<<32,1<<26,(1<<32)|8,(1<<26)|(1<<32)|1,1|(1<<26)|8,(1<<32)|1|8][j%8]
 wi(SH+0x6a8,mask&0xffffffff);wi(SH+0x6ac,mask>>32)
 for n in (2,5,13):
  base=SH+0xae8+n*0x50;value=[-1,0,1,2,4,8][(j//8+n)%6]
  wi(base+4,value);wf(base+8,float(value)+.25);wi(base+12,j%3);wi(base+16,1)
  wf(base+0x14,[.125,-.25,1.,0.][j%4]);wf(base+0x18,[.5,-.125,.25,0.][(j//4)%4]);wi(base+0x34,3)
 # Persisted command programs execute one to five consecutive real frames.
 w(SH+0x6c4,bytes(24*0x2c));wi(SH+0x69c,0);wi(SH+0x6a8,0);wi(SH+0x6ac,0);wi(SH+0x6bc,-1)
 flavor=j%8; limit=(-1,0,1,3,5)[(j//8)%5]; parallel=[0,1][(j//40)%2]
 def command(ix,kind,time=1,arg=0,repeat=0):
  base=SH+0x6c4+0x2c*ix
  wi(base+0x20,kind);wi(base+0x24,time);wi(base+0x10,arg);wi(base+0x14,repeat)
  wf(base,[-.25,.125,.5,1.][j%4]);wf(base+4,[0.,-.5,.25][j%3])
 # Two parallel impulse streams: absolute per-frame acceleration, and approach target speed over N ticks.
 limit=(1,2,3,5,9)[(j//8)%5]
 zero=(0.,.00005,-.000099,.0001,.00011,1.,-1.)[(j//8)%7]
 wf(SH+0x65c,zero);wf(SH+0x660,-zero if j%2 else 0.);wf(SH+0x664,(j%3)*.25)
 for slot in (1,10):wf(SH+0xae8+slot*0x50+0x30,(-.75,0.,.125)[j%3])
 if flavor==0:command(0,4,1,limit)
 if flavor==1:command(0,0x200000,1,limit)
 if flavor==2:command(0,4,1,limit);command(1,0x200000,1,limit+1)
 if flavor==3:command(0,0x200000,1,limit);command(1,4,0,2)
 if flavor==4:command(0,4,1,limit);command(1,1,1);command(2,8,1,4)
 if flavor==5:command(0,0x04000000,1,1);command(1,0x200000,0,2);command(2,4,1,2)
 if flavor==6:command(0,0x40000001,1,2);command(1,4,1,2);command(2,0x200000,1,3)
 if flavor==7:command(0,4,1,limit);command(1,4,1,2);command(2,0x200000,1,3)
 if j%5==0:
  wf(SH+0x6c4,0.);wf(SH+0x668,0.)
 # Mode five has a body wait and its backward branch always reaches the timed gate.
 result=[]; trace=[]
 for frame in range(1+(j//8)%5):
  result.append(c.call(H,ecx=SH,clobber=j+frame,limit=140000))
  trace.append(c.read(SH+0x69c,20).hex())
  if result[-1]==0xffffffff:break
 result=(result,trace)
 check(c.read(0,4)==word(0xffffffff),"SEH head was not restored")
 return result,c.read(SH,0x1090),c.read(F+0x8156ac,0x80),c.read(c.addr[0x5c6418],4)
def go():
 _,cs=start();counts=Counter();first={};errs=Counter()
 for c in cs.values():init(c)
 for j in range(280):
  measurements=[]
  for m,c in cs.items():
   try:v=one(c,j)
   except Exception as exc:
    errs[m]+=1;first.setdefault('fault '+m,(j,str(exc)[:180]));v=None
   measurements.append(v)
  if measurements[0] is None:continue
  counts['program '+str(j%8)]+=1
  if measurements[0][0][0][-1]==0xffffffff:counts['retired']+=1
  if measurements[0]==measurements[1]==measurements[2]:counts['equal']+=1
  else:
   counts['different']+=1
   for m,k in zip('AB',measurements[1:]):
    if k is not None and k!=measurements[0]:
     first.setdefault('diff '+m,(j,[measurements[0][0],k[0]],[(b,mismatch(measurements[0][b],k[b]))for b in [1,2,3]if k[b]!=measurements[0][b]]))
 return dict(cases=280,calls=sum(c.calls for c in cs.values()),counts=counts,exceptions=errs,first=first,scope='8 live impulse programs, 1-5 frames, idle/overlapping/exclusive/newly released low and high commands, five durations and sub-epsilon velocities, third spatial axis; stop once retired')

if __name__=='__main__':
    result=go()
    checks=result.get('counts',{})
    errors=result.get('different',0)+checks.get('different',0)+sum(result.get('exceptions',{}).values())+sum(result.get('wrong',{}).values())
    equal=checks.get('equal',result.get('equal',0))
    assert result.get('n',result.get('cases'))==280
    if equal!=280:errors+=1
    print(json.dumps(dict(summary=dict(roots=1,cases=280,invocations=result['calls'],failures=errors),differences=result.get('first',{}) if errors else {},details=result)))
