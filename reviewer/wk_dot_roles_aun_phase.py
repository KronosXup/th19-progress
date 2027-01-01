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
 out={};truth={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;vt=0x5a8de8 if m=='R' else im.symbols['??_7EXAunInf@@6B@'];slots=[0x41a920,0x41a9b0];addrs=[im.ptr(vt+12),im.ptr(vt+16)];c.addr.update(dict(zip(slots,addrs)));cv=[set(),set()];ds=hashlib.sha256()
  for j in range(192):
   K=keyed(INPUT_SEED+'|Aun-target-cast',str(j));ctx=M+0x8000;player=CH;input=DATA+0x25d00;pos=K.randbytes(12);c.write(input,pos)
   initial=bytearray(K.randbytes(0xdc));put(initial,0,vt);put(initial,0xd0,ctx);phase=(-1,0,1,2)[j//2%4];put(initial,0xd8,phase);put(initial,0x98,[0,1,0x80,0x81][j%4]);c.write(O,initial);actor=bytearray(K.randbytes(0x2088));put(actor,0x2084,[0x80,1][j%2]);c.write(player,actor);c.write(ctx+4,word(player));expected=bytearray(initial)
   def settime(t,k,x):
    if not get(t,k+16)&1:put(t,k+12,0);put(t,k+16,get(t,k+16)|1)
    put(t,k,x-1);put(t,k+4,x);put(t,k+8,fbits(float(x)))
   for n,(h,ar)in enumerate(zip(slots,addrs)):
    c.blocks.clear();ret=c.call(h,ecx=O,args=[] if n else [input],pop=0 if n else 1,clobber=j)
    if n==0 and phase==0:settime(expected,0x88,0);expected[0x9c:0xa8]=pos;put(expected,0xd4,10)
    if n==1:settime(expected,0x88,0);put(expected,0xd4,11);put(expected,0xd8,1);settime(actor,0x2074,90)
    check(ret==0 and c.read(O,0xdc)==expected and c.read(player,len(actor))==actor,'complete Aun state and player protection '+str((m,j,n)))
    seen=bytearray(expected);put(seen,0,0);result=bytes(seen+actor);ds.update(result);k=j,n
    if m=='R':truth[k]=result
    else:check(result==truth[k],'match original state')
    cv[n].update(x-ar for lo,nn in c.blocks for x in range(lo,lo+nn)if ar<=x<ar+(134,174)[n])
  out[m]=dict(cases=192,full=[len(x)for x in cv],offsets=[sorted(x)for x in cv],sha256=ds.hexdigest())
 return dict(executions=1152,modes=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
