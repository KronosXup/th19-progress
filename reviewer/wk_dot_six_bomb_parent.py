import sys,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from wk_dot_bomb_cohort_fixture import *
FD=0x4100000;S=0x1088;ACT=0x8156d4;CTL=DATA+0x2b000;SIDE=DATA+0x2c000
def test(seed,n):
 p,cs=start();tabs={'0x422c60':['BombSakiInf','0x5a9320']};stats=Counter();bad={};hashes={m:hashlib.sha256() for m in cs}
 for m,c in cs.items():
  c.v.hook_del(c.hook);c.tabs={};c.npath=Counter()
  for hs,(role,rt) in tabs.items():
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
  for h in [0x422c60,0x4eda90,*ROOTS,0x4edab0,TICK,COUNT,FLOAT,LOOK,ERASE,TARGETS,MARKER,ALOOK,0x4ef8e0]:
   if h not in c.addr:continue
   pc=c.addr[h];c.v.hook_add(UC_HOOK_CODE,seen,(c,h),begin=pc,end=pc)
  # Only the three original OS primitives and the terminal original free need a test boundary;
  # the game destructor, vtable, release/lock order and candidate allocator bookkeeping execute.
  guard=c.addr[0x62ad48];c.g=guard;c.heap=None if m=='R' else c.img.symbols['_actor_heap'];c.basevt=0x5a83e0 if m=='R' else c.img.symbols['??_7BombBaseInf@@6B@']
  c.held=False;c.frees=0
  for tgt in [guard,guard+47,c.addr[0x5d1a50]]+([c.heap,c.heap+11] if c.heap else []):c.v.mem_protect(tgt&~4095,4096,3)
  c.v.mem_write(c.addr[0x5d1a50],word(0));c.v.mem_write(0x24,word(41))
  for hs,(role,rt) in tabs.items():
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
 for h in [0x422c60]:
  for j in range(n):
   bs,nt,case=sample(seed,j%2,0x418190);bs=list(map(bytearray,bs));case['rate']=[.5,1.,1.5][j%3]
   # Active and post-effect/post-notification waiting (until duration+9). Frame==duration handled separately.
   dur=case['duration'];finished=(j%2==0);cur=(dur+12 if finished else dur+2);w=clock
   w(bs,BOMB+8,cur,float(cur),j%3,0);setv(bs,BOMB+0x74,32)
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
    draw=c.img.ptr(c.tabs[h]+12);vis=[]
    def live_hook(vm,pc,nb,arg):vis.append((pc,vm.reg_read(CX)))
    draw_h=c.v.hook_add(UC_HOOK_CODE,live_hook,c,begin=draw,end=draw)
    result=c.call(0x4eda90,args=(CTL,),pop=0,clobber=j,limit=180000);c.v.hook_del(draw_h);check(result==1 and vis==[(draw,BOMB)],'true display controller failed')
    ret=c.call(0x4edab0,args=(CTL,),pop=0,clobber=j,limit=180000)
    counts=c.npath;check(ret==1 and counts[0x4edab0]==counts[h]==1,'native virtual dispatch')
    live=cur<dur;check(counts[ERASE]==counts[TARGETS]==counts[MARKER]==int(live),'field or list endpoint skipped')
    check(c.frees==int(finished) and not c.held and get(c.read(c.g+44,4))==0,'free count or unreleased lock')
    if c.heap:check(get(c.read(c.heap+4,4))==int(not finished) and get(c.read(c.heap+8,4))==int(finished),'candidate release bookkeeping')
    check(get(c.read(BOMB,4))==(c.basevt if finished else c.tabs[h]),'actual post-frame vtable')
    if finished:check(c.read(CTL+0x114,8)==bytes(8),'AttackMode reset absent')
    observed=[bytearray(c.read(loc,ln))for _,loc,ln in REGIONS];put(observed[0],BOMB-REGIONS[0][1],0x5a83e0 if finished else h)
    # Native pool writes its expected link-image address to a new actor; verify before translating.
    if live:
     off=0xc4
     check(get(observed[7+side],off)==c.owned+side*60,'side linkage')
     put(observed[7+side],off,side)
    states=[get(c.read(q+0x1044,4))for q,_ in shots]
    clear=int(live and j%7!=0);check(states==[4 if clear else 1,2,1] and get(c.read(FD+0x815708,4))==19+clear,'clearing cases '+repr(states))
    driver=c.read(CTL,0x40);check(get(driver,0x20)==int(fl(137+case['rate'])),'controller clock')
    snap=tuple(map(bytes,observed))+(driver,c.read(CTL+0x100,48),c.read(c.notice,0x22f4),c.read(FD+ACT,0x40))+tuple(c.read(q,S)for q,_ in shots)
    dg=hashlib.sha256(b''.join(snap)).digest();hashes[m].update(dg)
    if m=='R':ref=snap;stats['native-virtual-frames']+=1;stats['field-erasures']+=clear;stats['active-circles']+=int(live);stats['completed-native-release']+=int(finished);stats['routes:'+hex(h)]+=1
    elif ref!=snap:bad.setdefault(m,[]).append([hex(h),j,[(i,mismatch(rr,aa))for i,(rr,aa)in enumerate(zip(ref,snap))if rr!=aa]])
 return dict(frames_per_role=n,source_runs=3*n,controller_calls=6*n,coverage=stats,hashes={m:q.hexdigest()for m,q in hashes.items()},mismatched={m:len(q)for m,q in bad.items()},first={m:q[:1]for m,q in bad.items()},scope='Both real display and update controllers, real Saki slot3 and slot2, post-effect waiting and slot4 destruction including resource release; three clock rates. Original operating system calls and terminal heap only intercepted. The active field has a dedicated 720-case fixture.')
def report(seed,n):
 z=test(seed,n);check(not z['mismatched'] and len(set(z['hashes'].values()))==1 and z['controller_calls']==6*n and z['coverage']['completed-native-release']==n//2,'actual Saki parent lifetime')
 return dict(summary=dict(roots=1,cases=n,invocations=6*n,failures=0),differences={},parent=z)
if __name__=='__main__':print(json.dumps(report(sys.argv[1],int(sys.argv[2]))))
