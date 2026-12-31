"""Real native 80-vertex draw state callback. Independently generate finite vertex buffers and verify actual 1920-byte submission, game writes and ordered device/matrix events. Numeric D3DX and device boundaries are explicit; no real GPU assertion."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from bare import *
import render_strip_model as r
from collections import Counter
H=0x4dca10

def direct(seed,n,selected=None):
 p,allc=start();cs={m:c for m,c in allc.items()if selected is None or m in ('R',selected)};digs={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};coverage={m:set()for m in cs};blocks={m:set()for m in cs};paths=Counter()
 for c in cs.values():r.set_up(c,p)
 def trial(c,t,j):
  r.reset(c,t);c.n=80;extra=keyed(seed,'actual ribbon80 vertices/'+str(j)).randbytes(1920-len(t[1]));c.write(r.FAR+len(t[1]),extra);buf=t[1]+extra;c.blocks.clear()
  check(len(buf)==80*24 and c.call(H,args=(r.ITEM,),pop=0,clobber=j,limit=180000)==0,'actual native 80 callback return')
  eligible=bool(t[0][0][r.ITEM-DATA+0x4b4]and t[0][0][r.ITEM-DATA+0x4b5]);check((r.STRIP,r.ITEM,r.FAR,80)in c.visits,'actual 80 native strip entry')
  drawn=[v for v in c.events if v[:2]==('device',83)and v[2][1]==5]
  check(len(drawn)==int(eligible)and c.read(r.FAR,1920)==buf,'actual submitted buffer and visibility')
  if drawn:check(drawn[0][2][2]==78 and drawn[0][2][4]==24 and drawn[0][-1]==sha(buf),'actual 80 vertices, 78 strip triangles, all bytes')
  base=c.addr[H]
  for pc,width in c.blocks:
   if base<=pc<base+197:check(pc+width<=base+197,'code outside actual original body');off=pc-base;coverage[c.mode].update(range(off,off+width));blocks[c.mode].add((off,width))
  got=r.outcome(c);return (got,sha(buf)),eligible,len(c.events),sum(e[0]=='D3DX'for e in c.events)
 for j in range(n):
  t=r.fixture(seed+'/actual80',j);expected=None
  for m,c in cs.items():
   got,on,ev,mat=trial(c,t,j);digs[m].update(repr(got).encode());writes[m].update(repr(got[0][2]).encode())
   if expected is None:expected=got;paths['actually_submitted']+=on;paths['filtered_before_draw']+=not on;paths['device_and_matrix_calls']+=ev;paths['modeled_D3DX_import_calls']+=mat
   else:check(got==expected,'actual original and compiled native draw state')
 hashes={m:x.hexdigest()for m,x in digs.items()};wh={m:x.hexdigest()for m,x in writes.items()};ed={m:dict(body=197,covered=len(coverage[m]),blocks=sorted(blocks[m]))for m in cs};check(set(hashes.values())=={hashes['R']}and len(set(wh.values()))==1 and all(s==set(range(197))for s in coverage.values())and all(x==ed['R']for x in ed.values()) and paths['actually_submitted']+paths['filtered_before_draw']==n and all(c.calls==n for c in cs.values()),'actual full body and equal native execution')
 return dict(observations={hex(H):dict(cases=n,failures=0,models=['actual finite D3DX numerical matrix boundary; real compiled local matrix backends','recorded virtual graphics device calls and complete 1920-byte submitted buffer; no GPU image equivalence'],paths=dict(paths),blocks=ed,hashes=hashes,expected=hashes['R'],writes=wh,same_observed_blocks=True,measured_calls={m:c.calls for m,c in cs.items()})},differences={},summary=dict(roots=1,cases=n,invocations=len(cs)*n,failures=0))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]),sys.argv[3]if len(sys.argv)>3 else None)))
