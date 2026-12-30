import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
H=0x4f55c0;F=0x4100000;VIEW_DATA=F+0x815700
SHOT=DATA+0x24000;SIDE=DATA+0x27000;ALERT=DATA+0x27100;PLAYER=DATA+0x30000
PANEL=DATA+0x40000;BUF=DATA+0x4a000;GUARD_ALLOC=0x62ad48;NEW=0x47a4d0;META=BUF+0x800
def alloc_setup(c):
 owner=c.addr[GUARD_ALLOC];arena=META if c.mode=='R' else c.img.symbols['_arena'];c.mutex[owner]=2
 for addr in (owner,arena):
  check(not c.img.code(addr),'data only');c.v.mem_protect(addr&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
 c.regions += [(PANEL,0x9040),(BUF,0x180),(owner,48),(arena,12)]
 if c.mode=='R':
  def alloc(v,p,n,user):
   sp=v.reg_read(SP);count=get(c.read(sp+4,4));pc=get(c.read(sp,4));check(c.img.code(pc) and get(c.read(owner+40,4))==41 and count==0x108,'allocator contract')
   check(get(c.read(arena+8,4))==0,'allocation repeated');v.mem_write(arena+8,word(count));v.reg_write(AX,BUF);v.reg_write(SP,sp+4);v.reg_write(IP,pc)
  addr=c.addr[NEW];c.v.hook_add(UC_HOOK_CODE,alloc,begin=addr,end=addr)
def generate(j):
 j=j*3+1
 b,g,_,_,info=seed_state('impact.live.1070',j,CREATE);r=keyed('impact.1070',str(j))
 reg=(bytearray(0x1090),bytearray(60),bytearray(0x90),bytearray(0x14c48),bytearray(0x20));sh,side,alert,pl,field=reg
 put(side,0,F);put(side,4,PLAYER);put(side,24,ALERT);put(field,12,ORIGIN)
 for o,val in [(0x10,2|0x400),(0x1084,SIDE),(0x1044,1),(0x690,info['chosen']),(0x698,2),(0x694,(j*0x1234500+31)&0xffffffff),(0x674,fbits(12.)),(0x678,fbits(10.)),(0x18+0x2c,0xffffffff),(0x18+0x4c0,1),(0x1080,0)]:put(sh,o,val)
 for k in range(3):
  val=fbits(r.uniform(-8,8));put(sh,0x650+k*4,val);put(pl,0x68c+k*4,val);put(sh,0x65c+k*4,fbits(r.uniform(-5.,5.)))
 put(pl,0x2078,11);put(pl,0x14c44,SIDE);put(pl,0x20cc,fbits(6));put(pl,0x20d0,fbits(6))
 put(side,0x28,PANEL)
 panel=bytearray(0x9040);put(panel,0x10,ORIGIN);put(panel,0x9038,j%2);b=list(b)
 bank=bytearray(b[3]);put(bank,SCRIPTS-ORIGIN,CODE)
 # The stock creation seed prepares only its selected template. Kind 4 requests template 0 too.
 t=ORIGINALS-ORIGIN;n=info['chosen'];bank[t:t+WIDTH]=bank[t+n*WIDTH:t+(n+1)*WIDTH];put(bank,t+0x28,0)
 b[3]=bytes(bank)
 return (*b,*(bytes(x)for x in reg),bytes(panel),b'~'*0x180,LOCK_INIT,word(BUF)+word(0x180)+word(0)),g
def go(n):
 _,cs=start();counts=Counter();wrong=Counter();first={}
 for c in cs.values():
  setup(c);c.v.mem_map(VIEW_DATA&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.regions += [(SHOT,0x1090),(SIDE,60),(ALERT,0x90),(PLAYER,0x14c48),(VIEW_DATA,0x20)]
  alloc_setup(c);c.v.mem_write(c.addr[0x5d1a50],word(0))
 for j in range(n):
  b,g=generate(j);outs={}
  for m,c in cs.items():
   try:
    start_frame(c,b,g);outs[m]=perform(c,dict(addr=H,ecx=SHOT,clobber=j,limit=170000),0)
   except Exception as ex:outs[m]=None;wrong[m+' fault']+=1;first.setdefault(m+' fault',[j,str(ex)])
  ref=outs['R']
  if ref:
   counts['retail calls spawning object']+=sum(ev[0]=='create' for ev in ref[1]);counts['retail secondary contact allocation']+=get(ref[0][-1],8)==0x108;counts['retail color transferred']+=get(ref[0][-3],0xa0)==get(b[9],0x694);counts['retail state3']+=get(ref[0][9],0x1044)==3
   counts['retail 30-frame interpolation']+=get(ref[0][0],mark(4)+0xe0)==30 and get(ref[0][0],mark(4)+0xe4)==6
  if ref and ref==outs['A']==outs['B']:counts['equal']+=1
  elif ref:
   for m in 'AB':
    if outs[m] and outs[m]!=ref:
     wrong[m+' diff']+=1;first.setdefault(m+' diff',[j,reason(ref,outs[m])])
 return dict(cases=n,calls=sum(c.calls for c in cs.values()),counts=counts,wrong=wrong,first=first,scope='protected live player hit triggers field state3, actual free slot allocation/VM setup, mode1 signal, full interpolation and manager/actor state; mode2 with a second real pool slot, game init callback, guarded heap and color')

if __name__=='__main__':
    result=go(48)
    checks=result.get('counts',{})
    errors=result.get('different',0)+checks.get('different',0)+sum(result.get('exceptions',{}).values())+sum(result.get('wrong',{}).values())
    equal=checks.get('equal',result.get('equal',0))
    assert result.get('n',result.get('cases'))==48
    if equal!=48:errors+=1
    print(json.dumps(dict(summary=dict(roots=1,cases=48,invocations=result['calls'],failures=errors),differences=result.get('first',{}) if errors else {},details=result)))
