"""Actual native shared virtual callback. Independent whole-object and memory guards, all seven real slot4 classes; separately all eight true slot5 alias tables. No copied original caller code in a candidate."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
H=0x409900;BASE=DATA+0x2000;OBJ=BASE+0x40;SIZE=0x400;TYPE={'PL16':0x5a9714,'Reimu':0x5a8af0,'Nazrin':0x5a8ef4,'Orin':0x5a901c,'Yachie':0x5a92a0,'Mamizou':0x5a91b8,'PL15':0x5a964c,'Marisa':0x5a8bf8}
def run(seed,n,alias=False):
 q,cs=start();selected=[k for k in TYPE if alias or k!='Orin'];names={};aliases={}
 for m,c in cs.items():
  names[m]={};aliases[m]={}
  for role,t0 in TYPE.items():
   t=c.addr[t0];typ='.?AVAura'+role+'Inf@@';check(ni.rtti(c.img,t)==typ and t+16 in c.img.reloc and t+20 in c.img.reloc,'actual class identity and real slots '+role)
   a=c.img.ptr(t+16);b=c.img.ptr(t+20)
   if m=='R':check(a==(0x41c9c0 if role=='Orin'else H)and b==H,'actual original shared slot identity')
   else:
    check(b==c.img.symbols['?on_slot5@AuraInf@@UAEHXZ']and b!=c.addr[H]and c.img.procs[b]==[('AuraInf::on_slot5',3)]and min(v-b for v in c.img.starts if v>b)==16 and c.img.read(b,16)==cs['R'].img.read(H,16),'actual uncredited generated slot5 copy')
    check(a!=c.addr[H]if role=='Orin'else a==c.addr[H],'actual inherited slot4 or Orin specific slot')
    f='_place_'+role.lower()+'_aura';c.addr[0x7ffe0000]=c.img.symbols[f];c.write(OBJ,bytes([0x76])*0x180);rv=c.call(0x7ffe0000,args=(OBJ,1),pop=0)
    check(rv==OBJ and get(c.read(OBJ,4))==t and get(c.read(OBJ+0x64,4))==1,'actual constructor and side for '+role)
    names[m][role]=typ
   aliases[m][role]=dict(original_table=hex(t0),actual_type=typ,slot4_default=role!='Orin',slot5_default=True)
  if alias:c.addr[H]=c.img.ptr(c.addr[TYPE['Reimu']]+20)
  c.calls=0;c.v.hook_del(c.hook);c.writes=[];c.cover=set()
  def writes(v,k,a,width,value,ctx):
   if STACK-65536<=a and a+width<=STACK:return
   ctx.writes.append((a,width,value&((1<<(width*8))-1)))
  def cover(v,a,k,ctx):ctx.cover.update(range(a-ctx.addr[H],a-ctx.addr[H]+k))
  c.v.hook_add(UC_HOOK_MEM_WRITE,writes,c);c.v.hook_add(UC_HOOK_CODE,cover,c,begin=c.addr[H],end=c.addr[H]+2)
 paths=Counter();hashes={m:hashlib.sha256()for m in cs};w={m:hashlib.sha256()for m in cs};fails={}
 for j in range(n):
  role=selected[j%len(selected)];t0=TYPE[role];paths[role]+=1
  r=keyed(seed,('alias'if alias else 'primary')+' real role/'+str(j));data=r.randbytes(SIZE)
  for m,c in cs.items():
   t=c.addr[t0];a=c.img.ptr(t+(20 if alias else 16));check(a==c.addr[H],'actual compiler-native direct dispatch address')
   b=paint(data,OBJ-BASE,t);c.write(BASE,b);c.writes.clear()
   ret=c.call(H,ecx=OBJ,clobber=j,limit=5000);got=c.read(BASE,SIZE)
   check(ret==0 and got==b and not c.writes,'actual default callback return and no memory writes '+repr((m,j,role,ret,c.writes,mismatch(got,b))))
   val=paint(got,OBJ-BASE,t0)+word(ret);hashes[m].update(val);w[m].update(repr(c.writes).encode())
   if m=='R':ref=val
   elif val!=ref:fails.setdefault(hex(H),[]).append([m,j])
 blocks={m:dict(body=3,covered=len(c.cover),offsets=sorted(c.cover))for m,c in cs.items()};check(all(v['offsets']==[0,1,2]for v in blocks.values()),'entire three original code bytes')
 d={m:x.hexdigest()for m,x in hashes.items()};out=dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(len(v)for v in fails.values())),observations={hex(H):dict(cases=n,failures=sum(len(v)for v in fails.values()),same_observed_blocks=True,hashes=d,expected=d['R'],blocks=blocks,writes={m:x.hexdigest()for m,x in w.items()},models=[],paths=dict(paths))},differences=fails,actual_native_constructors=names,actual_tables=aliases,uncredited_alias=alias)
 return out
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
