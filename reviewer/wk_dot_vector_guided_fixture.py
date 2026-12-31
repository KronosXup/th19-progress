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
  if (address,size)!=(speed,4) and not (c.addr[0x625440]<=address and address+size<=c.addr[0x625440]+0x22f4):raise ValueError('unexpected image mutation '+hex(address))
 c.v.hook_add(UC_HOOK_MEM_WRITE,speed_only,begin=page,end=page+4095)
 c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map((M+0x64c0780)&~4095,0x2000,UC_PROT_READ|UC_PROT_WRITE)
def one(c,j):
 c.addr[0x4f1460]=0x4f1460 if c.mode=='R' else c.img.symbols['?start_directives@FieldShot@@QAEXXZ']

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
 turn=SH+0xae8+3*0x50;q=c.addr[0x625440];req=bytearray(0x22f4)
 for i in range(12):put(req,28+i*520,-1)
 w(q,req)
 wi(SH+0x69c,0);wi(SH+0x6a8,0);wi(SH+0x6ac,0);w(SH+0x6c4,bytes(24*44));wi(SH+0x68c,60)

 a=SH+0x6c4;frames=(0,1,2,5,9,-1)[j%6];method=(0.,.25,1.,1.5,-.5,.75)[(j//6)%6];relative=(j//12)%2==0
 wi(SH+0x18+0x2c,0xffffffff);wi(SH+0x18+0x4bc,0);wi(SH+0x10,0)
 target_speed=(0.,2.25,-1.5,4.25)[(j//2)%4];theta=(0.,.75,-1.125,8.5)[j%4];player=DATA+0x2400;wi(OWNER+4,player)
 for k,v in enumerate((target_speed,theta,method,-2.)):wf(a+4*k,v)
 for k,v in enumerate((frames,0,0,0,0x40000002,1)):wi(a+0x10+k*4,v)
 wf(player+0x68c,x+(0.,16.,-24.125)[j%3]);wf(player+0x690,y+(0.,-8.,17.75)[j%3]);wf(SH+0x658,3.25)
 off=0xae8+7*0x50
 for k,v in enumerate((11,12,fbits(12.25),j%3,(j//3)%4)):wi(SH+off+k*4,v)
 for k,v in enumerate((0x41,0x42,0x43,0x44,17,3,0,0,0x8000,0)):wi(a+0x2c+k*4,v)
 # Start with a real bounce command, leave the simultaneous guide and the waiting marker in the script.
 w(a+44,c.read(a,88))
 for k,v in enumerate(((3.5 if j%2 else -9999.),48.,48.,0.)):wf(a+4*k,v)
 for k,v in enumerate(((j%3)+1,47 if j%5 else 63,0,0,64,1)):wi(a+0x10+k*4,v)
 wi(SH+0x6bc,0xffffffff)
 x=(24.25,-24.25,0.,24.)[j%4];y=(199.,249.,224.,248.)[(j//4)%4];wf(SH+0x650,x);wf(SH+0x654,y)
 wf(F+0x8156fc,0.);wf(F+0x815700,0.)
 c.call(0x4f1460,ecx=SH,clobber=j,limit=50000)
 sub=lambda addr:get(c.read(addr,4))
 def snap():return c.read(SH,0x1090),c.read(F+0x8156ac,0x80),c.read(c.addr[0x5c6418],4),c.read(q,0x22f4)
 check(sub(SH+0x6a8)&64 and sub(SH+0x6ac)&2 and sub(SH+off+0x28)==fbits(method) and sub(SH+off+0x34)==(frames&0xffffffff),'command fields')
 trace=[snap()];status=[]
 if (j//3)%2: wf(SH+0x650,x-.5);wf(SH+0x654,y+.25)
 for tick in range(13):
  if relative: wf(player+0x68c,x+(tick-1)*3.5);wf(player+0x690,y+1.125*tick)
  z=c.call(H,ecx=SH,clobber=j+tick,limit=80000);trace.append(snap());status.append((z,sub(SH+0x6ac)&2,sub(SH+0x680),sub(SH+0x670),sub(SH+0xaec+7*0x50),sub(SH+0xae8+4*0x50+0x34),sub(SH+0x6a8)&64))
  if z==0xffffffff or (not status[-1][1] and not status[-1][-1] and tick>0):break
 return trace,status,method,frames
