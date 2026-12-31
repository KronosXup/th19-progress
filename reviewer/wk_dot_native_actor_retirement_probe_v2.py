import sys
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from ecl_lifetimes import *
from unicorn import UC_HOOK_CODE
import math
ROOT=0x411d40
def run(mode,seed,number,gold,dif):
 p=load('plan')
 c=init_guest(Raw(mode,p));v=c.v;sy=c.img.symbols
 def addr(orig,n):
  if mode=='R':return orig
  if n in ('_spawn_group_number','_spawn_rank_limit'):
   # The already independently accepted real role_stage object contains both fields.
   return sy['_role_stage']+orig-0x62b0a0
  return sy[n]
 NEW=addr(0x4633bd,'??2@YAPAXI@Z');VT=addr(0x5a852c,'??_7SpawnContext@@6B@')
 SIDE=addr(0x5d1a60,'_arrival_sides');NEXT=addr(0x5d1a48,'_next_arrival');LAST=addr(0x5d1a44,'_last_arrival');COUNT=addr(0x62b250,'_spawn_group_number');RANK=addr(0x62ba8c,'_spawn_rank_limit');ANIMATION=addr(0x5d19bc,'_animation')
 OBJ=START+0x200;MGR=DATA+0x31000;AHEAD=DATA+0x1a000;DAMAGE=DATA+0x21500;REQUEST=DATA+0x22000;ARCH=DATA+0x24000;TABLE=ARCH+0x300;CODE=ARCH+0x1100;NAMES=ARCH+0x1600;ARG=ARCH+0x1800
 N=number;st=Counter();keys=('ExAttack','ExAttackE','ExAttackO','ExAttackW','ExtraAttack00');seen=set()
 def putglob(p,n):v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(p,word(n))
 for a in [NEXT,LAST,COUNT,RANK,SIDE,SIDE+60,ANIMATION]:putglob(a,0)
 if mode=="R":putglob(0x5c6418,0)
 def event(v,pc,n,key):
  sp=v.reg_read(SP);c.events.append(key)
  if key==NEW:
   check(get(c.read(sp+4,4))==0x68e4 and c.depth==1,'physical allocator size/lock');v.reg_write(AX,OBJ);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
  elif key==0x508f20:
   # Role test boundary: actual world update has its own independent native suite.
   check(v.reg_read(CX)==OBJ,'world update receiver');v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
 for label,a in [(NEW,NEW),(0x508f20,c.addr[0x508f20])]:
  v.hook_add(UC_HOOK_CODE,event,label,begin=a,end=a)
 AN=DATA+0x51000;TOTAL=DATA+0x42000;CLEAN_BASE=addr(0x5a8510,'??_7ScriptHost@@6B@');TOTAL_PTR=addr(0x5d1bd8,'_active_arrival_counts');free_events=[];dtcov=set();subcov=set();animationcov=set()
 def bottom(v,pc,n,which):
  sp=v.reg_read(SP);value=get(c.read(sp+4,4));check(c.depth==1 and START<=value<START+SIZE,'typed allocation ownership during destruction');free_events.append(value);c.trace.append(("direct",value))
  if mode=='R' or (pc==sy.get('_release_array')):v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
 for a in ([0x47a4db]if mode=='R'else[sy[n]for n in ('??3@YAXPAX@Z','_release_array')if n in sy]):v.hook_add(UC_HOOK_CODE,bottom,None,begin=a,end=a)
 sized=[]
 def del_object(v,pc,n,key):
  sp=v.reg_read(SP);who=get(c.read(sp+4,4));sz=get(c.read(sp+8,4));check(who==OBJ and sz==0x68e4 and c.depth==0,('operator delete(size)',who,sz,c.depth));sized.append(who);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
 sized_entry=addr(0x46338c,'??3@YAXPAXI@Z');v.hook_add(UC_HOOK_CODE,del_object,None,begin=sized_entry,end=sized_entry)
 putglob(TOTAL_PTR,TOTAL);d=hashlib.sha256();rootcov=set();root=c.addr[ROOT]
 check(c.img.ptr(VT)==root,'actual registered direct deleting slot')
 def seen_root(v,a,k,_):rootcov.update(range(a-root,a-root+k))
 v.hook_add(UC_HOOK_CODE,seen_root,begin=root,end=root+37)
 for j in keyed(seed,'independent actor retirement scene').sample(range(230,2700),N):
  side=j%2;existing=j//2%2;name=keys[(j//4)%len(keys)] if j%11!=10 else 'MissingEX';idx=keys.index(name) if name in keys else MASK
  serial=[0x0000ffff,0x00010001,0x0000fffe,0x0001ffff,0x00000001,0x00001234][j%6]; nextid=((serial+1)&0xffff) or 1; nextid|=side<<16
  coords=struct.pack('<fff',float(8+j),-3.25,-.5);hp=[200,800,2400,4000][j//2%4];pkt=coords+word(0)+word(0)+word(hp)+bytes(60)
  c.write(OBJ-16,bytes([0xcc])*16+bytes([0xa5 if j%2 else 0x5a])*0x68e4+bytes([0xdd])*16); c.write(MGR,bytes(0x4d00));c.write(AHEAD,bytes(0x28));c.write(DAMAGE,bytes(0xb0));c.write(ARCH,bytes(0x2000));c.write(REQUEST,pkt)
  targetside=SIDE+side*60;v.mem_write(targetside+8,word(MGR));v.mem_write(targetside+0x18,word(DAMAGE));c.write(MGR+0x4c80,word(side));c.write(MGR+0x4b48,word(ARCH));head=MGR+0x4b4c
  c.write(head+4,word(AHEAD if existing else 0));c.write(head+16,word(AHEAD if existing else head));c.write(MGR+0x4b78,word(existing));c.write(ARCH+8,word(len(keys)));c.write(ARCH+0x20c,word(TABLE));c.write(ARG,name.encode()+bytes(1));
  for k,s in enumerate(keys):
   addr=NAMES+32*k;c.write(TABLE+8*k,word(addr)+word(CODE+128*k));c.write(addr,s.encode()+bytes(1));c.write(CODE+128*k+16,instruction(1000,0))
  putglob(NEXT,serial);putglob(COUNT,42);putglob(RANK,5);c.events=[];c.blocks.clear();c.trace.clear()
  ret=c.call(0x50d410,MGR,args=(ARG,REQUEST),clobber=j,limit=240000)
  st['spawned']+=1;st['preexisting']+=existing;st['missing_script']+=int(idx==MASK);st['low_id_wrap']+=int((serial&0xffff)==0xffff);st['boss_strength']+=int(hp>=1000)
  seen.update(i for b,n in c.blocks if 0x50d410<=b<0x50d613 for i in range(b-0x50d410,b-0x50d410+n))
  ob=c.read(OBJ,0x68e4);node=OBJ+0x152c
  check(ret==OBJ and get(ob)==VT and get(ob,12)==OBJ+16 and get(ob,0x1218)==ARCH,'spawn returned initialized derived object')
  check(get(ob,20)==idx and get(ob,16)==get(ob,24)==0,'archive selected real name')
  check(ob[0x6880:0x68d4]==pkt and ob[0x1230+0x90:0x1230+0x9c]==coords and get(ob,0x6238)==hp and bool(get(ob,0x63a0)&0x4000)==(hp>=1000),'persist request, coordinates, HP, flags')
  check(get(ob,0x6858)==serial and get(c.read(NEXT,4))==nextid and get(c.read(LAST,4))==serial,'serial wrap and side bits')
  check(get(ob,0x68dc)==side and get(ob,0x68e0)==targetside and get(c.read(head+4,4))==node and get(ob,0x1534)==head and get(c.read(head+12,4))==head and get(c.read(head+16,4))==(AHEAD if existing else node) and get(c.read(MGR+0x4b78,4))==1+existing,'real two-sided insert')
  if existing:check(get(c.read(AHEAD+8,4))==node and get(ob,0x1530)==AHEAD,'existing first relink')
  check(c.read(OBJ-16,16)==bytes([0xcc])*16 and c.read(OBJ+0x68e4,16)==bytes([0xdd])*16 and c.depth==0 and get(c.read(0,4))==MASK,'no over-write or leaked SEH')
  check(c.events==[NEW,0x508f20],'fast heap + native world boundary; missing or extra events')
  # Verify the actual vptr is usable, then use the engine slots over this freshly allocated object.
  for slot,idx in [(3,-9985),(5,-9935),(2,-9985),(4,-9935)]:
   key=0x700000+slot;c.addr[key]=get(c.read(VT+4*slot,4))
   rr=c.call(key,OBJ,args=(idx,),clobber=j)
   if slot==3:
    check(rr==OBJ+0x14cc,'integer slot destination');c.write(rr,word(0x123+j))
   elif slot==5:
    check(rr==OBJ+0x14ec,'float slot destination');c.write(rr,word(fbits(2.25+j)))
   elif slot==2:check(rr==0x123+j,'int read after write through actual vtable')
   else:
    top=(v.reg_read(x.UC_X86_REG_FPSW)>>11)&7;mant,ex=v.reg_read(x.UC_X86_REG_FP0+top)
    check(math.ldexp(mant,(ex&0x7fff)-16446)==2.25+j,'float read after write through actual vtable')
  def w(a,x):v.mem_write(a,word(x))
  def rd(a):return get(c.read(a,4))
  w(ANIMATION,AN);c.write(AN,bytes(0x4500));c.write(TOTAL,bytes(0xc4));w(TOTAL+0xbc+4*side,5)
  c.write(START+0x6c00,bytes(0x1400));ext=START+0x6c00;seg=ext+0x100;pos=ext+0x200;tick=ext+0x300;shape=ext+0x400;link=ext+0x500;frame=ext+0x600
  hasext=bool(j%3);hasframe=(j//2)%2;skip=(j//4)%2;tracked=j%2;counts=(j//3)%2;scan=j%4!=1;owner=j%3!=1
  slot=j%16;wrflags=(0x40000 if skip else 0)|(0x80 if tracked else 0)|(0x1000000 if counts else 0)
  w(OBJ+0x63a0,rd(OBJ+0x63a0)|wrflags);w(OBJ+0x63b0,slot);w(MGR+0x54+slot*4,0x81001)
  if owner:w(OBJ+0x1538,head)
  w(MGR+0x4b74,node if scan else 0);w(head+16,node if (owner and j%2==0) else rd(head+16))
  if hasframe:w(OBJ+0x1220,link);w(link,frame);w(link+4,0)
  for k in range(1,7):
   sprite=AN+0x754+0x64c*k;w(sprite+0x4d8,0x10000+k);v.mem_write(sprite+0x644,b'\x01')
  for k in (1,2,3):
   queue=AN+0x4000+0x40*k;parent=AN+0x754+0x64c*k;child=parent+0x64c
   w(parent+0x540,queue);w(queue,child)
   if k==1:w(queue+4,queue+16);w(queue+16,0)
  for k in range(16):
   w(OBJ+0x1364+4*k,[0,0x10001,0x10005,0x20003][(k+j)%4])
  if hasext:
   w(OBJ+0x67fc,ext);w(ext,1+j%5);w(ext+8,0x10001);w(ext+12,seg);w(ext+16,pos if j%3==1 else 0);w(ext+20,tick if j%4 else 0);w(ext+24,shape if j%5 else 0)
   for k in range(j%5):w(seg+4*k,0x10001+k)
  expected_free=([q for q in [tick if j%4 else 0,shape if j%5 else 0,seg,pos if j%3==1 else 0,ext]if q]if hasext else [])+([frame,link]if hasframe else [])
  c.trace.clear();free_events.clear();c.blocks.clear();dtor=get(c.read(VT,4));check(dtor==root,'actual live object direct native destructor');sized.clear();do_free=(j//4)%2;rc=c.call(ROOT,OBJ,args=(do_free,),clobber=j,limit=200000)
  actual_free=[z[1]for z in c.trace if z[0]in('release','direct')];actual_count=len(actual_free)
  check(actual_free==expected_free,('release-order',mode,j,actual_free,expected_free))
  check(len(sized)==do_free,'outer free follows delete flag');st['whole_actor_releases']+=do_free
  check(rc==OBJ and rd(OBJ)==CLEAN_BASE and c.depth==0 and rd(0)==MASK,'derived/base destructors complete')
  check(rd(OBJ+0x67fc)==0 and rd(head+4)==(AHEAD if existing else 0) and rd(MGR+0x4b78)==existing+skip,'unlink,count,owned attachment')
  check(rd(TOTAL+0xbc+4*side)==5-counts and rd(MGR+0x54+slot*4)==(0 if tracked and not skip else 0x81001),'side and tracking counts')
  st['actor_free_calls']+=actual_count;st['attachment_destroy']+=int(hasext);st['script_frame_destroy']+=hasframe;st['reserved_owner']+=skip
  if mode=='R':
   for a,b in c.blocks:
    for h,limit,seenat in [(0x50a9c0,479,dtcov),(0x40c910,455,subcov),(0x4cb710,56,animationcov)]:
     if h<=a<h+limit:seenat.update(range(a-h,min(a+b-h,limit)))
  ob=bytearray(c.read(OBJ,0x68e4))
  for off,expected,ref in [(0,CLEAN_BASE,0x5a8510),(0x686c,targetside,0x5d1a60+side*60),(0x68e0,targetside,0x5d1a60+side*60)]:
   check(get(ob,off)==expected,'real relocation at '+hex(off));ob[off:off+4]=word(ref)
  ob=bytes(ob)+c.read(AN,0x4500)+c.read(TOTAL,0xc4)+c.read(ext,0x700)+c.read(MGR,0x4c80)
  observed=tuple(('release',z[1])if z[0]in('release','direct') else tuple(z)for z in c.trace)
  data=(ob,observed,tuple(sized),rc,rd(MGR+0x4b78),rd(TOTAL+0xbc+4*side))
  d.update(repr(data).encode())
  if mode=='R':gold[j]=data
  elif gold[j]!=data:
   ds=[i for i,(a,b)in enumerate(zip(gold[j][0],ob))if a!=b]
   dif.setdefault(mode,{})[j]=dict(bytes=len(ds),first=ds[:15],event_same=gold[j][1]==observed,sized_same=gold[j][2]==tuple(sized))
 return dict(n=N,mode=mode,digest=d.hexdigest(),paths=st,factory_covered=len(seen),dtor_covered=len(dtcov),attachment_covered=len(subcov),sprite_retire_covered=len(animationcov),calls=c.calls,root_coverage=sorted(rootcov))
def direct(seed,n):
 gold={};dif={};res={m:run(m,seed,n,gold,dif)for m in 'RAB'}
 hashes={m:r['digest']for m,r in res.items()};coverage={m:dict(body=38,covered=len(r['root_coverage']),coverage=r['root_coverage'])for m,r in res.items()}
 check(all(v['coverage']==list(range(38))for v in coverage.values()),'entire original and candidate root code')
 failures={m:dict(n=len(t),first=next(iter(t)),details=list(t.items())[:5])for m,t in dif.items()}
 report=dict(cases=n,expected=hashes['R'],hashes=hashes,blocks=coverage,same_observed_blocks=coverage['R']==coverage['A']==coverage['B'],failures=sum(x['n']for x in failures.values()),models=['actual factory terminal allocation','first world refresh','low-level heap release and operating-system locks/thread identity'],lifetime=res)
 return dict(observations={hex(ROOT):report},summary=dict(roots=1,cases=n,invocations=3*n,failures=report['failures']),differences={hex(ROOT):failures}if failures else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
