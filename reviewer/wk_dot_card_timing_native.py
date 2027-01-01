import sys,json,hashlib,random
sys.path[:0]=['/judge','/libpy']
from gate133 import check
from wk_dot_card_timing_context import TimingMachine
def test(seed,n):
 rr=random.Random(seed);cases=[(a,b)for a in (-1999,-1000,-67,-66,-1,0,1,934,999,1000,2000)for b in (-100,-34,-33,-1,0,1,66,99,100)]
 cases.extend((rr.randrange(-3000,3001),rr.randrange(-199,200))for _ in range(n))
 c={m:TimingMachine('',m)for m in 'RAB'};hashes={m:hashlib.sha256()for m in c};bad={}
 for a,b in cases:
  z=rr.getrandbits(32);ref=None
  for m,x in c.items():
   v=x.encode(a,b,z);hashes[m].update(hashlib.sha256(repr(v).encode()).digest())
   if m=='R':ref=v
   elif v!=ref:bad.setdefault(m,[]).append([a,b])
 digest={m:z.hexdigest()for m,z in hashes.items()};blocks={m:dict(body=67,covered=len(x.cov['encoder']),blocks=sorted(x.encoder_blocks))for m,x in c.items()}
 check(not bad and blocks['R']==blocks['A']==blocks['B'] and blocks['R']['covered']==67 and len(set(digest.values()))==1,'actual whole CardInf encoder state, write order, all original bytes')
 return dict(summary=dict(roots=1,cases=len(cases),invocations=len(cases)*3,failures=0),observations={'0x40e550':dict(cases=len(cases),expected=digest['R'],hashes=digest,failures=0,blocks=blocks,same_observed_blocks=True,models=[])},differences={})
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
