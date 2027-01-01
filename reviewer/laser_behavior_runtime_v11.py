import sys,json,hashlib,collections
from pathlib import Path
from gate133 import Image as GateImage
from native_identity import identify
from unicorn import Uc as BaseUc,UC_HOOK_CODE
PROBE_SEED=int(sys.argv[1],16)
R=GateImage(Path('/reference/original.exe'));IM={'R':R,**{m:GateImage(Path('/artifacts/trial'+m),'battle',m) for m in 'AB'}}
PLANS=json.loads(Path('/accept/laser-scopes-v11.json').read_bytes());ROOTS={};CUR='R';SAVES={};TRACES={m:{} for m in IM}
for m,im in IM.items():
 ROOTS[m]={}
 for h,p in PLANS.items():
  address=int(h,16);row=p['procedures'][h];ep=address if m=='R' else im.symbols[p['native_entries'][h]['symbol']];ROOTS[m][ep]=(h,row['length'])
def reference():
 global CUR
 CUR='R';return R
def Image(folder,unit,mode):
 global CUR
 CUR=mode;return IM[mode]
def save(p,data,replace=False):
 global CUR
 SAVES[Path(p).name]=data;CUR='R'
class TracedUc:
 def __init__(self,*a,**k):
  self.inner=BaseUc(*a,**k);self.mode=CUR
 def __getattr__(self,n):return getattr(self.inner,n)
 def emu_start(self,begin,*a,**k):
  row=ROOTS[self.mode].get(begin)
  if row is None:return self.inner.emu_start(begin,*a,**k)
  h,n=row;trace=[];hook=self.inner.hook_add(UC_HOOK_CODE,lambda u,p,s,d:trace.append((p-begin,s)),begin=begin,end=begin+n-1)
  try:return self.inner.emu_start(begin,*a,**k)
  finally:
   self.inner.hook_del(hook);TRACES[self.mode].setdefault(h,[]).append(trace)
