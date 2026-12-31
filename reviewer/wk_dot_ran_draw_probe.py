"""Independent actual EXRanExtraInf slot4 and genuine queue parent; inert/hidden drawable path only."""
import sys,json,hashlib,struct
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
H=0x418bb0;Q=0x417280;P=0x4c50f0;G=0x5d19bc;TABLE=0x5a8d10;BASE_TABLE=0x5a8b70
O=DATA+0x9000;CH=DATA+0x17000;M=DATA+0x40000;REGIONS=((O,0xe0),(CH,0x5000),(M,0x1a00));IMAGE=0x13c;WIDTH=0x780;NODE=0x128
def ancestry(img,t):
 col=img.ptr(t-4);head=img.ptr(col+16);base=img.ptr(head+12)
 return [img.read(img.ptr(img.ptr(base+j*4))+8,80).split(b'\0')[0].decode()for j in range(img.ptr(head+8))]
def run(seed,n,parent=False):
 q,cs=start();constructors={};writes={m:hashlib.sha256()for m in cs};hashes={m:hashlib.sha256()for m in cs};covers={m:set()for m in cs};counts={m:Counter()for m in cs};fail={};paths=Counter()
 for m,c in cs.items():
  t=c.addr[TABLE];t0=c.addr[BASE_TABLE]
  check(ni.rtti(c.img,t)=='.?AVEXRanExtraInf@@'and t+16 in c.img.reloc and c.img.ptr(t+16)==c.addr[H] and ancestry(c.img,t)==['.?AVEXRanExtraInf@@','.?AVExtraAttackBaseInf@@'] and ancestry(c.img,t0)==['.?AVExtraAttackBaseInf@@'],'actual original and native two-layer hierarchy')
  if m!='R':
   c.addr[0x7fff1001]=c.img.symbols['_place_ran_extra'];c.write(CH,bytes(WIDTH))
   rv=c.call(0x7fff1001,args=(CH,),pop=0,limit=200000);check(rv==CH and get(c.read(CH,4))==t,'actual compiled EXRanExtraInf true constructor writes exact native table')
   constructors[m]=dict(type='.?AVEXRanExtraInf@@',base='.?AVExtraAttackBaseInf@@')
  c.calls=0;c.v.hook_del(c.hook);c.events=[];c.wr=[];c.outside=[]
  at=c.addr[G];c.v.mem_protect(at&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(at,word(M))
  def cv(v,a,z,m):covers[m].update(range(a-cs[m].addr[H],a-cs[m].addr[H]+z))
  def ev(v,a,z,data):
   c,k=data;cx=v.reg_read(CX);sp=v.reg_read(SP);c.events.append((k,cx,get(c.read(sp+4,4)))if k=='submit'else(k,cx))
  def w(v,k,a,size,val,c):
   if STACK-65536<=a and a+size<=STACK:return
   ip=v.reg_read(IP);which='root'if c.addr[H]<=ip<c.addr[H]+21 else 'parent'if c.addr[Q]<=ip<c.addr[Q]+90 else 'service'
   if any(p<=a and a+size<=p+n for p,n in REGIONS):c.wr.append((which,a,size,val&((1<<(size*8))-1)))
   else:c.outside.append((hex(a),size))
  c.v.hook_add(UC_HOOK_MEM_WRITE,w,c);c.v.hook_add(UC_HOOK_CODE,cv,m,begin=c.addr[H],end=c.addr[H]+20)
  for root,tag in ((H,'member'),(P,'submit'),(Q,'parent')):
   a=c.addr[root];c.v.hook_add(UC_HOOK_CODE,ev,(c,tag),begin=a,end=a)
 for j in range(n):
  rr=keyed(seed,'EXRan independent '+str(parent)+'/'+str(j));kcount=(j%5)if parent else 1;depth=(j//5)%4 if parent else 0;pre=bool((j//20)%2);control=parent and j%7==0
  pdata=bytearray(0xe0);put(pdata,0x64,CH+NODE if kcount else 0);put(pdata,0x70,CH+(kcount-1)*0x1000+NODE if kcount else O+0x60)
  if pre:put(pdata,0x74+depth*4,CH+NODE)
  put(pdata,0x84,depth);mdata=bytes(0x1a00);children=bytearray(rr.randbytes(0x5000))
  for k in range(5):
   v=k*0x1000
   put(children,v+IMAGE+0x5fc,0);children[v+IMAGE+0x4b4]=(j+k)%2;children[v+IMAGE+0x4b5]=0;put(children,v+IMAGE+0x578,0)
   p0=CH+v;put(children,v+NODE,p0);put(children,v+NODE+4,p0+0x1000+NODE if k+1<kcount else 0);put(children,v+NODE+8,p0-0x1000+NODE if k else O+0x60);put(children,v+NODE+12,O+0x60)
  dest=CH+(kcount-1)*0x1000 if parent and kcount else CH
  order=([CH+k*0x1000 for k in range(kcount)][1 if control and kcount else 0:])if parent else[dest]
  expected=([('parent',O)]if parent else[])+[x for k in order for x in [('member',k),('submit',M,k+IMAGE)]]
  paths[f'{kcount}/{depth}/{int(pre)}/{int(control)}' if parent else str(j%2)]+=1
  for m,c in cs.items():
   buff=bytearray(children)
   for k in range(5):put(buff,k*0x1000,c.addr[BASE_TABLE]if control and k==0 else c.addr[TABLE])
   c.write(O,bytes(pdata));c.write(CH,bytes(buff));c.write(M,mdata);c.events.clear();c.wr.clear();c.outside.clear()
   rv=c.call(Q if parent else H,ecx=O if parent else dest,clobber=j,limit=500000)
   state=bytearray(c.read(CH,len(buff)))
   check(state==buff and c.read(M,len(mdata))==mdata,'actual hidden sprite child and manager immutable')
   for k in range(5):put(state,k*0x1000,BASE_TABLE if control and k==0 else TABLE)
   actual=(c.read(O,len(pdata)),bytes(state),c.read(M,len(mdata)),rv,list(c.events),list(c.wr),list(c.outside))
   check(not c.outside and c.read(c.addr[G],4)==word(M),'guarded writes only, actual manager global stable')
   if m=='R':check(rv==0 and list(c.events)==expected,'actual original specific direct/queue service order');ref=actual
   elif actual!=ref:
    f=fail.setdefault(hex(H),{}).setdefault(m,dict(n=0,case=j,events=[ref[4],actual[4]],writes=[ref[5],actual[5]],ret=[ref[3],rv]));f['n']+=1
   hashes[m].update(actual[0]+actual[1]+actual[2]+word(rv)+repr(actual[4:]).encode());writes[m].update(repr(c.wr).encode())
   counts[m].update(x[0]for x in c.events);counts[m]['base-control']+=int(control and kcount>0)
 blocks={m:dict(body=21,covered=len(z),offsets=sorted(z))for m,z in covers.items()};hh={m:z.hexdigest()for m,z in hashes.items()};nf=sum(v['n']for v in fail.get(hex(H),{}).values())
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=nf),observations={hex(H):dict(cases=n,failures=nf,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,hashes=hh,expected=hh['R'],writes={m:z.hexdigest()for m,z in writes.items()},models=q['procedures'][hex(H)]['details']['models'],paths=dict(paths),counts=counts)},differences=fail,constructors=constructors,scope='Actual native EXRanExtraInf direct finish and queue parent; real Manager::show executed only its hidden/inactive branch. Full guarded child/queue/manager state and all ordered actual writes, no visible GPU claim.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3 and sys.argv[3]=='parent')))
