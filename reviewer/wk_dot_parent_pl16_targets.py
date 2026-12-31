import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
INPUT_SEED="independent-parent-next"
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

def work():
 truth={};out={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;R=m=='R';vt=0x5a9744 if R else im.symbols['??_7EXPL16Inf@@6B@'];a=im.ptr(vt+12);b=im.ptr(vt+32);check((a,b)==((0x423ef0,0x423ee0) if R else (native(im,'?set_target@EXPL16Inf'),native(im,'?special@EXPL16Inf'))),'real true slots');c.addr.update({0x423ef0:a,0x423ee0:b});counts=Counter();seen=set();whole=set();dig=hashlib.sha256();ordered=[]
  def mem(v,access,p,size,val,_):
   if O<=p<O+0xec:ordered.append((p-O,size,val&((1<<(8*size))-1)))
  v.hook_add(UC_HOOK_MEM_WRITE,mem)
  for j in range(192):
   K=keyed(INPUT_SEED+'|pl16-target-phase',str(j));before=bytearray(K.randbytes(0xec));put(before,0,vt);boost=(-1,0,1,3)[j%4];age=(-6,-1,0,1)[(j//4)%4];put(before,0xdc,boost);put(before,0x8c,age);before[0x98]=(before[0x98]&254)|((j//16)%2);expected=bytearray(before);v3=K.randbytes(12);c.write(O,before);c.write(CH,v3);c.blocks.clear();ordered.clear()
   ready=c.call(0x423ee0,ecx=O,clobber=j)&255;seen.update(x-b for start,sz in c.blocks for x in range(start,start+sz)if b<=x<b+11);check(ready==int(boost>0) and c.read(O,0xec)==before,'real signed state predicate')
   c.blocks.clear();ret=c.call(0x423ef0,ecx=O,args=[CH],pop=1,clobber=j);whole.update(x-a for start,sz in c.blocks for x in range(start,start+sz)if a<=x<a+143)
   if not boost and age<0:
    counts['new_targets']+=1
    if not get(expected,0x98)&1:put(expected,0x94,0);put(expected,0x98,get(expected,0x98)|1)
    put(expected,0x88,-1);put(expected,0x8c,0);put(expected,0x90,0);expected[0x9c:0xa8]=v3;put(expected,0xd8,10)
   else:counts['kept_targets']+=1
   final=bytearray(c.read(O,0xec));check(ret==0 and expected==final,'entire owner '+str((m,j,mismatch(expected,final))));put(final,0,0);state=(ready,bytes(final),tuple(ordered));dig.update(repr(state).encode())
   if R:truth[j]=state
   else:check(state==truth[j],'diff')
  check(len(whole)==143 and len(seen)==11,'full actual incoming edge');out[m]=dict(covered=[len(whole),len(seen)],offsets=[sorted(whole),sorted(seen)],counts=counts,sha256=dig.hexdigest())
 return dict(cases=192,root_calls=1152,scope='Real native slot3 and slot8, all 236 parent bytes with both signed modes, old/new target and timer flag.',modes=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=="__main__":print(json.dumps(evaluate(sys.argv[1])))
