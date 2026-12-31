"""Independent actual original reward task registration, terminal OS heap/thread/SRW only.
The actual scheduler and three callback bodies execute normally; a true empty render path avoids device output."""
import sys,json,struct,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x5217f0;POOL=0x3600100;PLEN=0xff908;HEAP=0x3800000;MAN=0x3801000;POST=0x3803000;ANIM=0x3805000;PAUSE=0x3807000;OS=0x3500000
SIDE=0x5d1a60;CHAIN=0x5d1a24;ANIM_G=0x5d19bc;PAUSE_G=0x5d1a54;C_LOCK=0x62ad18;A_LOCK=0x62ad48
MAKE=0x4d5a60;ADD_D=0x4d5bb0;ADD_U=0x4d5c70;RESET=0x413510
CALLBACKS=(0x520b30,0x520b00,0x520ad0);PRIORITY=(38,35,19)
LOCK=word(2)+bytes(36)+word(-1)+word(0)
def wr(c,a,x):c.v.mem_write(a,word(x))
def rd(c,a):return get(c.read(a,4))
def rw(c,a,n):
 for p in range(a&~4095,(a+n+4095)&~4095,4096):
  check(not c.img.code(p)and not c.img.code(p+4095),'actual original/candidate global data')
  c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
def initialize(c):
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK);wr(c,0x24,7)
 c.v.mem_map(POOL&~4095,0x102000,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_map(HEAP,0x10000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map(OS,4096,UC_PROT_READ|UC_PROT_EXEC)
 c.alloc=[];c.os_events=[];c.locked=set()
 for a,n in ((SIDE,120),(CHAIN,4),(ANIM_G,4),(PAUSE_G,4),(C_LOCK,48),(A_LOCK,48)):rw(c,c.addr[a],n)
 if c.mode=='R':
  rw(c,0x5d14d8,4);wr(c,0x5d14d8,0x123456)
  for j,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','HeapAlloc')):
   slots=[a for a,v in c.img.imports.items()if v==('kernel32.dll',name)];check(len(slots)==1,'actual original OS import '+name);loc=slots[0];rw(c,loc,4);entry=OS+j*16;wr(c,loc,entry)
   def os(v,p,n,k):
    sp=v.reg_read(SP);ret=rd(c,sp);pop=0
    if k=='GetCurrentThreadId':v.reg_write(AX,7);c.os_events.append((k,))
    elif k in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive'):
     a=rd(c,sp+4);check(a in (C_LOCK+8,A_LOCK+8),'actual scheduler/allocation native lock')
     acquire=k.startswith('Acquire');check((a not in c.locked)==acquire,'actual balanced OS lock');
     if acquire:c.locked.add(a)
     else:c.locked.remove(a)
     c.os_events.append((k,a));pop=4
    else:
     args=struct.unpack('<III',c.read(sp+4,12));check(args==(0x123456,0,40)and len(c.alloc)<3,'actual original task allocation exactly40')
     addr=HEAP+48*len(c.alloc);c.alloc.append(addr);c.os_events.append((k,40,addr));v.reg_write(AX,addr);pop=12
    v.reg_write(SP,sp+4+pop);v.reg_write(IP,ret)
   c.v.hook_add(UC_HOOK_CODE,os,name,begin=entry,end=entry)
 else:
  c.series=c.img.symbols['_series_arena'];rw(c,c.series,12)
 c.trace=None;c.root_writes=None;c.cover=set();c.nested=Counter()
 root=c.addr[ROOT]
 def root_hit(v,a,n,u):c.cover.update(range(a-root,a-root+n));c.nested[ROOT]+=int(a==root)
 c.v.hook_add(UC_HOOK_CODE,root_hit,None,begin=root,end=root+147)
 def writes(v,k,a,n,val,u):
  if c.root_writes is None or not root<=v.reg_read(IP)<root+148:return
  val&=(1<<(8*n))-1
  if POOL<=a<POOL+PLEN:
   role='pool';off=a-POOL
   if off==0xff904:val=SIDE+(val-c.addr[SIDE])
  elif HEAP<=a<HEAP+144:role='task';off=a-HEAP
  elif c.addr[SIDE]<=a<c.addr[SIDE]+120:role='side';off=a-c.addr[SIDE]
  else:raise ValueError('unknown root output')
  c.root_writes.append((role,off,n,val))
 for a,n in ((POOL+8,16),(POOL+0xff900,8),(HEAP,144),(c.addr[SIDE],120)):
  c.v.hook_add(UC_HOOK_MEM_WRITE,writes,None,begin=a,end=a+n-1)
 def enter(v,pc,n,k):
  if c.trace is None:return
  sp=v.reg_read(SP);c.nested[k]+=1
  if k==MAKE:
   x=rd(c,sp+4);names=[h for h in CALLBACKS if c.addr[h]==x];check(len(names)==1,'actual registered callback address');c.trace.append((k,names[0]))
  elif k in (ADD_D,ADD_U):c.trace.append((k,rd(c,sp+4),rd(c,sp+8)))
  elif k==RESET:c.trace.append((k,v.reg_read(CX)))
  else:c.trace.append((k,rd(c,sp+4)))
 for k in (MAKE,ADD_D,ADD_U,RESET,*CALLBACKS):
  loc=c.addr[k];c.v.hook_add(UC_HOOK_CODE,enter,k,begin=loc,end=loc)
def chain(c,head,ls,start):
 prev=head;out=[]
 for k,pri in enumerate(ls):
  a=POST+48*(start+k);wr(c,a,pri);wr(c,a+20,a);wr(c,a+28,prev);wr(c,prev+4,a+20);prev=a+20;out.append((pri,a))
 return out
def values(c,head):
 p=rd(c,head+4);prev=head;out=[]
 while p:
  check(len(out)<16 and rd(c,p+8)==prev,'actual linked previous pointer');task=rd(c,p);out.append((rd(c,task),task));prev=p;p=rd(c,p+4)
 return out
def expected_write(side):
 out=[('side',side*60+12,4,POOL),('pool',0xff900,4,side),('pool',0xff904,4,SIDE+60*side)]
 for j,o in enumerate((8,12,20)):out.extend([('task',j*48+4,4,1),('task',j*48+36,4,POOL),('pool',o,4,HEAP+48*j)])
 return out
def trial(c,seed,j,callbacks):
 rng=keyed(seed,'independent original reward scheduler/'+str(j));side=j&1;preset=(j//2)%6;flags=(0,1,4,0x800)[(j//12)%4]
 # Independent ordered examples, including repeated equal priority at both queues.
 uls=([],[38],[1,18,38],[40,55],[2,38,38,50],[1,20,66])[preset]
 dls=([],[19],[19,35],[40,55],[19,19,35,35],[1,19,35,38])[preset]
 patt=rng.randrange(1,252);guard0=rng.randbytes(16);guard1=rng.randbytes(16)
 c.v.mem_write(POOL-16,guard0+bytes([patt])*PLEN+guard1);c.v.mem_write(MAN,bytes(0x120));c.v.mem_write(HEAP,bytes([0x97])*0x100);c.v.mem_write(POST,bytes(1024));c.v.mem_write(ANIM,bytes(0xef0));c.v.mem_write(PAUSE,bytes(0x144))
 c.v.mem_write(c.addr[C_LOCK],LOCK);c.v.mem_write(c.addr[A_LOCK],LOCK);c.v.mem_write(c.addr[SIDE],bytes(120));wr(c,c.addr[CHAIN],MAN);wr(c,c.addr[ANIM_G],ANIM);wr(c,c.addr[PAUSE_G],PAUSE);wr(c,PAUSE+0x140,flags);wr(c,0,MASK)
 c.alloc.clear();c.os_events.clear();check(not c.locked,'previous real OS locks released')
 if c.mode!='R':c.v.mem_write(c.series,word(HEAP)+word(144)+word(0))
 ul=chain(c,MAN+0x14,uls,0);dl=chain(c,MAN+0x3c,dls,8)
 c.trace=[];c.root_writes=[]
 check(c.call(ROOT,ecx=POOL,args=(side,),clobber=j,limit=8000000)==0,'actual scheduler root returns zero')
 trace0=[(MAKE,CALLBACKS[0]),(ADD_U,HEAP,38),(MAKE,CALLBACKS[1]),(ADD_D,HEAP+48,35),(MAKE,CALLBACKS[2]),(ADD_D,HEAP+96,19),(RESET,POOL)]
 check(c.trace==trace0 and c.root_writes==expected_write(side),'actual registration call/write order '+repr((c.mode,c.trace,c.root_writes)))
 check(rd(c,c.addr[SIDE]+60*side+12)==POOL and rd(c,POOL+0xff900)==side and rd(c,POOL+0xff904)==c.addr[SIDE]+60*side,'actual side and pool')
 check(values(c,MAN+0x14)==sorted([(38,HEAP)]+ul,key=lambda x:x[0])and values(c,MAN+0x3c)==sorted([(19,HEAP+96),(35,HEAP+48)]+dl,key=lambda x:x[0]),'actual sorted before equal')
 check([rd(c,POOL+k)for k in (8,12,20)]==[HEAP,HEAP+48,HEAP+96],'actual published task handles')
 check(rd(c,POOL+0xff884)==POOL+24 and rd(c,POOL+0xff8ac)==POOL+24+16*0xcf0,'actual original two free item lists')
 allocated=0
 if c.mode=='R':
  check(c.alloc==[HEAP,HEAP+48,HEAP+96]and not c.locked,'three original actual OS allocations and released locks');allocated=len(c.alloc)
 else:
  check(c.read(c.series,12)==word(HEAP+144)+word(0)+word(144),'three actual compiled bounded arena allocations');allocated=3
 tasks=bytearray(c.read(HEAP,144))
 for j0,k in enumerate(CALLBACKS):
  a=HEAP+48*j0;check(rd(c,a+8)==c.addr[k]and rd(c,a+4)==1 and rd(c,a+36)==POOL,'actual published callback/owner/flags');put(tasks,48*j0+8,k)
 if callbacks:
  for j0,k in enumerate(CALLBACKS):
   if j0:wr(c,ANIM+0x70c,side+(5 if j0==1 else 3)) # actual skip-drawing views; engine and state still run.
   check(rd(c,HEAP+48*j0+8)==c.addr[k]and c.call(k,args=(POOL,),pop=0,clobber=j+j0,limit=8000000)==1,'actual published callback returns one')
  check(c.trace==trace0+[(k,POOL)for k in CALLBACKS],'actual native execution of published callbacks')
 pool=bytearray(c.read(POOL,PLEN));put(pool,0xff904,SIDE+60*side)
 check(c.read(POOL-16,16)==guard0 and c.read(POOL+PLEN,16)==guard1 and rd(c,0)==MASK,'actual adjacent sentinels and exception state')
 check(not c.locked and c.read(c.addr[C_LOCK]+40,8)==word(-1)+word(0)and c.read(c.addr[A_LOCK]+40,8)==word(-1)+word(0),'actual original/compiled lock release')
 result=bytes(pool)+bytes(tasks)+c.read(MAN,0x58)+c.read(POST,18*48)+c.read(c.addr[SIDE],120)+c.read(ANIM,0xef0)+c.read(c.addr[C_LOCK]+40,8)+c.read(c.addr[A_LOCK]+40,8)+repr(c.trace).encode()+repr(c.root_writes).encode()
 record0=(side,preset,flags);events=list(c.os_events);c.trace=None;c.root_writes=None
 return result,record0,allocated,events
def run(seed,n,callbacks=False):
 plan,cs=start();dig={m:hashlib.sha256()for m in cs};cases=Counter();counts={m:Counter()for m in cs};osevents=Counter();first={}
 for c in cs.values():initialize(c)
 for j in range(n):
  for m,c in cs.items():
   v,case,a,events=trial(c,seed,j,callbacks);dig[m].update(v);counts[m]['allocated']+=a
   if m=='R':expect=v;cases[str(case)]+=1;osevents.update(x[0]for x in events)
   elif expect!=v:first.setdefault(m,dict(j=j,first=mismatch(expect,v)))
 hs={m:x.hexdigest()for m,x in dig.items()};blocks={m:dict(body=148,covered=len(c.cover),offsets=sorted(c.cover))for m,c in cs.items()}
 check(not first and len(set(hs.values()))==1 and all(x==blocks['R']and x['covered']==148 for x in blocks.values()),'actual original full scope and code coverage '+repr(first))
 actual={m:dict(c.nested)for m,c in cs.items()};check(len({repr(sorted(x.items()))for x in actual.values()})==1,'actual call counts')
 summary=dict(roots=1,cases=n,invocations=3*n*(4 if callbacks else 1),failures=0)
 details=dict(hashes=hs,actual=actual,allocations={m:v['allocated']for m,v in counts.items()},os_events=dict(osevents),cases=dict(cases),body_coverage=blocks,actual_calls={m:c.calls for m,c in cs.items()},scope='Both sides, six independently seeded populated/equal-priority insertion states, complete1MiB pool incl316 slot reset, real callback addresses, actual terminal original OS heap/thread/SRW versus compiled bounded arena; empty device state only.')
 if callbacks:return dict(summary=summary,differences={},details=details)
 return dict(summary=summary,observations={hex(ROOT):dict(cases=n,expected=hs['R'],hashes=hs,blocks=blocks,same_observed_blocks=True,failures=0,models=[details['scope']],actual=actual,allocations=details['allocations'],os_events=details['os_events'],cases0=details['cases'],actual_calls=details['actual_calls'])},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),sys.argv[3]=='callbacks')))
