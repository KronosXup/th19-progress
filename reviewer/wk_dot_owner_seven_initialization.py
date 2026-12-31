import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
INPUT_SEED='independent-owner-default'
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

from unicorn import UC_HOOK_MEM_WRITE
def run():
 expected={};out={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;sides=0x5d1a60 if m=='R' else im.symbols['_drop_sides'];ev=[];coverage=set();steps=[];classes={};clock_masks=Counter()
  def write(v,access,addr,num,value,data):
   if O<=addr<O+0xe4:
    if addr==O+0xd0:value-=sides
    ev.append((addr-O,num,value))
  v.hook_add(UC_HOOK_MEM_WRITE,write,None,begin=O,end=O+0xe3)
  for role,vt0 in [('Seiran',0x5a8fb0),('Nazrin',0x5a8ea4)]:
   vt=vt0 if m=='R'else im.symbols['??_7EX'+role+'Inf@@6B@'];root=im.ptr(vt+4);h=0x416fd0;base=0x417650 if m=='R' else native(im,'?initialize@ExtraAttackCharaBaseInf@@');c.addr[h]=root
   for j in range(128):
    data=bytearray(keyed(INPUT_SEED+'|reinit paired owner '+role,str(j)).randbytes(0xe4));put(data,0,vt);data[0x14]=(data[0x14]&0xfe)|(j&1);data[0x98]=(data[0x98]&0xfe)|((j>>1)&1);side=(j>>2)&1
    c.write(O,data);ev.clear();c.blocks.clear();ret=c.call(h,ecx=O,args=[side],pop=1,clobber=j)
    image=bytearray(c.read(O,0xe4));state=bytearray(data)
    for pos,n in ((4,0),(0x88,-1)):
     if get(data,pos+16)&1==0:put(state,pos+12,0);put(state,pos+16,get(data,pos+16)|1)
     put(state,pos,n-1);put(state,pos+4,n);put(state,pos+8,fbits(float(n)))
    for pos,val in ((0xb0,0),(0xb4,1),(0xc0,-1),(0xcc,side),(0xd0,sides+60*side)):put(state,pos,val)
    check(image==state and ret==0,'clock forms / binding / two styles '+str((m,role,j,mismatch(image,state))))
    put(image,0,0);put(image,0xd0,60*side);signature=(bytes(image),tuple(ev));key=(role,j)
    if m=='R':expected[key]=signature
    else:check(signature==expected[key],str((m,role,j,'state/writes',ev,expected[key][1])))
    ran=lambda p,n:{x-p for st,l in c.blocks for x in range(st,st+l) if p<=x<p+n}
    coverage|=ran(base,189);check(len(ran(root,41))==41,'full start root')
    clock_masks[(j&3)]+=1;steps.append(hashlib.sha256(repr(signature).encode()).hexdigest())
   check(root==(0x416fd0 if m=='R'else im.symbols['?initialize@EX'+role+'Inf@@UAEHH@Z']),'actual initialized concrete slot1');classes[role]='0x416fd0'
  check(len(coverage)==189,'entire borrowed base '+repr(sorted(set(range(189))-coverage)))
  out[m]=dict(roles=classes,base_covered=len(coverage),root_covered=41,cases=len(steps),flags={str(x):v for x,v in clock_masks.items()},digest=hashlib.sha256(repr(steps).encode()).hexdigest())
 return dict(executions=768,scope='Real native shared child slot1 incl. full original 189-byte parent implementation; all 228 object bytes, results and ordered writes, both sides and four timer flag combinations.',modes=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return run()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
