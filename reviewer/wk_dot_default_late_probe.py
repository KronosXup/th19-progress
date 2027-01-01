"""Actual default AuraInf non-reading point/box virtuals: independent controlled real base table, no ordinary player construction claim."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
BASE=DATA+0x2000;OBJ=BASE+0x40;SIZE=0x600;PT=BASE+0x400;TAB=0x5a8b20
def one(seed,n,H):
 q,cs=start();slot,pop={0x409910:(7,2),0x415a30:(8,4)}[H];names={};hashes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};writes={m:hashlib.sha256()for m in cs};fails={};paths=Counter()
 for m,c in cs.items():
  t=c.addr[TAB];a=c.img.ptr(t+4*slot);check(ni.rtti(c.img,t)=='.?AVAuraInf@@'and t+4*slot in c.img.reloc and a==c.addr[H],'actual compiler native AuraInf base virtual '+hex(H))
  if m!='R':check(c.img.procs[a]==[(q['native_entries'][hex(H)]['pdb_name'],5)]and min(v-a for v in c.img.starts if v>a)==16 and c.img.read(a,16)==cs['R'].img.read(H,16),'actual full native raw range')
  names[m]=dict(type='.?AVAuraInf@@',original_table=hex(TAB),slot=slot)
  c.calls=0;c.v.hook_del(c.hook);c.w=[]
  def w(v,k,a,width,value,ctx):
   if STACK-65536<=a and a+width<=STACK:return
   ctx.w.append((a,width,value&((1<<(width*8))-1)))
  def cover(v,a,k,m):covers[m].update(range(a-cs[m].addr[H],a-cs[m].addr[H]+k))
  c.v.hook_add(UC_HOOK_MEM_WRITE,w,c);c.v.hook_add(UC_HOOK_CODE,cover,m,begin=a,end=a+4)
 for j in range(n):
  rr=keyed(seed,'base default contact/'+hex(H)+'/'+str(j));data=rr.randbytes(SIZE);bits=[rr.randrange(2**32)for _ in range(pop-1)];point=[PT,0,0xffffffff][j%3];args=(point,*bits);paths['valid'if j%3==0 else 'null'if j%3==1 else 'invalid_unread']+=1
  for m,c in cs.items():
   t=c.addr[TAB];b=paint(data,OBJ-BASE,t);c.write(BASE,b);c.w.clear()
   ret=c.call(H,ecx=OBJ,args=args,pop=pop,clobber=j,limit=5000);got=c.read(BASE,SIZE);check(not c.w and got==b,'default contact actual immutable controlled state')
   val=paint(got,OBJ-BASE,TAB)+word(ret);hashes[m].update(val);writes[m].update(repr(c.w).encode())
   if m=='R':check(ret==0,'actual original base default zero');ref=val
   elif ref!=val:fails.setdefault(hex(H),[]).append([m,j])
 blocks={m:dict(body=5,covered=len(v),offsets=sorted(v))for m,v in covers.items()};d={m:v.hexdigest()for m,v in hashes.items()};nf=sum(len(v)for v in fails.values())
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=nf),observations={hex(H):dict(cases=n,failures=nf,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes=d,expected=d['R'],blocks=blocks,writes={m:v.hexdigest()for m,v in writes.items()},paths=dict(paths),models=[])},differences=fails,tables=names)
def run(seed,n):
 a=one(seed,n,0x409910);b=one(seed,n,0x415a30)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],tables={'0x409910':a['tables'],'0x415a30':b['tables']})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
