"""Actual player-shot initializers, normal in-memory state, direct original and compiler execution."""
import sys,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
SLOTS={0x54aca0:21,0x54ad90:19,0x54b3e0:11,0x54c2d0:4,0x54df00:8}
def direct(seed,n):
 q,cs=start();o={};errors={};obj=DATA+0x2800;L=0x128
 for m,c in cs.items():
  c.writes=[]
  def writes(v,k,p,w,val,c):
   if STACK-65536<=p and p+w<=STACK:return
   check(obj<=p and p+w<=obj+L,'actual object write only')
   c.writes.append((p-obj,w,val))
  c.v.hook_add(UC_HOOK_MEM_WRITE,writes,c)
 for a,slot in SLOTS.items():
  h=hex(a);size=q['procedures'][h]['length'];hashes={m:hashlib.sha256()for m in cs};wh={m:hashlib.sha256()for m in cs};seen={m:set()for m in cs};paths=Counter();bad=[]
  for m,c in cs.items():
   tab=0x5a0440 if m=='R'else c.img.symbols['_shot_initializers']
   check(tab+4*slot in c.img.reloc and c.img.ptr(tab+4*slot)==c.addr[a],'actual original and compiler dispatch entry '+h)
  for j in range(n):
   r=keyed(seed,'shot init '+h+':'+str(j));b=bytearray(r.randbytes(L+32));mode=j%4;raw=bytes(b);paths[str(mode)]+=1
   for m,c in cs.items():
    c.write(obj-16,raw);c.writes.clear();c.blocks.clear()
    ret=c.call(a,ecx=obj,args=(j^0xdeadbeef,),clobber=j);snapshot=c.read(obj-16,L+32);seen[m].update(c.blocks);state=(ret,snapshot,c.writes[:])
    check(ret==0 and snapshot[:16]==raw[:16]and snapshot[-16:]==raw[-16:],'actual return and object boundary')
    if a in (0x54aca0,0x54ad90,0x54b3e0):check(c.writes==[(0x114,1,1)] and snapshot[16+0x114]==1,'actual single flag store')
    elif a==0x54c2d0:check(get(snapshot,16+0x40)==get(raw,16+0x40)&~0x3c and get(snapshot,16+0xa0)==0,'actual flag and target cleanup')
    else:check(not c.writes and snapshot==raw,'actual no-op slot')
    hashes[m].update(word(ret)+snapshot);wh[m].update(repr(c.writes).encode())
    if m=='R':ref=state
    elif state!=ref:bad.append((m,j))
  blocks={}
  for m,c in cs.items():
   c.blocks=seen[m];blocks[m]=c.seen(a,size)
  if bad:errors[h]=bad
  hsh={m:v.hexdigest()for m,v in hashes.items()}
  o[h]=dict(cases=n,failures=len(bad),models=[],paths=dict(paths),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],expected=hsh['R'],hashes=hsh,writes={m:v.hexdigest()for m,v in wh.items()})
 return dict(summary=dict(roots=len(o),cases=n*len(o),invocations=sum(c.calls for c in cs.values()),failures=sum(v['failures']for v in o.values())),observations=o,differences=errors)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
