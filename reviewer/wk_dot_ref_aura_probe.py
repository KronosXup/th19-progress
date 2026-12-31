"""Independent original/candidate AuraReimu true slots8 and6/10. Real geometric and animation-release callees execute."""
import sys,json,hashlib,math
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
CONTACT=0x416f60;STOP_AURA=0x416fc0;GEO=0x4d44e0;RELEASE=0x4cb3d0;TABLE=0x5a8af0
BASE=DATA+0x2000;OBJ=BASE+0x30;POINT=BASE+0x1e0;POOL=BASE+0x600;SIZE=0x4500
def f(x):return single(fbits(x))
def write(buf,p,v):put(buf,p-BASE,v)
def read(buf,p):return get(buf,p-BASE)
def floatwrite(buf,p,v):write(buf,p,fbits(v))
def image_table(c,q):
 t=c.addr[TABLE];meta=q['native_entries'][hex(CONTACT)];expect=meta['retail_type']if c.mode=='R'else meta['linked_type']
 check(ni.rtti(c.img,t)==expect,'actual aura class RTTI')
 for s,h in ((8,CONTACT),(6,STOP_AURA)):
  check(t+4*s in c.img.reloc and c.img.ptr(t+4*s)==c.addr[h],'actual three native virtual entries including alias stop')
def contact_case(seed,j):
 rng=keyed(seed,'independent aura geometry/'+str(j));mem=bytearray(rng.randbytes(SIZE));mode=j%8;phase=(j//8)%8
 x=f(rng.randint(-64,64));y=f(rng.randint(-64,64));width=f(8+2*(phase%4));height=f(6+2*(phase//4));r=f(1+((j//64)%3))
 ang=f(0 if phase%2==0 else [0.25,-0.7,1.3,-2.1][phase//2])
 hx=width/2;hy=height/2
 u,v=[(0,0),(hx+4*r,0),(0,hy+3*r),(hx*.4,hy*.4),(hx+r*.7,hy+r*.25),(hx+r*3,hy+r*3),(0,hy-r*.25),(hx+r*.9,0)][mode]
 if phase%4==2:u=-u
 if phase%4==3:v=-v
 # Desired center distance in rectangle coordinates transformed to world. All decisions have nonzero margins.
 dx=f(u*math.cos(ang)-v*math.sin(ang));dy=f(u*math.sin(ang)+v*math.cos(ang));ax=f(x+dx);ay=f(y+dy)
 floatwrite(mem,POINT,x);floatwrite(mem,POINT+4,y);floatwrite(mem,OBJ+0x18,ax);floatwrite(mem,OBJ+0x1c,ay);floatwrite(mem,OBJ+0x9c,r)
 expected=int(mode in (0,3,4,6,7))
 args=(POINT,fbits(ang),fbits(height),fbits(width))
 geometry=(fbits(x),fbits(y),fbits(width),fbits(height),fbits(ang),fbits(ax),fbits(ay),fbits(r))
 return bytes(mem),expected,args,geometry,str((mode,phase))
def slot(i):return POOL+0x754+i*0x64c
def stop_case(seed,j):
 rng=keyed(seed,'independent aura picture retirement/'+str(j));mem=bytearray(rng.randbytes(SIZE));mode=j%6;children=(j//6)%3;id0=(rng.randrange(1,60000)<<16)|1
 for o in (0x714,0x71c,0x734,0x73c):write(mem,POOL+o,0)
 for k in range(1,4):
  write(mem,slot(k)+0x540,0);write(mem,slot(k)+0x578,0x20+k)
 if mode==5:id0|=0xffff
 write(mem,OBJ+0x60,0 if mode==0 else id0)
 write(mem,slot(1)+0x4d8,id0^0x10000 if mode==2 else id0);mem[slot(1)+0x644-BASE]=int(mode in (2,3,4,5))
 if mode==5:
  l=BASE+0x4400;write(mem,l,slot(1));write(mem,l+4,0);write(mem,POOL+(0x714,0x71c,0x73c)[j//18%3],l)
 for k in range(children):
  l=BASE+0x4220+k*16;write(mem,slot(1+k)+0x540,l);write(mem,l,slot(k+2));write(mem,l+4,0)
 expected=bytearray(mem);write(expected,OBJ+0x60,0)
 if mode in (3,4,5):
  for k in range(1,children+2):write(expected,slot(k)+0x578,1)
 return bytes(mem),bytes(expected),str((mode,children)),mode
def run(seed,ncontact,nclose,slot10=False):
 q,cs=start();observations={};fail={}
 constructor={}
 for m,c in cs.items():
  image_table(c,q)
  t=c.addr[TABLE];alias=c.img.ptr(t+40);check(t+40 in c.img.reloc,'actual slot10 relocation')
  if m=='R':check(alias==c.addr[STOP_AURA],'actual original two slots same routine')
  else:
   check(alias==c.img.symbols['?clear_picture@AuraInf@@UAEHXZ'] and c.img.procs[alias]==[('AuraInf::clear_picture',11)] and min(y-alias for y in c.img.starts if y>alias)==16,'actual distinct complete native slot10 copy')
   raw=bytearray(c.img.read(alias,16));check(alias+8+int.from_bytes(raw[4:8],'little',signed=True)==c.addr[RELEASE],'actual alias reference');raw[4:8]=cs['R'].img.read(STOP_AURA+4,4);check(bytes(raw)==cs['R'].img.read(STOP_AURA,16),'actual alias entire mapped 16 bytes')
   a=DATA+0x1000;c.addr[0x7ffe0010]=c.img.symbols['_place_reimu_aura'];c.write(a,bytes([0x5e])*0xa0);rv=c.call(0x7ffe0010,args=(a,1),pop=0,limit=15000)
   check(rv==a and get(c.read(a,4))==t and get(c.read(a+0x64,4))==1 and get(c.read(a+0x60,4))==0,'actual constructed object, true linked RTTI and selected side')
   constructor[m]=dict(type='.?AVAuraReimuInf@@',actual_calls=c.calls,side=1);c.calls=0
  if slot10:c.addr[STOP_AURA]=alias
  c.v.hook_del(c.hook)
  gp=c.addr[0x5d19bc];c.v.mem_protect(gp&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(gp,word(POOL))
 for h,n,body in [(CONTACT,ncontact,89),(STOP_AURA,nclose,11)]:
  if not n:continue
  paths=Counter();digs={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};hooks={};evs={};counts={m:Counter()for m in cs}
  for m,c in cs.items():
   c.ev=[];c.wr=[]
   def cover(v,a,k,ctx):covers[ctx].update(range(a-cs[ctx].addr[h],a-cs[ctx].addr[h]+k))
   hooks[m]=[c.v.hook_add(UC_HOOK_CODE,cover,m,begin=c.addr[h],end=c.addr[h]+body-1)]
   def service(v,a,k,c0):
    if h==CONTACT:
     sp=v.reg_read(SP);c0.ev.append(tuple(v.reg_read(X0+i)&MASK for i in range(4))+struct.unpack('<4I',c0.read(sp+4,16)))
    else:c0.ev.append(v.reg_read(CX))
   helper=GEO if h==CONTACT else RELEASE;hooks[m].append(c.v.hook_add(UC_HOOK_CODE,service,c,begin=c.addr[helper],end=c.addr[helper]))
   def write_hook(v,k,a,s,i,c0):
    if STACK-65536<=a and a+s<=STACK:return
    check(BASE<=a and a+s<=BASE+SIZE,'unexpected memory write');c0.wr.append((a-BASE,s,i&((1<<(8*s))-1)))
   hooks[m].append(c.v.hook_add(UC_HOOK_MEM_WRITE,write_hook,c))
  for j in range(n):
   if h==CONTACT:
    data,truth,args,geo,path=contact_case(seed,j);expect=data;expected_events=[geo]
   else:
    data,expect,path,mode=stop_case(seed,j);truth=0;args=();expected_events=[OBJ+0x60]
   paths[path]+=1
   for m,c in cs.items():
    t=c.addr[TABLE];painted=paint(data,OBJ-BASE,t);c.write(BASE,painted);c.wr.clear();c.ev.clear()
    s=8 if h==CONTACT else (10 if slot10 else 6)
    check(get(c.read(OBJ,4))==t and c.img.ptr(t+s*4)==c.addr[h],'actual selected virtual slot')
    rv=c.call(h,ecx=OBJ,args=args,clobber=j,limit=100000)
    actual=paint(c.read(BASE,SIZE),OBJ-BASE,TABLE);target=paint(expect,OBJ-BASE,TABLE)
    check(rv==truth and c.ev==expected_events and actual==target and (h!=CONTACT or not c.wr),'actual complete geometry or release outcome '+repr((m,hex(h),j,rv,truth,c.ev,expected_events,mismatch(target,actual))))
    behavior=(actual,rv,tuple(c.ev),tuple(c.wr));digs[m].update(actual+word(rv)+repr(c.ev).encode()+repr(c.wr).encode());writes[m].update(repr(c.wr).encode());counts[m]['helper']+=len(c.ev);counts[m]['hit']+=rv if h==CONTACT else 0
    if m=='R':ref=behavior
    elif ref!=behavior:fail.setdefault(hex(h),[]).append((m,j))
  for m,c in cs.items():
   for e in hooks[m]:c.v.hook_del(e)
  b={m:dict(covered=len(v),body=body,offsets=sorted(v))for m,v in covers.items()};check(all(x['offsets']==list(range(body))for x in b.values()),'actual full procedure code coverage')
  d={m:v.hexdigest()for m,v in digs.items()};w={m:v.hexdigest()for m,v in writes.items()}
  observations[hex(h)]=dict(cases=n,failures=len(fail.get(hex(h),[])),same_observed_blocks=True,hashes=d,expected=d['R'],blocks=b,models=[],writes=w,paths=dict(paths),counts=counts)
 return dict(summary=dict(roots=len(observations),cases=ncontact+nclose,invocations=sum(c.calls for c in cs.values()),failures=sum(len(v)for v in fail.values())),observations=observations,differences=fail,constructor=constructor)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
