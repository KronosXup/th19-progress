import sys,json,random,hashlib,struct
sys.path[:0]=['/judge','/libpy']
from gate133 import check
from wk_dot_card_timing_context import TimingMachine
MASK=(1<<64)-1
def signed(n):return ((n+(1<<63))&MASK)-(1<<63)
def packd(n):return struct.pack('<d',float(n))
def model(now,start,freq,base):
 if freq:
  v=float(signed(now-start))/float(freq)
  if base>v:base=v
  result=v-base
 else:
  v=float(now&0xffffffff)
  if base>v:base=v
  result=(v-base*1000.)/1000.
 return packd(result)+packd(base)
def frames(seed,nr):
 rng=random.Random(seed)
 for j in range(nr):rng.getrandbits(64)
 f=[(1234,0,1000,0.0),(2375,0,0,0.0)]
 for t in [0,1,(1<<31)-1,1<<31,0xffffffff,1<<32,1234]:
  for b in [0.,-0.,0.125,-10.,1e8,float(0xffffffff)]:f.append((t,3,0,b))
 for n in [-(1<<63),-(1<<53)-1,-1234,-1,0,1,1234,1<<32,(1<<53)+1,(1<<63)-1]:
  for v in [-(1<<63),-1,1,1000,10000000,1<<32,(1<<63)-1]:
   for b in [-1.0,0.,0.125,5.,1e10]:f.append((n,1234,v,b))
 for j in range(max(50,nr//8)):
  f.append((rng.getrandbits(64),rng.getrandbits(64),rng.choice([0,1,1000,3579545,10000000,signed(rng.getrandbits(64))]),rng.uniform(-1e5,1e5)))
 return f
def test(seed,oldseed,nr):
 ff=frames(oldseed,nr);hashes={};coverage={}
 for m in 'RAB':
  c=TimingMachine('',m);out=hashlib.sha256()
  for args in ff:
   actual=c.timer(*args);check(actual==model(*args),'old actual full clock and original time model '+str(args));out.update(actual)
  hashes[m]=out.hexdigest();coverage[m]=dict(conversions=c.conversions,covered=len(c.cov['clock']))
 check(set(hashes.values())=={'4ec4c62c4e027d1acd9d82c23eb27e22b103858aa6a703a012d4fa7ea5d35e00'} and len(ff)==33162 and sum(not a[2]for a in ff)==5352 and all(x['conversions']==55620 for x in coverage.values()),'actual frozen original clock historical digest and whole original timer inventory')
 return dict(summary=dict(roots=1,cases=len(ff),invocations=len(ff)*3,failures=0),differences={},old_clock_seed=oldseed,retail_timer_digest=hashes,coverage=coverage,actual_fallback=5352)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],sys.argv[2],int(sys.argv[3]))))
