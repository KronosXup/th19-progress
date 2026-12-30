import sys, struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
F=0x4100000;SH=DATA+0x11000;P=DATA+0x20000;PROF=DATA+0x6000;V=DATA+0xc000;Q=0x625440;E=0x4f1340;S=0x4f3910;L=0x22f4
def init(c):
 c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 q=c.addr[Q];lo=q&~4095;hi=(q+L+4095)&~4095
 for p in range(lo,hi,4096):check(not c.img.code(p) and not c.img.code(p+4095),'q data')
 c.v.mem_protect(lo,hi-lo,UC_PROT_READ|UC_PROT_WRITE)
 def guard(v,access,a,size,value,_):check(q<=a and a+size<=q+L,'outside notice')
 c.v.hook_add(UC_HOOK_MEM_WRITE,guard,begin=lo,end=hi-1)
 if c.mode!='R':
  c.addr[E]=c.img.symbols['?f_4f1340@DropView@@QAEHABUFieldVolley@@@Z']
  c.addr[S]=c.img.symbols['?emit_one@DropView@@QAEHABUFieldVolley@@HHM@Z']
 else:c.addr[E]=E;c.addr[S]=S
 def entering(vm,a,n,u):
  sp=vm.reg_read(SP);c.indices.append(tuple(get(c.read(sp+4+k*4,4))for k in (1,2,3)))
 c.v.hook_add(UC_HOOK_CODE,entering,begin=c.addr[S],end=c.addr[S])
def one(c,j):
 c.indices=[];w=lambda a,b:c.v.mem_write(a,bytes(b));wi=lambda a,v:w(a,word(v));wf=lambda a,f:wi(a,fbits(f))
 side=j%2;d=c.addr[0x5d1a60]+side*60;full=j%12>=4;single=j%5==0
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
 co=(-1,0,1,2,3,4)[(j//2)%6];ro=(-1,0,1,2,3)[(j//12)%5];w(V+0x46c,struct.pack('<hhh',co,ro,j%2));wi(V+0x474,32 if j%3 else 0);wi(V+0x478,(1,3,7,42)[j%4]);w(V+0x485,bytes([j%3!=2]))
 aim=(.5,-1.25,3.75)[j%3]
 if single:result=c.call(S,ecx=F,args=(V,1 if co>1 else 0,1 if ro>1 else 0,fbits(aim)),clobber=j,limit=100000)
 else:result=c.call(E,ecx=F,args=(V,),clobber=j,limit=240000)
 sh=bytearray(c.read(SH,0x1090))
 if get(sh,0x1084):
  check(get(sh,0x1084)==d,'wrong shot owner');put(sh,0x1084,0x71717171)
 view=bytearray(c.read(free,0x78));check(get(view,0x815720-0x8156ac)==d,'manager owner');put(view,0x815720-0x8156ac,0x71717171)
 return (result,tuple(c.indices),bytes(sh),bytes(view),c.read(c.addr[Q],L))
def go():
 _,cs=start()
 for c in cs.values():init(c)
 counts=Counter();bad=Counter();first={}
 for j in range(360):
  outs=[]
  for m,c in cs.items():
   try:v=one(c,j)
   except Exception as e:
    v=None;bad[m+' fault']+=1;first.setdefault(m+' fault',(j,str(e)[:200]))
   outs.append(v)
  if outs[0] is None:continue
  o=outs[0];counts['single' if j%5==0 else 'volley']+=1
  counts['emit '+str(o[0])]+=1;counts['dispatched']+=len(o[1]);counts['nonempty volley']+=int(j%5!=0 and len(o[1])>0)
  if all(v==o for v in outs[1:]):counts['equal']+=1
  else:
   for name,v in zip('AB',outs[1:]):
    if v is not None and v!=o:
     bad[name+' diff']+=1
     first.setdefault(name+' diff',(j,o[0],v[0],o[1][:2],v[1][:2],[(k,hex(mismatch(o[k],v[k]))) for k in (2,3,4) if o[k]!=v[k]]))
 return dict(cases=360,calls=sum(c.calls for c in cs.values()),counts=counts,errors=bad,first=first,scope='positive, zero and negative grid extents, empty pool and actual reserve/recycle inside each side player safe radius, odd/even fan columns, radial offsets and queue; no game call replacement')

if __name__=='__main__':
    r=go();errors=sum(r['errors'].values())+(r['counts'].get('equal',0)!=360)
    assert r['cases']==360
    print(json.dumps(dict(summary=dict(roots=1,cases=360,invocations=r['calls'],failures=int(errors)),differences=r['first'] if errors else {},details=r)))
