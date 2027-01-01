import sys,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_dot_bomb_cohort_fixture import *
FD=0x4100000;S=0x1088;ACT=0x8156d4;CTL=DATA+0x2b000;SIDE=DATA+0x2c000
def test(seed,n):
 p,cs=start();tabs={'0x422c60': ['BombSakiInf', '0x5a9320', 312], '0x53c510': ['BombReimuInf', '0x5a8b50', 300], '0x53d9b0': ['BombMarisaInf', '0x5a8c28', 252], '0x418190': ['BombSanaeInf', '0x5a8ca0', 300], '0x53fac0': ['BombAunInf', '0x5a8e68', 308], '0x541b10': ['BombSeiranInf', '0x5a8f90', 300]};stats=Counter();bad={};hashes={m:hashlib.sha256() for m in cs}
 roots={0x422c60:0x4244c0,0x53c510:0x417060,0x53d9b0:0x417e70,0x418190:0x417060,0x53fac0:0x41aa60,0x541b10:0x417060};unique=set(roots.values());by={r:{m:hashlib.sha256()for m in cs}for r in unique};bs0={r:{m:set()for m in cs}for r in unique};copies={m:{}for m in cs}
 for m,c in cs.items():
  c.v.hook_del(c.hook);c.tabs={};c.npath=Counter()
  for hs,(role,rt,owned_size) in tabs.items():
   h=int(hs,16);vt=int(rt,16) if m=='R' else c.img.symbols['??_7'+role+'@@6B@']
   check(c.img.ptr(vt+8)==c.addr[h] and vt+8 in c.img.reloc,'incorrect actual slot2')
   c.tabs[h]=vt
  c.owned=c.addr[SG]-48;c.notice=c.addr[NG]
  for loc,size in [(c.owned,120),(c.notice,0x22f4),(c.addr[SPEED],4),(c.addr[ANM],4)]:
   c.v.mem_protect(loc&~4095,((loc+size+4095)&~4095)-(loc&~4095),3)
  c.v.mem_map(FD,0x816000,3);c.v.mem_map(0,4096,3);c.v.mem_write(0,word(MASK)); c.v.mem_write(c.addr[ANM],word(MAN))
  c.v.mem_write(c.addr[SPEED],word(fbits(1.)))
  def seen(vm,pc,sz,payload):
   c,k=payload;c.npath[k]+=1
  for h in [*ROOTS,0x4edab0,TICK,COUNT,FLOAT,LOOK,ERASE,TARGETS,MARKER,ALOOK,0x4ef8e0]:
   if h not in c.addr:continue
   pc=c.addr[h];c.v.hook_add(UC_HOOK_CODE,seen,(c,h),begin=pc,end=pc)
  # Only the three original OS primitives and the terminal original free need a test boundary;
  # the game destructor, vtable, release/lock order and candidate allocator bookkeeping execute.
  guard=c.addr[0x62ad48];c.g=guard;c.heap=None if m=='R' else c.img.symbols['_actor_heap'];c.basevt=0x5a83e0 if m=='R' else c.img.symbols['??_7BombBaseInf@@6B@']
  c.held=False;c.frees=0
  for tgt in [guard,guard+47,c.addr[0x5d1a50]]+([c.heap,c.heap+11] if c.heap else []):c.v.mem_protect(tgt&~4095,4096,3)
  c.v.mem_write(c.addr[0x5d1a50],word(0));c.v.mem_write(0x24,word(41))
  for hs,(role,rt,owned_size) in tabs.items():
   h=int(hs,16);vt=c.tabs[h];to=c.img.ptr(vt+16);check(c.img.code(to),'retirement slot missing')
   if m!='R':check(to==c.img.symbols['?retire@'+role+'@@UAEHXZ'],'wrong retirement override')
  def freed(v,p,n,c):
   sp=v.reg_read(SP);check(get(c.read(sp+4,4))==BOMB and get(c.read(BOMB,4))==c.basevt and get(c.read(c.g+40,4))==41 and get(c.read(c.g+44,4))==1,'release ownership or base type')
   c.frees+=1
   if c.mode=='R':v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
  pc=c.addr[0x4633ed];c.v.hook_add(UC_HOOK_CODE,freed,c,begin=pc,end=pc)
  if m=='R':
   port=0x3500000;c.v.mem_map(port,4096,5)
   def os(v,p,n,arg):
    c,k=arg;sp=v.reg_read(SP);cnt=0
    if k==0:ret=41
    else:
     check(get(c.read(sp+4,4))==c.g+8 and c.held==(k==2),'unexpected OS lock')
     c.held=k==1;cnt=1;ret=0
    v.reg_write(AX,ret);v.reg_write(SP,sp+4+4*cnt);v.reg_write(IP,get(c.read(sp,4)))
   for i,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
    slot,=[a for a,(lib,q)in c.img.imports.items() if lib=='kernel32.dll'and q==name]
    pc=port+i*16;c.v.mem_write(slot,word(pc));c.v.hook_add(UC_HOOK_CODE,os,(c,i),begin=pc,end=pc)
 for h in map(lambda x:int(x,16),tabs):
  for j in range(n):
   bs,nt,case=sample(seed,j%2,0x418190);bs=list(map(bytearray,bs));case['rate']=[.5,1.,1.5][j%3]
   # Active and post-effect/post-notification waiting (until duration+9). Frame==duration handled separately.
   dur=case['duration'];finished=(j%4==2);cur=(dur+12 if finished else dur+2 if j%4==3 else 3);w=clock
   w(bs,BOMB+8,cur,float(cur),j%3,0)
   for off,lev in ((0xc8,12.+j%4),(0xf8,6.+j%3)):
    scalar(bs,BOMB+off,lev,lev,0,0,cur,case['rate'])
   setv(bs,BOMB+0xc4,SIDE);setv(bs,TARGET+0x14,0);setv(bs,TARGET+0x34,0)
   for i in range(4):setv(bs,TARGET+0x24+4*i,0)
   side=case['side'];objs=[0,2,5];ori=(PLAYER+0x68c if h==0x53c510 else BOMB+0x30)
   x,y,z=struct.unpack('<fff',getbytes(bs,ori,12))
   shots=[]
   for k,ix in enumerate(objs):
    body=bytearray(S);q=FD+0x60+ix*S
    for off,v in [(0,q),(4,(FD+0x60+objs[k+1]*S)if k+1<len(objs)else 0),(8,(FD+0x60+objs[k-1]*S)if k else FD+ACT),(12,FD+ACT),
                  (0x10,0x200),(0x14,1 if k==2 else 0),(0x1044,1+k%2),(0x1084,SIDE),(0x1080,side),(0x690,MASK),
                  (0x674,fbits(3.)),(0xfd4,fbits(1.)),(0x650,fbits(x if k!=1 else x+255)),(0x654,fbits(y)),(0x658,fbits(z)),(0x18+0x2c,MASK),(0x18+0x4c0,1),(0x698,22),(0x690,MASK)]:put(body,off,v)
    shots.append((q,body))
   for m,c in cs.items():
    v=c.v;c.npath.clear();setv(bs,BOMB,c.tabs[h]);setv(bs,BOMB+0xc4,SIDE)
    for (_,ptr,_),buf in zip(REGIONS,bs):v.mem_write(ptr,bytes(buf))
    v.mem_write(c.addr[SPEED],word(fbits(case['rate'])));v.mem_write(c.notice,nt)
    ds=bytearray(60);put(ds,0,FD);put(ds,4,PLAYER);put(ds,0x14,TARGET);put(ds,0x1c,CTL+0x100);put(ds,0x2c,METER);put(ds,48,POOLS[side]);v.mem_write(SIDE,bytes(ds))
    machine=bytearray(120)
    for ix in (0,1):put(machine,ix*60+48,POOLS[ix])
    v.mem_write(c.owned,bytes(machine));v.mem_write(FD+0x815720,word(SIDE))
    v.mem_write(FD+ACT,bytes(0x40));v.mem_write(FD+ACT+4,word(shots[0][0] if j%7 else 0));v.mem_write(FD+ACT+16,word(shots[-1][0]));v.mem_write(FD+0x815708,word(19))
    for q,body in shots:v.mem_write(q,bytes(body))
    d=bytearray(0x40);put(d,0x14,BOMB);put(d,0x38,side);put(d,0x1c+4,137);put(d,0x1c+8,fbits(137.));put(d,0x3c,SIDE);v.mem_write(CTL,bytes(d))
    v.mem_write(c.g,word(0x101)+bytes(36)+word(-1)+word(0));v.mem_write(CTL+0x100,bytes(range(48)))
    if c.heap:v.mem_write(c.heap,word(BOMB)+word(1)+word(0))
    c.frees=0
    at=c.tabs[h];dtor=c.img.ptr(at);flag=[0,1,2,3][j%4];calls=[]
    root=roots[h];row=p['procedures'][hex(root)];check(at in c.img.reloc and c.img.code(dtor),'actual native scalar dtor slot')
    if m=='R':check(dtor==root,'original true shared class dtor')
    else:check([x[1]for x in c.img.procs[dtor]]==[row['pdb']],'real compiled dtor full native PDB')
    copies[m][hex(h)]=hex(dtor if m=='R' else dtor-c.img.base)
    def actual_code(vm,pc,n,unused):bs0[root][m].update(range(pc-dtor,pc-dtor+n))
    track=c.v.hook_add(UC_HOOK_CODE,actual_code,begin=dtor,end=dtor+row['length']-1)

    base_dtor=0x4ed640 if m=='R' else c.img.symbols['??1BombBaseInf@@UAE@XZ']
    sized=0x46338c if m=='R' else c.img.symbols['??3@YAXPAXI@Z']
    def visit(v,pc,sz,c):calls.append(('base',v.reg_read(CX)))
    def drop(v,pc,sz,c):
     sp=v.reg_read(SP);ptr=get(c.read(sp+4,4));size=get(c.read(sp+8,4))
     check(get(c.read(ptr,4))==c.basevt,'original type erased before sized release')
     calls.append(('release',ptr,size));v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
    db=c.v.hook_add(UC_HOOK_CODE,visit,c,begin=base_dtor,end=base_dtor)
    dd=c.v.hook_add(UC_HOOK_CODE,drop,c,begin=sized,end=sized);c.addr[0xf010005]=dtor
    ret=c.call(0xf010005,ecx=BOMB,args=(flag,),clobber=j,limit=180000);c.v.hook_del(db);c.v.hook_del(dd);c.v.hook_del(track)
    expect=[('base',BOMB)]+([('release',BOMB,tabs[hex(h)][2])] if flag&1 else [])
    check(ret==BOMB and calls==expect and get(c.read(BOMB,4))==c.basevt,'genuine concrete class destruction and conditional sized release')
    check(c.read(CTL+0x114,8)==bytes(8),'owner reset')
    obs=[bytearray(c.read(loc,ln))for _,loc,ln in REGIONS];put(obs[0],BOMB-REGIONS[0][1],0x5a83e0);snap=tuple(map(bytes,obs))+(c.read(CTL+0x100,48),c.read(c.notice,0x22f4))
    hashes[m].update(hashlib.sha256(b''.join(snap)).digest());by[root][m].update(hashlib.sha256(b''.join(snap)+repr(calls).encode()).digest())
    if m=='R':ref=snap;stats['sized-deallocation' if flag&1 else 'destroy-only']+=1
    else:check(snap==ref,'full region mismatch')
 obs={}
 for r in unique:
  h=hex(r);length=p['procedures'][h]['length'];blocks={m:dict(body=length,covered=len(z),offsets=sorted(z))for m,z in bs0[r].items()};dig={m:v.hexdigest()for m,v in by[r].items()}
  check(blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==length and len(set(dig.values()))==1,'actual complete matching virtual deletion')
  obs[h]=dict(cases=n*sum(v==r for v in roots.values()),models=p['procedures'][h]['details']['models'],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True)
 return dict(summary=dict(roots=len(unique),cases=n*len(tabs),invocations=3*n*len(tabs),failures=0),observations=obs,differences={},paths=stats)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
