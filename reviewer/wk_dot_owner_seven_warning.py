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

HUD=DATA+0x50000
def go():
 truth={};out={}
 for mode in 'RAB':
  c=Run(mode);v=c.v;im=c.img;R=mode=='R';sc=0x62b254 if R else im.symbols['_score']+0x194;scale=0x62eeb0 if R else im.symbols['_magnification'];hp=0x5d1a34 if R else im.symbols['_secondary_resources']
  for p in (sc,scale,hp):v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  v.mem_write(hp,word(HUD));ds=hashlib.sha256();ct=Counter()
  if R:
   def format(v,pc,n,k):
    sp=v.reg_read(SP);buf,cap,fmt,locale,var=[get(c.read(sp+4+4*i,4))for i in range(5)];check(cap==256 and locale==0,'original message formatter');txt=im.read(fmt,40).split(b'\0')[0]
    if b'%d'in txt:txt=txt.replace(b'%d',str(signed(get(c.read(var,4)))).encode())
    v.mem_write(buf,txt+b'\0');v.reg_write(AX,len(txt));v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
   v.hook_add(UC_HOOK_CODE,format,None,begin=0x401a80,end=0x401a80)
  for j in range(120):
   k=keyed(INPUT_SEED+'|owner-warning',str(j));side=j%2;cls=['EXSeiranInf','EXNazrinInf'][(j//2)%2];vt=([0x5a8fb0,0x5a8ea4][(j//2)%2]if R else im.symbols['??_7'+cls+'@@6B@']);root=0x50d980;c.addr[root]=im.ptr(vt+18*4)
   b=bytearray(k.randbytes(0xe4));put(b,0,vt);put(b,0xcc,side);timer=[-1,0,1,2,3,4,13][(j//2)%7];kind=3 if (j//3)%2 else 4;put(b,0xbc,kind);put(b,0xc0,timer);put(b,0xc4,j%8);put(b,0xc8,4-j%5);c.write(O,b)
   mode0=(-3,0,1,2,3,9)[(j//3)%6];v.mem_write(sc,word(mode0));v.mem_write(scale,word(fbits((.5,1.,1.5)[j%3])));v.mem_write(M+0x710,word(77))
   n0=[0,5,317,318,319,320][j%6];c.write(HUD+0x19778,word(n0)+k.randbytes(52));rowsize=0x13c;span=min(4,320-n0);start=HUD+0xc78+n0*rowsize
   if span:c.write(start,k.randbytes(rowsize*span))
   res=c.call(root,ecx=O,clobber=j,limit=140000);h=c.read(HUD+0x19778,56);n=get(h);check(n==n0+(span if timer>=0 else 0) and res==0 and get(c.read(O+0xc0,4))==((timer-1 if timer>=0 else timer)&MASK),'warning count/tick');rows=c.read(start,rowsize*span)if span else b'';state=h,rows,c.read(O+4,0xe0),bytes(v.mem_read(sc,4)),bytes(v.mem_read(M+0x710,4));ct['rows']+=n-n0;ct['disabled']+=timer<0;ct['capacity_limited']+=timer>=0 and span<4
   if R:truth[j]=state
   else:check(truth[j]==state,str((cls,j,[(i,mismatch(a,b))for i,(a,b)in enumerate(zip(truth[j],state))if a!=b])))
   ds.update(repr(state).encode())
  out[mode]=dict(digest=ds.hexdigest(),counts=ct)
 return dict(cases=120,calls=360,results=out,scope='Actual slot18 and CPU text queue; only original generic CRT printf formatting adapter used for its five caller-specific strings. Actual original bounded string copy executes. No render device.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return go()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
