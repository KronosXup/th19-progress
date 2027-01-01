"""Replay actual previously credited basic title skipper with exact original fixture order."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
import wk_lines_probe as old
ROOT=old.BASIC
def run(seed,count):
 p,cpus=start();r=keyed(seed,'leaf/line')
 # Original old two-scanner test draws cases for its previous first scanner before BASIC.
 # Preserve exact sample stream, but do not claim execution of the unrelated uncredited scanner.
 for j in range(count):old.sample(r,j,False)
 for c in cpus.values():old.attach(c)
 truth=hashlib.sha256();actual={m:hashlib.sha256()for m in cpus};reads={m:hashlib.sha256()for m in cpus};stats=Counter()
 for j in range(count):
  buf,base,at,left=old.sample(r,j,False);w=old.expected(buf,base,at,ROOT);truth.update(old.encode(w));text=buf[base:base+left]
  stats['empty']+=int(left==0);stats['exhausted']+=int(left>0 and get(w[0],at)==0);stats['partial']+=int(get(w[0],at)>0);stats['zero_byte']+=int(0 in text);stats['high_byte']+=int(any(b>127 for b in text))
  for k,b in (('CR',13),('LF',10),('FF',12)):stats[k]+=int(b in text)
  for m,c in cpus.items():
   c.write(DATA,buf);z=old.invoke(c,base,at,ROOT,len(buf),j);check(z==w,'actual old title skipper original fixture and write sequence')
   reads[m].update(repr(c.reads).encode());actual[m].update(old.encode(z))
 blocks={}
 for m,c in cpus.items():
  n=load('retail'if m=='R'else m)['observed'][hex(c.addr[ROOT])]['n'];blocks[m]=c.seen(ROOT,n)
 hashes={m:x.hexdigest()for m,x in actual.items()};telemetry={m:x.hexdigest()for m,x in reads.items()};check(set(hashes.values())=={truth.hexdigest()}and len(set(telemetry.values()))==1 and all(stats.values()),'actual historical scanner state/read parity')
 obs=dict(cases=count,failures=0,models=[],paths=dict(stats),expected=truth.hexdigest(),hashes=hashes,read_sequences=telemetry,same_reads=True,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
 return dict(summary=dict(roots=1,cases=count,invocations=3*count,failures=0),observations={hex(ROOT):obs},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
