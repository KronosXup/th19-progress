import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
INPUT_SEED="independent-real-meter"
from unicorn import UC_HOOK_CODE
from collections import Counter
O=DATA+0x9000;CH=DATA+0x17000;M=DATA+0x40000;Q=0x417280;H=0x418bb0;G=0x5d19bc;P=0x4c50f0
def native(img,needle):
 return next(a for n,a in img.symbols.items()if needle in n)
class Run(Raw):
 def __init__(self,m):
  self.mode=m;im=self.img=Image(Path('/reference/original.exe'))if m=='R'else Image(Path('/artifacts/trial'+m),'battle',m)
  self.vt=0x5a8d10 if m=='R' else im.symbols['??_7EXRanExtraInf@@6B@']
  self.basevt=0x5a8b70 if m=='R' else im.symbols['??_7ExtraAttackBaseInf@@6B@']
  self.addr={n:n for n in (Q,H,P,G)}if m=='R'else {Q:native(im,'?support_417280@ExtraAttackCharaBaseInf'),H:im.ptr(self.vt+16),P:native(im,'?show@Manager'),G:im.symbols['_animation']}
  self.calls=0;v=self.v=Uc(UC_ARCH_X86,UC_MODE_32);v.mem_map(im.base,(len(im.data)+4095)&~4095,UC_PROT_READ);v.mem_write(im.base,im.data);v.mem_protect(im.code_start,(im.code_end-im.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
  v.mem_map(DATA,LIMIT,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(STACK-65536,65536,UC_PROT_READ|UC_PROT_WRITE);v.mem_protect(self.addr[G]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(self.addr[G],word(M));self.write(M,bytes(0x1a00))
  self.blocks=set();self.events=[];v.hook_add(UC_HOOK_BLOCK,self._block)
  def watch(v,pc,size,which):
   cx=v.reg_read(CX);ev=(which,cx)if which!='submit' else (which,cx,get(self.read(v.reg_read(SP)+4,4)));self.events.append(ev)
  for n,tag in ((Q,'parent'),(H,'member'),(P,'submit')):v.hook_add(UC_HOOK_CODE,watch,tag,begin=self.addr[n],end=self.addr[n])


FLAG=0x412180;DTOR=0x50e3e0;ROOT=0x50e150; CM=DATA+0x15000; PLAYER=DATA+0x48000; GAUGE=DATA+0x10000; PROF=DATA+0x35000; SLOT=DATA+0x20000
NAMES='Reimu Marisa Sanae Ran Aun Nazrin Seiran Orin Tsukasa Mamizou Yachie Saki Toutetsu Suika PL14 PL15 PL16 PL17 PL18'.split()
SIZES=[0xd4,0xd8,0xe8,0x100,0xdc,0xe4,0xe4,0x100,0x134,0x134,0x138,0xec,0x120,0xec,0xec,0xec,0xec,0xec,0x130]
TABLES=[0x5a8a18,0x5a8ba8,0x5a8cc0,0x5a8d7c,0x5a8de8,0x5a8ea4,0x5a8fb0,0x5a906c,0x5a9128,0x5a9208,0x5a92d0,0x5a938c,0x5a9448,0x5a9504,0x5a95c0,0x5a967c,0x5a9744,0x5a9800,0x5a98e0]
def go():
 truth={};out={}
 for mode in 'RAB':
  c=Run(mode);im=c.img;v=c.v;R=mode=='R';c.addr[ROOT]=ROOT if R else im.symbols['@create_role_meter@4']
  byname=lambda s:im.symbols[s];write=lambda a,b:v.mem_write(a,bytes(b));read=lambda a,n:bytes(v.mem_read(a,n))
  og=lambda a,n:a if R else byname(n)
  sides=og(0x5d1a60,'_drop_sides');sc=0x62b250 if R else byname('_score')+0x190;bonus=og(0x62ba80,'_award_multiplier');hub=og(0x5d1a24,'_chain_manager');lock=og(0x62ad18,'_chain_lock');catalog=og(0x5a0320,'_role_catalog')
  c.addr[FLAG]=FLAG if R else native(im,'?flag_tasks@ExtraAttackInf');c.addr[DTOR]=DTOR if R else native(im,'??1ExtraAttackInf');orig_vt=og(0x5a8558,'??_7ExtraAttackInf@@6B@');task_vt=og(0x5a7290,'??_7TaskInf@@6B@');mem_lock=og(0x62ad48,'_allocation_guard');delpc=og(0x4633ed,'??3@YAXPAX@Z');released=[]
  calls=[og(0x50de30,'_update_attack_meter'),og(0x50dda0,'_draw_attack_field'),og(0x50dd30,'?f_50dd30@ExtraAttackInf@@SAHPAV1@@Z')]
  v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);write(0,word(MASK));v.mem_map(0x10000,4096,UC_PROT_READ|UC_PROT_WRITE)
  for p in {x&~4095 for x in [sides,sides+119,sc,bonus,lock,lock+48,hub,mem_lock,mem_lock+48]}:v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
  write(hub,word(CM));write(lock,bytes(48));alloc=0x4d6b50 if R else native(im,'?do_allocate@debug_memory_resource');requests=[];locks=[];factory=[]
  def allocate(v,pc,n,x):
   sp=v.reg_read(SP);sz,al=get(read(sp+4,4)),get(read(sp+8,4));pos=len(requests);check(al==4 and pos<5,'allocation shape');requests.append(sz);v.reg_write(AX,GAUGE if not pos else SLOT+0x1000*(pos-1));v.reg_write(IP,get(read(sp,4)));v.reg_write(SP,sp+12)
  def mutex(v,pc,n,name):
   sp=v.reg_read(SP);lk=get(read(sp+4,4));check(lk in [lock,mem_lock],'actual job/memory lock');locks.append(name if lk==lock else name+'-memory');v.reg_write(AX,0);v.reg_write(IP,get(read(sp,4)));v.reg_write(SP,sp+4)
  def release(v,pc,n,x):
   sp=v.reg_read(SP);released.append(get(read(sp+4,4)));v.reg_write(IP,get(read(sp,4)));v.reg_write(SP,sp+4)
  v.hook_add(UC_HOOK_CODE,release,None,begin=delpc,end=delpc)
  v.hook_add(UC_HOOK_CODE,allocate,None,begin=alloc,end=alloc)
  for pc,t in [(og(0x46230c,'_enter'),'enter'),(og(0x46231d,'_leave'),'leave')]:v.hook_add(UC_HOOK_CODE,mutex,t,begin=pc,end=pc)
  for i in range(19):
   f=im.ptr(catalog+4*i)
   def trace(v,pc,n,i):factory.append(i)
   v.hook_add(UC_HOOK_CODE,trace,i,begin=f,end=f)
  stats=Counter();examples={};failures=[];digest=hashlib.sha256();covered=set();flags_digest=hashlib.sha256()
  for k,name in enumerate(NAMES):
   cls='EX'+name+'Inf';vt=TABLES[k] if R else byname('??_7'+cls+'@@6B@');col=im.ptr(vt-4);tree=im.ptr(col+16);arr=im.ptr(tree+12)
   ids=[im.read(im.ptr(im.ptr(arr+i*4))+8,64).split(b'\0')[0].decode() for i in range(im.ptr(tree+8))]
   check(ids==['.?AV'+cls+'@@','.?AVExtraAttackCharaBaseInf@@'],'RTTI chain '+name)
   for j in range(4):
    side=(k+j)%2;level=j;gmode=(0,1,2,3)[j];ba=(1,55,400,999)[j];K=keyed(INPUT_SEED+'|actual-19-owner-task-lifetime',str((k,j)))
    write(sides,bytes(120));write(sides+60*side+44,word(PROF));write(sides+60*side+4,word(PLAYER));profile=bytearray(K.randbytes(0xc4));put(profile,12,k);write(PROF,profile);write(CM,bytes(0x58));write(GAUGE,K.randbytes(0x1fc));write(sc,word(level)+word(gmode));write(bonus,word(ba));write(lock,bytes(48))
    for n in range(4):write(SLOT+n*0x1000,K.randbytes(0x200))
    released.clear();requests.clear();locks.clear();factory.clear();ret=c.call(ROOT,ecx=side,args=[],pop=0,clobber=j,limit=350000)
    check(requests==[508,40,40,40,SIZES[k]] and locks==['enter','leave']*3 and factory==[k] and ret==GAUGE,'three full task nodes+one true selected controller '+repr((mode,k,j,requests,locks,factory,ret)))
    caddr=SLOT+0x3000;owner=bytearray(read(caddr,SIZES[k]));check(get(owner)==vt and get(owner,0xd0)==sides+60*side,'canonical selected object')
    put(owner,0,0);put(owner,0xd0,side);gauge=bytearray(read(GAUGE,0x1fc));check(get(gauge,0x18)==caddr and get(gauge,0x1f8)==sides+side*60 and get(read(sides+side*60+56,4))==GAUGE,'live owner/meter link');put(gauge,0x1f8,side);check(get(gauge)==orig_vt and get(gauge,4)==2,"derived task identity and created state");put(gauge,0,0)
    tasks=[]
    for tix,(pr,off)in enumerate(zip([29,38,69],[8,12,20])):
     ta=SLOT+tix*0x1000;t=bytearray(read(ta,40));check(get(gauge,off)==ta and get(t)==pr and get(t,8)==calls[tix]and get(t,36)==GAUGE and get(t,4)&3==1,'actual priority / flag / callback');put(t,8,tix);tasks.append(bytes(t))
    hub_bytes=read(CM,0x58);check(get(hub_bytes,24)==SLOT+20 and get(hub_bytes,64)==SLOT+0x1000+20 and get(tasks[1],24)==SLOT+0x2000+20,'sorted actual two queues')
    state=(bytes(owner),bytes(gauge),*tasks,hub_bytes,read(PROF,0xc4));dig=hashlib.sha256(b''.join(state)).digest();key=(k,j)
    check(im.ptr(orig_vt+4)==c.addr[FLAG] and orig_vt+4 in im.reloc,'actual true virtual pause slot')
    c.blocks.clear();prior_flags=[get(read(SLOT+i*4096+4,4))for i in range(3)]
    c.call(FLAG,ecx=GAUGE,args=[],clobber=j);pc=c.addr[FLAG]
    covered.update(x-pc for a0,n0 in c.blocks for x in range(a0,a0+n0)if pc<=x<pc+22)
    new_flags=[get(read(SLOT+i*4096+4,4))for i in range(3)]
    check(new_flags==[x|2 for x in prior_flags],'actual slot sets only pause bit')
    flags_digest.update(repr((prior_flags,new_flags)).encode())
    check(all(get(read(SLOT+i*4096+4,4))&3==3 for i in range(3)),'all three real tasks marked')
    locks.clear();released.clear();c.call(DTOR,ecx=GAUGE,args=[],clobber=j,limit=100000)
    check(released==[SLOT,SLOT+4096,SLOT+8192,caddr] and not get(read(sides+60*side+56,4)) and not get(read(GAUGE+0x18,4)), 'actual releases and detach '+repr((mode,k,j,released,locks)))
    check(not get(read(CM+24,4)) and not get(read(CM+64,4)),'task queues drained')
    check(locks.count('enter')==3 and locks.count('leave')==3 and locks.count('enter-memory')==4 and locks.count('leave-memory')==4, 'lock pairs across real cleanup '+repr(locks))
    g2=bytearray(read(GAUGE,508));check(get(g2)==task_vt,'restored real base vptr');put(g2,0,0);put(g2,0x1f8,side)
    state=(*state,bytes(g2),read(CM,88),tuple(released));dig=hashlib.sha256(b''.join(state[:-1])).digest()
    if R:truth[key]=state
    elif state!=truth[key]:
     failures.append(dict(role=name,seed=j,components=[i for i,(x,y)in enumerate(zip(state,truth[key]))if x!=y],first_different=[next((p for p,(a,b)in enumerate(zip(x,y))if a!=b),None)for x,y in zip(state,truth[key])]))
    digest.update(dig);stats[name]+=1;examples[name]=dict(rtti=ids,bytes=SIZES[k],slots=len(im.read(vt,19*4))//4)
  out[mode]=dict(counts=stats,observed=examples,sha256=digest.hexdigest(),failures=failures,coverage=sorted(covered),flag_sha=flags_digest.hexdigest())
 return dict(cases=76,executions=228,modes=out,scope='Normal 19 selectable character IDs, two seats, four actual difficulty settings; three native task creations and sorted registrations, one full real actor factory, real initializer. Only raw allocation and OS mutex transport intercepted; no frame, game music, or GPU.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return go()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
