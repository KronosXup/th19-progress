"""Observe two complete sector Bomb updates. Call the original erasure implementation on every CPU.
The screen flash allocator and the laser target are bounded ABI observations. Neither entry earns credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_rectbomb_probe import *
import wk_rectbomb_probe as rect
import wk_reigeki_probe as ring
from wk_reigeki_probe import FIELD,SCAN,NODES,SHOT,STRIDE,SHOT_END,CONTACT_FN
from unicorn import UC_HOOK_BLOCK
YACHIE,BITEN=0x420ef0,0x4272f0
ERASE,HIT,CONTACT,SECTOR=0x4ee640,0x4d26a0,0x530320,0x51f860
UPDATE,ADVANCE,RAD,COUNT=0x4d4dc0,0x4d4a00,0x402c30,0x403250
ROOTS=(YACHIE,BITEN)
NODE=LASER+0x100;UNIT=LASER+0x200;VT=LASER+0x340
zones=((SCAN,0x54),(SHOT,5*STRIDE),(NODES,80))
def attach(c,p,ref):
    v=c.v;v.hook_del(c.hook);c.sides=c.addr[SIDE];c.q=c.addr[NOTICE]
    check(c.sides+48==c.addr[SIDE+48]and g(c,c.addr[TABLE])==c.addr[SPEED],'placement')
    for dst in (0,CONTACT_FN):v.mem_map(dst,4096,UC_PROT_READ|(UC_PROT_EXEC if dst else UC_PROT_WRITE))
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_map(FIELD,0x6000,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(SCAN&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_protect(c.q&~4095,((c.q+QUEUE_SIZE+4095)&~4095)-(c.q&~4095),UC_PROT_READ|UC_PROT_WRITE)
    if c.mode!='R':
        top=(SIDE+120+4095)&~4095
        check(ref.code_end<top<=c.img.base,'reference overlap')
        v.mem_map(ref.base,top-ref.base,UC_PROT_READ);v.mem_write(ref.base,ref.read(ref.base,top-ref.base))
        v.mem_protect(ref.code_start,(ref.code_end-ref.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        page=0x639000;check(c.img.base+len(c.img.data)<=page or c.img.base>=page+4096,'runtime overlap')
        v.mem_map(page,4096,UC_PROT_READ);v.mem_write(page,ref.read(page,4096))
        def route(vm,pc,n,_):
            who=vm.reg_read(CX);ret=g(c,vm.reg_read(SP))
            a=c.addr[c.entry];check(who==FIELD and a<=ret<a+c.width[c.entry],'origin of sector call')
            c.redirect+=1;vm.reg_write(IP,ERASE)
        a=c.addr[ERASE];v.hook_add(UC_HOOK_CODE,route,None,begin=a,end=a)
    for k,val in [(ANM,MAN),(SPEED,fbits(1.))]:
        for a in {k,c.addr[k]}:v.mem_write(a,word(val))
    v.mem_protect(SPEED&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.width={h:p['procedures'][hex(h)]['length'] if c.mode=='R'else c.img.procs[c.addr[h]][0][1] for h in ROOTS}
    c.hits={h:set() for h in ROOTS}
    def block(vm,pc,n,h):
        offset=pc-c.addr[h];check(offset>=0 and offset+n<=c.width[h],'root border')
        c.hits[h].add((offset,n))
    for h in ROOTS:
        a=c.addr[h];v.hook_add(UC_HOOK_BLOCK,block,h,begin=a,end=a+c.width[h]-1)
    def touch(vm,kind,ptr,n,value,_):
        if STACK-65536<=ptr and ptr+n<=STACK:return
        if ptr==0 and n==4:return
        value&=(1<<(n*8))-1
        if c.q<=ptr and ptr+n<=c.q+QUEUE_SIZE:ptr+=NOTICE-c.q
        elif ptr==SPEED and n==4:pass
        elif RECORD<=ptr and ptr+n<=RECORD+0x400 and (ptr-RECORD)%256==0xc4:
            check(n==4 and value==c.sides+c.side*60,'foreign region owner');value=SIDE+c.side*60
        else:check(B<=ptr and ptr+n<=B+N or any(a<=ptr and ptr+n<=a+w for a,w in zones),'store '+hex(ptr))
        c.writes.append((ptr,n,value))
    v.hook_add(UC_HOOK_MEM_WRITE,touch)
    def visit(vm,pc,n,h):
        sp=vm.reg_read(SP);who=vm.reg_read(CX)
        def arg(i):return g(c,sp+4+4*i)
        def xmm(i):return vm.reg_read(X0+i)&MASK
        def pos(i):return c.read(arg(i),12).hex()
        def done(out,words):
            ret=g(c,sp);check(c.img.code(ret),'callback return')
            vm.reg_write(AX,out);vm.reg_write(SP,sp+4+words*4);vm.reg_write(IP,ret)
            vm.reg_write(CX,0x44221100);vm.reg_write(DX,0x44660021)
            for i in range(4):vm.reg_write(X0+i,0x7fc04320+i)
        if h==ERASE:
            check(who==FIELD and arg(0)==O+0x30,'erase receiver');c.events.append(('erase',pos(0),*map(arg,range(1,7))))
        elif h==HIT:c.events.append(('overlap',who,*map(xmm,range(4)),*map(arg,range(3))))
        elif h==SHOT_END:c.events.append(('cancel',(who-SHOT)//STRIDE,arg(0)))
        elif h==CONTACT:
            check(who==LASER and arg(0)==O+0x30,'laser receiver')
            c.events.append(('laser',pos(0),xmm(2),xmm(3),arg(1)))
        elif h==CONTACT_FN:
            check(g(c,who)==VT,'laser callback');c.events.append(('target',who,pos(0),*map(arg,range(1,6))));done(1,6)
        elif h==SECTOR:
            check(who==EFFECT and arg(1)==O+0x30,'actor pool')
            c.events.append(('make',pos(1),xmm(3),arg(2),arg(3),arg(5)))
        elif h==FIND:
            check(who==EFFECT,'lookup pool');c.events.append(('find',arg(0)))
        elif h==PLAY:
            check(who==c.q,'notice entry');c.events.append(('notice',arg(0),arg(1)))
        elif h==STOP_NOTE:c.events.append(('stop',arg(0)))
        elif h==FLASH:
            c.events.append(('screen',who,vm.reg_read(DX),arg(0),arg(1),arg(3),arg(4)));done(0,0)
        elif h==0x4cb830:c.events.append(('signal',arg(0),arg(1)))
        elif h in (UPDATE,ADVANCE,RAD,COUNT):
            check(who==O+{UPDATE:0x30,ADVANCE:0x30,RAD:0xc8,COUNT:0x88}[h],'method receiver '+hex(h))
            c.events.append(('step',h))
    for h in (ERASE,HIT,SHOT_END,CONTACT_FN,CONTACT,SECTOR,FIND,PLAY,STOP_NOTE,FLASH,0x4cb830,UPDATE,ADVANCE,RAD,COUNT):
        q=h if h in (ERASE,HIT,SHOT_END,CONTACT_FN)else c.addr[h]
        v.hook_add(UC_HOOK_CODE,visit,h,begin=q,end=q)
    if c.mode!="R":v.hook_add(UC_HOOK_CODE,visit,0x4cb830,begin=0x4cb830,end=0x4cb830)
def make(seed,j,h):
    r=keyed(seed,'sector/'+hex(h)+'/'+str(j));data,q,d=setup_role(r,j,h)
    b=bytearray(data);side=d['side']
    wr(b,LOCAL,FIELD)
    b[O+0x3c-B:O+0x78-B]=bytes(0x3c)
    flags=(32,0,16,2,3,4)[(j//2+j//19)%6]
    wr(b,O+0x74,flags)
    phase=f((j%21-10)/10.);ang=f((j%31-15)/5.)
    wr(b,O+0x48,*map(fbits,(1.25,phase,12.,.125,.75,1.5,.5,.125,.25,.375,0.)))
    if h==BITEN:
        ang={2:f(3.14),7:f(-6.),17:f(222.),30:f(-222.)}.get(j%43,ang)
    wr(b,O+0xfc,fbits(ang));d.update(flags=flags,angle=ang)
    d['player']=struct.pack('<3f',r.uniform(-125,125),r.uniform(18,411),r.uniform(-2,2))
    b[PLAYER+0x68c-B:PLAYER+0x698-B]=d['player']
    count=(j//3)%4;wr(b,LASER+20,NODE if count else 0);wr(b,LASER+32,NODE+16*(count-1)if count else LASER+16)
    wr(b,VT+52,CONTACT_FN)
    for i in range(count):
        who=UNIT+i*64;wr(b,NODE+i*16,who,NODE+16*(i+1)if i+1<count else 0)
        wr(b,who,VT);wr(b,who+28,int((j+i)%3==0))
    state=tuple(map(bytes,ring.field(side,d['point']if h==YACHIE else d['player'])))
    return (bytes(b),q,state),d
def run_one(c,inputs,d,j):
    b,q,state=inputs;side=d['side']
    edge=bytes([j%253])*16
    reset(c,b,q,side,edge);c.redirect=0
    c.v.mem_write(c.sides+60*side,word(FIELD))
    if c.mode!='R':c.v.mem_write(SIDE,c.read(c.sides,120))
    for (p,n),z in zip(zones,state):check(len(z)==n,'zone size');c.v.mem_write(p,z)
    try:z=fire(c,d['h'],j,edge)
    except Exception as e:raise ValueError(str((c.mode,j,hex(d['h']),hex(c.v.reg_read(IP)),hex(g(c,c.v.reg_read(SP))),c.events[-3:]))+str(e))from e
    check(g(c,SPEED)==g(c,c.addr[SPEED])==fbits(1.),"speed restore")
    check(c.redirect==int(c.mode!='R' and d['i']<d['n']),'erasure calls')
    return (*z,tuple(c.read(p,n)for p,n in zones))
def audit(start,d,result,paths):
    source,q0,field=start;self0,queue,events,ret,new_field=result
    scan,shots,nodes=field;new_scan,new_shots,new_nodes=new_field
    h=d['h'];i=d['i'];n=d['n'];side=d['side'];primary=d['main']
    def read(at):return get(self0,at-B)
    def vec(at):return self0[at-B:at-B+12]
    check(ret==int(i>=n+10)and read(O+12)==i and read(TIMER)==39 and read(TIMER+4)==40,'protection or timing')
    amount=int(f(f(-d['first']*f(i/n))+d['first']))if i<n else 0
    if i>=n+10:amount=d['saved']
    check(read(STATS+36)==max(0,min(2500,amount)),'profile')
    paths['side'+str(side)]+=1
    steps=[('step',UPDATE),('step',ADVANCE),('step',COUNT)]
    if i>=n:
        if i==n:
            steps+=[('signal',d['secondary'],1),('signal',primary,1),('screen',1,15,6,6,103,side),('stop',49),('notice',44,0)]
            paths['stop']+=1
        else:paths['return'if i>=n+10 else'grace']+=1
        check(tuple(steps)==events and field==new_field,'unrelated effect')
        return
    paths['active']+=1;paths['motion_'+str(d['flags'])]+=1
    is_y=h==YACHIE;segments,damage=(6,20)if is_y else(8,10)
    frac=f(1.-f(i/n));scale=f(1.+f(f(d['last']-1.)*f(1.-f(frac*frac))))
    width=fbits(scale);angle=fbits(d['angle']if is_y else ring.wrap(f(d['angle']+f(ring.PI/180.))))
    position=vec(O+0x30);center=position.hex()
    if not is_y:
        paths['overflow_angle']+=int(abs(d['angle'])>200)
        paths['wrapped_angle']+=int(abs(d['angle'])>3.14)
        if d['flags']==32:check(read(O+0x4c)==fbits(ring.wrap(single(angle))),'normalized heading')
    check(read(O+(0xf8 if is_y else 0x100))==width and read(O+0xfc)==angle,'size or angle')
    if primary==0x20001:
        check(read(slot(1)+0x54)==width and read(slot(1)+0x58)==(width if is_y else fbits(30.))and
              read(slot(1)+0x44)==angle and self0[slot(1)-B+0x4b8]==1,'sprite shape')
        check(vec(slot(1)+0x614)==(position if is_y else d['player']),'origin')
        paths['valid']+=1
    else:paths['stale'if primary else'zero']+=1
    if is_y and d['secondary']:
        check(vec(slot(2)+0x614)==d['player'],'secondary location');paths['emission']+=1
    steps.append(('step',RAD))
    if not is_y:steps.extend([('step',UPDATE),('step',ADVANCE)])
    steps.append(('erase',center,width,angle,segments,0,99999,0))
    visible=tuple(x for x in events if x[0]not in ('overlap','cancel','signal'))
    steps.append(('laser',center,width,angle,segments))
    node=get(source,LASER-B+20)
    while node:
        who=get(source,node-B)
        if get(source,who-B+28)!=1:
            steps.append(('target',who,center,width,angle,segments,0,1));paths['target']+=1
        node=get(source,node-B+4)
    key=d['key'];steps.extend([('make',center,width,angle,segments,damage),('find',key)])
    check(tuple(steps)==visible,'timeline '+str((steps,visible))[:610])
    check(new_nodes==nodes,'projectile iteration links')
    cancelled=[x[1]for x in events if x[0]=='cancel']
    check(len(cancelled)==len(set(cancelled))and set(cancelled)<={0,1,4},'wrong cancellation')
    check(get(new_scan,0x38)==len(cancelled)and new_scan[24:44]==bytes(20),'field counters')
    hits=[];paths['cancelled']+=len(cancelled);paths['untouched']+=not cancelled
    for ix in range(5):
        at=ix*STRIDE
        check(get(new_shots,at+0x1044)==(4 if ix in cancelled else get(shots,at+0x1044)),'shot state')
        if get(shots,at+0x1044)in (1,2)and get(shots,at+0x14)==0:
            hits.append(('overlap',segments,get(shots,at+0x650),get(shots,at+0x654),get(shots,at+0x674),get(position),get(position,4),width,angle))
    check([x for x in events if x[0]=='overlap']==hits,'contact ABI')
    paths['tests']+=len(hits)
    check(vec(RECORD+0x34)==position and read(RECORD+0x18)==width and read(RECORD+0x24)==fbits(ring.wrap(single(angle))) and
      read(RECORD+0x80)==1 and read(RECORD+0x84)==fbits(1.)and read(RECORD+0x90)==key and
      read(RECORD+0x98)==damage and read(RECORD+0xbc)==segments and read(RECORD+0xc4)==SIDE+side*60 and
      read(RECORD+0x14)&0x3f==0x17,'acquired area')
    check(read(EFFECT+0x6410)==(side<<16)|(((key+1)&65535)or 1)and read(LIVE+4)==RECORD+4,'generation and pool')
    paths['serial_wrap']+=int((key&65535)==65535)
def direct(seed,n):
    plan,cs=start();observations={};bad={}
    for c in cs.values():attach(c,plan,cs['R'].img)
    for h in ROOTS:
        paths=Counter();hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
        for j in range(n):
            state,d=make(seed,j,h)
            for m,c in cs.items():
                try:
                    z=run_one(c,state,d,j)
                    audit(state,d,z,paths if m=='R'else Counter())
                    if m=='R':baseline=z;order=c.writes
                    if z!=baseline or order!=c.writes:
                        b=bad.setdefault(hex(h),{}).setdefault(m,dict(first=j,n=0))
                        b['n']+=1
                    hashes[m].update(z[0]+z[1]+repr(z[2:4]).encode()+b''.join(z[4]))
                    writes[m].update(repr(c.writes).encode())
                except Exception as e:raise ValueError(f'{h:x} case {j}/{m} {e}')from e
        blocks={m:dict(blocks=sorted(c.hits[h]),covered=len(set(i for p,k in c.hits[h]for i in range(p,p+k))),body=c.width[h])for m,c in cs.items()}
        if n>=384:check(all(paths[k]for k in ['side0','side1','return','grace','stop','tests','valid','stale','zero','serial_wrap','target','cancelled']+
          ['motion_'+str(i)for i in (32,0,16,2,3,4)]),'uncovered events')
        if n>=2048:
            check(all(q['covered']==q['body'] for q in blocks.values())and blocks['A']==blocks['B'],'missing code block')
            if h==BITEN:check(paths['overflow_angle']>0 and paths['wrapped_angle']>paths['overflow_angle'],'angle normalization')
        observations[hex(h)]=dict(cases=n,models=['Reference erasure consumer, flash observation, virtual laser target. Numerically compared uncredited sector methods.'],
          expected=hashes['R'].hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},writes={m:t.hexdigest()for m,t in writes.items()},
          paths=paths,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=sum(q['n']for q in bad.get(hex(h),{}).values()))
    return dict(observations=observations,differences=bad,summary=dict(roots=2,cases=2*n,invocations=6*n,failures=sum(q['failures']for q in observations.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
