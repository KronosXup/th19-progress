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
 truth={};out={}
 for mode in 'RAB':
  c=Run(mode);v=c.v;im=c.img;R=mode=='R';vt=0x5a9128 if R else im.symbols['??_7EXTsukasaInf@@6B@'];a,b,p=(im.ptr(vt+i*4)for i in(3,4,8));c.addr.update({0x41e550:a,0x41e5e0:b,0x41e540:p})
  create=0x4cb960 if R else native(im,'?support_4cb960@Bank');release=0x4cb3d0 if R else native(im,'?support_4cb3d0@Handle')
  ctx,player,bank,at=DATA+0x25000,DATA+0x35000,DATA+0x28000,DATA+0x4000;c.write(ctx+4,word(player));c.write(player+0x44,word(bank));actions=[];dig=hashlib.sha256();counts=Counter();covered=[set(),set(),set()]
  def evt(v,pc,n,k):
   sp=v.reg_read(SP);cx=v.reg_read(CX);args=[get(c.read(sp+i*4,4))for i in range(1,9)]
   if k=='spawn':
    assert cx==bank;dst,unused,index,pos,angle,layer,extra1,extra2=args
    assert index in(12,13)and pos==O+0x18 and(angle,layer,extra1,extra2)==(0,MASK,0,0);new=0x4000+index*137+j*3;actions.append((k,index,c.read(pos,12),new));assert STACK-65536<=dst<STACK-3;v.mem_write(dst,word(new));rv=dst;pop=32
   else:assert cx==O+0xd4;actions.append((k,get(c.read(cx,4))));c.write(cx,word(0));rv=0;pop=0
   v.reg_write(AX,rv);v.reg_write(IP,get(c.read(sp,4)));v.reg_write(SP,sp+4+pop)
  for ptr,kind in [(create,'spawn'),(release,'release')]:v.hook_add(UC_HOOK_CODE,evt,kind,begin=ptr,end=ptr)
  for j in range(160):
   K=keyed(INPUT_SEED+'|tsukasa-real-field',str(j));state=bytearray(K.randbytes(0x134));put(state,0,vt);put(state,0xd0,ctx);put(state,0x110,(0,0,1,-1,2)[j%5]);put(state,0x124,(-5,-1,0,1,2,169)[j%6]);c.write(O,state);pt=struct.pack('<fff',K.uniform(-140,140),K.uniform(0,320),0.);c.write(at,pt);c.write(player+0x68c,pt);actions.clear();seq=[]
   for ix,orig in [(2,0x41e540),(0,0x41e550),(1,0x41e5e0),(2,0x41e540)]:
    c.blocks.clear();ret=c.call(orig,ecx=O,args=[at]if not ix else [],pop=int(not ix),clobber=j,limit=10000);pc=c.addr[orig];limit=(134,362,11)[ix];covered[ix].update(x-pc for base,n in c.blocks for x in range(base,base+n)if pc<=x<pc+limit)
    if ix==2:ret &= 255
    now=bytearray(c.read(O,0x134));put(now,0,0)
    seq.append((ret,bytes(now)))
   assert [x[0]for x in actions]==['spawn','release','spawn']and actions[0][1]==13 and actions[2][1]==12
   assert seq[0][0]==int((-5,-1,0,1,2,169)[j%6]>0) and seq[3][0]==1 and get(seq[3][1],0x124)==170
   rv=(seq,actions[:]);dig.update(repr(rv).encode());counts['spells']+=1;counts['positives_before']+=seq[0][0]
   if R:truth[j]=rv
   else:check(rv==truth[j],str((mode,j,'casting differential')))
  out[mode]=dict(counts=counts,coverage=[len(x)for x in covered],offsets=[sorted(x)for x in covered],sha256=dig.hexdigest())
 return dict(cases=160,root_calls=1920,scope='Slots 3,4,8 through real class, random pre-existing owner and both handles. Native create/release endpoint observed. Full owner state after every call.',results=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return run()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
