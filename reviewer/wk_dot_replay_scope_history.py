import sys,json,random,hashlib
sys.path[:0]=['/judge','/libpy']
import wk_dot_replay_runtime_context as ctx
from wk_dot_replay_runtime_context import Run,fixture
from wk_dot_replay_direct_context import Direct
from wk_dot_replay_score_context import Score
from gate133 import check
def test(seed,na,nck,nlook,nsum,nfile,nhelp):
 ctx.ACTIVE_SEED=seed;rr=random.Random(0x42fef0 if seed=='legacy'else int.from_bytes(hashlib.sha256((seed+'|scope').encode()).digest(),'little'))
 es=[Direct('actual',m)for m in 'RAB'];scores=[Score('actual',m)for m in 'RAB'];files=[Run('actual',m)for m in 'RAB'];counts={};dig={}
 def one(h,n,fn):
  dig[h]={m:hashlib.sha256()for m in 'RAB'}
  for j in range(n):
   z=fn(j);check(z[0]==z[1]==z[2],'old actual scoped behavior divergence '+str((h,j)))
   for m,x in zip('RAB',z):dig[h][m].update(hashlib.sha256(repr(x).encode()).digest())
  counts[h]=n
 def av(i):
  a=rr.randbytes(0x2200+32);return [e.reset_avatar(a,i)for e in es]
 def ck(i):
  a=bytearray(rr.randbytes(0x318+32))
  if i<587:a[16+0xa4:16+0x2ef]=bytes(587);a[16+0xa4+i]=1+i%255
  elif i%3==0:a[16+0xa4:16+0x2ef]=b'\xff'*587
  elif i%3==1:a[16+0xa4:16+0x2ef]=bytes(587)
  return [e.checksum(a,i)for e in es]
 def look(i):
  entries=[(f'a-{i}-{j}.dat'.encode(),rr.randrange(1,0xf0000))for j in range(7)];key=entries[i%7][0].upper()if i%4!=3 else b'not-present.bin'
  return [e.lookup(i,entries,key,i%3)for e in es]
 def summ(i):
  size=[-17,-1,0,1,7,8,9,15,16,31,33,0x2538,0x318][i%13] if i<26 else rr.randrange(8,0x2539)
  b=rr.randbytes(max(64,size+64));return [e.direct(i,size,b)for e in scores]
 def read(i):
  f=fixture(i,('file','archive','missing','open-fail','magic','version')[i%6]);return [e.run(f)for e in files]
 one('avatar',na,av);one('network_checksum',nck,ck);one('find_and_size',nlook,look);one('score_sum',nsum,summ)
 one('real_replay_load',nfile,read);one('real_shared_file_helpers',nhelp,lambda j:[e.helpers(j)for e in files])
 digs={k:{m:x.hexdigest()for m,x in h.items()}for k,h in dig.items()}
 check(all(len(set(x.values()))==1 for x in digs.values()),'actual old scopes all observed equal')
 obs={e.mode:{k:len(v)for k,v in e.cover.items()}for e in es};check(all(v=={'avatar':132,'ck':198,'find':63,'size':68}for v in obs.values())or all(v==obs['R']and v['avatar']==132 and v['find']==63 and v['size']==68 and v['ck']>=198 for v in obs.values()),'actual prior direct roots runtime coverage')
 return dict(summary=dict(roots=6,cases=sum(counts.values()),invocations=3*sum(counts.values()),failures=0),scope_cases=counts,hashes=digs,coverage=obs,score_coverage={e.mode:len(e.cover_sum)for e in scores},file_coverage={e.mode:{k:len(v)for k,v in e.cover.items()}for e in files},differences={})
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
