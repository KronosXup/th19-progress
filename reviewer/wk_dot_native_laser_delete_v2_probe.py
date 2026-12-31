"""Original LaserDataInf real native deleting destructor with actual base body and storage return boundary."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity as ni
inspect_module.mapped=ni.mapped;bare.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x416230;BODY=38;TABLE=0x5a88ec;NATIVE_BASE=0x416260;SIZED=0x46338c;FREE=0x4633ed;GUARD=0x62ad48
OBJ=DATA+0x10000;STORAGE=DATA+0x20000;API=0x3500000
def wr(c,a,z):c.v.mem_write(a,word(z))
def rd(c,a):return get(c.read(a,4))
def writable(c,a,n):
 for pg in range(a&~4095,(a+n+4095)&~4095,4096):
  check(not c.img.code(pg)and not c.img.code(pg+4095),'actual data page');c.v.mem_protect(pg,4096,UC_PROT_READ|UC_PROT_WRITE)
def slot(c):
 t=c.addr[TABLE];check(ni.rtti(c.img,t)=='.?AVLaserDataInf@@'and t+136 in c.img.reloc and c.img.ptr(t+136)==c.addr[ROOT],'actual direct LaserDataInf slot34')
 return t
def init(c):
 c.t=slot(c);c.g=c.addr[GUARD];writable(c,c.g,48)
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK);wr(c,0x24,41)
 c.v.mem_map(API,4096,UC_PROT_READ|UC_PROT_EXEC);c.history=[];c.os=[];c.count=Counter();c.cover=set();c.held=False
 c.v.mem_write(c.g,word(0x101)+bytes(36)+word(-1)+word(0))
 def ret(pop=0,result=0):
  sp=c.v.reg_read(SP);dst=rd(c,sp);c.v.reg_write(AX,result);c.v.reg_write(SP,sp+4+pop);c.v.reg_write(IP,dst)
 def hook(v,a,n,k):
  sp=v.reg_read(SP);arg=rd(c,sp+4)
  if k=='root':
   c.history.append(('slot',v.reg_read(CX),arg));c.count['slot']+=1
  elif k=='base':
   c.count['base']+=1
  elif k=='sized':
   check(rd(c,c.g+44)==0 and rd(c,sp+8)==0x888,'actual sized object delete after guard release');c.history.append(('sized',arg,0x888));c.count['sized']+=1;ret()
  elif k=='free':
   check(rd(c,c.g+44)==1,'actual storage returned under lock');c.history.append(('free',arg));c.count['free']+=1;ret()
  elif k=='thread':c.os.append(('thread',));ret(result=41)
  elif k in ('lock','unlock'):
   check(arg==c.g+8 and c.held==(k=='unlock'),'actual original SRW guard state');c.held=k=='lock';c.os.append((k,));ret(pop=4)
  else:raise ValueError(k)
 def bind(a,k):c.v.hook_add(UC_HOOK_CODE,hook,k,begin=a,end=a)
 root=c.addr[ROOT];bind(root,'root');bind(c.addr[NATIVE_BASE],'base');bind(c.addr[SIZED],'sized');bind(c.addr[FREE],'free')
 if c.mode!='R':
  p=c.img.symbols['_release_actor_record']
  if p!=c.addr[FREE]:bind(p,'free')
 else:
  for j,k in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
   ss=[a for a,v in c.img.imports.items()if v==('kernel32.dll',k)];check(len(ss)==1,'actual original OS lock import');writable(c,ss[0],4);ptr=API+16*j;wr(c,ss[0],ptr);bind(ptr,('thread','lock','unlock')[j])
 def coverage(v,a,n,_):c.cover.update(range(a-root,a-root+n))
 c.v.hook_add(UC_HOOK_CODE,coverage,None,begin=root,end=root+BODY-1)
def reset_guard(c):
 check(not c.held and rd(c,c.g+44)==0,'actual previous underlying lock balanced')
 c.v.mem_write(c.g,word(0x101)+bytes(36)+word(-1)+word(0));c.history.clear();c.os.clear()
def normalize(c,a,n):return paint(c.read(a,n),0,TABLE)
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};ev={m:hashlib.sha256()for m in cs};paths=Counter();fail={}
 for c in cs.values():init(c)
 for j in range(n):
  rng=keyed(seed,'independent laser scalar deleting object/'+str(j));flag=j%8;storage=STORAGE+32*(j%11)if(j//8)%2 else 0;body=rng.randbytes(0x888);body=paint(body,0,TABLE)
  for off in (8,12,16,20):body=paint(body,off,0)
  body=paint(body,0x868,storage);expected=paint(body,0x868,0);guard0=rng.randbytes(16);guard1=rng.randbytes(16)
  for m,c in cs.items():
   reset_guard(c);c.write(OBJ-16,guard0+paint(body,0,c.t)+guard1)
   check(rd(c,OBJ)==c.t and c.img.ptr(c.t+136)==c.addr[ROOT],'actual object vtable deleting slot')
   trace=[]
   def store(v,k,addr,n,val,_):
    check(addr==OBJ+0x868 and n==4 and val==0 and rd(c,c.g+44)==0,'actual storage write after release')
    trace.append([addr-OBJ,n,val]);c.history.append(('storage-zero',OBJ));c.count['storage_clear']+=1
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,store,None,begin=OBJ+0x868,end=OBJ+0x86b)
   v=c.call(ROOT,ecx=OBJ,args=(flag,),clobber=j,limit=50000);c.v.hook_del(wh)
   check(trace==([[0x868,4,0]]if storage else[]),'actual original no storage write when already null')
   wanted=[('slot',OBJ,flag)]+([('free',storage),('storage-zero',OBJ)]if storage else[])+([('sized',OBJ,0x888)]if flag&1 else[])
   check(v==OBJ and rd(c,OBJ)==c.t and normalize(c,OBJ,0x888)==expected and c.history==wanted and not c.held and rd(c,c.g+44)==0 and rd(c,0)==MASK,'whole object, exact virtual destructor and guarded storage release')
   check(c.read(OBJ-16,16)==guard0 and c.read(OBJ+0x888,16)==guard1,'adjacent allocation sentinels')
   sample=normalize(c,OBJ,0x888)+word(v);dig[m].update(sample);ev[m].update(repr(c.history).encode())
   if m=='R':ref=(sample,list(c.history));paths[str((flag,bool(storage)))]+=1
   elif ref!=(sample,c.history):fail.setdefault(hex(ROOT),[]).append((m,j))
 check(all(c.calls==n for c in cs.values()),'one actual root per case in each image')
 blocks={m:dict(body=BODY,covered=len(c.cover),offsets=sorted(c.cover))for m,c in cs.items()};check(all(x['covered']==BODY and x['offsets']==list(range(BODY))for x in blocks.values()),'actual whole native root body reached')
 hashes={m:d.hexdigest()for m,d in dig.items()};writes={m:d.hexdigest()for m,d in ev.items()};check(len(set(writes.values()))==1,'actual identical call/free event order')
 nf=sum(len(v)for v in fail.values())
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=nf),observations={hex(ROOT):dict(cases=n,failures=nf,same_observed_blocks=True,hashes=hashes,expected=hashes['R'],blocks=blocks,models=['Actual original Windows thread/SRW operations, guarded storage free and sized final delete observed at allocator boundaries. Both game destructor bodies execute; exact actual storage null write/no-write and order observed.'],writes=writes,paths=dict(paths))},differences=fail,actual_counts={m:dict(c.count)for m,c in cs.items()})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
