import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
INPUT_SEED='independent-maincast-children'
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

def run():
 answer={};truth={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;R=m=='R';v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_map(0x10000,4096,UC_PROT_READ|UC_PROT_WRITE)
  lk=0x62ad48 if R else im.symbols['_allocation_guard'];v.mem_protect(lk&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  if not R:ar=im.symbols['_arena'];v.mem_protect(ar&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  freed=[];slots=[];memo={};stats=Counter();digest=hashlib.sha256()
  def callsite(v,pc,n,k):
   sp=v.reg_read(SP);a=get(c.read(sp+4,4));depth=get(c.read(lk+44,4))
   if k=='enter':check(depth==0 and a==lk,'enter');v.mem_write(lk+44,word(1))
   elif k=='leave':check(depth==1 and a==lk,'leave');v.mem_write(lk+44,word(0))
   else:
    check(a in live and a not in freed and depth==1,'release scope');freed.append(a);check(c.read(a+0x12c,12)==bytes(12),'detach precedes freeing');memo[a]=c.read(O+0x60,40)
   if R:v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
  for a,k in ([(0x46230c,'enter'),(0x46231d,'leave'),(0x4633ed,'free')]if R else [(im.symbols['??3@YAXPAX@Z'],'free')]):v.hook_add(UC_HOOK_CODE,callsite,k,begin=a,end=a)
  def observe(v,pc,n,k):
   ptr=v.reg_read(CX);slots.append(ptr)
   if not R and k=='child':check(not get(c.read(ar+8,4)),'previous object returned');v.mem_write(ar,word(ptr)+word(0x77c)+word(0x77c))
  vts={'Reimu':0x5a8ad4 if R else im.symbols['??_7EXOnmyoInf@@6B@'],'Marisa':0x5a8b8c if R else im.symbols['??_7EXLaserInf@@6B@']}
  for pc in set(im.ptr(t+20)for t in vts.values()):v.hook_add(UC_HOOK_CODE,observe,'child',begin=pc,end=pc)
  noop=im.ptr(c.basevt+20);v.hook_add(UC_HOOK_CODE,observe,'base',begin=noop,end=noop)
  byrole={}
  for role in vts:
   h={'Reimu':0x53af00,'Marisa':0x53cea0}[role];c.addr[h]=h if R else native(im,'?retire_children@EX'+role+'Inf@@')
   ownvt=({'Reimu':0x5a8a18,'Marisa':0x5a8ba8}[role]if R else im.symbols['??_7EX'+role+'Inf@@6B@']);check(im.ptr(ownvt+64)==c.addr[h],'real retire slot');c.addr[h]=im.ptr(ownvt+64)
   vt=vts[role];spans=set();ct=Counter()
   for j in range(144):
    K=keyed(INPUT_SEED,str(j));count=j%5;depth=(j//5)%4;pre=(j//20)%2;keep=(j//40)%2==1 and count>=2
    ptrs=[CH+x*0x1000 for x in range(count)];nodes=[p+0x128 for p in ptrs];live=[p for i,p in enumerate(ptrs) if not(keep and i==1)];freed.clear();slots.clear();memo.clear()
    if not R:v.mem_write(ar,bytes(12))
    v.mem_write(lk,bytes(48));owner=bytearray(0xd4 if role=='Reimu' else 0xd8);owner[0x98:0x9c]=K.randbytes(4);put(owner,0,ownvt);head=O+0x60;put(owner,0x64,nodes[0] if nodes else 0);put(owner,0x6c,head if nodes else 0);put(owner,0x70,nodes[-1]if nodes else head);put(owner,0x84,depth)
    if pre:put(owner,0x74+4*depth,nodes[0] if count else CH+0x128);c.write(O,owner)
    else:c.write(O,owner)
    for i,(ptr,node) in enumerate(zip(ptrs,nodes)):
     c.write(ptr-8,b'BEFORE!!'+bytes(0x77c)+b'AFTER!!!')
     if R:
      start,end={'Reimu':(0x53b1fb,0x53b208),'Marisa':(0x53cf6b,0x53cf78)}[role];v.reg_write(x.UC_X86_REG_ESI,ptr);v.reg_write(CX,ptr);v.reg_write(SP,STACK-0x400);v.reg_write(x.UC_X86_REG_EBP,STACK-0x100);v.reg_write(x.UC_X86_REG_MXCSR,0x1f80);v.reg_write(x.UC_X86_REG_FPCW,0x037f);v.emu_start(start,end,count=90000);check(v.reg_read(IP)==end,'original constructed')
     else:
      c.addr[0x73999900]=im.symbols['_place_'+('onmyo'if role=='Reimu'else'laser')+'_extra'];check(c.call(0x73999900,args=(ptr,),pop=0)==ptr,'constructed')
     if keep and i==1:v.mem_write(ptr,word(c.basevt))
     c.write(node,word(ptr)+word(nodes[i+1] if i+1<count else 0)+word(nodes[i-1]if i else head)+word(head))
    c.blocks.clear();ret=c.call(h,ecx=O,clobber=j,limit=175000);spans.update(i-c.addr[h] for a,n in c.blocks for i in range(a,a+n) if c.addr[h]<=i<c.addr[h]+90)
    check(ret==0 and slots==ptrs and freed==live,'actual dispatch or free order '+str((j,slots,ptrs,freed)));check(get(c.read(lk+44,4))==0 and(R or not get(c.read(ar+8,4))),'ownership restored')
    op=c.read(O,len(owner));surv=[p for p in ptrs if p not in live];check(get(op,0x64)==(surv[0]+0x128 if surv else 0)and get(op,0x70)==(surv[-1]+0x128 if surv else head),'head and tail')
    check(all(c.read(p-8,8)==b'BEFORE!!' and c.read(p+0x77c,8)==b'AFTER!!!'for p in ptrs),'guards');k=(bytes(4)+op[4:],tuple(c.read(p+0x128,16)for p in ptrs),tuple(slots),tuple(freed),memo.copy())
    if R:truth[role,j]=k
    else:check(k==truth[role,j],'real list state differs '+str((role,j)))
    digest.update(repr(k).encode());ct['empty' if not count else 'nonempty']+=1;ct['freed']+=len(freed);ct['base-control']+=len(surv);ct['saturated-depth']+=int(pre and depth==3)
   byrole[role]=dict(counts=ct,touched=len(spans),offsets=sorted(spans))
   check(len(spans)==90,'full parent coverage')
  answer[m]=dict(roles=byrole,sha256=digest.hexdigest())
 return dict(scenarios=288,executions=864,states=answer,scope='Direct reconstructed parent member versus original virtual slots; actual child slot 5, detach, destructor, lock and storage return, including saved list cursor and queue with a retained base-slot control. Candidate uses one-block arena sequentially at each local heap boundary; no audio.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return run()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
