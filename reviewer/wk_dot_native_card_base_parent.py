"""Real original and newly linked factory for its 18 reconstructed player option cards, plus independent old record lookup. Only terminal OS/arena boundaries modeled. Every byte of both factory and derived objects is checked at their actual registration and retirement states; the ungraded parent is not claimed fully matched."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_native_card_base_probe import *
from native_identity import rtti

def types(c,witness):
 c.types={}
 for k,t in witness.items():
  key=int(k);a=t['original_table']if c.mode=='R'else c.img.symbols['??_7'+t['name']+'@@6B@'];check(rtti(c.img,a)=='.?AV'+t['name']+'@@' and a+22*4 in c.img.reloc,'actual exact concrete virtual table')
  b=c.img.ptr(a+22*4);check(c.img.code(b),'actual native concrete destructor');
  if c.mode=='R':check(c.img.ptr(0x4df87c+4*key)==t['original_factory_case'] and b==t['original_destructor'],'actual original factory table and dtor')
  c.types[key]=(a,b,t['original_table']);c.addr[0x19000000+key]=b
 rw(c,c.addr[0x62ba94],4)

def normalized(c,state,active,key):
 z=bytearray(state);a,_,orig=c.types[key];check(get(z)==(a if active else c.vptr),'actual derived or fully destroyed base vptr');put(z,0,orig if active else BASE)
 check(get(z,0x4c)==c.table+32*key and get(z,0x5c)==c.side_base+60*get(z,0x58),'actual pointer roles');put(z,0x4c,TABLE+32*key);put(z,0x5c,0x5d1a60+60*get(z,0x58));return bytes(z)

def acquire(c,seed,j,keys):
 rng=keyed(seed,'actual option parent/'+str(j));key=keys[j%len(keys)];a,b,_=c.types[key];side=(j//len(keys))%2;degree=(-3,0,1,2,3,4)[(j//3)%6];payload=rng.randbytes(132)
 c.write(OBJ-16,payload);c.write(FAC,bytes(0x1004));putw(c,FAC+0x1000,side);putw(c,c.addr[0x62ba94],degree);reset_heap(c,100)
 before=c.count[0x4098b0];c.lookup.clear()
 for count,invalid in ((256,key),(0,40),(0,-1)):
  putw(c,FAC+0x2c,count);guard=c.read(FAC,0x1004);obj=c.read(OBJ-16,132)
  check(c.call(PARENT,FAC,args=(invalid,0),clobber=j,limit=100000)==MASK and c.read(FAC,0x1004)==guard and c.read(OBJ-16,132)==obj and not c.events and not c.lookup and c.count[0x4098b0]==before,'actual capped/invalid factory skips allocation and both children')
 putw(c,FAC+0x2c,0)
 check(c.call(PARENT,FAC,args=(key,0),clobber=j,limit=120000)==1,'actual acquired option and returned count');heap_state(c,True)
 check(c.count[0x4098b0]==before+1 and c.lookup==[key],'actual factory called both true target helpers once')
 check(c.read(OBJ,28)==word(a)+word(key)+word(1)+word(OBJ)+word(0)+word(FAC+0x1c)+word(0)and get(c.read(FAC+0x20,4))==OBJ+12,'actual constructed typed card and linked node')
 check(c.read(OBJ+0x50,16)==word(max(0,degree))+word(0x45)+word(side)+word(c.side_base+60*side),'actual level, flags, side and owner')
 check(get(c.read(FAC+0x2c,4))==1 and get(c.read(FAC+0x38,4))==1 and get(c.read(FAC+0x40+4*max(degree,0),4))==1 and get(c.read(FAC+0xebc+4*key,4))==1 and get(c.read(c.addr[0x62ba94],4))==max(0,degree),'actual factory counts and clamp')
 alive=normalized(c,c.read(OBJ,100),True,key);factory=c.read(FAC,0x1004)
 check(c.read(OBJ-16,16)==payload[:16]and c.read(OBJ+100,16)==payload[116:132],'actual adjacent allocation guards')
 check(c.call(0x19000000+key,OBJ,args=(1,),clobber=j,limit=120000)==OBJ,'actual derived native virtual retirement');heap_state(c,False)
 check(c.read(OBJ+16,12)==bytes(12)and get(c.read(FAC+0x20,4))==0 and get(c.read(0,4))==MASK,'actual original link detached and exception state restored')
 dead=normalized(c,c.read(OBJ,100),False,key);final=c.read(FAC,0x1004);check(c.read(OBJ-16,16)==payload[:16]and c.read(OBJ+100,16)==payload[116:132],'actual retirement guards')
 return alive+factory+dead+final,key,side,degree

def run(seed,n,fixed_n,mutated_n):
 from wk_dot_native_card_base_types import WITNESS
 _,cs=start();w=WITNESS;dig={m:hashlib.sha256()for m in cs};paths=Counter();calls=Counter();keys=sorted(map(int,w));
 for c in cs.values():init(c);types(c,w)
 check(all(c.db==cs['R'].db for c in cs.values()),'actual full41-record linked data')
 for j in range(n):
  exp=None
  for m,c in cs.items():
   a=acquire(c,seed,j,keys);dig[m].update(a[0]+repr(a[1:]).encode());calls[m]+=5
   if exp is None:exp=a;paths[str(a[1])]+=1
   else:check(exp==a,'actual parent acquisition and retirement whole state')
 # Explicit independent old 4DE830 numeric lookup: full table, all natural IDs and mutable-key variant.
 # Reuse original exact old observer logic restricted to this actual scoped helper. The sibling old name-lookup group remains sealed independently.
 import wk_dot_ability_definitions_probe as old
 old.ROOTS={LOOKUP:40};fixed=old.run(seed,fixed_n);changed=old.run(seed,mutated_n,mutated=True)
 for t in (fixed,changed):check(set(t['observations'])=={hex(LOOKUP)} and not t['differences']and t['observations'][hex(LOOKUP)]['same_observed_blocks'],'actual original old lookup behavior and complete scope')
 hashes={m:v.hexdigest()for m,v in dig.items()};check(set(hashes.values())=={hashes['R']}and set(paths)==set(map(str,keys))and all(v==n//18 for v in paths.values()),'all actual eighteen concrete factory paths')
 return dict(summary=dict(roots=1,cases=n+fixed_n+mutated_n,invocations=sum(c.calls for c in cs.values())+fixed['summary']['invocations']+changed['summary']['invocations'],failures=0),differences={},details=dict(parent_cases=n,hashes=hashes,types=dict(paths),actual_calls={m:c.calls for m,c in cs.items()},old_numeric=[t['observations'][hex(LOOKUP)]for t in (fixed,changed)],old_table_hash=fixed['table_hash'],models=['original real CRT to OS thread/lock and heap; compiled actual bounded arena'],partial_parent='exactly 18 supported option card types, real input validation; other 22 and full parent bytes not asserted'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))))
