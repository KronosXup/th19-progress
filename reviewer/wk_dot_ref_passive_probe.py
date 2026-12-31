"""Independent original 19-card virtual behavior; true nested extra-life routine and passive list dispatch. No game replacement or candidate-informed interval sizes."""
import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from native_identity import rtti
from collections import Counter
# Verified directly from original disassembly of the independently observed bodies.
FIELDS={0x408420:(0x84,4,50),0x4085a0:(0x88,4,125),0x4085c0:(0x8c,4,125),0x4085e0:(None,0,None),0x408600:(0x90,4,150),
 0x408d50:(0x9c,1,1),0x409060:(0xba,1,1),0x409070:(0xa9,1,1),0x409080:(0xac,1,1),0x409090:(0xa8,1,1),0x4090a0:(0xab,1,1),0x4090b0:(0xaa,1,1),0x4090c0:(0xad,1,1),0x4091e0:(0xb4,4,50),0x409300:(0xaf,1,1),0x409410:(0xae,1,1),0x409520:(0xb0,1,1),0x409640:(0xb8,1,1),0x409750:(0xb9,1,1)}
ARMED=set(sorted(FIELDS)[:5]);PASSIVE=sorted(set(FIELDS)-ARMED);CHILD=0x537c30;PARENT=0x4dd560
AREA=DATA+0x18000;OBJ=AREA+0x200;OWNER=AREA+0x600;PROF=AREA+0x900;END=AREA+0x1200
MAN=AREA+0x1800;NODES=AREA+0x2000;PROFILES=AREA+0x4800;OWNERS=AREA+0x6000;LEND=AREA+0x7800
ROOTS={}
def putw(c,a,v):c.v.mem_write(a,word(v))
def no_scene(c):
 a=0x5d1a50 if c.mode=='R'else c.img.symbols['_scene'];check(not c.img.code(a),'actual scene global');
 c.v.mem_protect(a&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);putw(c,a,0)
def actual_tables(plan,cs):
 for m,c in cs.items():
  c.tables={}
  for h in FIELDS:
   s=plan['native_entries'][hex(h)];a=int(s['retail_vtable'],16)if m=='R'else c.img.symbols[s['linked_vtable']];p=c.addr[h];where=a+4*s['slot']
   check(rtti(c.img,a)==s['retail_type'] and where in c.img.reloc and c.img.ptr(where)==p,'actual independently bound original/candidate RTTI virtual slot')
   c.tables[h]=(a,int(s['retail_vtable'],16))
  no_scene(c)
def direct(seed,n):
 plan,cs=start();actual_tables(plan,cs);obs={};diff={};child_diffs=[]
 for h,(off,siz,value)in FIELDS.items():
  body=plan['procedures'][hex(h)]['length'];seen={m:set()for m in cs};dig={m:hashlib.sha256()for m in cs};wr={m:hashlib.sha256()for m in cs};chash={m:hashlib.sha256()for m in cs};child_count=Counter();paths=Counter();bad=[];hook={}
  for m,c in cs.items():
   a=c.addr[h]
   def hit(v,pc,k,m):seen[m].update(range(pc-cs[m].addr[h],pc-cs[m].addr[h]+k))
   hook[m]=c.v.hook_add(UC_HOOK_CODE,hit,m,begin=a,end=a+body-1)
  for j in range(n):
   rng=keyed(seed,'independent native card '+hex(h)+' '+str(j));payload=rng.randbytes(END-AREA);flags=rng.getrandbits(32)&~2|(2 if j&1 else 0)
   lives=(-3,0,1,3,5,6,7,11)[(j//2)%8];cap=(-5,0,1,4,6,7,12)[(j//16)%7];pieces=rng.randrange(10);side=(j//2)&1
   root_trace={};full_child={}
   for m,c in cs.items():
    a,orig=c.tables[h];c.write(AREA,payload);putw(c,OBJ,a);putw(c,OBJ+0x54,flags);owner=0 if h in ARMED and not flags&2 and j%4==0 else OWNER;putw(c,OBJ+0x5c,owner);putw(c,OWNER+0x2c,PROF);putw(c,PROF+0x68,lives);putw(c,PROF+0x6c,pieces);putw(c,PROF+0x74,cap);putw(c,PROF+0xc0,side)
    expected=bytearray(c.read(AREA,END-AREA));put(expected,OBJ-AREA,orig)
    active=h not in ARMED or bool(flags&2);trace=[];nested=[];root=[];child=[]
    def memory(v,k,addr,size,val,u):
     pc=v.reg_read(IP);event=(addr-AREA,size,val&((1<<(size*8))-1))
     if c.addr[h]<=pc<c.addr[h]+body:root.append(event)
     else:child.append(event)
    def child_enter(v,pc,k,u):
     sp=v.reg_read(SP);nested.append((v.reg_read(CX),get(c.read(sp+4,4)),get(c.read(sp+8,4))))
    w=c.v.hook_add(UC_HOOK_MEM_WRITE,memory,None,begin=AREA,end=END-1);z=c.v.hook_add(UC_HOOK_CODE,child_enter,None,begin=c.addr[CHILD],end=c.addr[CHILD])
    try:
     ans=c.call(h,ecx=OBJ,clobber=j,limit=10000)
    finally:c.v.hook_del(w);c.v.hook_del(z)
    check(ans==0,'actual passive/active return zero')
    if active:
     if off is not None:expected[PROF-AREA+off:PROF-AREA+off+siz]=value.to_bytes(siz,'little');trace.append((PROF-AREA+off,siz,value))
     else:
      c0=min(max(cap,0),7);l0=lives+2
      put(expected,PROF-AREA+0x68,min(l0,c0));put(expected,PROF-AREA+0x74,c0)
      if l0>=c0:put(expected,PROF-AREA+0x6c,0)
     if h in ARMED:put(expected,OBJ-AREA+0x54,flags&~2);trace.append((OBJ-AREA+0x54,4,flags&~2))
    child_count[m]+=len(nested);check(nested==([(PROF,2,0)]if h==0x4085e0 and active else []),'actual real extra-life child identity and this/arguments')
    actual=bytearray(c.read(AREA,END-AREA));put(actual,OBJ-AREA,orig)
    if actual!=expected or root!=trace:bad.append(dict(mode=m,case=j,first=mismatch(expected,actual),root=root,expected_writes=trace))
    root_trace[m]=root;full_child[m]=child;dig[m].update(actual);wr[m].update(repr(root).encode());chash[m].update(repr(child).encode())
    # Re-execute without re-arming to exercise the natural idempotent second frame.
    trace2=[];nested2=[]
    def enter2(v,pc,k,u):nested2.append(v.reg_read(CX))
    def write2(v,k,addr,size,val,u):
     if c.addr[h]<=v.reg_read(IP)<c.addr[h]+body:trace2.append((addr-AREA,size,val&((1<<(size*8))-1)))
    z2=c.v.hook_add(UC_HOOK_CODE,enter2,None,begin=c.addr[CHILD],end=c.addr[CHILD]);w2=c.v.hook_add(UC_HOOK_MEM_WRITE,write2,None,begin=AREA,end=END-1)
    try:ans2=c.call(h,ecx=OBJ,clobber=j+1,limit=10000)
    finally:c.v.hook_del(z2);c.v.hook_del(w2)
    after=bytearray(c.read(AREA,END-AREA));put(after,OBJ-AREA,orig);check(ans2==0 and after==actual and not nested2 and trace2==([]if h in ARMED else trace),'actual second frame no repeated extra-life/armed write')
   if len({repr(x)for x in full_child.values()})!=1:child_diffs.append(dict(root=hex(h),case=j,events=full_child))
   paths['armed'if h in ARMED and flags&2 else 'inactive'if h in ARMED else 'passive']+=1
  for m,c in cs.items():c.v.hook_del(hook[m])
  b={m:dict(body=body,covered=len(t),offsets=sorted(t))for m,t in seen.items()};check(all(x==b['R'] and x['covered']==body for x in b.values()),'all original and linked instruction bytes physically executed '+hex(h))
  v={m:x.hexdigest()for m,x in dig.items()};w={m:x.hexdigest()for m,x in wr.items()};child_w={m:x.hexdigest()for m,x in chash.items()}
  check(len(set(v.values()))==len(set(w.values()))==1 and not bad,'real original and linked state/write trace differs '+hex(h)+' '+repr(bad[:2]))
  obs[hex(h)]=dict(cases=n,expected=v['R'],hashes=v,writes=w,blocks=b,failures=len(bad),same_observed_blocks=True,paths=dict(paths),actual_child_calls=dict(child_count),child_write_trace=child_w,models=['valid owner/profile, actual original/candidate native card slots and direct nested Profile::change_lives; absent scene is an actual valid original path; no replaced game service'])
  if bad:diff[hex(h)]=bad
 return dict(summary=dict(roots=len(FIELDS),cases=n*len(FIELDS),invocations=3*n*len(FIELDS),failures=len(diff)),observations=obs,differences=diff,auxiliary_child_trace_differences=child_diffs,actual_calls={m:c.calls for m,c in cs.items()})
def parent(seed,n):
 plan,cs=start();actual_tables(plan,cs);dig={m:hashlib.sha256()for m in cs};visits=Counter();calls=Counter();counts=Counter();covered={m:set()for m in cs};hooks={}
 for m,c in cs.items():
  a=c.addr[PARENT]
  def hit(v,pc,k,m):covered[m].update(range(pc-cs[m].addr[PARENT],pc-cs[m].addr[PARENT]+k))
  hooks[m]=c.v.hook_add(UC_HOOK_CODE,hit,m,begin=a,end=a+36)
 for j in range(n):
  rng=keyed(seed,'actual passive list '+str(j));kind=j%6
  seq=[] if kind==0 else PASSIVE if kind==1 else list(reversed(PASSIVE))if kind==2 else [PASSIVE[(j//6)%len(PASSIVE)]] if kind==3 else [PASSIVE[(j+k)%len(PASSIVE)]for k in range(3)]if kind==4 else [rng.choice(PASSIVE)for _ in range(9)]
  payload=rng.randbytes(LEND-MAN);counts[str(kind)]+=1
  for m,c in cs.items():
   c.write(MAN,payload);putw(c,MAN+0x20,NODES+12 if seq else 0)
   for k,h in enumerate(seq):
    a=NODES+k*0x80;owner=OWNERS+0x40*(k%2);pr=PROFILES+0x100*(k%2)
    putw(c,a,c.tables[h][0]);putw(c,a+12,a);putw(c,a+16,NODES+(k+1)*0x80+12 if k+1<len(seq)else 0);putw(c,a+0x5c,owner);putw(c,owner+0x2c,pr)
   want=bytearray(c.read(MAN,LEND-MAN))
   for k,h in enumerate(seq):
    a=NODES+k*0x80;put(want,a-MAN,c.tables[h][1]);off,siz,value=FIELDS[h];pr=PROFILES+0x100*(k%2);want[pr-MAN+off:pr-MAN+off+siz]=value.to_bytes(siz,'little')
   t=[]
   def enter(v,pc,n,h):t.append((h,v.reg_read(CX)))
   hh=[c.v.hook_add(UC_HOOK_CODE,enter,h,begin=c.addr[h],end=c.addr[h])for h in PASSIVE]
   try:
    for fr in range(2):check(c.call(PARENT,ecx=MAN,clobber=j+fr,limit=20000)==0,'real passive list return')
   finally:
    for g in hh:c.v.hook_del(g)
   exp=[(h,NODES+k*0x80)for k,h in enumerate(seq)]*2;check(t==exp,'actual parent visit order and object ptr');visits[m]+=len(t);calls[m]+=2
   actual=bytearray(c.read(MAN,LEND-MAN))
   for k,h in enumerate(seq):put(actual,NODES+k*0x80-MAN,c.tables[h][1])
   check(actual==want,'complete actual parent linked list, owner/profile and adjacent sentinel states');dig[m].update(actual+repr(t).encode())
 for m,c in cs.items():c.v.hook_del(hooks[m])
 h={m:x.hexdigest()for m,x in dig.items()};check(len(set(h.values()))==1 and len(set(visits.values()))==1 and all(v==set(range(37))for v in covered.values()),'actual parent full37 and exact visits')
 return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=0),differences={},details=dict(hashes=h,visits=dict(visits),actual_calls=dict(calls),scenario_counts=dict(counts),body_coverage={m:len(v)for m,v in covered.items()},models=['actual original and linked passive parent/14 real concrete virtual implementations; real two-owner profiles and all list-node order, parent not counted separately']))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))if sys.argv[3]=='direct'else parent(sys.argv[1],int(sys.argv[2]))))
