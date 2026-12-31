"""Execute the submitted actor updates with the original script scheduler, handle lookup and clocks.
Movement, contact provider, animation selection, auxiliary events and the optional actor callback
are explicit lower boundaries. Each image owns all inputs and write history.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import math
from ecl_lifetimes import instruction
SLOW,ONCE,TICK,CONTROL,REQUEST=0x508f20,0x50d2e0,0x509030,0x5089d0,0x50be30
SCALE,MANAGER,SLOTS,GROUP,RANK=0x5c6418,0x5d19bc,0x596da0,0x62b250,0x62ba8c
MOTION,SELECTION,EFFECT=0x50a470,0x509980,0x5092a0
ENABLE,HIT,CALLBACK=0x3500000,0x3500010,0x3500020
MODELS={MOTION:'motion',SELECTION:'selection',EFFECT:'auxiliary',ENABLE:'enabled',HIT:'contact',CALLBACK:'callback'}
VM=0x56b4e0;STEP=0x5687d0;LOOKUP=0x4cb8b0
WALK=(0x40f2f0,0x40f220,0x56bf30,VM,STEP,0x402650,0x4026c0,0x404810)
KNOWN={CONTROL:'?refresh@Enemy@@',REQUEST:'?apply_request@SpawnContext@@',
       SELECTION:'?update_animation_selection@Enemy@@',EFFECT:'?update_auxiliary_effects@Enemy@@',
       GROUP:'_spawn_group_number',RANK:'_spawn_rank_limit'}
ACT=0x1000;E=ACT+0x1230;ANM=0x8000;CTX=0xd000
ARCH=0xe500;ENTRIES=0xe800;CODE=0xe900;NAME=0xea00
SIDE=0xf000;DAMAGE=0xf100;PROVIDER=0xf300;VT=0xf400;REQ=0xf800
SIZE=0x10000
TIMERS=(0x14fc,0x1510,0x6308,0x6358,0x636c)
def slot(k):return ANM+0x754+k*0x64c
def emit(*u):return b''.join(word(i)for i in u)
def digest(buf):return hashlib.sha256(buf).hexdigest()
def fixture(seed,h,j):
    r=keyed(seed,str(h)+'-'+str(j))
    b=bytearray(r.randbytes(SIZE))
    branch=j%24
    rate=[1.,.5,0.,-0.,-1.,.25,1.5,1.01,.99,2.][(j//3)%10]
    slow=[0.,.25,-1.,1.,.5,2.,-0.,.125,.75,3.,1.25,.875][(j//5)%12]
    fl=[0,0,0x400,4,0x10000,0x4000000,0x100000,0x180000,0x200000,0,0,0,0,0,0,0x10000,0,0x400,0x4000000,0x80,0,0,0x100000,0][branch]
    if j&32:fl|=0x10000
    if branch==18 and j&32:fl|=4
    scale=fbits(rate);ratio=fbits(slow)
    if j%17==11:
        ratio=(0x7fc12345,0x7f800000,0xff800000)[j//17%3]
    if j%23==7:
        scale=(0xffc12345,0x7f800000,0xff800000)[j//23%3]
    put(b,ACT+0x1524,ratio);put(b,ACT+0x63a0,fl)
    put(b,ACT+0x122c,(r.getrandbits(32)&~1)|int(branch in(4,16)))
    put(b,ACT+0x639c,0x20 if branch in (0,3,15,19) else 0)
    put(b,E+0x120,fbits(r.choice([1.,4.,7.,33.])))
    for k,at in enumerate(TIMERS):
        val=(-3,0,1,5)[(j+k)%4]
        b[ACT+at:ACT+at+20]=emit(val-1,val,fbits(val+.25),0 if not k else (j+k)%3,1 if (j+k)%7 else 0)
    for d in (0x1278,0x12b0):
        b[ACT+d:ACT+d+12]=emit(*(fbits(r.randint(-70,70)*.125)for _ in range(3)))
    for k in range(14):
        b[ACT+0x13a4+12*k:ACT+0x13b0+12*k]=emit(*(fbits(r.randint(-32,32)*.25)for _ in range(3)))
        put(b,ACT+0x1464+4*k,(-1,-1,0,1,14,15)[(j+k)%6])
    b[ANM+0x714:ANM+0x754]=bytes(64)
    ids=[((j+21)<<16)|k for k in range(10)]
    ids[8]=((j+42)<<16)|0xffff;ids[9]=((j+44)<<16)|0xffff
    for k,a in enumerate(ids):
        o=slot(k);put(b,o+0x4d8,a);put(b,o+0x56c,fbits(-7.))
        b[o+0x644]=int(k!=3 and k!=6)
        b[o+0x4cc]=(j+k)%7;put(b,o+0x54,fbits((-4.,-0.,0.,1.,2.)[(j+k)%5]))
        b[o+0x30:o+0x3c]=emit(*(fbits(r.randint(-32,32)*.25)for _ in range(3)))
    for k in range(2):
        node=ANM+0x4900+32*k
        put(b,ANM+0x714+0x20*k+(8 if j&1 else 0),DATA+node)
        b[node:node+8]=emit(DATA+slot(8+k),0)
    handles=[0,(j+30)<<16|1,0x9ffffff,ids[0],*ids[1:10],ids[1],0,ids[8]]
    for k in range(16):put(b,ACT+0x1364+4*k,handles[(j+k)%16])
    put(b,E+0x55c8,DATA+CTX);put(b,E+0x563c,DATA+SIDE)
    put(b,E+0x5648,CALLBACK if j%3!=0 else 0)
    put(b,SIDE+0x18,DATA+DAMAGE);put(b,DAMAGE+0x18,int(branch in (1,2,6,8,9,10,20)))
    put(b,DAMAGE+0x8c,0 if branch==23 else DATA+PROVIDER)
    put(b,PROVIDER,DATA+VT);put(b,VT+0x24,ENABLE);put(b,VT+0x1c,HIT)
    b[E+0x51d0:E+0x51d0+5]=b'test\0'
    b[CTX:CTX+0x1230]=bytes(0x1230)
    put(b,CTX+12,DATA+CTX+16);put(b,CTX+0x1218,DATA+ARCH)
    put(b,CTX+0x121c,DATA+CTX+16);put(b,CTX+0x14,1)
    put(b,CTX+0x1028,DATA+CTX);put(b,CTX+0x1030,1)
    put(b,ARCH+8,2);put(b,ARCH+0x20c,DATA+ENTRIES)
    for i,name in enumerate((b'GhostPureOrinDisable\0',b'test\0')):
        q=NAME+64*i;section=CODE+96*i;b[q:q+len(name)]=name
        put(b,ENTRIES+8*i,DATA+q);put(b,ENTRIES+8*i+4,DATA+section)
        code=instruction(0,1 if branch in(8,12,22)else 0)+instruction(100,1)
        b[section+16:section+16+len(code)]=code
    put(b,ACT+0x632c,0 if j&1 else 17)
    put(b,ACT+0x14a8,2);put(b,ACT+0x14ac,(3,5,53,25,56,96,101,30,35,40,106,15)[j%12])
    put(b,REQ+20,(1,999,1000,2000)[j%4])
    group=(-2,0,5,30,99999,100000)[(j//4)%6]
    rank=(-7,0,2,999,1051)[j%5]
    effect=dict(enabled=int(branch not in (5,14)),contact=-2 if branch in (9,10,19)else (1 if branch in (1,6,8,13,22)else 0),
        change=branch==9,motion=int(branch==11),selection=int(branch==17),callback=int(branch in(10,16,20)),auxiliary=0,
        change_rate=branch in (10,13,20))
    return bytes(b),(scale,group&MASK,rank&MASK),effect

def setup(c,plan):
    for k,prefix in KNOWN.items():
        if c.mode=='R':p=k
        elif k in (GROUP,RANK):
            owner=c.img.symbols['_role_stage']
            p=owner+k-0x62b0a0
            check(not c.img.code(owner) and not c.img.code(p),'actual role stage member')
        elif k==REQUEST:
            p=c.img.symbols['?apply_spawn@SpawnContext@@QAEHPBUSpawnRequest@@@Z']
            check(c.img.code(p) and p in c.img.starts,'real request application')
        else:p,=[a for s,a in c.img.symbols.items()if s.startswith(prefix)]
        c.addr[k]=p
    for s in (SCALE,GROUP,RANK):
        q=c.addr[s];check(q>c.img.code_end,'writable data expected')
        c.v.mem_protect(q&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SCALE],'native time source')
    c.v.mem_write(c.addr[MANAGER],word(DATA+ANM))
    c.v.mem_map(ENABLE,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.v.mem_write(ENABLE,bytes([0xcc])*4096)
    for a in (ENABLE,HIT,CALLBACK):c.addr[a]=a
    c.sizes={}
    for h in (SLOW,ONCE,TICK,CONTROL,REQUEST):
        c.sizes[h]=({REQUEST:745,CONTROL:1328}.get(h)or plan['procedures'][hex(h)]['length'])if c.mode=='R'else c.img.procs[c.addr[h]][0][1]
    def read(p):return get(c.read(p,4))
    def watch(v,p,n,key):
        cx=v.reg_read(CX);sp=v.reg_read(SP)
        extra=()
        rate=read(c.addr[SCALE])
        if key in (TICK,CONTROL,CALLBACK,MOTION,SELECTION,EFFECT):
            check(cx==DATA+E,'enemy receiver '+hex(key))
            extra=(read(cx+0x5170),read(cx+0x2f8))
        elif key==LOOKUP:
            check(cx==DATA+ANM,'animation receiver')
            extra=(read(sp+4),)
        elif key in (ENABLE,HIT):
            check(cx==DATA+PROVIDER,'damage provider')
            if key==HIT:
                extra=(read(sp+4),read(sp+8));check(extra[0]==DATA+E+0x48,'world position')
        elif key in (0x40f2f0,0x40f220,0x56bf30,VM):
            check(cx==DATA+CTX,'script context')
            if key==0x56bf30:
                name=c.read(read(sp+4),21).split(b'\0')[0];extra=(name.decode('ascii'),)
            if key==VM:
                extra=(v.reg_read(X0+1)&MASK,read(cx+12))
                check(extra[0]==rate,'VM delta')
        elif key==STEP:
            check(cx==DATA+CTX+16,'unexpected child frame')
            extra=(v.reg_read(X0+1)&MASK,read(cx),read(cx+4),read(cx+8))
        elif key in (SLOW,ONCE,REQUEST):
            check(cx==DATA+ACT,'actor receiver')
        elif key in (0x402650,0x4026c0,0x404810):
            check(cx-DATA-ACT in TIMERS,'clock receiver')
        c.events.append((key,cx,rate,extra))
        if key not in MODELS:return
        c.models.add(MODELS[key]);value=c.response[MODELS[key]]
        if key==HIT and c.response['change']:
            # A reentrant contact provider can change the actor category on the second branch.
            p0=DATA+E+0x5170;v.mem_write(p0,word(read(p0)|0x100000))
        if key==MOTION and c.response['change_rate']:
            # Deliberately change the shared rate inside the external method, never in its caller.
            v.mem_write(c.addr[SCALE],word(fbits(.375)))
        v.reg_write(AX,value&MASK);v.reg_write(SP,sp+(12 if key==HIT else 4));v.reg_write(IP,read(sp))
    taps=(*KNOWN.keys(),SLOW,ONCE,TICK,LOOKUP,*WALK,*MODELS.keys())
    for key in dict.fromkeys(taps):
        if key in (GROUP,RANK):continue
        p=c.addr[key];c.v.hook_add(UC_HOOK_CODE,watch,key,begin=p,end=p)
    def record_write(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        point=v.reg_read(IP)
        at=next((s for s in (SLOW,ONCE,TICK,CONTROL,REQUEST)if c.addr[s]<=point<c.addr[s]+c.sizes[s]),0)
        if DATA<=p and p+n<=DATA+SIZE:
            relative=p-DATA
            check(ACT<=relative and relative+n<=ACT+0x68f0 or ANM<=relative and relative+n<=ANM+0x4900 or
                  CTX<=relative and relative+n<=CTX+0x1230,'write outside objects '+hex(p))
        else:
            relative=next((s for s in (SCALE,GROUP,RANK) if p==c.addr[s] and n==4),None)
            check(relative is not None,'unknown global '+hex(p))
        c.writes.append((at,relative,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,record_write)

def restore(c,s):
    data,values,response=s
    c.write(DATA,data);c.response=response
    for a,b in zip((SCALE,GROUP,RANK),values):c.v.mem_write(c.addr[a],word(b))
def snapshot(c):
    return c.read(DATA,SIZE),tuple(get(c.read(c.addr[q],4))for q in (SCALE,GROUP,RANK)),c.response
def run(c,h,j):
    c.events=[];c.writes=[];c.models=set()
    v=c.call(h,ecx=DATA+(E if h==TICK else ACT),edx=j,clobber=j,
             args=(DATA+REQ,)if h==REQUEST else (),limit=100000)
    data,glob,resp=snapshot(c)
    check(get(c.read(c.addr[MANAGER],4))==DATA+ANM and get(c.read(c.addr[SLOTS],4))==c.addr[SCALE],'global corruption')
    return (v,glob,digest(data),tuple(c.events),tuple(c.writes))
def history_blocks(c,h):
    base=c.addr[h];body=c.sizes[h]
    blocks=sorted((p-base,n)for p,n in c.blocks if base<=p<base+body)
    for p,n in c.blocks:
        check(c.img.code(p) or p in (ENABLE,HIT,CALLBACK),'outside image')
        if base<=p<base+body:check(p+n<=base+body,'ran past body')
    return dict(blocks=blocks,covered=len({a for i,n in blocks for a in range(i,i+n)}),body=body)
def different(a,b):
    for i,k in enumerate(('return','globals','state','events','writes')):
        if a[i]==b[i]:continue
        if i<3:return [k,a[i],b[i]]
        p=next((j for j,(u,v)in enumerate(zip(a[i],b[i]))if u!=v),min(len(a[i]),len(b[i])))
        return [k,p,a[i][p:p+1],b[i][p:p+1]]
def direct_only(seed,n,roots=(SLOW,ONCE,TICK)):
    facts={};bad={};count=0
    for h in roots:
        plan,cs=start()
        for c in cs.values():setup(c,plan)
        hashes={m:hashlib.sha256()for m in cs}
        stats=Counter();models=set()
        for j in range(n):
            sample=fixture(seed,h,j);views={}
            for m,c in cs.items():
                restore(c,sample);views[m]=run(c,h,j)
                models|=c.models
                hashes[m].update(repr(views[m]).encode())
            obs=views['R'];q=hex(h)
            check_rate(h,sample,obs,snapshot(cs['R']),stats)
            stats.update([hex(e[0])for e in obs[3]])
            stats['reject' if obs[0] else 'normal']+=1
            if h==ONCE and len(obs[3])==1:stats['duplicate']+=1
            for m in 'AB':
                if views[m]==obs:continue
                row=bad.setdefault(q,{}).setdefault(m,dict(j=j,n=0,first=different(obs,views[m])))
                row['n']+=1
                if obs[2]!=views[m][2] and 'state_diff'not in row:
                    row['state_diff']=[j,mismatch(snapshot(cs['R'])[0],snapshot(cs[m])[0])]
        blocks={m:history_blocks(c,h)for m,c in cs.items()}
        dig={k:d.hexdigest()for k,d in hashes.items()}
        facts[q]=dict(cases=n,expected=dig['R'],hashes=dig,paths=stats,models=sorted(models),blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=sum(x['n'] for x in bad.get(q,{}).values()))
        count+=sum(c.calls for c in cs.values())
    return dict(summary=dict(cases=n*len(roots),roots=len(roots),invocations=count,failures=sum(v['failures']for v in facts.values())),
        differences=bad,observations=facts)

def check_rate(h,sample,output,after,stats):
    before,glob,service=sample
    ret,final,_,events,writes=output
    old=get(before,ACT+0x63a0)
    slow=single(get(before,ACT+0x1524))
    current=single(glob[0])
    if h==ONCE and (get(before,ACT+0x122c)&1):
        check(not ret and len(events)==1 and not writes and sample==after,'second call not inert')
        return
    if h in (ONCE,SLOW):
        entry=TICK if h==ONCE else CONTROL
        ix=next(i for i,e in enumerate(events)if e[0]==entry)
        adjusted=not (slow<=0.)
        stats['temporary' if adjusted else 'direct']+=1
        if h==SLOW:
            handles=16 if adjusted or old&0x10000 else 0
            check(ix==1+handles and all(row[0]==LOOKUP for row in events[1:ix]),'wrong pre-controller lookups')
            check([row[3][0]for row in events[1:ix]]==[get(before,ACT+0x1364+i*4)for i in range(handles)],'handle order')
        else:
            check(ix==1 and get(after[0],ACT+0x122c)==get(before,ACT+0x122c)|1,'one-frame flag')
        changes=[z for z in writes if z[1]==SCALE]
        if adjusted:
            check(len(changes)==2 and changes[0][3]==events[ix][2] and changes[1][3]==glob[0]and
                  final[0]==glob[0] and get(after[0],ACT+0x63a0)&0x10000,'rate restore or status')
            if math.isfinite(slow)and math.isfinite(current):
                rate=single(fbits(current-single(fbits(current*slow))))
                expected=0. if rate<0 else 1. if rate>1 else rate
                check(fbits(expected)==events[ix][2],'finite rate')
                stats['finite']+=1
            else:stats['nonfinite']+=1
        else:
            check(not changes and events[ix][2]==glob[0],'direct scale write')
        if service['change_rate'] and any(e[0]==MOTION for e in events):
            check(final[0]==(glob[0]if adjusted else fbits(.375)),'nested rate overwrite')
            stats['nested_restored' if adjusted else 'nested_preserved']+=1
    if h==REQUEST:
        check(sum(e[0]==SLOW for e in events)==1 and ret==0,'request dispatch')
    for k,cx,rate,args in events:
        if k==0x56bf30:stats['restart_'+args[0]]+=1
        if k==STEP:stats['frame_calls']+=1

def direct(seed,n):
    import wk_spawn_clock_handles as handles
    roots=direct_only(seed,n)
    old=handles.test(seed,8192)
    check(roots['observations'].keys().isdisjoint(old['observations'])and
          old['summary']['cases']==108544 and old['summary']['roots']==14 and not old['differences'],'old handles')
    for k in ('cases','roots','invocations','failures'):roots['summary'][k]+=old['summary'][k]
    roots['observations'].update(old['observations'])
    roots['differences'].update(old['differences'])
    return roots

if __name__=='__main__':print(json.dumps(direct_only(sys.argv[1],int(sys.argv[2]))))
