import math,sys,itertools
sys.path[:0]=['/judge','/libpy']
import wk_dot_guided_field_context as fixture
from wk_dot_guided_field_context import *
from native_identity import rtti
H=0x4272f0;N=fixture.N=0x16000;F=B+0x4900-0x8156d4;HEAD=F+0x8156d4
def place(b,at,v):b[at-B:at-B+12]=struct.pack('<3f',*v)
def go(seed,n):
 plan,cs=start();hist=Counter();errors={};hashes={m:hashlib.sha256()for m in cs};rnd=keyed(seed,'native polygon PL14|gameplay-v1')
 for m,c in cs.items():
  init(c,dict(plan,procedures={**plan['procedures'],**{'0x419000':{'length':852},'0x53d9b0':{'length':666},'0x4bb8a0':{'length':36}}}))
  tab=0x5a9554 if m=='R' else c.img.symbols['??_7BombPL14Inf@@6B@'];check(rtti(c.img,tab)=='.?AVBombPL14Inf@@' and c.img.ptr(tab+8)==c.addr[H],'slot 2')
  c.v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
  c.hit=set();c.wid=963 if m=='R'else c.img.procs[c.addr[H]][0][1]
  def block(v,p,size,c):c.hit.update(range(p-c.addr[H],p-c.addr[H]+size));c._block(v,p,size,None)
  c.v.hook_add(UC_HOOK_BLOCK,block,c,begin=c.addr[H],end=c.addr[H]+c.wid-1)
  endpoint=0x0f24f000
  c.v.mem_map(endpoint,4096,UC_PROT_READ|UC_PROT_EXEC)
  def observe_contact(v,pc,n,c):
   esp=v.reg_read(SP);oid=v.reg_read(CX);pp,radius,theta,nside,mode,opt=struct.unpack('<6I',c.read(esp+4,24))
   check(oid in (B+0xd800,B+0xd900) and c.read(pp,12)==c.read(O+0x30,12) and nside==8 and (mode,opt)==(0,1),'shape-owner slot13 forwarded state')
   c.trace_field.append(('slot13',oid,radius,theta));v.reg_write(AX,1);v.reg_write(SP,esp+28);v.reg_write(IP,g(c,esp))
  c.v.hook_add(UC_HOOK_CODE,observe_contact,c,begin=endpoint,end=endpoint)
  def track(v,p,n,z):
   c,a=z;sp=v.reg_read(SP)
   if a in (0x4ee640,0x530320,0x51f860):
    getarg=lambda i:g(c,sp+4*i)
    if a==0x4ee640:pp=getarg(1);args=[getarg(2),getarg(3),getarg(4)]
    elif a==0x530320:pp=getarg(1);args=[v.reg_read(X0+2)&0xffffffff,v.reg_read(X0+3)&0xffffffff,getarg(2)]
    else:pp=getarg(2);args=[v.reg_read(X0+3)&0xffffffff,getarg(3),getarg(4)]
    c.trace_field.append((a,c.read(pp,12),args))
   elif a==0x4eeb30:c.trace_field.append((a,v.reg_read(CX)))
  for a in (0x4ee640,0x530320,0x51f860,0x4eeb30):c.v.hook_add(UC_HOOK_CODE,track,(c,a),begin=c.addr[a],end=c.addr[a])
 for j in range(n):
  edge=rnd.randbytes(16);data,q,meta=setup_role(rnd,j,RAN,active=(j%4!=0));b=bytearray(data);side=meta['side'];dur=meta['n'];age=meta['i']
  player=(float(j%15-7),180.+j%19,2.5);axis=(-1.,-.1,0.,.1,1.)[j%5];heading=(0.,.125,-.5,3.75,-4.25,.27,217.,-217.,250.,-250.,12.,-12.)[j//3%12]
  b[O+0x30-B:O+0x78-B]=bytes(0x48);place(b,O+0x30,(1.,2.,3.));wr(b,O+0x74,32);wr(b,O+0xfc,fbits(heading));place(b,PLAYER+0x68c,player);wr(b,PLAYER+0x20f4,fbits(axis))
  expected_center=player if 8==8 else (1.,f(2.-f(.1)),3.)
  wr(b,LOCAL,F);wr(b,F+0x815720,LOCAL);wr(b,HEAD,0,0,0,0,HEAD,0,0,0,0,0);wr(b,F+0x815708,0)
  nodes=B+0x8900;shots=[B+0x9100,B+0xa300];wr(b,HEAD+4,nodes)
  for i,sh in enumerate(shots):
   node=nodes+32*i;wr(b,node,sh,node+32 if not i else 0,0,0,HEAD)
   b[sh-B:sh+0x1088-B]=bytes(0x1088);wr(b,sh+0x18+0x2c,-1);wr(b,sh+0x18+0x4c0,1);wr(b,sh+0x10,0x200);wr(b,sh+0x690,-1,0,5);wr(b,sh+0x1080,side,LOCAL);wr(b,sh+0x1044,2 if j%2 else 1);wr(b,sh+0x14,1 if (j%7==0 and not i)else 0);wr(b,sh+0x674,fbits(.5));wr(b,sh+0x698,88);place(b,sh+0x650,expected_center if not i else (900.,800.,0.))
  la,lb=B+0xd800,B+0xd900;na,nb=B+0xd600,B+0xd620;tab=B+0xda00
  wr(b,tab+13*4,0x0f24f000);wr(b,la,tab);wr(b,lb,tab);wr(b,la+0x1c,int(j%4==1));wr(b,lb+0x1c,int(j%3==1))
  count=j%3;wr(b,LASER+0x14,na if count else 0);wr(b,na,la,nb if count==2 else 0,0,0);wr(b,nb,lb,0,na,0)
  depth=(j//6)%4;busy=(j//7)%2
  for kk in range(4):wr(b,LASER+0x24+4*kk,0)
  wr(b,LASER+0x34,depth);wr(b,LASER+0x24+depth*4,nb if busy else 0)
  for m,c in cs.items():
   reset(c,bytes(b),q,side,edge);c.trace_field=[];got=fire(c,H,j,edge);writes=list(c.writes);calls=list(c.trace_field);hashes[m].update(hashlib.sha256(repr((got,writes,calls)).encode()).digest())
   if m=='R':
    truth=got;common_writes=writes;orig_calls=calls;active=age<dur
    rd=lambda a:get(got[0],a-B)
    check(got[3]==int(age>=dur+10) and rd(TIMER)==39 and rd(TIMER+4)==40,'protection/finished')
    if active:
     pos=struct.pack('<3f',*expected_center)
     selected=[v for v in calls if v[0] in (0x4ee640,0x530320,0x51f860)]
     check([v[0] for v in selected]==[0x4ee640,0x530320,0x51f860] and all(v[1]==pos for v in selected),'polygon center and true field, laser, region order')
     check(all(v[2][2]==8 for v in selected) and len(set(v[2][0]for v in selected))==1 and len(set(v[2][1]for v in selected))==1,'consistent radius rotation and polygon sides '+str(selected))
     check(rd(RECORD+0xbc)==8 and rd(RECORD+0x98)==10 and rd(RECORD+0x14)&0x3f==23,'original actor polygon registration '+str([rd(RECORD+o) for o in (0xbc,0x98,0x14)]))
     visited=[v[1:] for v in calls if v[0]=='slot13']
     want=[(ob,selected[1][2][0],selected[1][2][1])for ob,on in [(la,j%4!=1),(lb,j%3!=1)][:count] if on]
     check(want==visited,'true registered laser contacts and full callback data')
     hist['actual_laser_callbacks']+=len(visited);hist['nested_cursors']+=int(depth>0 and busy)
     retired=[p for a,*tail in calls if a==0x4eeb30 for p in tail];check(retired==([] if j%7==0 else shots[:1]),'real shot retirement')
     hist['active']+=1;hist['live_polygon']+=1;hist['actual_retirements']+=len(retired);hist['large-input-heading']+=abs(heading)>math.pi
    else:hist['nonactive']+=1
   else:
    obs=(got[0]!=truth[0],got[1]!=truth[1],got[2:]!=truth[2:],calls!=orig_calls,writes!=common_writes)
    if any(obs):
     stat=errors.setdefault(m,dict(cases=0,changes=[0]*5,first=None));stat['cases']+=1;stat['changes']=[a+int(b)for a,b in zip(stat['changes'],obs)]
     if stat['first'] is None:stat['first']=dict(j=j,buffer=mismatch(truth[0],got[0]),events=(truth[2:]==got[2:]),first_call=next(((i,str(x),str(y)) for i,(x,y) in enumerate(zip(orig_calls,calls))if x!=y),None),call_lengths=[len(orig_calls),len(calls)],first_write=next(((i,x,y)for i,(x,y)in enumerate(zip(common_writes,writes))if x!=y),None),write_lengths=[len(common_writes),len(writes)])
 blocks={m:c.seen(H,c.wid)for m,c in cs.items()};dig={m:x.hexdigest()for m,x in hashes.items()}
 z=dict(cases=n,paths=dict(hist),models=['Actual PL14 slot2 and true shot retirement and laser controller; laser child slot13 parameter observer and screen endpoint.'],failures=sum(v['cases']for v in errors.values()),expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=z['failures']),observations={hex(H):z},differences={hex(H):errors}if errors else{})
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]))))
