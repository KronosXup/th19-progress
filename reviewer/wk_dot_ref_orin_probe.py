"""Independent true AuraOrinInf slots9/10 and uncredited slot6 copy. Real animation handle, lookup and recursive child cleanup."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
CLOSE=0x41cb80;PERSIST=0x41cba0;SHARED=0x416fc0;TABLE=0x5a901c;RELEASE=0x4cb3d0
BASE=DATA+0x2000;OBJ=BASE+0x40;POOL=BASE+0x600;SIZE=0x5800
def slot(i):return POOL+0x754+i*0x64c
def put0(buf,a,v):put(buf,a-BASE,v)
def get0(buf,a):return get(buf,a-BASE)
def fixture(seed,j,single=False):
 rng=keyed(seed,'independent Orin ownership/'+str(j));mem=bytearray(rng.randbytes(SIZE));a=j%6;b=(j//6)%6;depth=(j//36)%3;paths=str((a,b,depth))
 for x in (0x714,0x71c,0x734,0x73c):put0(mem,POOL+x,0)
 for k in (1,2,3,4,5,6):put0(mem,slot(k)+0x540,0);put0(mem,slot(k)+0x578,0x20+k);mem[slot(k)+0x644-BASE]=1
 valid={};keys=[]
 for i,(mode,root) in enumerate(((a,1),(b,4))):
  key=(rng.randrange(1,29000)+i*30000)<<16|root;loc=slot(root)
  if mode in (3,5):key=(key&0xffff0000)|0xffff
  if mode==0:handle=0
  elif i==1 and mode==5:handle=keys[0]
  else:handle=key
  keys.append(handle);put0(mem,OBJ+(0x60 if i==0 else 0xd4),handle)
  put0(mem,loc+0x4d8,key^(0x10000 if mode in (2,5)else 0));mem[loc+0x644-BASE]=0 if mode==4 else 1
  if mode==3:
   li=BASE+0x5400+i*0x10;put0(mem,li,loc);put0(mem,li+4,0);put0(mem,POOL+(0x714 if i==0 else 0x734),li)
  if mode in (1,3):valid[handle]=[root+k for k in range(depth+1)]
  for k in range(depth):
   parent=slot(root+k);child=slot(root+k+1);node=BASE+0x5000+i*0x100+k*16
   put0(mem,parent+0x540,node);put0(mem,node,child);put0(mem,node+4,0)
 expected=bytearray(mem);events=[]
 for i,key in enumerate(keys[:1]if single else keys):
  for k in valid.get(key,[]):addr=slot(k)+0x578;put0(expected,addr,1);events.append((addr-BASE,4,1))
  addr=OBJ+(0x60 if i==0 else 0xd4);put0(expected,addr,0);events.append((addr-BASE,4,0))
 return bytes(mem),bytes(expected),events,paths
def run(seed,nclose,npersist,single=False):
 q,cs=start();observations={};fail={};constructors={}
 for m,c in cs.items():
  t=c.addr[TABLE];check(ni.rtti(c.img,t)=='.?AVAuraOrinInf@@'and t+24 in c.img.reloc and t+36 in c.img.reloc and t+40 in c.img.reloc and c.img.ptr(t+36)==c.addr[PERSIST]and c.img.ptr(t+40)==c.addr[CLOSE],'actual Orin native table')
  alt=c.img.ptr(t+24)
  if m=='R':check(alt==SHARED,'original shared stop')
  else:
   check(alt==c.img.symbols['?stop@AuraOrinInf@@UAEHXZ']and c.img.procs[alt]==[('AuraOrinInf::stop',11)]and min(y-alt for y in c.img.starts if y>alt)==16,'actual compiler generated shared original stop copy')
   raw=bytearray(c.img.read(alt,16));check(alt+8+int.from_bytes(raw[4:8],'little',signed=True)==c.addr[RELEASE],'actual duplicate calls same release');raw[4:8]=cs['R'].img.read(SHARED+4,4);check(bytes(raw)==cs['R'].img.read(SHARED,16),'actual entire independent duplicate mapped16')
   a=DATA+0x1000;c.addr[0x7ffe0010]=c.img.symbols['_place_orin_aura'];c.write(a,bytes([0x76])*0x124);rv=c.call(0x7ffe0010,args=(a,1),pop=0)
   check(rv==a and get(c.read(a,4))==t and get(c.read(a+0x64,4))==1 and get(c.read(a+0x60,4))==0 and get(c.read(a+0xd4,4))==0,'actual constructed native Orin with two empty handles')
   constructors[m]=dict(type='.?AVAuraOrinInf@@',side=1,calls=1);c.calls=0
  if single:c.addr[SHARED]=alt
  c.v.hook_del(c.hook);gp=c.addr[0x5d19bc];c.v.mem_protect(gp&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(gp,word(POOL))
 for h,n,body in [(SHARED if single else CLOSE,nclose,11 if single else 26),(PERSIST,npersist,11)]:
  if not n:continue
  paths=Counter();digs={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};hooks={};counts={m:Counter()for m in cs}
  for m,c in cs.items():
   c.ev=[];c.wr=[]
   def cover(v,a,k,ctx):covers[ctx].update(range(a-cs[ctx].addr[h],a-cs[ctx].addr[h]+k))
   hooks[m]=[c.v.hook_add(UC_HOOK_CODE,cover,m,begin=c.addr[h],end=c.addr[h]+body-1)]
   def service(v,a,k,ctx):ctx.ev.append(v.reg_read(CX))
   hooks[m].append(c.v.hook_add(UC_HOOK_CODE,service,c,begin=c.addr[RELEASE],end=c.addr[RELEASE]))
   def store(v,k,a,s,val,ctx):
    if STACK-65536<=a and a+s<=STACK:return
    check(BASE<=a and a+s<=BASE+SIZE,'unexpected actual write '+hex(a));ctx.wr.append((a-BASE,s,val&((1<<(s*8))-1)))
   hooks[m].append(c.v.hook_add(UC_HOOK_MEM_WRITE,store,c))
  for j in range(n):
   if h==PERSIST:
    rng=keyed(seed,'independent remaining signed/'+str(j));mem=bytearray(rng.randbytes(SIZE));vals=(0,1,-1,0x7fffffff,-0x80000000,79,-91,0x10000,-0x10000,0x40000000,-0x40000000,0);v=vals[j%len(vals)];put0(mem,OBJ+0xa0,v);data=expect=bytes(mem);expected_writes=[];truth=(0xeebb0000|(j&0xff00)|int(v>0));wanted=[];path=str(j%len(vals))
   else:
    data,expect,expected_writes,path=fixture(seed,j,single);truth=0;wanted=[OBJ+0x60] if single else [OBJ+0x60,OBJ+0xd4]
   paths[path]+=1
   for m,c in cs.items():
    t=c.addr[TABLE];c.write(BASE,paint(data,OBJ-BASE,t));c.ev.clear();c.wr.clear();s=9 if h==PERSIST else (6 if single else 10);check(c.img.ptr(t+s*4)==c.addr[h] and get(c.read(OBJ,4))==t,'actual slot selected')
    rv=c.call(h,ecx=OBJ,clobber=j,limit=50000);actual=paint(c.read(BASE,SIZE),OBJ-BASE,TABLE);target=paint(expect,OBJ-BASE,TABLE)
    check(rv==truth and c.ev==wanted and c.wr==expected_writes and actual==target,'actual full Orin object, explicit mark/write sequence and ABI '+repr((m,hex(h),j,rv,truth,c.ev,c.wr,expected_writes,mismatch(target,actual))))
    val=(actual,rv,tuple(c.ev),tuple(c.wr));digs[m].update(actual+word(rv)+repr(val[2:]).encode());writes[m].update(repr(c.wr).encode());counts[m]['release']+=len(c.ev);counts[m]['positive']+=int((rv&255)==1)if h==PERSIST else 0
    if m=='R':ref=val
    elif ref!=val:fail.setdefault(hex(h),[]).append((m,j))
  for m,c in cs.items():
   for hook in hooks[m]:c.v.hook_del(hook)
  blocks={m:dict(covered=len(x),body=body,offsets=sorted(x))for m,x in covers.items()};check(all(x['offsets']==list(range(body))for x in blocks.values()),'complete actual Orin body')
  d={m:x.hexdigest()for m,x in digs.items()};w={m:x.hexdigest()for m,x in writes.items()};observations[hex(h)]=dict(cases=n,failures=len(fail.get(hex(h),[])),same_observed_blocks=True,hashes=d,expected=d['R'],blocks=blocks,models=[],writes=w,paths=dict(paths),counts=counts)
 return dict(summary=dict(roots=len(observations),cases=nclose+npersist,invocations=sum(c.calls for c in cs.values()),failures=sum(len(v)for v in fail.values())),observations=observations,differences=fail,constructors=constructors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
