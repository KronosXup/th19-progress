"""Independent direct true virtual pause-slot cases. Verify all flag bits and ordered writes, including repeated call idempotence."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from wk_dot_parent_eight_suite import obs
from wk_dot_meter_task_lifetime import Run
def run(seed):
 plan=load('plan');h='0x412180';root=int(h,16);baseline={};modes={};O=DATA+0x10000;nodes=[DATA+0x20000+k*0x100 for k in range(3)]
 for m in 'RAB':
  c=Run(m);im=c.img;v=c.v;tab=0x5a8558 if m=='R'else im.symbols['??_7ExtraAttackInf@@6B@'];a=im.ptr(tab+4)
  check(tab+4 in im.reloc and a==(root if m=='R'else im.symbols['?flag_tasks@ExtraAttackInf@@UAEXXZ']),'actual original and native direct pause slot')
  c.addr[root]=a;writes=[];cover=set();dig=hashlib.sha256();counts=collections.Counter()
  def watch(v,kind,addr,n,value,_):
   if O<=addr<O+0x1fc or nodes[0]<=addr<nodes[-1]+40:writes.append((addr,n,value))
  v.hook_add(UC_HOOK_MEM_WRITE,watch)
  for j in range(160):
   k=keyed(seed+'|actual-pause-flag-bits',str(j));obj=bytearray(k.randbytes(0x1fc));put(obj,0,tab);order=[0,1,2]if j%4 else [0,0,2];slots=[nodes[n]for n in order]
   for off,x in zip((8,12,20),slots):put(obj,off,x)
   c.write(O,obj)
   initial=[]
   for i,node in enumerate(nodes):
    state=bytearray(k.randbytes(40));put(state,4,k.randrange(1<<32));c.write(node,state);initial.append(bytes(state))
   state=[bytearray(x)for x in initial]
   for repeat in range(2):
    writes.clear();c.blocks.clear();c.call(root,ecx=O,args=[],clobber=j+repeat,limit=1000)
    exp=[]
    for ix in order:
     old=get(state[ix],4);put(state[ix],4,old|2);exp.append((nodes[ix]+4,4,old|2))
    check(writes==exp and c.read(O,0x1fc)==bytes(obj)and [c.read(n,40)for n in nodes]==[bytes(x)for x in state],'actual flag writes in source-owned task order, including repeated and shared slot')
    for x,n in c.blocks:cover.update(y-a for y in range(x,x+n)if a<=y<a+22)
    result=(tuple(writes),tuple(bytes(x)for x in state));dig.update(repr(result).encode());counts['calls']+=1;counts['aliased']+=int(order[0]==order[1]);counts['repeat']+=repeat
    if m=='R':baseline[j,repeat]=result
    else:check(result==baseline[j,repeat],'actual independent direct pause state')
  modes[m]=dict(sha=dig.hexdigest(),coverage=sorted(cover),paths=counts)
 res={h:obs(plan,h,320,modes['R']['paths'],{m:modes[m]['sha']for m in 'RAB'},{m:modes[m]['coverage']for m in 'RAB'})}
 return dict(summary=dict(roots=1,cases=320,invocations=960,failures=0),observations=res,differences={},direct=modes)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
