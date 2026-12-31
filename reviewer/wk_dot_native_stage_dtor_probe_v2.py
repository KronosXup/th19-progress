"""Compiler native deleting destructor, complete scene retirement and explicit external boundaries."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
ROOT=0x40cae0;PARENT=0x4ecd80;S=DATA+0x400;Pool=S+0x5000;Header=S+0xa000;Q0=S+0xd000;Q1=Q0+0x400
def wr(c,p,v):c.v.mem_write(p,word(v))
def rd(c,p):return get(c.read(p,4))
GLOBALS={'q':(0x5d1a24,'_sceneScheduler'),'heap':(0x62ad48,'_allocation_guard'),'qlock':(0x62ad18,'_chain_lock'),'shutdown':(0x62b0ac,'_flagsDuringShutdown'),'am':(0x5d19bc,'_animation'),'current':(0x5d1a3c,'_sceneForeground'),'pending':(0x5d1a38,'_sceneLoading')}
SERVERS={'detach':(0x4d5990,'?detach@StageQueue@@QAEHPAUDrawJob@@@Z'),'lock':(0x46230c,'_enter'),'unlock':(0x46231d,'_leave'),'free':(0x47a4db,'_release'),'handle':(0x40c310,'?dispose@Handle@@QAEXXZ'),'bank':(0x4cdc10,'_stageBankUnload'),'sized':(0x46338c,'??3@YAXPAXI@Z'),'err':(0x4627e2,'_raise_error')}
def init(c):
 c.original=c.mode=='R';c.tb=[0x5a83d0,0x5a7290] if c.original else [c.img.symbols['??_7BackGroundInf@@6B@'],c.img.symbols['??_7TaskInf@@6B@']]
 check(c.img.ptr(c.tb[0])==c.addr[ROOT],'actual compiler generated direct vslot')
 c.g={n:a if c.original else c.img.symbols[b]for n,(a,b)in GLOBALS.items()}
 for a in c.g.values():
  k=a&~4095;check(not c.img.code(k)and not c.img.code(k+4095),'actual global data');c.v.mem_protect(k,4096,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK)
 c.cover={ROOT:set(),PARENT:set()};c.events=[];c.count=Counter();c.held=None;c.j=0
 for k,n in ((ROOT,38),(PARENT,1057 if c.original else c.img.procs[c.addr[PARENT]][0][1])):
  pc=c.addr[k]
  def seen(v,a,size,l):c.cover[l].update(range(a-c.addr[l],a-c.addr[l]+size))
  c.v.hook_add(UC_HOOK_CODE,seen,k,begin=pc,end=pc+n-1)
 def boundary(u,a,z,k):
  st=u.reg_read(SP);cx=u.reg_read(CX);arg=lambda j:rd(c,st+4+4*j);pop=0
  if k=='detach':
   val=(cx,arg(0));pop=4
   if c.j%2:wr(c,c.g['q'],Q1 if rd(c,c.g['q'])==Q0 else Q0)
  elif k in ('lock','unlock'):
   lk=arg(0);check(lk in (c.g['qlock'],c.g['heap']),'actual lock address');val='queue'if lk==c.g['qlock']else 'heap'
   if k=='lock':check(c.held is None,'double lock');c.held=val
   else:check(c.held==val,'unpaired unlock');c.held=None
  elif k=='free':check(c.held=='heap','release outside actual heap lock');val=arg(0)
  elif k=='handle':
   p=arg(0)if c.original else cx;pop=4 if c.original else 0;val=(p-S,rd(c,p));wr(c,p,0)
  elif k=='bank':
   check((cx if c.original else arg(0))==Q0+0x850,'actual resource manager');val=arg(0 if c.original else 1);pop=4 if c.original else 0
  elif k=='sized':
   val=(arg(0),arg(1));check(val==(S,0x3638)and rd(c,S)==c.tb[1],'actual sized destruction/base vptr')
  else:raise ValueError('unexpected error boundary')
  c.events.append((k,val));c.count[k]+=1;u.reg_write(AX,0);u.reg_write(SP,st+4+pop);u.reg_write(IP,rd(c,st))
 for k,(a,b)in SERVERS.items():
  pc=a if c.original else c.img.symbols[b];check(c.img.code(pc),'actual external service code');c.v.hook_add(UC_HOOK_CODE,boundary,k,begin=pc,end=pc)
def scenario(c,seed,j):
 c.j=j;c.events=[];c.held=None
 g=keyed(seed,'stage-retirement/'+str(j));c.write(S-32,g.randbytes(0xb140))
 for k in ('heap','qlock'):c.v.mem_write(c.g[k],bytes(48))
 wr(c,c.g['am'],Q0+0x850);wr(c,c.g['q'],Q0);wr(c,c.g['shutdown'],j%5);wr(c,c.g['current'],S if j%3 else Q1);wr(c,c.g['pending'],S if j%4 else Q0);wr(c,0,MASK)
 wr(c,S,c.tb[0]);wr(c,S+8,0 if j%3 else Q1+60);wr(c,S+12,0 if j%5==2 else Q1+160);wr(c,S+0x3634,0 if j%3==2 else Q0+44)
 wr(c,S+0x35e8,Pool if j%7 else 0);wr(c,S+0x35ec,Header if j%7 or j%2 else 0);c.write(Header+2,struct.pack('<h',j%7-2));wr(c,S+0x362c,Header+1024 if j%3 else 0);wr(c,S+0x3588,0 if j%4==1 else 0x400010);wr(c,S+0x358c,0 if j%4==2 else 0x400001);wr(c,S+0x3624,j-87)
 for base,n in ((S+0x3c4,8),(Pool,5)):
  for k in range(n):
   p=base+k*0x634;wr(c,p+0x55c,0);wr(c,p+0x570,Header+0x800+k*16+(base!=Pool)*0x100 if (k+j)%3 else 0);wr(c,p+0x574,42)
 flag=j%7;rv=c.call(ROOT,ecx=S,args=(flag,),pop=1,limit=1000000,clobber=j)
 check(rd(c,0)==MASK and c.held is None and rv==S and rd(c,S)==c.tb[1] and sum(k=='sized' for k,_ in c.events)==int(bool(flag&1)),'actual destructor return, SEH, flags and base vptr')
 wr(c,S,0)
 return (tuple(c.events),'base',tuple(rd(c,c.g[k])for k in ('current','pending','q')),c.read(S-32,0xb140))
def direct(seed,n,negative=False):
 _,cs=start()
 for c in cs.values():init(c)
 hashes={m:hashlib.sha256()for m in cs};bad={};js=keyed(seed,'stage-retirement cases').sample(range(224,24000),n);paths=Counter()
 for j in js:
  original=None;paths[str(j%7)]+=1
  for m,c in cs.items():
   got=scenario(c,seed,j);hashes[m].update(repr(got).encode())
   if m=='R':original=got
   elif got!=original:
    z=bad.setdefault(m,dict(n=0,first=j));z['n']+=1
 proof={m:dict(body=38,covered=len(c.cover[ROOT]),coverage=sorted(c.cover[ROOT]))for m,c in cs.items()};hs={m:v.hexdigest()for m,v in hashes.items()}
 events={m:dict(c.count)for m,c in cs.items()}
 if not negative:check(not bad and set(hs.values())=={hs['R']}and all(b['coverage']==list(range(38))for b in proof.values())and events['R']==events['A']==events['B'],'actual full deleting destructor')
 result=dict(models=['observed scheduler task detach','observed queue and heap locking','observed heap release and sized delete','observed animation handle disposal','observed stage bank unload'],cases=n,expected=hs['R'],hashes=hs,failures=sum(v['n']for v in bad.values()),blocks=proof,same_observed_blocks=proof['R']==proof['A']==proof['B'],events=events,paths=dict(paths),parent_coverage={m:len(c.cover[PARENT])for m,c in cs.items()})
 return dict(observations={hex(ROOT):result},summary=dict(roots=1,cases=n,invocations=3*n,failures=result['failures']),differences={hex(ROOT):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
