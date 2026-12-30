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
 if c.mode!='R':
  c.addr[E]=c.img.symbols['?f_4f1340@DropView@@QAEHABUFieldVolley@@@Z']
  c.addr[S]=c.img.symbols['?emit_one@DropView@@QAEHABUFieldVolley@@HHM@Z']
 else:c.addr[E]=E;c.addr[S]=S
 c.addr[0x4f1460]=0x4f1460 if c.mode=='R' else c.img.symbols['?start_directives@FieldShot@@QAEXXZ']
 def entering(vm,a,n,u):
  sp=vm.reg_read(SP);c.indices.append(tuple(get(c.read(sp+4+k*4,4))for k in (1,2,3)))
 c.v.hook_add(UC_HOOK_CODE,entering,begin=c.addr[S],end=c.addr[S])
def one(c,j):
 c.indices=[];w=lambda a,b:c.v.mem_write(a,bytes(b));wi=lambda a,v:w(a,word(v));wf=lambda a,f:wi(a,fbits(f))
 c.lock=False;w(c.addr[GUARD],LOCK);w(c.addr[RNG],b''.join(word(k)for k in(0,1+j*4877,0,0xffff00,0x7fffffff,j)))
 side=(j//16+j)%2;d=c.addr[0x5d1a60]+side*60;full=True;single=j%3!=1
 q=bytearray(L)
 for k in range(12):put(q,28+520*k,-1)
 w(c.addr[Q],q);w(F+0x8156ac,bytes(0x90));w(SH,bytes(0x1090));w(V,bytes(0x490));w(P,bytes(0x700))
 wi(c.addr[0x5d19bc],DATA);wi(d,F);wi(d+4,P);wi(d+44,PROF);w(PROF+0xb8,bytes([j%3==0]))
 wi(F+0x81571c,side);wi(F+0x815720,d);wf(F+0x48,16384.)
 free=F+0x8156ac;used=F+0x8156d4
 wi(free+16,SH if full else free);wi(used+16,used);wi(SH,SH)
 if full:wi(free+4,SH);wi(SH+8,free);wi(SH+12,free)
 for k in (0xfd8,0x101c,0x1030,0x1048,0x105c):
  wi(SH+k,3);wi(SH+k+4,7);wf(SH+k+8,7.125);wi(SH+k+12,j%3);wi(SH+k+16,j%4)
 wi(SH+0x10,0x344 if j%2 else 0x300);wi(SH+0x69c,9);wi(SH+0xfcc,36);wi(SH+0x1070,9)
 x=(0.,50.,-60.,64.)[j%4];y=(30.,100.,96.)[j%3]
 for n,f in zip((8,12,16,20,24,28,32,36),(x,y,7.5,(.25,-.75,3.3)[j%3],(.2,.5,-.125)[j%3],5.25,-1.5,(-4.,0.,2.5)[j%3])):wf(V+n,f)
 dx,dy=((0.,0.),(2.,4.),(-2.,0.),(3.,-2.))[(j//3)%4];wf(P+0x68c,x+dx);wf(P+0x690,y+dy)
 co=1+j//5%6;ro=1+j//7%4;w(V+0x46c,struct.pack('<hhh',co,ro,6+(j+j//16)%7));wi(V+0x474,32 if j%3 else 0);wi(V+0x478,(1,3,7,42)[j%4]);w(V+0x485,bytes([j%3!=2]))
 aim=(.5,-1.25,3.75)[j%3]
 # Root/rate/sprite script and animation VM. No replacement for a game call.
 wi(0,0xffffffff);wi(c.addr[0x5d1a50],0);wf(c.addr[0x5c6418],1.);wi(c.addr[0x596da0],c.addr[0x5c6418])
 wf(F+0x48,0.); wi(F+0x815718,j%2)
 typ=4+j//16;color=j%16;wi(V,typ);wi(V+4,color)
 B=DATA+0x4000;T=DATA+0x8000;PROG=DATA+0x9100;wi(F+0x81570c,B);wi(B+0x224,T);wi(B+0x22c,0);wi(DATA+0x64c0780,B)
 wi(DATA+0x64c08a4,0)
 aid=(37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,74,75,76,77,78,79,80,110,111,112,113,83,81,84,82,318,109,55,56,57,161,320,321,322,323,324,327,328,329,330)[typ];wi(T+4*aid,PROG);wi(T,PROG);w(PROG,struct.pack('<hHhHhHhH',2,8,0,0,-1,8,0,0))
 wi(V+0x47c,-1);wi(V+0x480,0)
 if j%4 in (1,2):
  wi(V+0x48,2);wi(V+0x38,j%3);wi(V+0x4c,1)
 if j%4 in (0,2):
  n=1 if j%4==2 else 0;wi(V+0x48+44*n,0x80);wi(V+0x38+44*n,11);wi(V+0x4c+44*n,1)
 # Run the parent two-record pattern command; its recursively launched volley uses untouched pool, manager, VM and RNG.
 actor=DATA+0x30000;w(actor,bytes(0x1090));wi(actor+0x1080,side);wi(actor+0x1084,d);wi(actor+0x1044,1)
 for o,f in ((0x650,x),(0x654,y),(0x658,7.5),(0x668,2.875),(0x670,aim)):wf(actor+o,f)
 ix=(0,3,9,19)[j%4];wi(actor+0x69c,ix);p=actor+0x6c4+44*ix
 wi(p+32,0x2000);wi(p+36,1);wi(p+16,(j+j//16)%13);wi(p+20,ix+2 if j%3 else 23)
 wi(p+24,co if j%7 else 0);wi(p+28,ro if j%11 else 0)
 for o,vv in enumerate(((-.4,.2,-999991.)[j%3],(.35,.24,-.125)[j%3],(1.5,-999990.,-1000000.,-999989.)[j%4],-.75)):wf(p+4*o,vv)
 wf(p+44+12,-.0625 if j%2 else 0.);wi(p+44+16,typ);wi(p+44+20,color);wi(p+44+24,0)
 if j%3!=1:
  wi(p+88+32,0x80);wi(p+88+36,1);wi(p+88+16,32+j)
 c.call(0x4f1460,ecx=actor,clobber=j,limit=280000)
 result=get(c.read(actor+0x69c,4))
 sh=bytearray(c.read(SH,0x1090))
 if get(sh,0x1084):
  check(get(sh,0x1084)==d,'wrong shot owner');put(sh,0x1084,0x71717171)
 if get(sh,0x1074):
  check(get(sh,0x1074)==c.addr[0x5c6650]+344*typ,'wrong catalogue entry');put(sh,0x1074,0x72727272)
 view=bytearray(c.read(free,0x78));check(get(view,0x815720-0x8156ac)==d,'manager owner');put(view,0x815720-0x8156ac,0x71717171)
 check(not c.lock and c.read(c.addr[GUARD],48)==LOCK,'final RNG guard')
 return (result,tuple(c.indices),bytes(sh),bytes(view),c.read(c.addr[Q],L),c.read(DATA+0x64c0780,0x180),c.read(c.addr[RNG],24),c.read(actor,0x1080))
def go():
 _,cs=start()
 for c in cs.values():init(c)
 counts=Counter();bad=Counter();first={}
 for j in range(44*8):
  outs=[]
  for m,c in cs.items():
   try:v=one(c,j)
   except Exception as e:
    v=None;bad[m+' fault']+=1;first.setdefault(m+' fault',(j,str(e)[:200]))
   outs.append(v)
  if outs[0] is None:continue
  o=outs[0];counts['parent split']+=1
  counts['child mode '+str((j+j//16)%13)+' equal']+=int(all(v==o for v in outs[1:])); counts['emit '+str(o[0])]+=1;counts['living at finish']+=int(get(o[2],0x1044)>0);counts['real on-start command']+=int(get(o[2],0x14)==11);counts['dormant at finish']+=int(get(o[2],0x1044)==2);counts['dispatched']+=len(o[1]);counts['nonempty volley']+=int(j%3==1 and len(o[1])>0)
  if all(v==o for v in outs[1:]):counts['equal']+=1
  else:
   for name,v in zip('AB',outs[1:]):
    if v is not None and v!=o:
     bad[name+' diff']+=1
     first.setdefault(name+' diff'+str((j+j//16)%13),(j,o[0],v[0],o[1][:2],v[1][:2],[(k,hex(mismatch(o[k],v[k]))) for k in (2,3,4,5,6,7) if o[k]!=v[k]]))
 return dict(cases=44*8,calls=sum(c.calls for c in cs.values()),counts=counts,errors=bad,first=first,scope='Actual 4F1460 two-command split into real 4F1340 and 4F3910, continuation on the parent/selected child cursor, pool and random state. Direct and relative headings; inherited speed and empty extents. Parent survives.')

if __name__=='__main__':
    r=go();errors=sum(r['errors'].values())+(r['counts'].get('equal',0)!=352)
    assert r['cases']==352
    print(json.dumps(dict(summary=dict(roots=1,cases=352,invocations=r['calls'],failures=int(errors)),differences=r['first'] if errors else {},details=r)))
