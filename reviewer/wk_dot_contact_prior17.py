import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity_v3
inspect_module.mapped=native_identity_v3.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
import wk_dot_six_bomb_prior as prior
import wk_dot_six_bomb_start as marisa,wk_dot_six_bomb_old_stops as extras,wk_dot_six_bomb_saki as saki,wk_dot_six_bomb_destructors as dtor
def draw(seed,n,root,role,rt):
 p,cs=start();hashes={m:hashlib.sha256()for m in cs}
 for m,c in cs.items():
  vt=rt if m=='R' else c.img.symbols['??_7'+role+'@@6B@']
  check(c.img.ptr(vt+12)==c.addr[root] and vt+12 in c.img.reloc,'actual real role draw slot')
  c.table=vt;c.writes=[]
  def watch(v,k,a,z,val,c):
   if STACK-65536<=a and a+z<=STACK:return
   c.writes.append((a,z,val))
  c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
 for j in range(n):
  rng=keyed(seed,'actual-role-draw-'+role+str(j));body=rng.randbytes(0x600);obj=DATA+((j%7)*16)
  for m,c in cs.items():
   live=paint(body,obj-DATA,c.table);c.write(DATA,live);c.writes.clear()
   r=c.call(root,ecx=obj,clobber=j)
   check(r==1 and c.read(DATA,len(body))==live and not c.writes,'true role draw returns one and does not touch owner')
   hashes[m].update(body+word(r))
 blocks={m:c.seen(root,6)for m,c in cs.items()};dig={m:h.hexdigest()for m,h in hashes.items()}
 check(blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==6 and len(set(dig.values()))==1,'complete unique raw draw')
 z=dict(cases=n,models=[],failures=0,expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=True)
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),observations={hex(root):z},differences={})

def test(seed,nstart,nstop,ndraw,nsaki,ndtor):
 marisa.ROLES=(0x53dc50,)
 parts=[prior.test(seed,nstart,nstop,ndraw),marisa.direct(seed,nstart),extras.direct(seed,nstop),
        saki.go(seed,nsaki),dtor.test(seed,ndtor),draw(seed,ndraw,0x53d9a0,'BombMarisaInf',0x5a8c28),draw(seed,ndraw,0x53fab0,'BombAunInf',0x5a8e68)]
 obs={};diff={};summary={k:0 for k in ('roots','cases','invocations','failures')}
 for w in parts:
  check(not set(obs)&set(w['observations']),'no double count')
  obs.update(w['observations']);diff.update(w['differences'])
  for k in summary:summary[k]+=w['summary'][k]
 check(set(obs)==set(load('plan')['procedures'])-{'0x52afe0','0x52da30','0x41d650','0x4244f0','0x42abe0','0x42c020','0x4272f0','0x5303f0'} and not diff and not summary['failures'],'actual 17 root set')
 return dict(summary=summary,observations=obs,differences=diff,scalar_release_paths=parts[4]['paths'],old_release_paths=parts[0]['release_paths'])
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
