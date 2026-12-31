import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
INPUT_SEED="independent-next-gauge-factories"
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

def go():
 truth={};out={}
 for mode in 'RAB':
  c=Run(mode);v=c.v;im=c.img;R=mode=='R';v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_map(0x10000,4096,UC_PROT_READ|UC_PROT_WRITE)
  byname=lambda s:im.symbols[s]; alloc=0x4d6b50 if R else native(im,'?do_allocate@debug_memory_resource'); sides=0x5d1a60 if R else byname('_drop_sides');counters=Counter();dig=hashlib.sha256();types={}
  def allocate(v,pc,n,unused):
   sp=v.reg_read(SP);sz,al=get(c.read(sp+4,4)),get(c.read(sp+8,4));check((sz,al)==(0xec,4),'owner allocation');counters['allocation_calls']+=1
   v.reg_write(AX,O);v.reg_write(IP,get(c.read(sp,4)));v.reg_write(SP,sp+12)
  v.hook_add(UC_HOOK_CODE,allocate,None,begin=alloc,end=alloc)
  sc=0x62b250 if R else im.symbols['_score']+0x190;bonus=0x62ba80 if R else im.symbols['_award_multiplier'];gauge=M+0x10000
  for pg in {sc&~4095,bonus&~4095,sides&~4095,(sides+119)&~4095}:v.mem_protect(pg,4096,UC_PROT_READ|UC_PROT_WRITE)
  for role,orig,vt in [('Saki',0x542dc0,0x5a938c),('PL14',0x543940,0x5a95c0)]:
   cls='EX'+role+'Inf';vt=vt if R else byname('??_7'+cls+'@@6B@')
   c.addr[orig]=orig if R else byname('_'+role.lower()+'_wave_owner')
   def typename(td):return im.read(td+8,70).split(b'\0')[0].decode()
   col=im.ptr(vt-4);hier=im.ptr(col+16);bc=im.ptr(hier+8);arr=im.ptr(hier+12);ids=[typename(im.ptr(im.ptr(arr+4*i)))for i in range(bc)];check(ids==['.?AV'+cls+'@@','.?AVExtraAttackCharaBaseInf@@'],'complete owner hierarchy '+repr(ids));slots=[im.ptr(vt+4*i)for i in range(19)];check(all(vt+4*i in im.reloc and im.code(z)for i,z in enumerate(slots)),'actual native 19 slots');types[role]=dict(rtti=ids,slots=19)
   for j in range(24):
    side=j%2;base=keyed(INPUT_SEED+'|seed-native-owner-'+role,str(j)).randbytes(0xec);c.write(O,base)
    level=j%4;game_mode=(-2,0,1,2,3,6)[j%6];v.mem_write(sc,word(level)+word(game_mode));ba=(-5,1,67,1001)[j//4%4];v.mem_write(bonus,word(ba));v.mem_write(sides+60*side+0x38,word(gauge));ch=keyed(INPUT_SEED+'|gauge-retain',str(j)).randbytes(0x1e0);c.write(gauge,ch)
    ret=c.call(orig,args=[side],pop=0,clobber=j,limit=300000);state=bytearray(c.read(O,0xec));check(ret==O and get(state)==vt and get(state,0xd0)==sides+60*side,'complete ctor, slot1 side binding');put(state,0,0);put(state,0xd0,side)
    check(get(state,0x70)==O+0x60 and get(state,0xb4)==1 and get(state,0xd8)==10 and get(state,0xc0)==MASK and get(state,0x8c)==MASK and get(state,0x98)&1,'clock, child list and parent initial state')
    x=bytearray(ch);put(x,0x38,([12,15,17,20][level] if role=='Saki'else 30)+(2*max(0,min(999,ba))if game_mode<=0 else 0));put(x,0x40,240 if role=='Saki'else 300);check(c.read(gauge,len(x))==x,'whole gauge after true ctor including correct ticks')
    state+=x;tag=role,j
    if R:truth[tag]=state
    else:check(state==truth[tag],str((role,j,'state',mismatch(state,truth[tag]))))
    dig.update(state);counters[role]+=1
  out[mode]=dict(counts=counters,sha256=dig.hexdigest(),types=types)
 return dict(cases=48,executions=144,scope='Actual parent factories, initialized owner, real slot1 and complete two-level COL tables; raw storage allocation endpoint only. Stored vptr and module-specific side-table ptr normalized.',modes=out)
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return go()
if __name__=="__main__":print(json.dumps(evaluate(sys.argv[1])))
