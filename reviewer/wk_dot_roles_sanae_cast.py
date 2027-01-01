import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
INPUT_SEED='independent-ran-sanae-aun'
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
def work():
 truth={};out={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;R=m=='R';vt=0x5a8cc0 if R else im.symbols['??_7EXSanaeInf@@6B@'];h=0x418d20;c.addr[h]=im.ptr(vt+16);check(c.addr[h]==(h if R else native(im,'?begin_spell@EXSanaeInf')),'actual slot4');covered=set();dig=hashlib.sha256()
  for j in range(192):
   K=keyed(INPUT_SEED+'|Sanae-cast',str(j));owner=bytearray(K.randbytes(0xe8));ctx=M-0x1000;player=CH;put(owner,0,vt);put(owner,0xd0,ctx);put(owner,0x98,[0,1,0x80,0x81][j%4]);c.write(O,owner);c.write(ctx+4,word(player));actor=bytearray(K.randbytes(0xc20));pos=[K.uniform(-180,180),K.uniform(-40,400),K.uniform(-7,7)];actor[0x68c:0x698]=struct.pack('<fff',*pos);c.write(player,actor);c.blocks.clear();ret=c.call(h,ecx=O,clobber=j)
   expected=bytearray(owner);flags=get(owner,0x98)
   if not flags&1:put(expected,0x94,0);put(expected,0x98,flags|1)
   for o,n in [(0x88,-1),(0x8c,0),(0x90,0),(0xd8,11),(0xdc,1)]:put(expected,o,n)
   expected[0x9c:0xa8]=actor[0x68c:0x698]
   xx,yy,zz=struct.unpack('<fff',expected[0x9c:0xa8]);put(actor,0xc18,int(xx*128.));put(actor,0xc1c,int(yy*128.))
   check(ret==0 and c.read(O,0xe8)==expected and c.read(player,len(actor))==actor,'full cast, signed fixedpoint');put(expected,0,0);state=bytes(expected+actor);dig.update(state)
   if R:truth[j]=state
   else:check(truth[j]==state,'original role state')
   covered.update(x-c.addr[h]for lo,n in c.blocks for x in range(lo,lo+n)if c.addr[h]<=x<c.addr[h]+198)
  out[m]=dict(cases=192,covered=len(covered),offsets=sorted(covered),sha256=dig.hexdigest())
 return dict(cases=192,executions=576,modes=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
