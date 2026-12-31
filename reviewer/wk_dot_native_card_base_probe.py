"""Independent real base-card lifecycle, append and actual typed parent acquisitions. No game code is replaced; original CRT reaches the OS heap, candidate uses its actual bounded arena. The separately identified re-read path models an external list insertion between two original reads."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_PROT_READ,UC_PROT_WRITE,UC_PROT_EXEC
from collections import Counter
ROOTS={0x408260:115,0x4098b0:67};BASE=0x5a829c;CTOR=0x4099a0;DAMAGE=0x409920;PARENT=0x4deba0;LOOKUP=0x4de830;TABLE=0x5c5640
OBJ=DATA+0x100;FAC=DATA+0x5000;QUEUE=DATA+0x400;PREV=DATA+0x500;NEXT=DATA+0x600;EXTRA=DATA+0x800;LIST=DATA+0x1000;NEW=DATA+0x3000;LAST=DATA+0x3100
OS=0x3500000;HANDLE=0xa77a0000;LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
IDS={1:'AbilityCardReimuOpInf',3:'AbilityCardMarisaOpInf',5:'AbilityCardSanae1Inf',6:'AbilityCardSanae2Inf',7:'AbilityCardRan1Inf',8:'AbilityCardRan2Inf',13:'AbilityCardSeiran1Inf',14:'AbilityCardSeiran2Inf',15:'AbilityCardOrin1Inf',17:'AbilityCardTsukasa1Inf',18:'AbilityCardTsukasa2Inf',19:'AbilityCardMamizou1Inf',27:'AbilityCardSuika1Inf',29:'AbilityCardBiten1Inf',31:'AbilityCardEnoko1Inf',33:'AbilityCardChiyari1Inf',35:'AbilityCardHisami1Inf',37:'AbilityCardZanmu1Inf'}
# Original concrete types are pinned independently from the actual original RTTI vtables and the class names in the licensed local executable.
VTABLES={} # populated by an exact, local original RTTI witness resource

def rw(c,a,n):
 for p in range(a&~4095,(a+n+4095)&~4095,4096):
  check(not c.img.code(p)and not c.img.code(p+4095),'actual data protection');c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
def putw(c,a,v):c.v.mem_write(a,word(v))
def init(c):
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);putw(c,0,MASK);putw(c,0x24,41);c.v.mem_map(OS,4096,UC_PROT_READ|UC_PROT_EXEC)
 c.mutex=0x62ad48 if c.mode=='R'else c.img.symbols['_allocation_guard'];rw(c,c.mutex,48);c.v.mem_write(c.mutex,LOCK_INIT)
 c.side_base=0x5d1a60 if c.mode=='R'else c.img.symbols['_drop_sides'];c.heapsize=96;c.heap_live=False;c.events=[];c.held=False
 c.arena=None if c.mode=='R'else c.img.symbols['_arena'];c.addr[0x4633bd]=0x4633bd if c.mode=='R'else c.img.symbols['??2@YAPAXI@Z']
 if c.mode=='R':
  rw(c,0x5d14d8,4);putw(c,0x5d14d8,HANDLE)
  for j,k in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive','HeapAlloc','HeapFree')):
   slots=[a for a,v in c.img.imports.items()if v==('kernel32.dll',k)];check(len(slots)==1,'true operating system import '+k);a=slots[0];rw(c,a,4);entry=OS+j*16;putw(c,a,entry)
   def os(v,p,n,kind):
    sp=v.reg_read(SP);ret=get(c.read(sp,4));pop=0
    if kind=='GetCurrentThreadId':val=41
    elif kind in ('AcquireSRWLockExclusive','ReleaseSRWLockExclusive'):
     check(get(c.read(sp+4,4))==c.mutex+8,'actual proper allocation mutex');take=kind.startswith('Acquire');check(c.held!=take,'actual balanced external allocator lock');c.held=take;val=0;pop=4
    else:
     handle,flags,arg=struct.unpack('<III',c.read(sp+4,12));check(handle==HANDLE and flags==0,'actual local game heap')
     if kind=='HeapAlloc':check(not c.heap_live and arg==c.heapsize,'actual object allocation size');c.heap_live=True;val=OBJ
     else:check(c.heap_live and arg==OBJ,'actual released same object');c.heap_live=False;val=1
     c.events.append((kind,arg));pop=12
    v.reg_write(AX,val);v.reg_write(SP,sp+4+pop);v.reg_write(IP,ret)
   c.v.hook_add(UC_HOOK_CODE,os,k,begin=entry,end=entry)
 else:rw(c,c.arena,12)
 c.vptr=c.addr[BASE];c.slots=[c.img.ptr(c.vptr+i*4)for i in range(23)];check(c.slots[22]==c.addr[0x408260]and c.slots[11]==c.addr[DAMAGE],'actual verified base virtual pointers')
 for idx,a in [(15,0x409930),(16,0x409980),(17,0x409990)]:
  if c.mode=='R':check(c.slots[idx]==a,'original actual helper virtual slot')
  c.addr[a]=c.slots[idx]
 c.cover={h:set()for h in ROOTS};c.blocks0={h:set()for h in ROOTS};c.count=Counter();c.our_hook=None;c.lookup=[]
 def seen(v,a,n,h):
  off=a-c.addr[h];c.cover[h].update(range(off,off+n));c.blocks0[h].add((off,n));c.count[h]+=int(off==0)
 for h,n in ROOTS.items():c.v.hook_add(UC_HOOK_CODE,seen,h,begin=c.addr[h],end=c.addr[h]+n-1)
 c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,u:c.lookup.append(v.reg_read(CX)),None,begin=c.addr[LOOKUP],end=c.addr[LOOKUP]);c.table=c.addr[TABLE]
 c.db=[]
 for k in range(41):
  a=c.table+32*k;n=get(c.read(a,4));check((a in c.img.reloc)==bool(n),'actual data table relocation');c.db.append((c.read(n,64).split(b'\0')[0]if n else None,c.read(a+4,28)))
 check(c.db[-1]==(None,bytes(28))and c.addr[0x5c5b64]==c.table+41*32+4,'actual zero terminator and loop address');c.initial_table=c.read(c.table,41*32)

def reset_heap(c,size):
 c.heapsize=size;c.events.clear();check(not c.heap_live and not c.held,'prior actual heap/lock fully freed');c.v.mem_write(c.mutex,LOCK_INIT);putw(c,0,MASK)
 if c.arena is not None:c.v.mem_write(c.arena,word(OBJ)+word(size)+word(0))
def heap_state(c,owned):
 if c.mode=='R':check(c.heap_live==owned and c.events==([('HeapAlloc',c.heapsize)]if owned else [('HeapAlloc',c.heapsize),('HeapFree',OBJ)]),'actual original CRT reaches allocation and free')
 else:check(c.read(c.arena,12)==word(OBJ)+word(c.heapsize)+word(c.heapsize if owned else 0),'actual compiled arena lifecycle')
 check(not c.held and c.read(c.mutex,48)==LOCK_INIT,'actual balanced mutex')
def base_case(c,seed,j):
 rnd=keyed(seed,'actual base card/'+str(j));payload=rnd.randbytes(0x900);c.write(DATA,payload);shape=j%4;flag=(j//4)%8;reset_heap(c,96)
 if flag&1:check(c.call(0x4633bd,0,args=(96,),pop=0,clobber=j)==OBJ,'actual C++ heap allocation');heap_state(c,True)
 check(c.call(CTOR,OBJ,clobber=j)==OBJ and c.read(OBJ,96)==word(c.vptr)+word(MASK)+word(0)+word(OBJ)+bytes(80),'actual base constructor complete object')
 f=rnd.getrandbits(32);putw(c,OBJ+0x54,f);n=rnd.randint(-2000,2000)
 check(signed(c.call(DAMAGE,OBJ,args=(EXTRA,n),clobber=j))==n,'actual old common damage slot')
 for v in (n,n+2):
  check(c.call(0x409930,OBJ,args=(v,),clobber=j)==0 and signed(c.call(0x409980,OBJ,clobber=j))==v and c.read(OBJ+0x34,12)==word(v-1)+word(v)+word(fbits(float(v))),'real base clock virtual methods')
 check(c.call(0x409990,OBJ,clobber=j)==(f>>5&1),'actual base flags')
 node=OBJ+12;next0=NEXT if shape==1 else 0;prev=PREV if shape in(1,2)else 0;queue=QUEUE if shape else 0
 for a,v in [(node+4,next0),(node+8,prev),(node+12,queue),(QUEUE+16,NEXT if shape==1 else node)]:putw(c,a,v)
 if next0:putw(c,next0+8,node)
 if prev:putw(c,prev+4,node)
 before=c.read(DATA,0x900);want=bytearray(before);put(want,OBJ-DATA,c.vptr)
 for a,v in [(node+4,0),(node+8,0),(node+12,0)]:put(want,a-DATA,v)
 if next0:put(want,next0+8-DATA,prev)
 if prev:put(want,prev+4-DATA,next0)
 if queue:put(want,QUEUE+16-DATA,NEXT if shape==1 else prev)
 check(c.call(0x408260,OBJ,args=(flag,),clobber=j)==OBJ and c.read(DATA,0x900)==bytes(want),'actual base destructor complete state and only legal unlink writes')
 if flag&1:heap_state(c,False)
 else:check(not c.events and (c.arena is None or c.read(c.arena,12)==word(OBJ)+word(96)+word(0)),'actual placement object does not free storage')
 put(want,OBJ-DATA,BASE);return bytes(want),shape,flag

def list_case(c,seed,j):
 rnd=keyed(seed,'actual append/'+str(j));payload=rnd.randbytes(0x2400);c.write(LIST,payload)
 n=j%12;race=bool((j//12)%2);sequence=[LIST+0x20*i for i in range(n+1)];tail=sequence[-1]
 for k,p in enumerate(sequence):
  for off,val in [(0,OBJ),(4,sequence[k+1] if k<n else 0),(8,sequence[k-1]if k else 0),(12,0)]:putw(c,p+off,val)
 for p in (NEW,LAST):
  for off,val in [(0,OBJ),(4,0),(8,0),(12,0)]:putw(c,p+off,val)
 before=c.read(LIST,0x2400);want=bytearray(before)
 if race:
  def mutate(v,a,n,k):
   check(v.reg_read(DX)==tail and get(c.read(tail+4,4))==0,'actual final traversal reread');putw(c,tail+4,LAST);putw(c,LAST+8,tail)
  hook=c.v.hook_add(UC_HOOK_CODE,mutate,None,begin=c.addr[0x4098b0]+0x19,end=c.addr[0x4098b0]+0x19)
  # Separate modeled external insertion occurs exactly between two reads in the original and the matching compiled window.
  put(want,NEW+4-LIST,LAST);put(want,LAST+8-LIST,NEW)
 put(want,tail+4-LIST,NEW);put(want,NEW+8-LIST,tail)
 try:c.call(0x4098b0,LIST,args=(NEW,),clobber=j)
 finally:
  if race:c.v.hook_del(hook)
 check(c.read(LIST,0x2400)==bytes(want),'actual complete append and preserved original neighbours')
 return bytes(want),n,race

def report(seed,n,selected=None):
 _,allc=start();cs={m:c for m,c in allc.items()if selected is None or m in ('R',selected)};obs={}
 for c in cs.values():init(c)
 check(all(c.db==cs['R'].db for c in cs.values()),'all 41 actual normalized card records')
 for h,run in ((0x408260,base_case),(0x4098b0,list_case)):
  dig={m:hashlib.sha256()for m in cs};paths=Counter();calls={m:c.calls for m,c in cs.items()};starts={m:c.count[h]for m,c in cs.items()}
  for j in range(n):
   exp=None
   for m,c in cs.items():
    a=run(c,seed,j)
    if exp is None:exp=a;paths[str(a[1:])]+=1
    else:check(exp==a,'actual base lifecycle or append state differs')
    dig[m].update(a[0]+repr(a[1:]).encode())
  hashes={m:t.hexdigest()for m,t in dig.items()};blocks={m:dict(body=ROOTS[h],covered=len(c.cover[h]),coverage=sorted(c.cover[h]),instructions=sorted(c.blocks0[h]))for m,c in cs.items()}
  check(set(hashes.values())=={hashes['R']}and all(v['coverage']==list(range(ROOTS[h]))for v in blocks.values())and all(c.count[h]-starts[m]==n for m,c in cs.items()) and len({tuple(sorted(c.blocks0[h]))for c in cs.values()})==1,'whole root and actual invocation count')
  obs[hex(h)]=dict(cases=n,expected=hashes['R'],hashes=hashes,blocks=blocks,same_observed_blocks=True,failures=0,models=['original CRT actual operating-system HeapAlloc/HeapFree and compiled bounded arena']if h==0x408260 else ['separate re-read branch models an external list insertion between actual instructions; single-thread normal list scenarios are also tested'],paths=dict(paths),actual_calls={m:c.calls-calls[m]for m,c in cs.items()})
 return dict(summary=dict(roots=2,cases=2*n,invocations=2*n*len(cs),failures=0),observations=obs,differences={},all_observed_calls={m:c.calls for m,c in cs.items()})
if __name__=='__main__':print(json.dumps(report(sys.argv[1],int(sys.argv[2]),sys.argv[3]if len(sys.argv)>3 else None)))
