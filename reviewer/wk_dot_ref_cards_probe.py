"""Actual typed option card acquisition, four genuine native virtual slots and real retirement.
The original CRT and candidate arena use the same explicit terminal service contract."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_native_card_base_probe import *
from wk_dot_native_card_base_parent import types,normalized
from wk_dot_native_card_base_types import WITNESS
N={0x4082e0:(14,17),0x408300:(21,5),0x409980:(16,4),0x409990:(17,10)}
def direct(seed,n):
 p,cs=start();obs={};diff={};paths={h:Counter()for h in N}
 for c in cs.values():init(c);types(c,WITNESS);check(c.addr[0x5a81dc]==c.types[1][0],'actual Reimu virtual table identity')
 check(all(c.db==cs['R'].db for c in cs.values()),'actual41 card table rows')
 for h,(slot,body)in N.items():
  seen={m:set()for m in cs};nested={m:0 for m in cs};hashes={m:hashlib.sha256()for m in cs};wr={m:hashlib.sha256()for m in cs};bad=[];hooks={}
  for m,c in cs.items():
   d=c.types[1][0];a=c.addr[h];check(d+4*slot in c.img.reloc and c.img.ptr(d+4*slot)==a,'actual direct inherited or derived native slot')
   def hit(v,pc,k,data):
    mode,start=data;seen[mode].update(range(pc-start,pc-start+k))
   root=c.v.hook_add(UC_HOOK_CODE,hit,(m,a),begin=a,end=a+body-1)
   def child(v,pc,n,mode):nested[mode]+=1
   b=c.addr[0x408300];sub=c.v.hook_add(UC_HOOK_CODE,child,m,begin=b,end=b)
   hooks[m]=(root,sub)
  for j in range(n):
   rng=keyed(seed,'actual option new virtual/'+hex(h)+'/'+str(j));payload=rng.randbytes(132);flags=[0,1,2,3,32,34,0xffffffff,0x80000000,rng.randrange(2**32)][j%9];timer=[0,1,-1,-0x80000000,0x7fffffff,rng.randrange(2**32)][j%6];event=[0,1,0xffffffff,DATA+0x6000][(j//3)%4];side=j&1;degree=(-3,0,1,2,3,4)[(j//2)%6]
   for m,c in cs.items():
    a,dt,_=c.types[1]
    c.write(OBJ-16,payload);c.write(FAC,bytes(0x1004));putw(c,FAC+0x1000,side);putw(c,c.addr[0x62ba94],degree);reset_heap(c,100)
    before=c.count[0x4098b0];c.lookup.clear()
    check(c.call(PARENT,FAC,args=(1,0),clobber=j,limit=120000)==1,'actual real Reimu factory acquisition');heap_state(c,True)
    check(c.count[0x4098b0]==before+1 and c.lookup==[1],'actual real old registration and lookup')
    live=c.read(OBJ,100);parent=normalized(c,live,True,1);f0=c.read(FAC,0x1004);check(get(live)==a and get(f0,0x2c)==1,'true derived entity linked')
    putw(c,OBJ+0x54,flags);putw(c,OBJ+0x38,timer);putw(c,OBJ+0x60,event)
    expect=bytearray(normalized(c,c.read(OBJ,100),True,1));oldchild=nested[m]
    if h in (0x4082e0,0x408300):put(expect,0x54,flags&~2)
    if h==0x4082e0:put(expect,0x60,0)
    trace=[]
    def watch(v,k,a1,n1,va,_):trace.append((a1,n1,va&((1<<(8*n1))-1)))
    wh=c.v.hook_add(UC_HOOK_MEM_WRITE,watch,begin=OBJ,end=OBJ+99)
    ans=c.call(h,ecx=OBJ,clobber=j);c.v.hook_del(wh)
    actual=normalized(c,c.read(OBJ,100),True,1);check(actual==bytes(expect),'actual role-specific virtual state')
    expected_trace=[] if h in (0x409980,0x409990)else [(OBJ+0x54,4,flags&~2)]+([(OBJ+0x60,4,0)]if h==0x4082e0 else [])
    check(trace==expected_trace and nested[m]-oldchild==int(h in (0x4082e0,0x408300)),'actual physical virtual call and write order')
    if h==0x409980:check(ans==timer&MASK,'actual full32-bit timer')
    if h==0x409990:check(ans==flags>>5&1,'actual full32-bit flag value')
    # Void slots leave volatile EAX unspecified; the exact state and write trace are authoritative.
    output=parent+f0+actual+(word(ans)if h in (0x409980,0x409990)else b'')
    c.write(OBJ,live);check(c.call(0x19000001,OBJ,args=(1,),clobber=j,limit=120000)==OBJ,'actual real derived retirement after independent call');heap_state(c,False)
    check(c.read(OBJ+16,12)==bytes(12) and get(c.read(FAC+0x20,4))==0 and get(c.read(0,4))==MASK,'actual detached and heap freed')
    check(c.read(OBJ-16,16)==payload[:16]and c.read(OBJ+100,16)==payload[116:132],'actual adjacent guards')
    dead=normalized(c,c.read(OBJ,100),False,1);sample=output+dead+c.read(FAC,0x1004);hashes[m].update(sample);wr[m].update(repr(trace).encode())
    if m=='R':ref=(sample,trace);paths[h]['actual_acquire_and_retire']+=1
    elif ref!=(sample,trace):bad.append([m,j,mismatch(ref[0],sample)])
  for m,c in cs.items():
   for f in hooks[m]:c.v.hook_del(f)
  v={m:z.hexdigest()for m,z in hashes.items()};w={m:z.hexdigest()for m,z in wr.items()};b={m:dict(body=body,covered=len(t),offsets=sorted(t))for m,t in seen.items()};check(all(g==b['R']and g['covered']==body for g in b.values())and len(set(w.values()))==1,'actual complete native body and exact writes')
  obs[hex(h)]=dict(cases=n,expected=v['R'],hashes=v,failures=len(bad),same_observed_blocks=True,blocks=b,models=['actual original CRT/OS terminal heap and candidate bounded arena; valid option card class construction and actual virtual retirement'],paths=dict(paths[h]),writes=w,nested_drop_calls=nested)
  if bad:diff[hex(h)]=bad[0]
 return dict(summary=dict(roots=4,cases=4*n,invocations=12*n,failures=sum(v['failures']for v in obs.values())),observations=obs,differences=diff,all_calls={m:c.calls for m,c in cs.items()})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
