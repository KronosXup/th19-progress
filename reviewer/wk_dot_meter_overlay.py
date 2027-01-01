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


METER=DATA+0x7100; OWNER=DATA+0x12000; DEVICE=DATA+0x26000; TABLE=DATA+0x28000; MARK=0x4200000
def work():
 baseline={};out={}
 for m in 'RAB':
  c=Run(m);v=c.v;im=c.img;orig=m=='R'
  gr=0x62bb40 if orig else im.symbols['_role_graphics'];gp=c.addr[G];pr=0x535ac0 if orig else native(im,'?project_view@role_view');ov=0x5a9208 if orig else im.symbols['??_7EXMamizouInf@@6B@']
  for pg in range(gr&~4095,(gr+0x1000+4095)&~4095,4096):v.mem_protect(pg,4096,UC_PROT_READ|UC_PROT_WRITE)
  for lo in [M+0x64c0f64,M+0x80c0f68]:v.mem_map(lo&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  v.mem_map(MARK,4096,UC_PROT_READ|UC_PROT_EXEC)
  c.write(DEVICE,word(TABLE));v.mem_write(gr+8,word(DEVICE));ev=[]
  def io(v,pc,sz,ctx):
   name,n=ctx;sp=v.reg_read(SP);args=[get(c.read(sp+4+i*4,4))for i in range(n)]
   if name=='projection':ev.append((name,args[0]-gr,args[1]-gr))
   else:
    check(args[0]==DEVICE,'COM receiver')
    if name=='matrix':ev.append((name,args[1],args[2]-gr))
    elif name=='view':ev.append((name,args[1]-gr))
    else:ev.append((name,tuple(args[1:])))
   v.reg_write(AX,0);v.reg_write(IP,get(c.read(sp,4)));v.reg_write(SP,sp+4+4*n)
  v.hook_add(UC_HOOK_CODE,io,('projection',2),begin=pr,end=pr)
  for slot,n,k in [(44,3,'matrix'),(47,2,'view'),(57,3,'state'),(83,5,'primitive'),(89,2,'format')]:
   pc=MARK+4*slot;c.write(TABLE+slot*4,word(pc));v.hook_add(UC_HOOK_CODE,io,(k,n),begin=pc,end=pc)
  counters=Counter();covers={};dig=hashlib.sha256()
  for root,role in [(0x50dd30,13)]:
   dest=im.ptr(ov+role*4)
   def render(v,pc,sz,n):ev.append(('role',n,v.reg_read(CX)))
   hk=v.hook_add(UC_HOOK_CODE,render,role,begin=dest,end=dest);c.addr[root]=root if orig else im.symbols[{13:'?f_50dd30@ExtraAttackInf@@SAHPAV1@@Z',12:'_draw_attack_field'}[role]];covered=set()
   for j in range(192):
    key=keyed(INPUT_SEED+'|actual-role-overlay',str(j));side=j%2;target=10 if role==13 else side+5;cache=[target,3,10,5,6,13][(j//2)%6];fog=(j//3)%2;depth=(j//7)%2;N=(0,2,4,0)[(j//5)%4];ev.clear();vm=bytearray(key.randbytes(0x760));put(vm,0x70c,cache);c.write(M,vm);c.write(OWNER,bytes(0x134));c.write(OWNER,word(ov));c.write(OWNER+0x70,word(OWNER+0x60));c.write(METER,bytes(0x200));c.write(METER+0x18,word(OWNER));c.write(METER+0x1f4,word(side))
    for k in [0,2]:
     p=gr+0x2d4+k*0x18c;v.mem_write(p,key.randbytes(0x18c));v.mem_write(p+0x54,struct.pack('<f',.53));v.mem_write(p+0x140,word(640)+word(480))
    v.mem_write(gr+0x904,word(0)+word(0));v.mem_write(gr+0xbcc,word(fog)+word(depth));v.mem_write(M+0x64c0f64,word(N));v.mem_write(M+0x80c0f68,word(DATA+0x6000)+word(DATA+0x5500));c.blocks.clear();ret=c.call(root,args=[METER],pop=0,clobber=j,limit=15000)
    check(ret==1 and ev[-1]==('role',role,OWNER) and get(c.read(M+0x70c,4))==target,'role and cached viewport')
    if cache==target:check(ev==[('role',role,OWNER)] and c.read(M+0xc0,20)==vm[0xc0:0xd4],'cache hit bypass')
    else:
     counters['viewport_switch']+=1;check(ev[0][0]=='projection' and sum(e[0]=='matrix'for e in ev)==2 and sum(e[0]=='view'for e in ev)==1,'actual camera matrix and viewport')
     if role==13:check(c.read(M+0xc4,8)==bytes(8) and ('state',(23,8))in ev,'overlay clears clip')
     else:check(get(c.read(gr+0xbcc,4))==0 and (('state',(28,0))in ev)==bool(fog),'field fog gate')
    if N and cache!=target:check(('primitive',(4,N*2,DATA+0x5500,28))in ev and get(c.read(M+0x64c0f64,4))==0,'real pending vertices')
    result=(ret,tuple(ev),c.read(M+0xc0,20),get(c.read(M+0x70c,4)),c.read(gr+0xbcc,8),get(c.read(M+0x64c0f64,4)),c.read(M+0x80c0f68,8),c.read(OWNER+0x60,40));dig.update(repr(result).encode());counters['root'+hex(root)]+=1
    if orig:baseline[root,j]=result
    else:check(result==baseline[root,j],str((m,hex(root),j,[(k,str(x)[:210],str(y)[:210])for k,(x,y)in enumerate(zip(result,baseline[root,j]))if x!=y])))
    rn=([109,137][role==12]if orig else im.procs[c.addr[root]][0][1]);covered.update(y-c.addr[root]for x,n in c.blocks for y in range(x,x+n)if c.addr[root]<=y<c.addr[root]+rn)
   covers[hex(root)]=sorted(covered);v.hook_del(hk)
  out[m]={'sha256':dig.hexdigest(),'counts':counters,'covered':covers}
 return dict(cases=192,executions=576,results=out,scope='Actual room-side render selection, viewport application, flush, depth/fog, COM arguments, empty real EXMamizouInf child list. Only mathematical projection and GPU driver methods are intercepted; no hardware audio or GPU.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return work()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
