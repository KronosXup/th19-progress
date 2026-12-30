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
 for a,s in ((0x4f1460,'?start_directives@FieldShot@@QAEXXZ'),(0x4f08a0,'?step_turn@FieldShot@@QAEHXZ')):
  c.addr[a]=a if c.mode=='R' else c.img.symbols[s]
def one(c,j):
 w=lambda p,data:c.v.mem_write(p,bytes(data));wi=lambda p,x:w(p,word(x));wf=lambda p,x:wi(p,fbits(x))
 q=c.addr[Q];seed=1+j*4877;side=j%2
 w(c.addr[GUARD],LOCK);w(c.addr[RNG],b''.join(word(k) for k in (0,seed,0,0xffff00,0x7fffffff,j)))
 c.lock=False;wi(0,0xffffffff);wi(0x24,41);w(SH,bytes(0x1090));w(P,bytes(0x800));OWNER=DATA+0x1600
 d=c.addr[0x5d1a60]+side*60;wi(d+4,P);wi(OWNER,F);wi(OWNER+4,P);wi(SH+0x1080,side);wi(SH+0x1084,OWNER);wi(SH+0x1044,1)
 wf(c.addr[0x5c6418],(.875,1.,1.75)[j%3]);wi(c.addr[0x596da0],c.addr[0x5c6418])
 req=bytearray(L)
 for i in range(12):put(req,28+i*520,-1)
 w(q,req);wi(SH+0x6bc,11 if j%3==2 else -1)
 x,y=float(j%34)-16.,float(j%19)+104.;wf(SH+0x650,x);wf(SH+0x654,y)
 dx,dy=((0.,0.),(16.,-2.),(-4.,8.),(0.,-7.))[j//5%4];wf(P+0x68c,x+dx);wf(P+0x690,y+dy)
 wf(SH+0x668,(.5,-1.25,0.,6.75)[j//9%4]);wf(SH+0x670,(-.75,0.,1.375,2.5)[j//15%4])
 turn=SH+0xae8+3*0x50;wf(turn+0x1c,x-.5);wf(turn+0x20,y+2.);wf(turn+0x18,-.25);wf(SH+0xae8+12*0x50+0x1c,x+dx+(0. if j%5==1 else 8.));wf(SH+0xae8+12*0x50+0x20,y+dy+(0. if j%5==1 else -3.));wf(SH+0xae8+12*0x50+0x18,-1.5)
 mode=(j%9)-1;a=SH+0x6c4
 inp=(-999990.,-1.125,.25,990.,999990.,3e6,4e6)[(j//9)%7];speed=(-999990.,.75,3.5,-.325)[j//63%4]
 for k,v in enumerate((inp,speed,(-.25,.5,2.)[j%3],.625)):wf(a+4*k,v)
 for k,v in enumerate((j//5%3,j//11%3+1,mode,-2 if j%2 else 3,16,1)): wi(a+0x10+k*4,v)
 def snap():
  check(not c.lock and c.read(c.addr[GUARD],48)==LOCK,'restored rng locks'); check(c.read(0,4)==word(-1),'restored SEH head')
  return (c.read(SH,0x1090),c.read(c.addr[RNG],24),c.read(q,L))
 c.call(0x4f1460,ecx=SH,clobber=j,limit=60000);r=[snap()]
 while len(r)<8 and get(c.read(SH+0x6a8,4))&16:
  c.call(0x4f08a0,ecx=SH,clobber=j+len(r),limit=60000);r.append(snap())
 return r
def run():
 _,cs=start()
 for c in cs.values():init(c)
 counts=Counter();issues=Counter();first={}
 for j in range(252):
  row=[]
  for k,c in cs.items():
   try:row.append(one(c,j))
   except Exception as e:row.append(None); issues[k+' fault']+=1;first.setdefault(k+' fault',(j,str(e)[:200]))
  if row[0] is None:continue
  orig=row[0];counts['started']+=int(get(orig[0][0],0x6a8)&16!=0);counts['ended']+=int(not get(orig[-1][0],0x6a8)&16)
  counts['state samples']+=len(orig);counts['equal initial']+=int(all(r is not None and r[0]==orig[0] for r in row[1:]))
  if row[0]==row[1]==row[2]:counts['equal sequence']+=1
  else:
   for k,r in zip('AB',row[1:]):
    if r is None or r==orig: continue
    firststep=next((n for n,(p,v)in enumerate(zip(orig,r))if p!=v),min(len(r),len(orig)))
    firstdiff=[] if firststep>=min(len(r),len(orig)) else [(s,hex(mismatch(x,y))) for s,(x,y) in enumerate(zip(orig[firststep],r[firststep])) if x!=y]
    name=k+' mode '+str(j%9-1);issues[name]+=1;first.setdefault(name,(j,firststep,firstdiff))
 return dict(cases=252,calls=sum(c.calls for c in cs.values()),counts=dict(counts),issues=dict(issues),first=first)

if __name__=='__main__':
 r=run();bad=sum(r['issues'].values())+(r['counts'].get('equal sequence',0)!=252)
 assert r['cases']==252
 print(json.dumps(dict(summary=dict(roots=1,cases=252,invocations=r['calls'],failures=int(bad)),differences=r['first']if bad else {},details=r)))
