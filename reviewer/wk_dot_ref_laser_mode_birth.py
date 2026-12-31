"""Real original and linked laser birth+cancel; execute actual direct native Object mode inside the parent."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity_v3 as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
ROOT=0x407c50;PARENT=0x523e50;TABLE=0x5a86ac;OB=DATA+0x2040;SRC=DATA+0x6000;L=0x2320;SZ=0x460
def run(seed,n):
 q,cs=start();hashes={m:hashlib.sha256()for m in cs};counts={};fail={};paths={}
 for m,c in cs.items():
  t=c.addr[TABLE];p=c.img.ptr(t+20);cancel=c.img.ptr(t+68)
  check(p==c.addr[PARENT] and ni.rtti(c.img,t)=='.?AVLaserBeamInf@@'and t+20 in c.img.reloc and t+68 in c.img.reloc,'actual original and linked birth/cancel virtual table')
  c.addr[0x523de0]=cancel;c.count=0;c.trace=[]
  def hit(u,a,k,c0):c0.count+=1
  def w(u,k,a,s,val,c0):
   if a==OB+0xce8+0x4bb:c0.trace.append((a-OB,s,val&((1<<(s*8))-1)))
  c.v.hook_add(UC_HOOK_CODE,hit,c,begin=c.addr[ROOT],end=c.addr[ROOT])
  c.v.hook_add(UC_HOOK_MEM_WRITE,w,c,begin=OB,end=OB+L-1)
 for j in range(n):
  rng=keyed(seed,'actual native laser birth/'+str(j));raw=bytearray(rng.randbytes(SZ));put(raw,0x45c,j%2)
  vals=(0,0x80000000,0x3fc00000,0xff800000,0x7fc02345,2)
  for k,o in enumerate((0,4,8,0x18,0x20)):put(raw,o,vals[(j+k)%len(vals)])
  initial=bytearray(rng.randbytes(L));guard=rng.randbytes(32)
  for m,c in cs.items():
   t=c.addr[TABLE];side=c.addr[0x5d1a60];c.write(OB-32,guard+paint(initial,0,t)+guard);c.write(SRC,raw)
   prev=c.count;c.trace=[];ret=c.call(PARENT,ecx=OB,args=(SRC,),limit=1000000,clobber=j)
   b=bytearray(c.read(OB,L));check(ret==0 and c.count==prev+1 and c.trace and c.trace[-1]==(0xce8+0x4bb,1,1),'actual parent calls new native method precisely once')
   check(b[0x888:0xce8]==raw and b[0x1320:0x1b20]==raw[0x20:0x24]*512 and b[0x60:0x6c]==raw[:12]and get(b,0x880)==side+(j%2)*60 and get(b,0x87c)==j%2 and get(b,0x80)==0x3f800000 and get(b,0x131c)==0 and b[0xce8+0x4bb]==1,'actual birth full fields')
   check([get(b,k)for k in (0x1c,0x20,0x78,0x7c,0x94,0x878)]==[3,3,get(raw,0x18),get(raw,0x20),get(raw,0x28),get(raw,0x2c)],'actual source params')
   def normalize(x):
    x=bytearray(x);put(x,0,TABLE);put(x,0x880,0x5d1a60+j%2*60);return bytes(x)
   states=[normalize(b)]
   for f in (0xffffffff,0,2,0):
    old=bytearray(c.read(OB,L));x=c.call(0x523de0,ecx=OB,args=(j*31,f),clobber=j);new=c.read(OB,L)
    if not f:put(old,0x18,(get(old,0x18)&~6)|2)
    check(x==0 and new==old,'actual cancel flags and memory')
    states.append(normalize(new))
   check(c.read(OB-32,32)==guard==c.read(OB+L,32)and c.read(SRC,SZ)==raw,'actual whole guards and input')
   sample=b''.join(states);hashes[m].update(sample)
   if m=='R':ref=sample
   elif sample!=ref:fail.setdefault(hex(ROOT),[]).append((m,j))
 counts={m:dict(parent_entries=n,cancel_entries=4*n,helper_entries=c.count)for m,c in cs.items()};check(all(v['helper_entries']==n for v in counts.values()),'one genuine helper call each parent')
 hs={m:x.hexdigest()for m,x in hashes.items()}
 return dict(summary=dict(roots=1,cases=n,invocations=15*n,failures=sum(len(v)for v in fail.values())),hashes=hs,expected=hs['R'],differences=fail,counts=counts,scope='Original and real linked LaserBeamInf birth and cancel slot5/17, actual Object::enable_mode call during birth. All 0x2320 bytes, normalized only bound table and side address identities; whole input and guards intact.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
