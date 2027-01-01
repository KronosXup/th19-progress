import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
import wk_dot_bomb_cohort_stop as stop
import wk_dot_bomb_cohort_twin as twin,wk_dot_bomb_cohort_starts as starts
twin.ROLES=(twin.REI,twin.SEI);starts.ROLES=(starts.SANAE,)
def draw(seed,n):
 p,cs=start();root=0x53c500;hashes={m:hashlib.sha256()for m in cs}
 for m,c in cs.items():
  vt=0x5a8b50 if m=='R' else c.img.symbols['??_7BombReimuInf@@6B@']
  check(c.img.ptr(vt+12)==c.addr[root] and vt+12 in c.img.reloc,'actual real Reimu draw slot')
  c.table=vt;c.writes=[]
  def watch(v,k,a,z,val,c):
   if STACK-65536<=a and a+z<=STACK:return
   c.writes.append((a,z,val))
  c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
 for j in range(n):
  rng=keyed(seed,'reimu-draw-'+str(j));body=rng.randbytes(0x600);obj=DATA+((j%7)*16)
  for m,c in cs.items():
   live=paint(body,obj-DATA,c.table);c.write(DATA,live);c.writes.clear()
   r=c.call(root,ecx=obj,clobber=j)
   check(r==1 and c.read(DATA,len(body))==live and not c.writes,'true Reimu draw returns one and does not touch owner')
   hashes[m].update(body+word(r))
 blocks={m:c.seen(root,6)for m,c in cs.items()};dig={m:h.hexdigest()for m,h in hashes.items()}
 check(blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==6 and len(set(dig.values()))==1,'complete unique raw draw')
 z=dict(cases=n,models=[],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True)
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(root):z},differences={})
def test(seed,nstart,nstop,ndraw):
 parts=[twin.direct(seed,nstart),starts.direct(seed,nstart,prior=True),stop.test(seed,nstop),draw(seed,ndraw)]
 obs={};diff={};summary={k:0 for k in ('roots','cases','invocations','failures')}
 for w in parts:
  check(not set(obs)&set(w['observations']),'repeated behavioral root')
  obs.update(w['observations']);diff.update(w['differences'])
  for k in summary:summary[k]+=w['summary'][k]
 check(set(obs)=={'0x417f10','0x418490','0x41ab30','0x41b5c0','0x53c410','0x53c500','0x53c7d0'} and set(obs)<=set(load('plan')['procedures']) and not diff and not summary['failures'],'every actual registered root executed')
 return dict(summary=summary,observations=obs,differences=diff,release_paths=parts[2]['release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
