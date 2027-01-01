"""Actual native controller. Child slot11 is a controlled argument observer."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
H=0x5303f0;ctrl=DATA+0x100;nodes=DATA+0x500;objects=DATA+0x900;tab=DATA+0x1800;pp=DATA+0x2000;dim=pp+64;hook=0x0f277000
def go(seed,n):
 p,cs=start();hashes={m:hashlib.sha256()for m in cs};summary=Counter();errors={}
 for m,c in cs.items():
  c.write(tab+44,word(hook));c.v.mem_map(hook,4096,UC_PROT_READ|UC_PROT_EXEC);c.hit=set();c.seq=set()
  def block(v,pc,k,c):
   c.seq.add((pc-c.addr[H],k));c.hit.update(range(pc-c.addr[H],pc-c.addr[H]+k))
  c.v.hook_add(UC_HOOK_BLOCK,block,c,begin=c.addr[H],end=c.addr[H]+205)
  def endpoint(v,pc,k,c):
   sp=v.reg_read(SP);ob=v.reg_read(CX);idx=(ob-objects)//0x100
   check(ob==objects+idx*0x100 and 0<=idx<c.count,'actual observed child identity')
   ap=list(struct.unpack('<5I',c.read(sp+4,20)));check(ap==[pp,dim,c.angle,0,1],'actual geometry/angle and fixed arguments')
   di=get(c.read(ctrl+52,4));cur=get(c.read(ctrl+36+di*4,4));c.actual.append((idx,di,cur))
   if c.mut and len(c.actual)==1 and cur:
    c.v.mem_write(ctrl+36+di*4,c.read(cur+4,4));c.mut_hits+=1
   v.reg_write(AX,c.rvals[idx]&MASK);v.reg_write(CX,0x9acb11);v.reg_write(DX,0x823418);v.reg_write(X0+1,0xdeadcafe);v.reg_write(SP,sp+24);v.reg_write(IP,get(c.read(sp,4)))
  c.v.hook_add(UC_HOOK_CODE,endpoint,c,begin=hook,end=hook)
  def watch(v,acc,addr,z,val,c):c.writes.append((addr-ctrl,z,val&((1<<(8*z))-1)))
  c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c,begin=ctrl,end=ctrl+0x85)
 rng=keyed(seed,'actual rectangle direct and nested list cursor')
 for j in range(n):
  count=j%6;depth=(j//3)%4;busy=(j//7)%2;mut=(j//5)%3==1
  state=bytearray(rng.randbytes(0x80));nextptr=lambda i:nodes+0x20*i if i<count else 0
  for k in range(4):put(state,36+k*4,0 if k==depth else(nextptr(rng.randrange(6))if j%3 else 0))
  put(state,52,depth);put(state,20,nextptr(0));put(state,36+4*depth,nodes+0x300 if busy else 0)
  cases=[];rvals=[];flags=[]
  for k in range(count):
   st=rng.choice([0,1,1,2,0xffffffff]);f=rng.choice([0,1,3,6,0xffff]);flags.append(st!=1 and f&1);cases.append((f,st));rvals.append(rng.choice([-45,-1,0,2,0x7ffffffe,0x70001234]))
  angle=get(rng.randbytes(4));x,y=rng.randbytes(12),rng.randbytes(12);expected=bytearray(state);di=min(3,depth+int(bool(busy)));exp=[];ans=0;k=0
  while k<count:
   cn=nextptr(k+1)
   if flags[k]:
    exp.append((k,di,cn));ans+=rvals[k]
    if mut and len(exp)==1 and cn:k+=1
   k+=1
  put(expected,36+di*4,0);put(expected,52,max(0,di-1));expected[64:88]=x+y
  for m,c in cs.items():
   c.write(ctrl,state);c.write(pp,x);c.write(dim,y);c.actual=[];c.writes=[];c.count=count;c.angle=angle;c.rvals=rvals;c.mut=mut;c.mut_hits=0
   for k,(f,st)in enumerate(cases):
    ob=objects+k*0x100;node=nodes+k*0x20;c.write(node,word(ob)+word(nextptr(k+1)));c.write(ob,word(tab));c.write(ob+24,word(f)+word(st))
   ret=c.call(H,ecx=ctrl,args=(pp,dim,0,1),fp=(0,0,0,angle),clobber=j,limit=5000)
   state_got=c.read(ctrl,len(expected));z=(state_got,list(c.writes),list(c.actual),ret)
   check(c.read(pp,12)==x and c.read(dim,12)==y,'read only source geometry')
   if m=='R':
    check(state_got==bytes(expected)and c.actual==exp and ret==ans&MASK,'independently expected original controller state/visits/accumulator')
    orig=z;summary['virtual calls']+=len(c.actual);summary['nested cursor']+=int(bool(busy));summary['empty chain']+=int(not count);summary['filtered']+=count-sum(1 for f in flags if f);summary['callback removed queued next']+=c.mut_hits
   elif z!=orig:
    stat=errors.setdefault(m,{'cases':0,'first':None});stat['cases']+=1
    if stat['first']is None:stat['first']=dict(case=j,memory=mismatch(orig[0],state_got),same_writes=orig[1]==z[1],same_children=orig[2]==z[2],same_result=orig[3]==ret)
   hashes[m].update(hashlib.sha256(repr(z).encode()).digest());c.blocks.clear()
 blocks={m:dict(blocks=sorted(c.seq),covered=len(c.hit),body=206)for m,c in cs.items()};dig={m:x.hexdigest()for m,x in hashes.items()}
 z=dict(cases=n,paths=dict(summary),models=['Actual nested rectangle list controller; virtual child argument/return and mutation observer only.'],failures=sum(v['cases']for v in errors.values()),expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=z['failures']),observations={hex(H):z},differences={hex(H):errors}if errors else{})
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]))))
