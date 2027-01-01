import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_dot_compression_context import *
def test(seed,n):
 es=[Run(m)for m in 'RAB'];rr=random_for(seed,'parent');dig=hashlib.sha256();rows=[];old=[]
 for e in es:e.disable_instruction_hooks()
 for size in (1,2,3,17,18,19,127,129,1024,2048,8191,8192,8193,16384,20000):
  kinds=(0,1,2,3)if size<=2048 else(0,1,3)
  for k in kinds:
   if k==0:data=bytes(size)
   elif k==1:data=bytes([rr.randrange(256)])*size
   elif k==2:data=rr.randbytes(size)
   else:q=rr.randbytes(min(size,61));data=(q*((size+len(q)-1)//len(q)))[:size]
   v=[e.compression(data)for e in es];check(v[0]==v[1]==v[2],'actual whole original compression stream, dictionary, tree and lock state mismatch '+str((size,k)))
   dig.update(hashlib.sha256(repr(v[0]).encode()).digest());rows.append(dict(length=size,kind=k,compressed=len(v[0][0]),stream_sha=sha(v[0][0]),dictionary_sha=sha(v[0][1]),tree_sha=sha(v[0][2]),events=v[0][3]))
 for i in range(n):
  size=1+rr.randrange(32000);v=[e.allocator_case(i,size)for e in es];check(v[0]==v[1]==v[2],'actual old allocator and free event mismatch');old.append(dict(size=size,events=v[0]))
 fail=[]
 for size in (1,63,1024,20000):
  v=[e.allocation_failure(size)for e in es];check(v[0]==v[1]==v[2],'actual old allocator failure mismatch');fail.append(dict(size=size,events=v[0]))
 return dict(summary=dict(roots=2,cases=len(rows)+len(old)+len(fail),invocations=3*(len(rows)+len(old)+len(fail)),failures=0),compression_cases=len(rows),allocator_cases=len(old),failures_checked=len(fail),parent_digest=dig.hexdigest(),compression=rows,allocations=old,failed_allocations=fail,differences={},scope='Actual complete stream, dict/tree, independent synthetic decoding; full parent code not counted. Old listed alloc/free helpers and real stock mutex; only Win32 heap/thread/SRW endpoints synthetic. No real file or network.')
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
