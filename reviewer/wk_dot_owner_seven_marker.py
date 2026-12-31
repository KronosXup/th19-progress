"""Independent native old marker and both actual shared slot3 copies.

Full concrete virtual slot, real Notice::enqueue, actor lookup and ordered
state writes; two previously bounded creation endpoints are observed explicitly.
These tests supplement the old sealed behavior; they do not replace it.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_owner_seven_phase import Run,queue,expected_queue,native,QUEUE_SIZE
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
O=DATA+0x9000;CTX=DATA+0x4500;PLAYER=DATA+0x30000;BANK=DATA+0x26000;REC=DATA+0x27000;POOL=DATA+0x1a000;NODE=REC+4;LIVE=POOL+0x6414;SPARE=POOL+0x643c;POINT=DATA+0x4300
H=0x41b420;SH=0x418c90
def run(seed,n):
 truth={};alias_truth={};outputs={};root_records={}
 for mode in 'RAB':
  c=Run(mode);im=c.img;v=c.v;retail=mode=='R'
  vt=0x5a8ea4 if retail else im.symbols['??_7EXNazrinInf@@6B@'];c.addr[H]=im.ptr(vt+16)
  check(c.addr[H]==(H if retail else native(im,'?begin_spell@EXNazrinInf@@'))and vt+16 in im.reloc,'real old marker native slot4')
  c.addr[SH]=im.ptr(vt+12);check(c.addr[SH]==(SH if retail else native(im,'?set_target@EXNazrinInf@@'))and vt+12 in im.reloc,'real shared Nazrin slot3')
  notice=0x625440 if retail else im.symbols['_notice'];d=0x5c4e0a if retail else im.symbols['_notice_descriptors']+10;ttl=struct.unpack('<h',c.read(d+29*20,2))[0]
  v.mem_protect(notice&~4095,((notice+QUEUE_SIZE+4095)&~4095)-(notice&~4095),UC_PROT_READ|UC_PROT_WRITE)
  anim=0x4cb960 if retail else native(im,'?support_4cb960@Bank@@')
  circle=0x5200f0 if retail else native(im,'?create_circle@ActorPool@@')
  lookup=0x520240 if retail else native(im,'?lookup@ActorPool@@')
  enq=0x4bb8d0 if retail else native(im,'?enqueue@Notice@@')
  events=[];writes=[];covered=set();alias_covered=set();dig=hashlib.sha256();alias_sig=hashlib.sha256();paths=Counter();handles=[]
  def watch(v,pc,size,kind):
   sp=v.reg_read(SP);cx=v.reg_read(CX)
   arg=lambda i:get(c.read(sp+4+4*i,4))
   if kind=='notice':
    check(cx==notice,'actual notice receiver');events.append((kind,arg(0),signed(arg(1))));return
   if kind=='lookup':
    check(cx==POOL,'actual pool receiver');events.append((kind,arg(0)));return
   ptr=arg(0);check(STACK-65536<=ptr<STACK,'true local result pointer')
   if kind=='create':
    check(cx==BANK and arg(2)==9 and arg(3)==O+0x18 and arg(4)==0 and arg(5)==MASK and (arg(6),arg(7))==(0,0),'actual named animation request')
    events.append((kind,c.read(arg(3),12),arg(2),arg(4),arg(5),arg(6),arg(7)));val=handle;pop=8
   else:
    check(cx==POOL and arg(1)==O+0x18 and arg(2)==0 and arg(3)==999 and arg(4)==1 and (v.reg_read(X0+3)&MASK)==fbits(100.),'actual named region request')
    events.append((kind,c.read(arg(1),12),arg(2),arg(3),arg(4),v.reg_read(X0+3)&MASK));val=token;pop=5
   v.mem_write(ptr,word(val));v.reg_write(AX,ptr);v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,get(c.read(sp,4)))
  def mem(v,access,p,size,val,_):
   if STACK-65536<=p<STACK:return
   if O<=p<O+0xe4 or PLAYER<=p<PLAYER+0x2100 or REC<=p<REC+0xc8 or notice<=p<notice+QUEUE_SIZE:
    if notice<=p<notice+QUEUE_SIZE:p=0x625440+p-notice
    writes.append((p,size,val&((1<<(size*8))-1)))
  for address,kind in ((anim,'create'),(circle,'region'),(lookup,'lookup'),(enq,'notice')):
   v.hook_add(UC_HOOK_CODE,watch,kind,begin=address,end=address)
  v.hook_add(UC_HOOK_MEM_WRITE,mem)
  for j in range(n):
   rng=keyed(seed,'real old-birth marker '+str(j));handle=(j%5!=0)*0x10001;token=0x30007+(j%8)
   owner=bytearray(rng.randbytes(0xe4));player=bytearray(rng.randbytes(0x2100));p=struct.pack('<fff',[-192.,192.,0.,-0.,-1.85,32.001,rng.uniform(-320.,320.)][j%7],rng.uniform(-31,448),rng.uniform(-5,5));put(owner,0,vt);put(owner,0xd0,CTX);put(owner,0xdc,j%5);put(player,0x44,BANK);player[0x68c:0x698]=p;put(player,0x2084,(get(player,0x2084)&~1)|(j&1));c.write(O,owner);c.write(PLAYER,player);c.write(CTX+4,word(PLAYER));c.write(CTX+0x30,word(POOL));c.write(BANK,word(0)*32)
   rec=bytearray(0xc8);put(rec,0,1<<24);put(rec,4,REC);put(rec,0xc,LIVE);put(rec,0x10,LIVE);put(rec,0x14,(rng.getrandbits(12)|1));put(rec,0x90,token);put(rec,0xc4,CTX);c.write(REC,rec)
   pool=bytearray(0x80);put(pool,8,NODE);put(pool,0x14,NODE);put(pool,0x3c,SPARE);c.write(POOL+0x6410,pool)
   nq=queue(rng,j,29);v.mem_write(notice,nq);events.clear();writes.clear();c.blocks.clear()
   ret=c.call(H,ecx=O,clobber=j,limit=120000)
   px=single(get(p));pan=int(single(fbits(single(fbits(px*1000.))/192.)));exp_nq=expected_queue(nq,29,pan,{29:ttl},paths)
   owner[0x18:0x24]=p;put(owner,0xd4,handle);put(owner,0xdc,1);put(owner,0xe0,token)
   if not get(player,0x2084)&1:
    put(player,0x2080,0);put(player,0x2084,get(player,0x2084)|1)
   for off,val in ((0x2074,39),(0x2078,40),(0x207c,fbits(40.))):put(player,off,val)
   put(rec,0x14,(get(rec,0x14)&~0x100)|0x2c0)
   exp_ev=[('notice',29,pan),('create',p,9,0,MASK,0,0),('region',p,0,999,1,fbits(100.)),('lookup',token)]
   check(ret==0 and c.read(O,0xe4)==owner and c.read(PLAYER,0x2100)==player and c.read(REC,0xc8)==rec and c.read(notice,QUEUE_SIZE)==exp_nq and c.read(POOL+0x6410,0x80)==pool and events==exp_ev,'real marker state '+str((mode,j,events,exp_ev,mismatch(c.read(O,0xe4),owner),mismatch(c.read(PLAYER,0x2100),player))))
   s=(bytes(owner[4:]),bytes(player),bytes(rec),exp_nq,tuple(events),tuple(writes));dig.update(repr(s).encode())
   if retail:truth[j]=s
   else:check(truth[j]==s,'marker exact actual ordered state '+str((mode,j)))
   a=c.addr[H];covered.update(x-a for pc,sz in c.blocks for x in range(pc,pc+sz)if a<=x<a+300)
   # Additional true alias (original shared address, distinct concrete candidate).
   owner=bytearray(rng.randbytes(0xe4));put(owner,0,vt);put(owner,0xdc,(0,0,0,1,2,MASK)[j%6]);put(owner,0x98,[0,1,0x81][j%3]);c.write(O,owner);p2=rng.randbytes(12);c.write(POINT,p2)
   events.clear();writes.clear();c.blocks.clear();ret=c.call(SH,ecx=O,args=(POINT,),clobber=j)
   if not get(owner,0xdc):
    flag=get(owner,0x98)
    if not flag&1:put(owner,0x94,0);put(owner,0x98,flag|1)
    for off,val in ((0x88,MASK),(0x8c,0),(0x90,0),(0xd8,10)):put(owner,off,val)
    owner[0x9c:0xa8]=p2
   check(ret==0 and c.read(O,0xe4)==owner and c.read(POINT,12)==p2 and not events,'real shared alias state '+str((mode,j,mismatch(c.read(O,0xe4),owner))))
   s=(bytes(owner[4:]),p2,tuple(writes));alias_sig.update(repr(s).encode())
   if retail:alias_truth[j]=s
   else:check(alias_truth[j]==s,'real shared alias ordered write '+str((mode,j)))
   a=c.addr[SH];alias_covered.update(x-a for pc,sz in c.blocks for x in range(pc,pc+sz)if a<=x<a+134)
  outputs[mode]=dict(marker=dict(cases=n,digest=dig.hexdigest(),offsets=sorted(covered),covered=len(covered),paths=paths),alias=dict(cases=n,digest=alias_sig.hexdigest(),offsets=sorted(alias_covered),covered=len(alias_covered)))
  check(len(covered)==300 and len(alias_covered)==134,'actual coverage old marker and alias '+str((mode,len(covered),len(alias_covered))))
 return dict(executions=6*n,per_mode=outputs,scope='Real old native slot4 and the other real slot3 copy, actual Notice/lookup, ordered player clock/pose/region flag writes. Animation creation and region creation observed at their registered existing named boundaries; previous full sealed behavioral history remains required.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
