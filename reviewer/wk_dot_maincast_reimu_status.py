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
 data={};truth={};h=0x417000
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;vt=0x5a8a18 if m=='R'else im.symbols['??_7EXReimuInf@@6B@'];entry=im.ptr(vt+32);c.addr[h]=entry
  ds=hashlib.sha256();cover=set();counts=Counter()
  for j in range(384):
   g=keyed(INPUT_SEED+'|actual-reimu-present',str(j));cnt=j%8;depth=(j//8)%4;active=j//32%2;pattern=(j//8)%9;ob=bytearray(g.randbytes(0xd4));put(ob,0,vt);put(ob,0x84,depth)
   pointers=[CH+0x1000*n for n in range(cnt)];nodes=[p+0x128 for p in pointers];marks=[(1 if n==pattern else [0,MASK,2,10][n%4])for n in range(cnt)]
   for n,ptr in enumerate(pointers):
    b=bytearray(g.randbytes(0x77c));put(b,0x4c,marks[n]);put(b,0x128,ptr);put(b,0x12c,nodes[n+1]if n+1<cnt else 0);put(b,0x130,nodes[n-1]if n else O+0x60);put(b,0x134,O+0x60);c.write(ptr,b)
   put(ob,0x64,nodes[0]if cnt else 0);put(ob,0x70,nodes[-1]if cnt else O+0x60);put(ob,0x74+depth*4,(nodes[-1]if cnt else CH+0x8000)if active else 0)
   c.write(O,ob);expected=bytearray(ob);sub=depth
   for pass_no in range(2):
    if get(expected,0x74+4*sub):sub=min(3,sub+1);put(expected,0x84,sub)
    yes=False;slot=0x74+4*sub
    if not cnt:put(expected,slot,0)
    for n,mark in enumerate(marks):
     put(expected,slot,nodes[n+1]if n+1<cnt else 0)
     if mark==1:yes=True;break
    c.blocks.clear();ans=c.call(h,ecx=O,clobber=j+pass_no)&255
    check(ans==yes and c.read(O,0xd4)==expected,'native present and next-cursor '+str((m,j,pass_no)))
    v0=bytearray(expected);put(v0,0,0);obs=bytes(v0),ans
    if m=='R':truth[j,pass_no]=obs
    else:check(truth[j,pass_no]==obs,'owner parity')
    cover.update(y-entry for a,n in c.blocks for y in range(a,a+n)if entry<=y<entry+93);counts['present'if yes else'absent']+=1;counts['empty']+=int(not cnt);counts['depth3']+=int(sub==3);ds.update(obs[0]+bytes([ans]))
  data[m]=dict(counts=counts,covered=len(cover),offsets=sorted(cover),sha=ds.hexdigest());check(len(cover)==93,'all original condition paths')
 return dict(executions=384*2*3,results=data)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return run()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
