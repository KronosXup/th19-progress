"""Use the frozen shifts numeric model and fixtures, exercising just the two real timed callbacks and their native RNG/Clock/lock paths. No unrelated rendering symbol is modeled."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from shifts_ieee import *
ROOTS=(0x4ba010,0x4ba250)
def configure(c):
 v=c.v;g=c.addr[GRAPH]
 for base,n in [(0,4096),(BANK&~4095,8192),(RING&~4095,4096)]:v.mem_map(base,n,UC_PROT_READ|UC_PROT_WRITE)
 v.mem_map(PORT,8192,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*8192)
 v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
 for k,n in [(GRAPH,G),(RNG,24),(LOCK,48)]:
  lo=c.addr[k];check(lo>=c.img.code_end,'nonwritable location');v.mem_protect(lo&~4095,((lo+n+4095)&~4095)-(lo&~4095),UC_PROT_READ|UC_PROT_WRITE)
 check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'speed reference')
 c.logs=[];c.bad=[];c.trace=[];c.depth=0;c.held=False;c.os=Counter()
 def guard(vm,t,p,n,val,_):
  if STACK-65536<=p and p+n<=STACK:return
  if p==0 and n==4:return
  if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:return
  for base,size,region in c.allowed:
   if base<=p and p+n<=base+size:c.trace.append((region,p-base,n,val&((1<<(8*n))-1)));return
  c.bad.append((hex(p),n))
 v.hook_add(UC_HOOK_MEM_WRITE,guard)
 def observe(vm,p,n,k):
  sp=v.reg_read(SP);cx=v.reg_read(CX)
  if k in (ENTER,LEAVE):
   check(get(c.read(sp+4,4))==c.addr[LOCK],'foreign lock');c.depth+=1 if k==ENTER else -1;check(c.depth==int(k==ENTER),'lock depth');c.logs.append((k,))
  elif k==NEXT:
   check(cx==c.addr[RNG],'foreign RNG');c.logs.append((k,get(c.read(cx+4,4)),c.read(OBJ+0x30,20).hex()))
  elif k==TICK:
   check(cx==OBJ+0x30,'foreign tick');c.logs.append((k,c.read(OBJ+0x18,44).hex()))
 for k in (ENTER,LEAVE,NEXT,TICK):
  p=c.addr[k];v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
 if c.mode=='R':
  def os(v,p,n,k):
   sp=v.reg_read(SP)
   if k:
    check(get(c.read(sp+4,4))==LOCK+8 and c.held==(k==2),'OS lock mismatch');c.held=k==1
   c.os[k]+=1;v.reg_write(AX,41 if not k else 0);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
  for j,name in enumerate(KERNEL):
   q=[a for a,item in c.img.imports.items()if item==('kernel32.dll',name)];check(len(q)==1,'actual OS entry');p=NATIVE+16*j;v.mem_write(q[0],word(p));v.hook_add(UC_HOOK_CODE,os,j,begin=p,end=p)
def prepare_only(c,st,cfg):
 data,view,stream,env=st;v=c.v;g=c.addr[GRAPH];c.write(DATA,data)
 for k,d in [(RNG,stream),(LOCK,INIT),(GRAPH,paint(view,0x904,g+get(view,0x904))),(SLOTS,word(c.addr[SPEED]if cfg['hook']else 0)),(SPEED,word(cfg['rate'])),(PAUSE,word(cfg['paused'])),(ENDING,word(cfg['end'])),(SCALE,word(cfg['scale']))]:v.mem_write(c.addr[k],d)
 # Unused remote fixture guards are retained byte-for-byte to reproduce the old numeric observer's hash.
 v.mem_write(BANK,env[:20]);v.mem_write(COUNT,env[20:24]);v.mem_write(RING,env[24:])
def call_only(c,a,cfg,j):
 g=c.addr[GRAPH];stream=c.addr[RNG];c.logs.clear();c.trace.clear();c.os.clear()
 c.allowed=[(OBJ+0x18,4,'alpha'),(OBJ+0x20,4,'repeats'),(OBJ+0x30,20,'timer'),(stream+4,4,'seed'),(stream+20,4,'last')]+[(g+at+0x14c,24,'view'+str(j))for j,at in enumerate(ACTIVE)]
 ret=c.call(a,args=(OBJ,),pop=0,clobber=j);check(not c.depth and not c.held and c.read(c.addr[LOCK],48)==INIT,'lock state')
 if c.mode=='R':
  draws=sum(t[0]==NEXT for t in c.logs);check(c.os[1]==c.os[2]==draws and bool(c.os[0])==bool(draws),'OS draw count')
 for k,d in [(SPEED,word(cfg['rate'])),(SLOTS,word(c.addr[SPEED]if cfg['hook']else 0)),(PAUSE,word(cfg['paused'])),(ENDING,word(cfg['end'])),(SCALE,word(cfg['scale']))]:check(c.read(c.addr[k],len(d))==d,'input global changed')
 return snapshot(c),ret,list(c.logs),list(c.trace)
def run_shake(seed,n):
 plan,cpus=start();obs={};errors={};failures=0
 for c in cpus.values():configure(c)
 for a in ROOTS:
  h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];stats=Counter();expect=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
  for j in range(n):
   state,cfg=fixture(r,j,a);wanted,ret,events,tags=simulate(a,state,cfg);stats.update(tags)
   for m,c in cpus.items():
    prepare_only(c,state,cfg);result,value,observed,writes=call_only(c,a,cfg,j)
    if m=='R':reference_trace=writes;prediction=pack(wanted,ret,events,reference_trace);expect.update(prediction)
    actual=pack(result,value,observed,writes);hashes[m].update(actual)
    if actual!=prediction or c.bad:
     fails+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=mismatch(actual,prediction),ret=[value,ret],outside=c.bad[:3],writes=[writes,reference_trace]if writes!=reference_trace else None));c.bad.clear()
  blocks={m:coverage(c,plan,a)for m,c in cpus.items()};obs[h]=dict(cases=n,failures=fails,paths=stats,models=row['details']['models'],expected=expect.hexdigest(),hashes={m:b.hexdigest()for m,b in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B']);failures+=fails
 return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=failures),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run_shake(sys.argv[1],int(sys.argv[2]))))
