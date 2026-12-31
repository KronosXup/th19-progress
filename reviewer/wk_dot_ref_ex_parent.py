"""Execute the actual shot scheduling chain and its concrete object factories.
Use the same three OS imports and free-list VM domain as spawn_check. No game
call is intercepted or provided with a return. Address conversion verifies the
exact selected member and side before comparing otherwise complete arenas."""
import sys,itertools
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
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
ENEMY_M=(STATE+0x1e000,STATE+0x23000); ENEMY_O=(STATE+0x28000,STATE+0x2f000); ENEMY_N=STATE+0x36000; LENGTH=0x36c00;DEV=STATE+0x36200;VTB=DEV+0x100;GATE=0x3600000
ARC={4:0x54c2d0,5:0x54bc00,10:0x54b5c0,13:0x54b3f0,3:0x54c430,9:0x54b7a0,0:0,2:0x54d9e0,6:0x54bb20,7:0x54b830,12:0x54ccf0,14:0x54ba40,15:0x54b9a0,18:0x54d960,22:0x54aa00}
UPDATE={0: 0, 1: 5561408, 2: 5559152, 3: 5556128, 4: 5554304, 5: 5555520, 6: 5552000, 7: 5551952, 8: 5550976, 9: 5556272, 10: 5550272, 11: 5549504, 12: 5549472, 13: 5548768, 14: 5548384, 15: 0}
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
    c.v.mem_map(GATE,4096,UC_PROT_READ|UC_PROT_EXEC)
    def pan(v,a,n,o):
        sp=v.reg_read(SP);ret,obj,value=struct.unpack('<III',c.read(sp,12))
        check(obj==DEV,'wrong COM object')
        c.chain.append(('pan',signed(value)));v.reg_write(AX,0);v.reg_write(SP,sp+12);v.reg_write(IP,ret)
    c.v.hook_add(UC_HOOK_CODE,pan,begin=GATE,end=GATE)
    c.v.mem_write(c.addr[0x6270a4],word(DEV));c.v.mem_write(c.addr[0x5d1a50],word(0))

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
    c.child_hits=Counter()
    for h in set(UPDATE.values())-{0}:
        aa=c.addr[h]
        c.v.hook_add(UC_HOOK_CODE,lambda cpu,ad,n,entry:c.child_hits.update([entry]),h,begin=aa,end=aa)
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
    k=4
    update=j%16;sound=20 if j%4==2 else -1
    kind=(1,2,4,8,5,3)[(j//4)%6]
    state=list(state)
    bank=bytearray(state[3]);old=ORIGINALS-ORIGIN+WIDTH*info['chosen'];bank[old+0x4cc]=op
    put(bank,0x220,ORIGIN+0x4800);mat=0x4800+0x58;put(bank,old+0x24,1)
    for off,val in ((0x24,2.),(0x28,-1.5),(0x2c,1.),(0x30,1.),(0x34,.25)):put(bank,mat+off,fbits(val))
    bank[old+0x4b7]=(j//2)%4;bank[old+0x4c7]=(j//4)%3;bank[old+0x4c8]=(j//7)%3
    for off,val in ((0x5c,1.),(0x60,1.),(0x58,1.),(0x54,1.),(0x74,4.),(0x78,7.),(0x84,1.),(0x88,1.),(0x8c,0.),(0x44,.25)):put(bank,old+off,fbits(val))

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
    put(notice,0x1c64,DEV);w(b,DEV,VTB);w(b,VTB+0x40,GATE);w(b,RULE+0x3c,90);w(b,RULE+0x40,999);w(b,WATCH+0x10,ORIGIN);w(b,RECEIVER+0x60,EVENT)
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
    w(b,RULE+0x18,fbits((-.125,0.,.25)[j%3]));w(b,RULE+0x20,fbits((-.1,.5,0.)[j%3]));w(b,RULE+0x34,(0,1,3,-1)[j%4]);w(b,RULE+0x38,4);w(b,RULE+0x48,k,update);b[RULE+0x78-STATE]=255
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
    return state,glob,dict(addr=h,ecx=cx,args=args,clobber=j,limit=250000),dict(index=j,launcher=ARC[k],update=UPDATE[update],tick=tick,player=side,kind=kind,group=group,source=origin,orientation=op,sound=sound)
SELF=0x54f7c0;FIRE=0x54e490;DISABLED=0x54e930;CAP=0x417210
EXTRA=STATE+0x36c00;SZ=0x6200;SCENE=EXTRA;STOPSTATE=EXTRA+0x400;PADCONF=EXTRA+0x700;PAD0=EXTRA+0x3600
PLAYER_ALERT=EXTRA+0x3b00;METER=EXTRA+0x3c00;OWNER=EXTRA+0x4000;TC=EXTRA+0x4500;PROFILE=EXTRA+0x4600;EMPTY=EXTRA+0x4800
def extra_connect(c,plan):
    connect(c,plan,{CAP})
    c.regions.append((EXTRA,SZ))
    for h0,size in ((0x5d19a0,16),(0x5d19b0,4),(0x5d1a50,4),(0x5d1a54,4)):
        a=c.addr[h0];c.v.mem_protect(a&~4095,((a+size+4095)&~4095)-(a&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.firelog=[]
    for h0 in (0x408330,0x407b30,0x4de910,0x54e960,SELF,FIRE,DISABLED,CAP,0x54df10,0x54f990,0x42fc70,0x4bb7d0):
        a=c.addr[h0]
        def record(v,p,n,h):
            sp=v.reg_read(SP);c.firelog.append((h,get(c.read(sp+4,4)) if h==0x4bb7d0 else 0))
        c.v.hook_add(UC_HOOK_CODE,record,h0,begin=a,end=a)
def fireplay(c,j,table,seed):
    group=20
    state,glob,call,cfg=make(seed+'|native-fire-frame',j,BEGIN,group)
    buf=list(state);b=bytearray(buf[9]);sides=bytearray(buf[10]);side=cfg['player'];context=c.addr[SIDES]+60*side
    for at in [RECEIVER+0x5c,SLOT+0x1293c]:w(b,at,context)
    # Empty rules used for the power-level slots so this test exercises a single real shot through the full pool, without cloning new scene objects.
    for n in range(10): w(b,CONFIG+0xf0+4*n,EMPTY)
    ex=bytearray(SZ)
    def ew(at,*a):
        for i,x in enumerate(a):put(ex,at-EXTRA+4*i,x)
    def tw(at,k):c.write(at,word(k))
    sw=lambda off,val:put(sides,60*side+off,val)
    opts=(0,1,0x41,0x81,0x20,0x10,0x21,0x11,0xf1,0xc1)[j%10];index=(-1,0,1,2,3)[(j//4)%5]
    ew(PADCONF+0x2e30+4*side,index);ew(PAD0+0x29c,opts)
    no_scene=[False,False,False,False,True][(j//5)%5]
    ew(SCENE+0x310,1 if no_scene else 0);ew(STOPSTATE+0x140,(0,0,0x80000,0,0,0x80)[(j//6)%6])
    gate_a=(0,1,0,0,0,0,1)[(j//7)%7];gate_b=(-9,-1,-1,0,1,25)[j%6]
    ew(PLAYER_ALERT+0x18,gate_a);ew(OWNER+0x8c,gate_b)
    vt=c.addr[0x5a8a68]
    ew(OWNER,vt);ew(TC+8,c.addr[CAP]);ew(METER+0x18,OWNER);ew(EMPTY,255)
    ew(PROFILE+0x18,(-3,0,55,100,209,815)[j%6]);ew(PROFILE+0x20,(24,100,149,285,444)[j%5])
    # Lane 0 is a fully enabled three-frame positive case, with one extra shot produced by card slot 7 at clock 0.
    good=j%4==0
    if good:
        gate_a=0;gate_b=-1;index=0;ew(PLAYER_ALERT+0x18,0);ew(OWNER+0x8c,-1);ew(PADCONF+0x2e30+4*side,0);ew(PAD0+0x29c,1);ew(SCENE+0x310,0);ew(STOPSTATE+0x140,0)
    sw(0x18,PLAYER_ALERT);sw(0x38,METER);sw(0x2c,PROFILE)
    w(b,PLAYER+0x10,1 if j%9 else 3);w(b,PLAYER+0x14,(0,0,0,4,0xd0)[(j//11)%5])
    w(b,ENEMY_M[0]+0x4b78,0 if j%13==0 else 1)
    c0=(0,19,20,50,80,370)[j%6]
    v1=(-1,-1,0,1,13,14,15,16)[j%8];v2=(-1,0,21,119,120,4)[(j//2)%6]
    for at,x0 in [(SLOT+0x12800,v1),(SLOT+0x12814,v2),(SLOT+0x12828,c0)]:
        w(b,at,x0 if j%4==3 else x0-1,x0,fbits(float(x0)),0,1)
    w(b,SLOT+0x12910,(0,1,2,4)[j%4]);w(b,SLOT+0x12930,23,0x73323232)
    if good:
        w(b,PLAYER+0x10,1,0);w(b,ENEMY_M[0]+0x4b78,1);w(b,SLOT+0x12828,25,26,fbits(26.),0,1);w(b,SLOT+0x12910,0)
        w(b,SLOT+0x12800,-2,-1,fbits(-1.),0,1);w(b,SLOT+0x12814,-2,-1,fbits(-1.),0,1)
        # Preallocate real animation objects and region/shot slots, with legitimate node, owner and tail links.
        ob=bytearray(buf[0]);ft=bytearray(buf[1]);order=[4,6,7,8]
        put(ft,4,ptr(4)+0x634);put(ft,16,ptr(8)+0x634)
        for k,i in enumerate(order):
            off=mark(i);ob[off+0x644]=0;put(ob,off+0x648,i)
            prev=FREES if not k else ptr(order[k-1])+0x634;later=ptr(order[k+1])+0x634 if k+1<len(order)else 0
            ob[off+0x634:off+0x644]=word(ptr(i))+word(later)+word(prev)+word(FREES)
        buf[0]=bytes(ob);buf[1]=bytes(ft)
        for head,base,stride,off,first in [(FREE,SLOT,0x128,0,1),(SPARE,ACTOR,0xc8,4,0)]:
            inds=list(range(first,4));nodes=[base+i*stride+off for i in inds];w(b,head,0,nodes[0],0,0,nodes[-1])
            for k,node in enumerate(nodes):w(b,node,node-off,nodes[k+1]if k+1<len(nodes)else 0,head if not k else nodes[k-1],head)
        w(b,RULE,127);w(b,RULE+0x28,ptr32(b,RULE+0x28)&0xffff00ff | 1<<8);b[RULE+0x78-STATE]=255
    glob.update({0x5d19a0:b''.join(word(PAD0 if n==index and (good or j%17) else 0)for n in range(4)),0x5d19b0:word(PADCONF),0x5d1a50:word(SCENE),0x5d1a54:word(STOPSTATE)})
    buf[9]=bytes(b);buf[10]=bytes(sides);buf.append(bytes(ex));c.chain.clear();start_frame(c,buf,glob)
    saved_age=c.read(OWNER+0x8c,4)
    z=c.call(0x4172e0,ecx=OWNER,clobber=j);check(z==OWNER and get(c.read(OWNER,4))==vt,'genuine EX constructor/vtable')
    check(get(c.read(vt+8,4))==c.addr[CAP],'genuine vtable slot 2');c.write(OWNER+0x8c,saved_age)
    perform(c,call,0);c.chain.clear();c.firelog.clear()
    # Attach a genuine Reimu option card after the initial separately launched shot.
    if good:
        cvt=0x5a81dc if c.mode=='R'else TC+0x100
        cw=lambda dst,n:c.write(dst,word(n))
        cw(WATCH+0x20,EXTRA+0x4900);cw(EXTRA+0x4900,RECEIVER);cw(RECEIVER,cvt)
        cw(TC+0x100+7*4,c.addr[0x408330]);cw(TC+0x100+10*4,c.addr[0x407b30])
    after,trace,rv=perform(c,dict(addr=DISABLED,ecx=SLOT,clobber=j,limit=2000),1)
    check(rv==int(bool(gate_a or gate_b>=0)), 'virtual gate return')
    invocation=[]
    for k in range(3):
        c.callsites.clear();h=SELF if good or j%3!=1 else FIRE
        after,tr,z=perform(c,dict(addr=h,ecx=SLOT,clobber=j,limit=500000),1);check(z==0,'pool result')
        invocation.append((h,z,tr,c.read(SLOT+0x12800,0x3c).hex(),c.read(SLOT+0x12910,12).hex()))
    after=list(after);b=bytearray(after[9]);e=bytearray(after[-1]);
    for at in (RECEIVER+0x5c,SLOT+0x1293c,SLOT+0x124,ACTOR+0xc4):
        check(ptr32(b,at)==context,'bad binding '+hex(at));w(b,at,SIDES+side*60)
    for at,h in ((SLOT+0x44,cfg['launcher']),(SLOT+0x48,cfg['update'])):
        check(ptr32(b,at)==(c.addr[h]if h else 0),'bad member');w(b,at,h)
    check(get(e,OWNER-EXTRA)==vt and get(e,TC+8-EXTRA)==c.addr[CAP],'virtual binding')
    put(e,OWNER-EXTRA,table);put(e,TC+8-EXTRA,CAP);after[9]=bytes(b);after[-1]=bytes(e)
    if good:
        w(b,RECEIVER,0x5a81dc);put(e,TC+0x100-EXTRA+7*4,0x408330);put(e,TC+0x100-EXTRA+10*4,0x407b30)
        for i in range(1,4):
            base=SLOT+i*0x128
            if ptr32(b,base+0x124)==context:
                w(b,base+0x124,SIDES+side*60)
                for off,h0 in [(0x44,cfg['launcher']),(0x48,cfg['update'])]:
                    check(ptr32(b,base+off)==(c.addr[h0]if h0 else 0),'new callback');w(b,base+off,h0)
            ac=ACTOR+i*0xc8
            if ptr32(b,ac+0xc4)==context:w(b,ac+0xc4,SIDES+side*60)
        after[9]=bytes(b);after[-1]=bytes(e)
        active0=[h for h,_ in c.firelog]
        check(0x408330 in active0 and 0x4de910 in active0 and 0x54e960 in active0 and 0x407b30 in active0,'card->issue actual launch not executed '+str((j,active0)))
        check(active0.count(0x54df10)>=6,'two real shots expected')
    return tuple(after),(tuple(c.firelog),tuple(invocation),tuple(c.chain)),rv
def go(seed,n,vt):
    p,cc=start();bad=Counter();first={};counts=Counter(); coverage={};hs={m:hashlib.sha256()for m in cc}
    for c in cc.values():extra_connect(c,p)
    for j in range(n):
        for m,c in cc.items():
            t=fireplay(c,j,vt[j%len(vt)],seed);hs[m].update(trace_hash(t))
            if m=='R':
                ref=t
                for h,x in t[1][0]: counts[hex(h) if h!=0x4bb7d0 else 'cancel-'+str(x)]+=1
            elif t!=ref:
                bad[m]+=1;first.setdefault(m,dict(j=j,why=reason(ref,t),state=ref[0]==t[0],trace=ref[1]==t[1],same_callbacks=ref[1][0]==t[1][0]))
    for m,c in cc.items():coverage[m]={hex(k):len({i for a,z in v for i in range(a,a+z)}) for k,v in c.covered.items()}
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cc.values()),failures=sum(bad.values())),counts=counts,differences=first,coverage=coverage,hashes={m:x.hexdigest()for m,x in hs.items()},expected=hs['R'].hexdigest(),tables=vt)
if __name__=='__main__':print(json.dumps(go(sys.argv[1],int(sys.argv[2]),[0x5a8a68])))
