import sys,math
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from wk_dot_tsukasa_rect_context import *
from native_identity import rtti
H1,H2,STEP,ADV=0x41c200,0x41d870,0x4d4dc0,0x4d4a00
F=0x1a000000;S=0x1088
def go(seed,n):
 plan,cc=start();hist=Counter();errs={};hashes={m:hashlib.sha256()for m in cc};r=keyed(seed,'Tsukasa living oriented rectangle')
 for m,c in cc.items():
  init(c,dict(plan,procedures={**plan['procedures'],**{'0x419000':{'length':852},'0x53d9b0':{'length':666},'0x4bb8a0':{'length':36}}}));c.wid={};c.hit={};c.motion=[]
  for h,tab,cl,wid in [(H2,0x5a9108,'BombTsukasaInf',802)]:
   vt=tab if m=='R' else c.img.symbols['??_7'+cl+'@@6B@'];check(rtti(c.img,vt)=='.?AV'+cl+'@@' and c.img.ptr(vt+8)==c.addr[h],'true slot + RTTI')
   c.wid[h]=wid if m=='R' else c.img.procs[c.addr[h]][0][1];c.hit[h]=set()
   def bl(v,p,size,ctx):
    c,h=ctx;c.hit[h].update(range(p-c.addr[h],p-c.addr[h]+size))
   c.v.hook_add(UC_HOOK_BLOCK,bl,(c,h),begin=c.addr[h],end=c.addr[h]+c.wid[h]-1)
  c.v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE);c.retire=[]
  def entering_retirement(v,p,sz,c):
   obj=v.reg_read(CX);c.retire.append((obj,g(c,v.reg_read(SP)+4)))
  c.v.hook_add(UC_HOOK_CODE,entering_retirement,c,begin=c.addr[0x4eeb30],end=c.addr[0x4eeb30])
  def moved(vm,p,size,ctx):
   c,h=ctx;cx=vm.reg_read(CX);check(cx==O+0x30,'actual motion');c.motion.append((h,c.read(cx,12)))
  for h in [STEP,ADV]:c.v.hook_add(UC_HOOK_CODE,moved,(c,h),begin=c.addr[h],end=c.addr[h])
 for role,(h,aspect)in enumerate([(H2,4.)],1):
  for j in range(n):
   edge=r.randbytes(16);dat,q,meta=setup_role(r,j,RAN);b=bytearray(dat);side=meta['side'];active=j%6 not in (0,5);dur=(12,60,105,217)[j%4];age=(1,2,10,59,60,61,80,101)[j//3%8] if active else (dur,dur+1,dur+9,dur+10,dur+11)[j//3%5];age=min(age,dur-1) if active else age
   wr(b,O+4,dur);wr(b,O+8,age-2,age-1,fbits(float(age-1)),0,1)
   rate=[.0,-.01,.018,.9,-2.,3.25][j//3%6];heading=[0.,.5,-3.,.75,1.5][j%5];initp=(float(j%19-9),108.,6.);pilot=(18.,150.,-7.)
   b[O+0x30-B:O+0x78-B]=bytes(0x48);b[O+0x30-B:O+0x3c-B]=struct.pack('<3f',*initp);b[PLAYER+0x68c-B:PLAYER+0x698-B]=struct.pack('<3f',*pilot)
   flags=32 if j%4==0 else (16 if role and j%3 else 0);wr(b,O+0x48,fbits(rate),fbits(heading));wr(b,O+0x54,fbits(.0625));wr(b,O+0x74,flags);wr(b,O+0xc8,fbits(1.),fbits(float(24+j%33)),0,0,0,age-2,age-1,fbits(float(age-1)),0,1,dur,1)
   for m,c in cc.items():
    wr(b,LOCAL,F);c.motion=[];c.retire=[];reset(c,bytes(b),q,side,edge)
    ccbuf=c.v.mem_write;ccbuf(F+0x815708,word(0));ccbuf(F+0x815720,word(LOCAL))
    marked=[0,999,1999,2000];near=(float(j%19-9),107.,6.)
    for k,idx in enumerate(marked):
     obj=F+0x60+S*idx;c.v.mem_write(obj,bytes(S))
     for off,value in [(0x1044,(1,2,1,1)[k]),(0x14,1 if k==1 and j%2 else 0),(0x10,0x200),(0x690,-1),(0x698,88),(0x1080,side),(0x1084,LOCAL),(0x674,fbits(1.)),(0xfd4,fbits(1.)),(0x18+0x2c,-1),(0x18+0x4c0,1),(0x65c,fbits(.5))]:ccbuf(obj+off,word(value))
     pt=(975.,925.,4.) if k==2 and j%3!=0 else near
     ccbuf(obj+0x650,struct.pack('<3f',*pt))
    got=fire(c,h,j,edge);writes=list(c.writes);o0=[(idx,c.read(F+0x60+S*idx,S))for idx in marked];mix=(got,list(c.motion),list(c.retire),o0);hashes[m].update(hashlib.sha256(repr((mix,writes)).encode()).digest());rd=lambda a:get(got[0],a-B)
    if m=='R':
     truth=mix;ww=writes
     wanted=[]
     if active:
      fields=[e for e in got[2] if e[0]=='field'];check(len(fields)==1,'single true rectangular erase');_,loc,dim,heading_bits=fields[0];x,y,_=struct.unpack('<3f',loc);w0,h0,_=struct.unpack('<3f',dim);ang=single(heading_bits)
      for k,idx in enumerate(marked[:3]):
       px,py=(975.,925.) if k==2 and j%3!=0 else near[:2]
       dx=px-x;dy=py-y;xx=abs(dx*math.cos(ang)+dy*math.sin(ang));yy=abs(dy*math.cos(ang)-dx*math.sin(ang))
       ex=max(0,xx-w0/2);ey=max(0,yy-h0/2);intersects=(ex==0 and ey<=1 or ey==0 and ex<=1 or ex*ex+ey*ey<1)
       if intersects and -149<=px<=149 and -1<=py<=449 and not(k==1 and j%2):wanted.append(idx)
     used=[(obj-F-0x60)//S for obj,reward in c.retire];check(used==wanted and all(x[1]==0 for x in c.retire) and g(c,F+0x815708)==len(used),'actual shot order '+str((j,wanted,used)))
     for idx,buf in o0:
      check(get(buf,0x1044)==(4 if idx in used else (2 if idx==999 else 1)) and get(buf,0x698)==(0 if idx in used else 88),'real shot field')
     hist['really-retired']+=len(used);hist['reserved-skipped']+=int(active);v=struct.unpack_from('<3f',got[0],O+0x30-B);check(got[3]==int(age>=dur+10),'return')
     check([x[0]for x in c.motion]==[STEP,ADV],'single early Motion');motiondone=not flags&32
     if active:
      check(rd(TIMER)==39 and rd(TIMER+4)==40,'protect')
      if h==H1:
       changed=f(f(rate)+.05000000074505806) if age<60 else f(f(rate)-.03500000014901161) if rate>0.0 else f(rate);check(rd(O+0x48)==fbits(changed),str(('speed curve threshold',j,age,dur,rate,changed,single(rd(O+0x48)))))
       hist['Orin-speed-early' if age<60 else 'Orin-speed-late-positive' if rate>0 else 'Orin-speed-late-nonpositive']+=1
      else:
       y=math.floor(f(f(initp[1]+f(math.sin(heading)*rate))*100))/100. if motiondone else initp[1]
       check(abs(v[1]-f(y-1.))<.011,str(('one field pixel',v,y)))
      fpoint=struct.pack('<3f',*v);radius=single(rd(O+0xf8));rect=struct.pack('<3f',f(aspect*radius),radius,0.)
      ccalls=[e for e in got[2] if e[0]in ('list','field','add')];check(len(ccalls)==3 and ccalls[0][0]=='field'and ccalls[1][0]=='list'and ccalls[2][0]=='add','field and list and area')
      check(ccalls[0][1:]==(fpoint,rect,rd(O+0x4c)) and ccalls[1][1:]==(fpoint,rect,rd(O+0x4c)),'actual geometry')
      if meta['main']==0x20001:check(rd(slot(1)+0x54)==rd(O+0xf8) and rd(slot(1)+0x58)==rd(O+0xf8) and rd(slot(1)+0x44)==rd(O+0x4c) and got[0][slot(1)+0x614-B:slot(1)+0x620-B]==fpoint,'main shape/turn')
      if meta['secondary']==0x30002:check(got[0][slot(2)+0x614-B:slot(2)+0x620-B]==struct.pack('<3f',*pilot),'effect follows pilot')
     elif h==H2:check(rd(TIMER+4)==40,'Tsukasa continuous protection')
     else:check(got[0][TIMER-B:TIMER-B+20]==b[TIMER-B:TIMER-B+20],'Orin expiry preserves pilot timer')
     hist[hex(h)+('-active' if active else '-expiry')]+=1
    elif mix!=truth or writes!=ww:
     k=m+hex(h);ent=errs.setdefault(k,dict(states=0,writes=0,first=None));ent['states']+=mix!=truth;ent['writes']+=writes!=ww
     if ent['first']is None:ent['first']={'case':j,'buffer':mismatch(got[0],truth[0][0]),'events':got[2]==truth[0][2],'order':next(((k,a,b)for k,(a,b)in enumerate(zip(ww,writes))if a!=b),None)}
 return dict(cases_each=n,invocations=n*3,original=hist,comparison=errs,hashes={m:x.hexdigest()for m,x in hashes.items()},coverage={m:{hex(h):[len(c.hit[h]),c.wid[h]]for h in c.hit}for m,c in cc.items()},scope='True role slot and actual 2000-slot scan, rotated geometry, shot retirement with suppressed reward, real laser and region; screen flash remains a traced endpoint.')
def report(seed,n):
 z=go(seed,n);check(not z['comparison'] and len(set(z['hashes'].values()))==1 and z['coverage']['R']['0x41d870']==[802,802],'actual true role update, full original bytes and projectile retirement')
 return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),differences={},parent=z)
if __name__=='__main__':print(json.dumps(report(sys.argv[1],int(sys.argv[2]))))
