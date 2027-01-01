import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
INPUT_SEED='independent-maincast-children'
from unicorn import UC_HOOK_CODE
from collections import Counter
O=DATA+0x9000;CH=DATA+0x17000;M=DATA+0x40000;Q=0x417280;H=0x53bc20;G=0x5d19bc;P=0x4c50f0
def native(img,needle):
 return next(a for n,a in img.symbols.items()if needle in n)
class Run(Raw):
 def __init__(self,m):
  self.mode=m;im=self.img=Image(Path('/reference/original.exe'))if m=='R'else Image(Path('/artifacts/trial'+m),'battle',m)
  self.vt=0x5a8ad4 if m=='R' else im.symbols['??_7EXOnmyoInf@@6B@']
  self.basevt=0x5a8b70 if m=='R' else im.symbols['??_7ExtraAttackBaseInf@@6B@']
  self.addr={n:n for n in (Q,H,P,G)}if m=='R'else {Q:native(im,'?support_417280@ExtraAttackCharaBaseInf'),H:im.ptr(self.vt+16),P:native(im,'?show@Manager'),G:im.symbols['_animation']}
  self.calls=0;v=self.v=Uc(UC_ARCH_X86,UC_MODE_32);v.mem_map(im.base,(len(im.data)+4095)&~4095,UC_PROT_READ);v.mem_write(im.base,im.data);v.mem_protect(im.code_start,(im.code_end-im.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
  v.mem_map(DATA,LIMIT,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(STACK-65536,65536,UC_PROT_READ|UC_PROT_WRITE);v.mem_protect(self.addr[G]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(self.addr[G],word(M));self.write(M,bytes(0x1a00))
  self.blocks=set();self.events=[];v.hook_add(UC_HOOK_BLOCK,self._block)
  def watch(v,pc,size,which):
   cx=v.reg_read(CX);ev=(which,cx)if which!='submit' else (which,cx,get(self.read(v.reg_read(SP)+4,4)));self.events.append(ev)
  for n,tag in ((Q,'parent'),(H,'member'),(P,'submit')):v.hook_add(UC_HOOK_CODE,watch,tag,begin=self.addr[n],end=self.addr[n])
def go(n):
 cs={m:Run(m)for m in 'RAB'};ds={m:hashlib.sha256()for m in cs};st=Counter()
 for j in range(n):
  count=(j//2)%5;direct=j%2==0;depth=(0,1,2,3)[(j//10)%4];pre=(j//40)%2;control=not direct and j%13==0
  p=bytearray(0xe0);put(p,0x60+4,CH+0x128 if count else 0);put(p,0x70,CH+(count-1)*0x1000+0x128 if count else O+0x60)
  if pre:put(p,0x74+depth*4,CH+0x128)
  put(p,0x84,depth);raws=[];k0=keyed(INPUT_SEED+'|onmyo-finish-actual-child',str(j))
  for k in range(max(1,count)):
   child=bytearray(k0.randbytes(0x780));b=0x13c;put(child,b+0x5fc,0);child[b+0x4b4]=(j+k)%2;child[b+0x4b5]=0;put(child,b+0x578,0)
   node=0x128;put(child,node,CH+k*0x1000);put(child,node+4,CH+(k+1)*0x1000+node if k+1<count else 0);put(child,node+8,CH+(k-1)*0x1000+node if k else O+0x60);put(child,node+12,O+0x60);raws.append(child)
  for m,c in cs.items():
   c.write(O,p);dest=CH+(count-1)*0x1000 if count else CH;addrs=[]
   for k,child in enumerate(raws):
    ptr=CH+k*0x1000;put(child,0,c.basevt if control and k==0 else c.vt);c.write(ptr,child);addrs.append(ptr)
   c.events.clear()
   ret=c.call(H,ecx=dest,clobber=j) if direct else c.call(Q,ecx=O,clobber=j)
   order=[dest]if direct else addrs[:count][(1 if control and count else 0):];ex=([] if direct else [('parent',O)])+[ev for k in order for ev in [('member',k),('submit',M,k+0x13c)]]
   check(ret==0 and c.events==ex,'return/queue/submit '+str((m,j,c.events,ex)))
   state=tuple(c.read(ptr+4,0x77c)for ptr in addrs);check(state==tuple(bytes(ch[4:])for ch in raws),'hidden sprite state')
   saved=c.read(O,0xe0)
   key=(saved,state,tuple(c.events),ret)
   if m=='R':base=key;st['direct' if direct else 'parent']+=1;st['submits']+=len(order);st['real-base-slot-control-with-child']+=int(control and count>0)
   else:check(key==base,'differential '+str((m,j)))
   ds[m].update(b''.join([saved,*state])+repr((ex,ret)).encode())
 spans={m:sorted({k-c.addr[H] for a,z in c.blocks for k in range(a,a+z)if c.addr[H]<=k<c.addr[H]+21})for m,c in cs.items()}
 check(all(v==list(range(21))for v in spans.values()),'full member execution')
 return dict(cases=n,census=st,covered={m:len(v)for m,v in spans.items()},offsets=spans,digests={m:x.hexdigest()for m,x in ds.items()},scope='invisible/inactive native Manager branch and actual parent queue; no GPU')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return go(240)
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
