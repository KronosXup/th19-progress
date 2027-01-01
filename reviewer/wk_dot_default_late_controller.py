"""Independent direct-vtable plus actual active/quiet AlertSource and concrete Reimu contrast; controller and Reimu point code not newly credited."""
import sys,json,hashlib,struct
sys.path[:0]=['/judge','/libpy']
from wk_dot_default_late_probe import *
def run(seed,n):
 q,cs=start();PTR=DATA+0x1200;CTR=DATA+0x2000;PT=DATA+0x3000;BASE=DATA+0x1000;SIZE=0x3000;tabs=[0x5a8b20,0x5a8af0];roots=[0x409910,0x415a30,0x416f10,0x416f60]
 counts={m:Counter()for m in cs};d={m:hashlib.sha256()for m in cs};diff={};hist=Counter()
 for m,c in cs.items():
  c.calls=0;c.v.hook_del(c.hook);c.events=[];c.writes=[]
  def call(v,a,n,x):x[0].events.append(x[1])
  def write(v,k,a,width,value,c):
   if STACK-65536<=a and a+width<=STACK:return
   c.writes.append((a,width,value&((1<<(width*8))-1)))
  c.v.hook_add(UC_HOOK_MEM_WRITE,write,c)
  for role,t0 in enumerate(tabs):
   for slot in (7,8):
    root=roots[2*role+slot-7];t=c.addr[t0];a=c.img.ptr(t+4*slot);check(t+slot*4 in c.img.reloc and a==c.addr[root]and ni.rtti(c.img,t)==('.?AVAuraInf@@'if role==0 else'.?AVAuraReimuInf@@'),'actual base or concrete derived native slot');c.v.hook_add(UC_HOOK_CODE,call,(c,(role,slot)),begin=a,end=a)
 for j in range(n):
  rr=keyed(seed,'native controller/'+str(j));role=j%2;near=j//2%2;active=j//4%3!=2;cx=rr.randrange(-120,121)/4.;cy=rr.randrange(-120,121)/4.;point=(cx+(rr.randrange(-4,5)/8. if near else 40.),cy+(rr.randrange(-4,5)/8. if near else 40.),0.)
  hist[f'{role}/{near}/{int(active)}']+=1;data=bytearray(rr.randbytes(SIZE))
  for m,c in cs.items():
   buff=bytearray(data);t=c.addr[tabs[role]]
   rr0=bytearray(0xa0);put(rr0,0,t);rr0[0x18:0x24]=struct.pack('<fff',cx,cy,0.);put(rr0,0x9c,fbits(11.));h=bytearray(0x90);put(h,0x18,int(active));put(h,0x8c,PTR)
   buff[PTR-BASE:PTR-BASE+len(rr0)]=rr0;buff[CTR-BASE:CTR-BASE+len(h)]=h;buff[PT-BASE:PT-BASE+12]=struct.pack('<fff',*point);c.write(BASE,bytes(buff));c.events.clear();c.writes.clear();vals=[]
   for slot in (7,8):
    a=c.call(roots[role*2+slot-7],ecx=PTR,args=(PT,fbits(.25))if slot==7 else(PT,fbits(0.),fbits(2.),fbits(3.)),pop=2 if slot==7 else 4,clobber=j,limit=15000)
    b=c.call(0x4e78e0 if slot==7 else 0x4e7870,ecx=CTR,args=(PT,)if slot==7 else(PT,fbits(3.)),fp=(0,0,fbits(.25))if slot==7 else(0,0,fbits(0.),fbits(2.)),clobber=j,limit=15000);vals.append((a,b))
   ev=list(c.events);actual=(vals,ev,bytes(c.read(BASE,SIZE))==bytes(buff),list(c.writes));expected=int(role and near)
   if m=='R':
    check(actual==([(expected,expected*int(active))]*2,[(role,s)for s in(7,8)for _ in range(1+int(active))],True,[]),'actual original controlled base and concrete contrast');ref=actual
   elif actual!=ref:diff.setdefault(m,[]).append(j)
   counts[m]['direct']+=2;counts[m]['actual_controller']+=2;counts[m]['controller_virtual_dispatch']+=2*int(active);d[m].update(repr(actual).encode())
 return dict(summary=dict(roots=2,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(len(v)for v in diff.values())),observations={},differences=diff,counts=counts,hist=hist,digests={m:v.hexdigest()for m,v in d.items()},scope='Base-table controlled subobject, actual active/quiet controller, concrete Reimu near/far positive and negative; controller, derived point and separate aliases uncredited.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
