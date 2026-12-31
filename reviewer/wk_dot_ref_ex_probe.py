"""Independent typed EX base operations: real constructor/RTTI slots, child traversal, request and queue."""
import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
import wk_dot_ref_ex_fixture as req
from unicorn import UC_HOOK_CODE
from collections import Counter
OWNER=DATA+0x5000;CHILD=OWNER+0x600;NODE=OWNER+0x900;FIX=OWNER+0xb40
CB=0x5a8b70;T=0x5a8a68;CTOR=0x4172e0;X=0x417210;DRAW=0x417220;END=0x417280;EXTRA=0x50d8a0;PENDING=0x50d940
N={X:12,DRAW:90,END:90,EXTRA:155,PENDING:56}
slots={X:2,DRAW:12,END:13,EXTRA:5,PENDING:9}
def run(seed,nb,nq):
 p,cs=start();obs={};diff={};total=0
 def initialize(roots,cpus):
  hashes={h:{m:hashlib.sha256()for m in cpus}for h in roots};seen={h:{m:set()for m in cpus}for h in roots};fail={h:[]for h in roots};paths={h:Counter()for h in roots}
  for m,c in cpus.items():
   table=c.addr[T]
   for h in roots:
    a=c.addr[h];n=N[h];v=table+4*slots[h];check(c.img.ptr(v)==a and v in c.img.reloc,'actual typed original/candidate slot')
    def instr(v,pc,n,data):
     mm,hh,start=data;seen[hh][mm].update(range(pc-start,pc-start+n))
    c.v.hook_add(UC_HOOK_CODE,instr,(m,h,a),begin=a,end=a+n-1)
  return hashes,seen,fail,paths
 def output(h,n,hashes,seen,fail,paths,models=(),writes=None):
  v={m:x.hexdigest()for m,x in hashes[h].items()};body=N[h]
  b={m:dict(body=body,covered=len(z),offsets=sorted(z))for m,z in seen[h].items()}
  check(all(x==b['R']and x['covered']==body for x in b.values()),'actual full valid body '+hex(h))
  row=dict(cases=n,failures=len(fail[h]),same_observed_blocks=True,hashes=v,expected=v['R'],blocks=b,models=list(models),paths=dict(paths[h]))
  if fail[h]:diff[hex(h)]=fail[h][0]
  if writes:row['writes']={m:x.hexdigest()for m,x in writes.items()}
  obs[hex(h)]=row
 hashes,seen,fail,paths=initialize([X,DRAW,END],cs)
 for m,c in cs.items():
  a=[0x409900]if m=='R'else[c.img.symbols['?'+n+'@ExChild@@UAEHXZ']for n in ('draw','finish')]
  for f in set(a):c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,arg:arg.hits.append(v.reg_read(CX)),c,begin=f,end=f)
 for j in range(nb):
  rng=keyed(seed,'base-ex/'+str(j));size=0xe00;initial=rng.randbytes(size)
  age=(-2147483648,-50,-1,0,1,99,2147483647)[j%7];count=j%7;depth=(j//7)%4;busy=(j//28)%2;first=NODE if count else 0;ref={}
  for m,c in cs.items():
   c.write(OWNER-16,initial);rv=c.call(CTOR,ecx=OWNER,clobber=j);check(rv==OWNER and get(c.read(OWNER,4))==c.addr[T],'actual constructor vtable')
   def view():return paint(c.read(OWNER-16,size),16,T)
   c.write(OWNER+0x8c,word(age));ans=c.call(X,ecx=OWNER)&255;check(ans==int(age>=0),'actual signed age result')
   sample=view()+word(ans);hashes[X][m].update(sample)
   if m=='R':ref[X]=sample;paths[X]['active'if ans else 'inactive']+=1
   elif sample!=ref[X]:fail[X].append([m,j,mismatch(ref[X],sample)])
   c.write(OWNER+0x64,word(first));c.write(OWNER+0x70,word(NODE+16*(count-1)if count else OWNER+0x60));c.write(OWNER+0x84,word(depth));c.write(OWNER+0x74+4*depth,word(NODE+0xf0 if busy else 0))
   cv=CB if m=='R'else FIX
   for idx in (3,4):
    vp=c.img.symbols['?'+('draw' if idx==3 else 'finish')+'@ExChild@@UAEHXZ']if m!='R'else 0x409900;c.write(FIX+4*idx,word(vp))
    if m=='R':check(c.img.ptr(CB+idx*4)==vp,'actual original child table')
   for k in range(count):
    node=NODE+k*16;obj=CHILD+k*32;c.write(node,word(obj)+word(node+16 if k+1<count else 0)+word(node-16 if k else OWNER+0x60)+word(OWNER+0x60));c.write(obj,word(cv))
   for h in ([DRAW,END]if j%2 else [END,DRAW]):
    c.hits=[];ret=c.call(h,ecx=OWNER,clobber=j);check(ret==0 and c.hits==[CHILD+k*32 for k in range(count)],'actual complete child iteration')
    v=bytearray(view());put(v,FIX+12-(OWNER-16),0x409900);put(v,FIX+16-(OWNER-16),0x409900)
    for k in range(count):put(v,CHILD+32*k-(OWNER-16),CB)
    sample=bytes(v)+word(ret)+b''.join(word(i)for i in c.hits);hashes[h][m].update(sample)
    if m=='R':ref[h]=sample;paths[h]['child_calls']+=count;paths[h]['nonempty'if count else 'empty']+=1
    elif ref[h]!=sample:fail[h].append([m,j,mismatch(ref[h],sample)])
 for h in (X,DRAW,END):output(h,nb,hashes,seen,fail,paths)
 total+=sum(c.calls for c in cs.values())
 _,cc=req.start();hashes,seen,fail,paths=initialize([EXTRA,PENDING],cc);writes={m:hashlib.sha256()for m in cc}
 for m,c in cc.items():req.effects.connect(c);req.include(c)
 for j in range(nq):
  b,g,d=req.fixture(seed,j,req.PLAIN);first=None;expected=None
  for m,c in cc.items():
   c.os.clear();actual,w=req.call(c,b,g,d)
   if m=='R':
    first=actual;expected,_=req.service_writes(w,c.os);req.check_request(b,d,actual,paths[EXTRA])
   elif actual!=first or w!=expected:fail[EXTRA].append([m,j,req.reason(first,actual)])
   hashes[EXTRA][m].update(req.trace_hash(actual));writes[m].update(repr(expected if m=='R'else w).encode())
   side=d['side'];ix=j%20;idx=ix if ix<16 else -1
   c.v.mem_write(req.SELF+0xcc,word(side));c.v.mem_write(c.sidebase+60*side+8,word(req.GATES+256*side));c.v.mem_write(c.sidebase+60*(1-side)+8,word(req.GATES+256*(1-side)))
   for who in (side,1-side):
    arr=[int(who==side or (i==idx and who!=side))*(0xffffffff if j%2 else 7)for i in range(16)]
    c.v.mem_write(req.GATES+256*who+0x54,b''.join(word(x)for x in arr))
   check(req.rd(c,c.table+9*4)==c.addr[PENDING],'actual pending virtual pointer')
   before=c.read(req.GATES,512);z=c.call(PENDING,ecx=req.SELF,clobber=j)&255;after=c.read(req.GATES,512);check(z==int(idx>=0)and after==before,'actual opposing pending slots and no writes')
   hashes[PENDING][m].update(bytes([z])+after)
   if m=='R':paths[PENDING]['pending_slot_'+str(idx)]+=1;ref=bytes([z])+after
   elif bytes([z])+after!=ref:fail[PENDING].append([m,j,'pending mismatch'])
 output(EXTRA,nq,hashes,seen,fail,paths,['explicit original script creation service boundary, actual game animation/clock/notification and virtual slot17 active'],writes)
 output(PENDING,nq,hashes,seen,fail,paths);total+=sum(c.calls for c in cc.values())
 cases=sum(a['cases']for a in obs.values())
 return dict(summary=dict(roots=5,cases=cases,invocations=cases*3,failures=sum(a['failures']for a in obs.values())),observations=obs,differences=diff,all_calls=total)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
