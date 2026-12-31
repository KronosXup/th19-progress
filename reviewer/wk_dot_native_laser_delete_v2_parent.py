"""Actual two-side original round clear through 515BB9 and counterpart controller cleanup, real virtual destructor slot34."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity as ni
inspect_module.mapped=ni.mapped;bare.mapped=ni.mapped
from wk_dot_native_laser_delete_v2_probe import *
CTL=DATA+0x3000;CONTEXT=DATA+0x5000;MEM=DATA+0x6000;OBJECTS=DATA+0x10000;WORLD=DATA+0x40000;MANAGER=0x35000000;CUT=0x515bb9
SERVICES=(0x4f62b0,0x549250,0x413510,0x411df0)
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};events={m:hashlib.sha256()for m in cs};paths=Counter();fail={};sizes={}
 for m,c in cs.items():
  init(c);c.calls0=0;c.logical_sides=0;c.services=[];c.cut=False
  writable(c,c.addr[0x5d1a60],120);writable(c,c.addr[0x5d19bc],4)
  if m=='R':
   c.v.mem_map(MANAGER,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_map(MANAGER+0x64c0000,4096,UC_PROT_READ|UC_PROT_WRITE)
   def side_service(v,a,k,ctx,c0=c):
    sp=v.reg_read(SP);c0.services.append(a);v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,rd(c0,sp))
   for a in SERVICES:c.v.hook_add(UC_HOOK_CODE,side_service,None,begin=a,end=a)
   def stop(v,a,k,ctx,c0=c):c0.cut=True;v.emu_stop()
   c.v.hook_add(UC_HOOK_CODE,stop,None,begin=CUT,end=CUT)
 for j in range(n):
  rng=keyed(seed,'independent two-side laser clear/'+str(j));number=(j%5,(j//5)%5);paths[str(number)]+=1
  salt=[rng.getrandbits(32)for _ in range(10)]
  for m,c in cs.items():
   reset_guard(c);c.services=[];c.cut=False;c.write(CTL,bytes(0x300));c.write(OBJECTS,bytes(0x10000));c.write(WORLD,bytes(0x200));wanted=[];objects=[]
   for side,num in enumerate(number):
    cx=CTL+side*0x100;head=cx+16;wr(c,c.addr[0x5d1a60]+side*60+20,cx);nodes=[]
    for k in range(num):
     ob=OBJECTS+(side*5+k)*0x1000;ln=ob+8;nodes.append(ln);objects.append(ob);wr(c,ob,c.t);wr(c,ln,ob);wr(c,ln+12,head if (j+k+side)%4 else 0)
     s=MEM+32*(side*5+k)if (j+side+k)%3 else 0;wr(c,ob+0x868,s);wr(c,ob+0x800,salt[side*5+k])
     wanted.append(('slot',ob,0))
     if s:wanted.extend([('free',s),('storage-zero',ob)])
     wanted.append(('free',ob))
    for k,ln in enumerate(nodes):
     wr(c,ln+4,nodes[k+1]if k+1<num else 0);wr(c,ln+8,head if k==0 else nodes[k-1])
    wr(c,head+4,nodes[0]if num else 0);wr(c,head+16,nodes[-1]if num else head)
    dep=min((j//9+side)%4,2);wr(c,cx+0x34,dep);wr(c,cx+0x38,num)
    if j%3:wr(c,cx+0x24+4*dep,CONTEXT+side*32)
   def storage_write(v,k,a,n,val,owner):
    if (a-OBJECTS)%0x1000!=0x868:return
    ob=a-0x868
    check(ob in objects and n==4 and val==0 and rd(c,c.g+44)==0,'actual object storage clear after lock release')
    c.history.append(('storage-zero',ob));c.count['storage_clear']+=1
   wh=c.v.hook_add(UC_HOOK_MEM_WRITE,storage_write,None,begin=OBJECTS,end=OBJECTS+0xffff)
   if m=='R':
    wr(c,c.addr[0x5d19bc],MANAGER);wr(c,WORLD+0x140,0x1000);sp=STACK-128;c.v.mem_write(sp,word(STOP));c.v.reg_write(SP,sp);c.v.reg_write(CX,WORLD)
    c.v.emu_start(c.addr[0x515a10],STOP,count=500000)
    check(c.cut and c.v.reg_read(IP)==CUT and rd(c,WORLD+0x140)==0 and c.services==list(SERVICES)*2,'actual original two-side parent through exact original cut')
   else:
    for side in (0,1):c.call(0x515a10,ecx=CTL+side*0x100,limit=500000,clobber=j+side)
   c.v.hook_del(wh);c.calls0+=1 if m=='R'else 2;c.logical_sides+=2;check(c.history==wanted and not c.held and rd(c,c.g+44)==0,'actual both side lists, true virtual base destructor and exact guarded release order')
   for ob in objects:
    check(rd(c,ob)==c.t and rd(c,ob+0x868)==0 and all(rd(c,ob+x)==0 for x in (12,16,20)),'actual removed native link and storage');wr(c,ob,TABLE)
   sample=c.read(CTL,0x200)+c.read(OBJECTS,0x10000);dig[m].update(sample);events[m].update(repr(c.history).encode())
   if m=='R':ref=(sample,list(c.history));sizes[j]=len(objects)
   elif ref!=(sample,c.history):fail.setdefault(hex(ROOT),[]).append((m,j))
 counts={m:dict(c.count)|{'actual_parent_entries':c.calls0,'logical_sides':c.logical_sides}for m,c in cs.items()}
 check(all(v['slot']==v['base']==sum(sizes.values())and v['logical_sides']==2*n and v['actual_parent_entries']==(n if m=='R'else 2*n) for m,v in counts.items()),'actual real slot and base destructor counts')
 hashes={m:x.hexdigest()for m,x in dig.items()};writes={m:x.hexdigest()for m,x in events.items()};check(len(set(writes.values()))==1,'actual all release order')
 return dict(summary=dict(roots=1,cases=n,invocations=sum(x['actual_parent_entries']+x['slot']for x in counts.values()),failures=sum(len(v)for v in fail.values())),hashes=hashes,expected=hashes['R'],writes=writes,differences=fail,counts=counts,paths=dict(paths),real_objects=sum(sizes.values()),scope='Original parent 515A10 to original 515BB9 with four independent side services at their declared terminal observation boundary; candidate two actual LaserController cleanup methods. Both actual native virtual slot/base destructor execute on real intrusive lists; actual storage no-write when null and exactly once after release otherwise; sized/free/OS boundaries only, no whole parent or base body claimed.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
