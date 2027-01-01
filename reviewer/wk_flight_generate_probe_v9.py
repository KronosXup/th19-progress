import sys,json,random,hashlib,collections,struct
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,check
from native_identity import identify
from vendor_map_flight_guard_image_v1 import FlightGuardMapImage
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn import x86_const as X
from capstone import *
seed=sys.argv[1];plans=json.loads(Path('/accept/flight-scopes-v9.json').read_bytes());r=Image(Path('/reference/original.exe'));images={m:FlightGuardMapImage(Path('/artifacts/trial'+m),'battle',m)for m in 'AB'}
P=0x4300000;O=P+0x1000;CH=P+0x3000;OLD=P+0x5000;ARGS=P+0x7000;PAUSE=P+0x8000;SP=P+0xc000;END=P+0xc100
pk=lambda x:struct.pack('<I',x&0xffffffff);fl=lambda x:struct.pack('<f',x)
out={};c=Cs(CS_ARCH_X86,CS_MODE_32)
for h,plan in plans.items():
 root=int(h,16);row=plan['procedures'][h];s=plan['native_entries'][h];child_v=next((t,v)for t,v in plan['anchors'].items()if v['symbol'].startswith('??_7EX'));name=child_v[1]['symbol'];original_vt=int(child_v[0],16);original_begin=r.ptr(original_vt+4);size=next(int(x.op_str,16)for x in c.disasm(r.read(root,100),root)if x.mnemonic=='push'and x.op_str.startswith('0x7'));truth={};results={}
 for lay in ('R','A','B'):
  R=lay=='R';i=r if R else images[lay];sym=lambda n,a:a if R else i.symbols[n];entry=root if R else identify(i,plan,r)[1][root];vt=sym(name,original_vt);begin=i.ptr(vt+4);rg=sym('_rng1',0x5c6620);lock=sym('_stream_guard',0x62aef8);pause=sym('_pause_state',0x5d1a54);u=Uc(UC_ARCH_X86,UC_MODE_32);u.mem_map(i.base,(len(i.data)+4095)&~4095);u.mem_write(i.base,i.data);u.mem_map(P,0xd000);u.mem_map(0,4096);rng=random.Random(int(seed,16)^root);count=0;err=[];visited=set(); trace=[];traces=[];digest=hashlib.sha256();evt=[];tally=collections.Counter();depth=0
  def rd(a):return struct.unpack('<I',u.mem_read(a,4))[0]
  def wr(a,b):u.mem_write(a,pk(b))
  def ret(sp,pop,result):u.reg_write(X.UC_X86_REG_EAX,result);u.reg_write(X.UC_X86_REG_ESP,sp+4+pop);u.reg_write(X.UC_X86_REG_EIP,rd(sp))
  def hook(u,pc,n,k):
   global depth
   sp=u.reg_read(X.UC_X86_REG_ESP);owner=u.reg_read(X.UC_X86_REG_ECX);x=rd(sp+4)
   if k=='alloc':
    align=rd(sp+8);assert (x,align)==(size,4);evt.append((k,x,align));ret(sp,8,CH)
   elif k=='enter':assert x==lock and depth==0;depth=1;wr(lock+44,1);evt.append((k,));ret(sp,0,0)
   elif k=='leave':assert x==lock and depth==1;depth=0;wr(lock+44,0);evt.append((k,));ret(sp,0,0)
   else:
    assert owner==CH and x==ARGS and rd(CH)==vt;evt.append((k,bytes(u.mem_read(ARGS,84)).hex()));wr(CH+0x128,CH);ret(sp,4,0)
  for nm,a,k in [('?do_allocate@debug_memory_resource@@UAEPAXII@Z',0x4d6b50,'alloc'),('_enter',0x46230c,'enter'),('_leave',0x46231d,'leave')]:
   zz=sym(nm,a);u.hook_add(UC_HOOK_CODE,hook,k,begin=zz,end=zz)
  u.hook_add(UC_HOOK_CODE,hook,'actual-child-virtual-begin-interface',begin=begin,end=begin)
  def code(u,pc,n,_):
   visited.update(range(pc-entry,pc-entry+n));trace.append((pc-entry,n))
  u.hook_add(UC_HOOK_CODE,code,begin=entry,end=entry+row['length']-1)
  for j in range(120):
   evt.clear();trace.clear();depth=0;paused=j%5==0;side=j%2;nodes=j%3;wr(0,0xffffffff);u.mem_write(O-16,rng.randbytes(0xf4));u.mem_write(CH-16,rng.randbytes(size+32));u.mem_write(OLD-16,rng.randbytes(0x1000));u.mem_write(ARGS,rng.randbytes(84));u.mem_write(PAUSE,bytes(0x150));u.mem_write(lock,bytes(48));wr(pause,PAUSE);wr(PAUSE+0x140,0x80000 if paused else 0);u.mem_write(rg,pk(0)+pk(rng.randrange(1,0x7fffffff))+pk(0)+pk(0x00ffff00)+pk(0x7fffffff)+pk(0));
   for k in range(6):u.mem_write(ARGS+4*k,fl((j-k*3)*.375));wr(ARGS+0x3c,side);wr(ARGS+0x40,j%48);wr(ARGS+0x44,1)
   head=O+0x60;u.mem_write(head,bytes(40));ls=[OLD+0x128+k*0x400 for k in range(nodes)];wr(head+4,ls[0]if ls else 0);wr(head+16,ls[-1]if ls else head)
   for k,x in enumerate(ls):wr(x,x-0x128);wr(x+4,ls[k+1]if k+1<nodes else 0);wr(x+8,ls[k-1]if k else head);wr(x+12,head)
   wr(SP,END);wr(SP+4,ARGS);u.reg_write(X.UC_X86_REG_ESP,SP);u.reg_write(X.UC_X86_REG_ECX,O)
   try:
    u.emu_start(entry,END,count=500000);assert u.reg_read(X.UC_X86_REG_EIP)==END and u.reg_read(X.UC_X86_REG_ESP)==SP+8 and u.reg_read(X.UC_X86_REG_EAX)==0 and rd(0)==0xffffffff and depth==0
    child=bytearray(u.mem_read(CH-16,size+32));
    if not paused:
     assert rd(CH)==vt and rd(O+0x64)==CH+0x128 and rd(CH+0x128)==CH and any(x[0]=='actual-child-virtual-begin-interface'for x in evt);child[16:20]=pk(0)
    else:assert not evt
    v=(bytes(u.mem_read(O-16,0xf4)),bytes(child),bytes(u.mem_read(OLD-16,0x1000)),bytes(u.mem_read(ARGS,84)),bytes(u.mem_read(rg,24)),evt.copy())
    if R:truth[j]=(v,tuple(trace))
    else:assert truth[j][0]==v and truth[j][1]==tuple(trace),([k for k,(a,b)in enumerate(zip(truth[j][0],v))if a!=b],[(hex(k-16),a,b)for k,(a,b)in enumerate(zip(truth[j][0][1],v[1]))if a!=b][:25],truth[j][0][-1],v[-1])
    traces.append(tuple(trace));count+=1;tally['paused'if paused else 'full parent birth']+=1;digest.update(repr(v).encode())
   except Exception as e:err.append([j,str(e),hex(u.reg_read(X.UC_X86_REG_EIP)),evt.copy()])
  results[lay]=dict(passed=count,failures=err,digest=digest.hexdigest(),paths=dict(tally),covered=len(visited),trace=hashlib.sha256(repr(traces).encode()).hexdigest())
 expected=results['R']['digest']
 fail=sum(len(v['failures'])for v in results.values())
 out[h]=dict(cases=120,failures=fail,expected=expected,hashes={m:v['digest']for m,v in results.items()},same_observed_blocks=len({v['trace']for v in results.values()})==1, instruction_paths={m:v['trace']for m,v in results.items()}, blocks={m:dict(body=row['length'],covered=v['covered'])for m,v in results.items()},models=plan['procedures'][h]['details']['models'],paths=results['R']['paths'],errors={m:v['failures']for m,v in results.items()if v['failures']})
print(json.dumps(dict(summary=dict(roots=len(out),cases=120*len(out),invocations=360*len(out),failures=sum(z['failures']for z in out.values())),observations=out,differences={h:z['errors']for h,z in out.items()if z['failures']}),allow_nan=False))
