"""Three actual original direct native virtual slots; independent ordered memory effects and complete local object/queue state."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity as ni
inspect_module.mapped=ni.mapped;bare.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
BASE=DATA+0x1000;SIZE=0x4000;OBJ=BASE+0x1000;OWNER=BASE+0x100;PREV=BASE+0x180;NEXT=BASE+0x1c0;EXT=BASE+0x3000;NODE=OBJ+8
H={0x416160:(0x5a88ec,0,'LaserDataInf',25),0x4161a0:(0x5a88ec,9,'LaserDataInf',82),0x415a00:(0x5a873c,0,'LaserInfiniteInf',44)}
def tables(c):
 for h,(table,s,cl,n)in H.items():
  t=c.addr[table];check(ni.rtti(c.img,t)=='.?AV'+cl+'@@' and t+4*s in c.img.reloc and c.img.ptr(t+4*s)==c.addr[h],'actual native direct slot identity '+hex(h))
def w32(buf,addr,val):put(buf,addr-BASE,val)
def r32(buf,addr):return get(buf,addr-BASE)
def plan_case(seed,h,j):
 rng=keyed(seed,'independent native laser slot/'+hex(h)+'/'+str(j));fixture=bytearray(rng.randbytes(SIZE));t=H[h][0];w32(fixture,OBJ,t);trace=[]
 if h==0x4161a0:
  mask=j%16;alias=j//16%3;owner=OWNER if mask&1 else 0;tail=NODE if mask&2 else PREV
  prev=PREV if mask&4 else 0;nextp=NEXT if mask&8 else 0
  if alias==1 and prev and nextp:nextp=prev
  if alias==2:
   if prev:prev=NODE
   if nextp:nextp=NODE
  w32(fixture,NODE+4,nextp);w32(fixture,NODE+8,prev);w32(fixture,NODE+12,owner);w32(fixture,OWNER+16,tail)
  expected=bytearray(fixture)
  def sw(a,v):trace.append((a,4,v));w32(expected,a,v)
  # Read in the same sequence as the actual original instructions, including deliberate alias fixtures.
  own=r32(expected,NODE+12)
  if own and r32(expected,own+16)==NODE:sw(own+16,r32(expected,NODE+8))
  nxt=r32(expected,NODE+4)
  if nxt:sw(nxt+8,r32(expected,NODE+8))
  prv=r32(expected,NODE+8)
  if prv:sw(prv+4,r32(expected,NODE+4))
  sw(NODE+4,0);sw(NODE+8,0);sw(NODE+12,0)
  return fixture,expected,trace,(),0,str((mask,alias))
 aliases=(EXT,OBJ+0x58,OBJ+0x5c,OBJ+0x60,OBJ+0x64,OBJ+0x68,OBJ+0x6c,OBJ+0x884,OBJ+0x888,OBJ+0x88c,OBJ+0x890,OBJ+0x894)
 a=aliases[j%len(aliases)]
 bits=(0,0x80000000,0x7f800000,0xff800000,0x7fc12345,0xffcabcde,1,0x807fffff,rng.getrandbits(32),rng.getrandbits(32))
 for k in range(3):w32(fixture,a+k*4,bits[(j//12+3*k)%len(bits)])
 expected=bytearray(fixture)
 def copyq(src,dest):
  v=expected[src-BASE:src-BASE+8];trace.append((dest,8,int.from_bytes(v,'little')));expected[dest-BASE:dest-BASE+8]=v
 def sw(a,v):trace.append((a,4,v));w32(expected,a,v)
 copyq(a,OBJ+0x60);z=r32(expected,a+8);sw(OBJ+0x68,z)
 if h==0x415a00:copyq(OBJ+0x60,OBJ+0x888);sw(OBJ+0x890,z)
 return fixture,expected,trace,(a,),z,str(j%len(aliases))
def run(seed,n):
 q,cs=start();observations={};fail={};counts={}
 for c in cs.values():tables(c)
 for h,(table,s,cl,body)in H.items():
  digest={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};paths=Counter();hooks={}
  starts={m:c.addr[h]for m,c in cs.items()}
  for m,c in cs.items():
   def coverage(v,a,n,ctx):covers[ctx].update(range(a-starts[ctx],a-starts[ctx]+n))
   hooks[m]=c.v.hook_add(UC_HOOK_CODE,coverage,m,begin=starts[m],end=starts[m]+body-1)
  for j in range(n):
   fixture,expected,order,args,rv,path=plan_case(seed,h,j)
   for m,c in cs.items():
    t=c.addr[table];c.write(BASE,paint(fixture,OBJ-BASE,t));trace=[]
    def w(v,k,a,n,val,_):trace.append((a,n,val&((1<<(8*n))-1)))
    wh=c.v.hook_add(UC_HOOK_MEM_WRITE,w,None,begin=BASE,end=BASE+SIZE-1)
    check(get(c.read(OBJ,4))==t and c.img.ptr(t+4*s)==c.addr[h],'actual object selected genuine native slot')
    x=c.call(h,ecx=OBJ,args=args,clobber=j,limit=15000);c.v.hook_del(wh)
    actual=paint(c.read(BASE,SIZE),OBJ-BASE,table);check(actual==bytes(expected)and trace==order and x==rv,'actual full fixture, ordered writes and actual return '+repr((m,hex(h),j,trace,order,x,rv)))
    sample=actual+word(x);digest[m].update(sample);writes[m].update(repr(trace).encode())
    if m=='R':ref=(sample,trace);paths[path]+=1
    elif ref!=(sample,trace):fail.setdefault(hex(h),[]).append((m,j))
  for m,c in cs.items():c.v.hook_del(hooks[m])
  b={m:dict(body=body,covered=len(v),offsets=sorted(v))for m,v in covers.items()};check(all(z['covered']==body and z['offsets']==list(range(body))for z in b.values()),'actual whole original body '+hex(h))
  d={m:x.hexdigest()for m,x in digest.items()};w={m:x.hexdigest()for m,x in writes.items()};check(len(set(w.values()))==1,'true ordered writes identical '+hex(h))
  observations[hex(h)]=dict(cases=n,failures=len(fail.get(hex(h),[])),same_observed_blocks=True,hashes=d,expected=d['R'],blocks=b,models=[],writes=w,paths=dict(paths))
 check(all(c.calls==n*len(H)for c in cs.values()),'actual single new root per case')
 nf=sum(len(v)for v in fail.values())
 return dict(summary=dict(roots=len(H),cases=n*len(H),invocations=sum(c.calls for c in cs.values()),failures=nf),observations=observations,differences=fail)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
