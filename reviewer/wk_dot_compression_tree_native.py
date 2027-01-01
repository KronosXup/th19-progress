import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_dot_compression_context import *
def test(seed,n):
 es=[Run(m)for m in 'RAB'];rr=random_for(seed,'direct');dig={k:{m:hashlib.sha256()for m in 'RAB'}for k in ROOTS};cnt=collections.Counter();cases=[]
 for i in range(n):
  ids,t,raw=create_tree(rr,i);new=next(q for q in range(1,8192)if q not in t)
  c=[h for h in ids if not(t[h][1]and t[h][2])];j=c[i%len(c)]
  targets=[('erase',ids[i%len(ids)]if i%5 else new,0),('replace',ids[(i*3)%len(ids)],new),('splice',j,t[j][1]or t[j][2])]
  for k,a,b in targets:
   z=[e.node_case(k,a,b,raw)for e in es];check(z[0]==z[1]==z[2],'actual whole original tree ordered state divergence '+str((i,k)))
   for e,v in zip(es,z):dig[k][e.mode].update(hashlib.sha256(repr(v).encode()).digest())
   cnt[k]+=1;cases.append(dict(kind=k,index=i,node=a,replacement=b,writes=len(z[0][1])))
 observations={}
 for k,(a,b,s)in ROOTS.items():
  cov={e.mode:dict(body=b,covered=len(e.cover[k]),byte_offsets=sorted(e.cover[k]))for e in es};h={m:v.hexdigest()for m,v in dig[k].items()}
  check(len(set(h.values()))==1 and cov['R']==cov['A']==cov['B'] and cov['R']['covered']==b,'actual all original direct tree bytes executed '+k)
  observations[hex(a)]=dict(cases=cnt[k],hashes=h,expected=h['R'],blocks=cov,same_observed_blocks=True,models=['Actual original/linked roots, no host intervention in tree operations.'],failures=0)
 return dict(summary=dict(roots=3,cases=sum(cnt.values()),invocations=3*sum(cnt.values()),failures=0),observations=observations,differences={},rows=cases)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
