"""Actual original-registered draw callback before/after native real trophy updates."""
import sys,json,random,hashlib
sys.path[:0]=['/judge','/libpy']
from gate133 import check,sha
from wk_dot_trophy_draw_runtime_v3 import TrophyMachine
class Draw(TrophyMachine):
 def run(self,j,seed):
    ids=self.reset_fixture(j,seed);self.capture=True;owner=self.call(self.factory,ids[0]);d=self.d
    draw=d(owner+12);up=d(owner+8)
    check(d(draw+8)==self.draw and d(draw+0x24)==owner and d(up+8)==self.cb,'actual original registered callbacks and receiver')
    history=[]
    for phase in range(2):
      before=self.state(owner);events=len(self.trophy_calls);writes=len(self.native_writes);trace=len(self.trace)
      for _ in range(3):
        check(self.call(d(draw+8),0,(d(draw+0x24),))==1 and self.state(owner)==before,'actual registered draw returned1, unchanged owner')
      check((events,writes,trace)==(len(self.trophy_calls),len(self.native_writes),len(self.trace)),'actual no new draw writes/events')
      history.append(before)
      if phase==0:check(self.call(d(up+8),0,(owner,))==1,'actual native update between draws')
    self.call(self.transition,owner,(2,),1)
    check(self.call(d(up+8),0,(owner,))==1 and not self.live and not d(self.own),'actual native retirement and owner release')
    history.append(self.state(owner));self.capture=False
    return history,tuple(self.trophy_calls),tuple(self.native_writes),tuple(self.trace)
def run(seed,n):
    e={m:Draw('',m)for m in 'RAB'};r=random.Random(sha((seed+'|real-registered-draw').encode()));h={m:hashlib.sha256()for m in e}
    for j in range(n):
      k=r.getrandbits(32);z={m:t.run(j,k)for m,t in e.items()};check(z['R']==z['A']==z['B'],'actual original registered draw parent full events and state')
      for m,v in z.items():h[m].update(repr(v).encode())
    blocks={m:dict(body=6,covered=len(t.cover['draw']),executed_offsets=sorted(t.cover['draw']))for m,t in e.items()};dig={m:v.hexdigest()for m,v in h.items()}
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==6 and len(set(dig.values()))==1,'actual complete registered callback body')
    return dict(summary=dict(roots=1,cases=n,invocations=n*18,failures=0),observations={'0x55bf30':dict(cases=n,models=['host OS heap and lock/GDI/COM boundaries'],failures=0,hashes=dig,blocks=blocks,same_observed_blocks=True,draw_calls_each=6*n)},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
