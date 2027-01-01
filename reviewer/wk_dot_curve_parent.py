"""Execute the actual shot scheduling chain and its concrete object factories.
Use the same three OS imports and free-list VM domain as spawn_check. No game
call is intercepted or provided with a return. Address conversion verifies the
exact selected member and side before comparing otherwise complete arenas."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
SIDES=0x5d1a60
BEGIN=0x54e960
SEND=0x4de910
SCHEDULE=0x54f990
TAKE=0x54f150
REGION=0x51f320
FIND=0x520240
ADVANCE=0x4d4dc0
QUEUE_NOTICE=0x4bb8d0
STATE=DATA+0xa000
WATCH=STATE+0x100
CONFIG=STATE+0x300
RULE=STATE+0x600
RECEIVER=STATE+0x800
EVENT=STATE+0xa00
PLAYER=STATE+0x1800
POOL_USER=PLAYER+0x22f8
SLOT=POOL_USER
ACTIVE=SLOT+0x1283c
FREE=SLOT+0x12864
WORLD=STATE+0x17000
ACTOR=WORLD+0x10
LIVE=WORLD+0x6414
SPARE=WORLD+0x643c
ENEMY_M=(STATE+0x1e000,STATE+0x23000); ENEMY_O=(STATE+0x28000,STATE+0x2f000); ENEMY_N=STATE+0x36000; LENGTH=0x36100
ARC={5:0x54bc00,10:0x54b5c0,13:0x54b3f0,3:0x54c430,9:0x54b7a0,0:0,2:0x54d9e0,6:0x54bb20,7:0x54b830,12:0x54ccf0,14:0x54ba40,15:0x54b9a0,18:0x54d960,22:0x54aa00}
UPDATE={14:0x54a960}
TRACK=[BEGIN,SEND,SCHEDULE,TAKE,ADVANCE,REGION,FIND,QUEUE_NOTICE,*(x for x in ARC.values()if x)]
def w(buf,p,*nums):
    for i,n in enumerate(nums):put(buf,p-STATE+4*i,n)
def ptr32(b,p):return get(b,p-STATE)
def blank(queue,head,record,node):
    w(queue,head,0,node,0,0,node or head)
    if record:w(queue,node,record,0,head,head)
def speedpack(x,y,z):return struct.pack('<fff',x,y,z)
def connect(c,plan,roots):
    setup(c)
    for p,n in ((SIDES,120),(NOTE,0x22f4)):
        a=c.addr[p];c.v.mem_protect(a&~4095,((a+n+4095)&~4095)-(a&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(STATE,LENGTH),(c.addr[SIDES],120),(c.addr[NOTE],0x22f4)])
    c.chain=[]
    def visit(v,addr,n,a):
        sp=v.reg_read(SP);this=v.reg_read(CX)
        def args(q):return struct.unpack('<'+'I'*q,c.read(sp+4,4*q))
        if a==BEGIN:
            key,tick,point,source,side=args(5)
            c.chain.append(('launch',this,key,signed(tick),c.read(point,12).hex(),source,side))
        elif a==SEND:c.chain.append(('schedule',this,*args(4)))
        elif a==SCHEDULE:c.chain.append(('wave',this,*args(3)))
        elif a==TAKE:c.chain.append(('reserve',this))
        elif a==ADVANCE:c.chain.append(('motion',this))
        elif a==REGION:c.chain.append(('region',this,*args(6)[1:]))
        elif a==FIND:c.chain.append(('find',this,*args(1)))
        elif a==QUEUE_NOTICE:
            check(this==c.addr[NOTE],'notice owner');c.chain.append(('notice',*args(2)))
        else:c.chain.append(('initializer',a,this,*args(1)))
    for key in TRACK:
        p=c.addr[key]
        c.v.hook_add(UC_HOOK_CODE,visit,key,begin=p,end=p)
    c.covered={};c.body={}
    def record(vm,p,n,entry):
        q=c.addr[entry]
        check(q<=p<p+n<=q+c.body[entry],'covered outside '+hex(entry))
        c.covered[entry].add((p-q,n))
    for key in roots:
        p=c.addr[key];n=plan['procedures'][hex(key)]['length']if c.mode=='R'else c.img.procs[p][0][1]
        c.body[key]=n;c.covered[key]=set()
        c.v.hook_add(UC_HOOK_BLOCK,record,key,begin=p,end=p+n-1)
def make(seed,j,h,group):
    state,glob,_,_,info=seed_state(seed,j,CREATE)
    rng=keyed(seed,'live-attack'+hex(h)+'/'+str(j))
    side=j&1;tick=rng.randrange(7,90);sub=rng.randrange(1,16)
    op=(j//3)%6;origin=(0,2,6,4,1)[j%5]
    angular=[-.3,2.0,-2.0,995.,1000.,1.57079637,-1.57079637][(j//2)%7]
    if origin==0 and angular>=995.:angular=0.
    k=(5,10,13)[j%3]
    update=14;sound=20 if j%4==2 else -1
    kind=(1,2,4,5,6,3)[(j//4)%6]
    state=list(state)
    bank=bytearray(state[3]);old=ORIGINALS-ORIGIN+WIDTH*info['chosen'];bank[old+0x4cc]=op
    put(bank,old+0x54,fbits((-1.,1.5)[j%2]))
    state[3]=bytes(bank)
    b=bytearray(LENGTH);sides=bytearray(120);notice=bytearray([255])*0x22f4
    put(sides,60*side+4,PLAYER);put(sides,60*side+0x20,WATCH);put(sides,60*side+0x30,WORLD)
    for p in range(2):
        manager=ENEMY_M[p];enemy=ENEMY_O[p];node=ENEMY_N+16*p
        put(sides,60*p+8,manager);has=(j//3)%4!=0
        if has:
            w(b,manager+0x4b50,node);w(b,node,enemy,0,0,0)
            w(b,enemy+0x6858,(p<<16)|31);w(b,enemy+0x1278,fbits(8.+(j%5)*3),fbits(6.-j%3),fbits(0.))
            w(b,enemy+0x639c,0x21 if (j//3)%4==3 else 0);w(b,enemy+0x63a0,0x400 if (j//3)%4==2 else 0)
        level=j%4;w(b,manager+0x4b70,level)
        for l in range(4):w(b,manager+0x4b60+4*l,node if l==level and j%2 else 0)
    w(b,WATCH+0x10,ORIGIN);w(b,RECEIVER+0x60,EVENT)
    w(b,EVENT+0x78,rng.randrange(-4096,4096),rng.randrange(-4096,4096))
    w(b,PLAYER+0x44,ORIGIN,0,ORIGIN)
    w(b,PLAYER+0x68c,fbits(30.),fbits(-68.),fbits(1.))
    if origin:
        w(b,PLAYER+0x650+origin*0x128,rng.randrange(-4096,4096),rng.randrange(-4096,4096))
        w(b,PLAYER+0x6ac+origin*0x128,fbits(rng.uniform(-2.1,2.1)))
    w(b,PLAYER+0x2070,(j>>1)&1);w(b,PLAYER+0x2238,CONFIG)
    w(b,CONFIG+0xf0+4*group,RULE);w(b,SLOT+0x12914,fbits(rng.uniform(-7.,7.)),fbits(rng.choice([-.25,0.,1.,2.])));w(b,RULE+0x68,fbits(rng.uniform(-4.,4.)))
    w(b,RULE,1|((j%16)<<16),fbits(rng.uniform(-3.,3.)),fbits(rng.uniform(-3.,3.)),fbits(8.),fbits(12.),fbits(angular))
    w(b,RULE+0x1c,fbits(rng.choice([.5,2.,3.75,6.])))
    w(b,RULE+0x28,origin+(kind<<8)+(info['chosen']<<16),sound&65535)
    w(b,RULE+0x38,4);w(b,RULE+0x48,k,update);b[RULE+0x78-STATE]=255
    if h==BEGIN:
        blank(b,ACTIVE,SLOT,SLOT);blank(b,FREE,0,0)
        w(b,SLOT+16,(side<<16)|71)
    else:
        blank(b,ACTIVE,0,0);blank(b,FREE,SLOT,SLOT)
    w(b,SLOT+0x28,j&1);w(b,SLOT+0x40,rng.getrandbits(32)&~1)
    w(b,SLOT+0x118,1<<24)
    w(b,SLOT+0x1288c,(side<<16)|71);w(b,SLOT+0x1290c,CONFIG);w(b,SLOT+0x12938,side)
    blank(b,LIVE,0,0);blank(b,SPARE,ACTOR,ACTOR+4)
    w(b,WORLD+0x6410,(side<<16)|31);w(b,WORLD+0x647c,side);w(b,ACTOR,1<<24)
    cx=RECEIVER;args=(tick,sub)
    if h==BEGIN:cx=SLOT;args=(group<<8,tick,PLAYER+0x68c,EVENT,side)
    elif h==SCHEDULE:cx=SLOT;args=(tick,sub,group)
    elif h==SEND:args=(EVENT,tick,sub,group)
    state.extend([bytes(b),bytes(sides),bytes(notice)])
    return state,glob,dict(addr=h,ecx=cx,args=args,clobber=j,limit=250000),dict(launcher=ARC[k],update=UPDATE[update],tick=tick,player=side,kind=kind,group=group,source=origin,orientation=op,sound=sound)
def play(c,t):
    state,glob,args,cfg=t
    buf=list(state);b=bytearray(buf[9]);side=cfg['player'];context=c.addr[SIDES]+60*side
    for at in [RECEIVER+0x5c,SLOT+0x1293c]:w(b,at,context)
    buf[9]=bytes(b);c.chain.clear();start_frame(c,buf,glob)
    after,trace,value=perform(c,args,0 if args['addr']!=SEND else None)
    from unicorn import UC_HOOK_MEM_WRITE
    j=args['clobber'];rawa=c.read(SLOT+0x9c,4);p=get(c.read(SLOT+0x48,4));check(p==c.addr[0x54a960],'real upward slot')
    angle=(4.0,-6.0,1024.0,-1024.0,-1.5707964,3.1415927,0.0,-0.0,1.0)[j%9];c.write(SLOT+0x70,word(fbits(angle)))
    seen=[]
    hook=c.v.hook_add(UC_HOOK_MEM_WRITE,lambda u,k,addr,size,value,data:seen.append((addr-SLOT,size,value&0xffffffff)), begin=SLOT+0x6c,end=SLOT+0x73)
    for index,active in enumerate((1,1,1,0,2,1,1,1,1)):
        seen.clear();c.write(SLOT+0x9c,word(active));after,_,val=perform(c,dict(addr=0x54a960,ecx=SLOT,args=(),clobber=index),0)
        if c.mode=='R':check([(o,n)for o,n,_ in seen]==([(0x6c,4),(0x70,4)]if active==1 else []),'actual speed then heading writes')
        c.chain.append(('trajectory',index,active,c.read(SLOT+0x6c,8).hex(),tuple(seen)))
    c.v.hook_del(hook);c.write(SLOT+0x9c,rawa)
    after=tuple(c.read(u,n)for u,n in c.regions)
    after=list(after);b=bytearray(after[9])
    for at in (RECEIVER+0x5c,SLOT+0x1293c,SLOT+0x124,ACTOR+0xc4):
        check(ptr32(b,at)==context,'bad side binding '+hex(at))
        w(b,at,SIDES+60*side)
    for at,k in ((SLOT+0x44,cfg['launcher']),(SLOT+0x48,cfg['update'])):
        check(ptr32(b,at)==(c.addr[k]if k else 0),'incorrect registered member')
        w(b,at,k)
    after[9]=bytes(b)
    return tuple(after),tuple(trace)+tuple(c.chain),value
def verify(raw,t):
    state,trace,val=raw;cfg=t[-1];args=t[-2];b=state[9]
    check(val in (0,None),'bad return')
    check(ptr32(b,SLOT+0x9c)==1 and ptr32(b,SLOT+0xd8)==cfg['group']<<8,'missing launch')
    check(ptr32(b,SLOT+0x120)==SLOT and ptr32(b,SLOT+0x10c)==ORIGIN,'missing owners')
    check(ptr32(b,SLOT+0xdc)==ptr32(b,ACTOR+0x90)and ptr32(b,ACTOR+0x94)==ptr32(b,SLOT+16)and ptr32(b,ACTOR+0xb8)==1,'region identity')
    check(ptr32(b,SLOT+0x14)==get(state[0],mark(4)+0x4d8)!=0 and state[0][mark(4)+0x644],'display identity')
    check(state[0][mark(4)+0x614:mark(4)+0x620]==b[SLOT+0x54-STATE:SLOT+0x60-STATE],'final position')
    check(ptr32(b,SLOT+0x12894+16)==int(cfg['kind']==2),'channel latch')
    which=[v[0]for v in trace]
    check(all(which.count(k)==1 for k in ('launch','motion','region','create','take','template','run','attach')),'entry trace changed '+str(which))
    check(which.count('reserve')==int(args['addr']!=BEGIN),'acquisition path')
    init=[k for k in trace if k[0]=='initializer']
    check(init==([('initializer',cfg['launcher'],SLOT,cfg['tick'])]if cfg['launcher']else []),'wrong member call');
    if cfg['launcher'] in (0x54b5c0,0x54b3f0):
        token=ptr32(b,SLOT+0xa0);check(not token or token==((cfg['player']<<16)|31),'unrecognized live target')
def exercise(seed,n,group):
    plan,cpus=start()
    cards={int(h,16):q['details']['route']for h,q in plan['procedures'].items()if q['details'].get('kind')=='shared_event_dispatch'}
    chain={BEGIN:20,SEND:22,SCHEDULE:24}
    labels=chain if group=='core'else cards if group=='cards'else {**chain,**cards}
    keys={0x54a960}
    for c in cpus.values():connect(c,plan,keys)
    counts=Counter();fail=Counter();first={};hashes={m:hashlib.sha256()for m in cpus};per=Counter()
    for i,(h,key) in enumerate(labels.items()):
        for j in range(n):
            t=make(seed,j+i*31,h,key)
            for m,c in cpus.items():
                sample=play(c,t);hashes[m].update(trace_hash(sample))
                if m=='R':
                    ref=sample;verify(ref,t)
                    counts.update(v[0]for v in ref[1]);counts['orientation_'+str(t[-1]['orientation'])]+=1
                    per[hex(t[-1]['launcher'])]+=1;counts['retained_target' if ptr32(ref[0][9],SLOT+0xa0) else 'empty_target']+=1
                elif sample!=ref:
                    fail[m]+=1
                    first.setdefault(m,dict(root=hex(h),j=j+i*31,info=t[-1],why=reason(ref,sample)))
    profile={}
    for h in sorted(keys):
        row={}
        for m,c in cpus.items():
            reached={i for a,n0 in c.covered[h]for i in range(a,a+n0)}
            row[m]=dict(blocks=sorted(c.covered[h]),covered=len(reached),body_or_pdb=c.body[h])
        profile[hex(h)]=row
    return dict(summary=dict(roots=len(labels),cases=n*len(labels),invocations=sum(c.calls for c in cpus.values()),failures=sum(fail.values()),by_mode=fail),paths=counts,members=per,hashes={m:d.hexdigest()for m,d in hashes.items()},expected=hashes['R'].hexdigest(),extent=profile,differences=first,credit=0)
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]),sys.argv[3])))
