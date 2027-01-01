"""Offline synthetic-record observation only; actual original and two untouched compiler products."""
import sys,hashlib
sys.path[:0]=['/judge','/libpy']
import bare
from bare import *
from native_identity_v3 import mapped
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from collections import Counter
A=0x408130
LEN=0x311
def direct(seed,n):
 plan=bare.load('plan')
 saved=bare.mapped;bare.mapped=mapped
 try:_,cpu=bare.start()
 finally:bare.mapped=saved
 r=keyed(seed,'independent synthetic record observation')
 counts=Counter();aligns=Counter();results={m:hashlib.sha256()for m in cpu};read_hash={m:hashlib.sha256()for m in cpu};bad={};expected=hashlib.sha256()
 for c in cpu.values():
  c.reads=[];c.writes=[];c.other=[];c.rec=DATA+0x2000
  def read(v,k,p,w,value,c):
   if STACK-65536<=p and p+w<=STACK:return
   if c.rec<=p and p+w<=c.rec+LEN:c.reads.append((p-c.rec,w))
   else:c.other.append((hex(p),w))
  def write(v,k,p,w,value,c):
   if STACK-65536<=p and p+w<=STACK:return
   c.writes.append((hex(p),w,value))
  c.v.hook_add(UC_HOOK_MEM_READ,read,c);c.v.hook_add(UC_HOOK_MEM_WRITE,write,c)
 for i in range(n):
  rec=DATA+0x2000+(i%32);aligns[str(rec%32)]+=1
  raw=bytearray(r.randbytes(LEN+32));off=16
  if i<587:
   raw[off+0xa4:off+0x2ef]=b'\0'*587
   raw[off+0xa4+i]=1+r.randrange(255);kind='isolated'
  elif i%9==0:raw[off+0xa4:off+0x2ef]=b'\xff'*587;kind='filled'
  elif i%9==1:raw[off+0xa4:off+0x2ef]=b'\0'*587;kind='empty'
  else:kind='synthetic'
  raw=bytes(raw);counts[kind]+=1;actual={}
  for m,c in cpu.items():
   c.rec=rec;c.write(rec-off,raw);c.reads.clear();c.writes.clear();c.other.clear()
   ans=c.call(A,ecx=rec,clobber=i,limit=10000)&255
   state=c.read(rec-off,LEN+32)
   payload={p+j for p,w in c.reads for j in range(w)}
   check(not c.writes and not c.other and state==raw,'actual pure record observation')
   check(payload==set(range(0xa4,0x2ef)),'actual full expected original read domain')
   actual[m]=(ans,state,c.reads[:]);results[m].update(bytes([ans])+state);read_hash[m].update(repr(c.reads).encode())
  for m in 'AB':
   if actual[m]!=actual['R']:bad.setdefault(m,[]).append(i)
  expected.update(bytes([actual['R'][0]])+raw)
 blocks={m:c.seen(A,225)for m,c in cpu.items()}
 obs=dict(cases=n,failures=sum(map(len,bad.values())),models=plan['procedures'][hex(A)]['details']['models'],paths=dict(counts),blocks=blocks,expected=expected.hexdigest(),hashes={m:h.hexdigest()for m,h in results.items()},read_hashes={m:h.hexdigest()for m,h in read_hash.items()},alignments=dict(aligns),same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
 return dict(summary=dict(cases=n,roots=1,invocations=sum(c.calls for c in cpu.values()),failures=obs['failures']),observations={hex(A):obs},differences={hex(A):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
