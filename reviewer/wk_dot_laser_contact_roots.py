"""Actual two distinct native laser slot9 entries and direct whole object/no write observations."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from native_identity import rtti
SPECS=((0x52afe0,'LaserInfiniteInf',0x5a873c),(0x52da30,'LaserLineInf',0x5a885c))
OBJ=DATA+0x1000;PRED=DATA+0x3a00;SUCC=DATA+0x3a40;OWNER=DATA+0x3a80
def fill(c,body,j,table):
 c.write(OBJ,paint(body,0,table));n=OBJ+8
 for a,v in ((OBJ+8,OBJ),(OBJ+12,SUCC if j&2 else 0),(OBJ+16,PRED if j&1 else 0),(OBJ+20,OWNER if j&4 else 0),(PRED+4,n),(SUCC+8,n),(OWNER+16,n if j&8 else 0)):c.write(a,word(v))
def snapshot(c,table):
 a=bytearray(c.read(OBJ,0x2ac0));check(get(a)==table,'actual vptr retained');put(a,0,0);return bytes(a)
def one(seed,n,h,name,original_table):
 plan,cs=start();hashes={m:hashlib.sha256()for m in cs}
 for m,c in cs.items():
  table=original_table if m=='R'else c.img.symbols['??_7'+name+'@@6B@']
  check(rtti(c.img,table)=='.?AV'+name+'@@' and table+36 in c.img.reloc and c.img.ptr(table+36)==c.addr[h],'actual original and compiled own distinct slot9')
  c.table=table;c.writes=[]
  c.v.hook_add(UC_HOOK_MEM_WRITE,lambda v,k,p,z,val,c:c.writes.append((p-OBJ,z,val&((1<<(z*8))-1))),c,begin=OBJ,end=OWNER+32)
 rng=keyed(seed,'actual native detach own slot '+name)
 for j in range(n):
  b=rng.randbytes(0x2ac0)
  for m,c in cs.items():
   fill(c,b,j,c.table);before=snapshot(c,c.table);c.writes.clear()
   out=c.call(h,ecx=OBJ,clobber=j)
   check(out==0 and not c.writes and snapshot(c,c.table)==before,'actual native class returns zero and retains every object/link byte without writes')
   hashes[m].update(hashlib.sha256(before+word(out)).digest())
 blocks={m:c.seen(h,3)for m,c in cs.items()};dig={m:x.hexdigest()for m,x in hashes.items()}
 check(blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==3 and len(set(dig.values()))==1,'actual unique true independent root coverage/state')
 return dict(cases=n,models=[],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True,paths=dict(actual_own_virtual_slot=n,return_zero=n,zero_write=n))
def go(seed,n):
 obs={hex(h):one(seed,n,h,t,tab)for h,t,tab in SPECS};return dict(summary=dict(roots=2,cases=n*2,invocations=n*6,failures=0),observations=obs,differences={})
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]))))
