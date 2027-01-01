import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import wk_dot_replay_runtime_context as ctx
from wk_dot_replay_lifecycle_context import Lifecycle
from gate133 import check
ROOTS={'0x430230':'scalar','0x430260':'deact','0x430280':'cd'}
def test(seed,n1,n2,n3,n4):
 ctx.ACTIVE_SEED=seed
 es=[Lifecycle('' if m=='R'else 'actual',m)for m in 'RAB'];parts={h:{m:hashlib.sha256()for m in 'RAB'}for h in ROOTS};cnt={h:0 for h in ROOTS};rows=[];visits={}
 def one(h,kind,j,fn):
  zs=[]
  for e in es:
   val=fn(e);z=(val,e.root_writes.copy());parts[h][e.mode].update(hashlib.sha256(repr(z).encode()).digest());zs.append(z)
  check(zs[0]==zs[1]==zs[2],'actual Replay lifecycle object/event/root write mismatch '+str((kind,j)))
  cnt[h]+=1;rows.append(dict(kind=kind,case=j,exact=True))
 for j in range(n1):one('0x430280','channel',j,lambda e:e.channel_case(j))
 for j in range(n2):one('0x430260','virtual',j,lambda e:e.slots_case(j))
 for j in range(n3):one('0x430230','true-owner-release',j,lambda e:e.create_case(j))
 for j in range(n4):
  k=('file','archive','missing','open-fail','magic','version')[j%6];one('0x430230','real-factory-'+k,j,lambda e:e.factory_case(j,k))
 obs={}
 for h,k in ROOTS.items():
  dig={m:v.hexdigest()for m,v in parts[h].items()};cover={e.mode:dict(body={'scalar':38,'deact':26,'cd':80}[k],covered=len(e.cover2[k]),byte_offsets=sorted(e.cover2[k]))for e in es};check(len(set(dig.values()))==1 and cover['R']==cover['A']==cover['B'] and cover['R']['covered']==cover['R']['body'],'actual complete native root executed and ordered state')
  obs[h]=dict(cases=cnt[h],models=['Only actual Win32 file/heap/SRW endpoints modeled in synthetic input memory; real task/array/locking/allocator/CRT code. Replay mode1 unresolved excluded.'],expected=dig['R'],hashes=dig,blocks=cover,same_observed_blocks=True,failures=0)
 return dict(summary=dict(roots=3,cases=sum(cnt.values()),invocations=3*sum(cnt.values()),failures=0),observations=obs,differences={},visits={e.mode:dict(e.visits)for e in es},rows=rows)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
