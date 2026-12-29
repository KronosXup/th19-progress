"""Compare independently initialized warning, slot and charge callbacks inside real spawn pools.
Use the archived numeric-program generator and observe calls. No original state reaches a candidate."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
from collections import Counter
ACT,SLOT,BEGIN,FINISH=0x50db70,0x4dea70,0x4251f0,0x425390
DISPOSE,MARK,ENQUEUE=0x4cb3d0,0x4cb710,0x4bb8d0
NOTICE=0x625440;PAUSE_GLOBAL=0x5d1a54
BANK2=DATA+0x8000;SOURCE1=DATA+0x12000;SOURCE2=DATA+0x20000;IDS=DATA+0x2e000
LOCAL=DATA+0x31000;SELF=LOCAL+0x80;CTX=LOCAL+0x300;ALERT=LOCAL+0x400;EFFECT=LOCAL+0x500
LEVELS=LOCAL+0x600;PAUSED=LOCAL+0x700;POS=LOCAL+0x900;PLAYER=DATA+0x34000
CLUSTER,UPDATE=0x426140,0x426360
GAMES=(ACT,SLOT,BEGIN,FINISH,CLUSTER,UPDATE)
def f(u):return single(fbits(u))
def connect(c):
    setup(c)
    v=c.v
    for h,n in [(NOTICE,0x22f4),(PAUSE_GLOBAL,4)]:
        p=c.addr[h];v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[PAUSE_GLOBAL],word(PAUSED))
    c.regions.extend([(BANK2,0x5700),(SOURCE1,WIDTH*32),(SOURCE2,WIDTH*32),(IDS,256),(LOCAL,4096),(c.addr[NOTICE],0x22f4),(PLAYER,0x2200)])
    def visit(vm,ip,n,target):
        sp=vm.reg_read(SP);args=get(c.read(sp+4,4))
        if target==ENQUEUE:
            check(vm.reg_read(CX)==c.addr[NOTICE],'wrong queue')
            c.callsites.append(('notice',args,get(c.read(sp+8,4))))
        elif target==DISPOSE:c.callsites.append(('drop',vm.reg_read(CX),get(c.read(SELF+0x110,4))))
        elif target in (0x402c30,0x4026c0):c.callsites.append(('step',target,vm.reg_read(CX)))
        else:c.callsites.append(('child',args))
    for t in (DISPOSE,MARK,ENQUEUE,0x402c30,0x4026c0):
        if t in c.addr:
            p=c.addr[t];v.hook_add(UC_HOOK_CODE,visit,t,begin=p,end=p)

def base(seed,j):
    state,gl,_,_,info=seed_state(seed,j,CREATE)
    ob,table,epoch,bank,*other=map(bytearray,state)
    ids=[get(bank),(get(bank)+1)%32]
    start=ORIGINALS-ORIGIN+WIDTH*info['chosen']
    exemplar=bank[start:start+WIDTH]
    banks=[bank,bank.copy()];sources=[]
    for idx,baseptr in enumerate((ORIGIN,BANK2)):
        file=ids[idx];src=bytearray(exemplar*32)
        for k in range(32):
            for offset,val in [(28,file),(32,file),(40,k),(44,0)]:put(src,WIDTH*k+offset,val)
        sources.append(src)
        for off,v in [(0,file),(0x20c,32),(0x210,(SOURCE1,SOURCE2)[idx]),(0x224,IDS+idx*128)]:put(banks[idx],off,v)
        put(table,20+4*file,baseptr)
    free=[4,6,7]
    def node(ix):return ptr(ix)+0x634
    put(table,4,node(free[0]));put(table,16,node(free[-1]))
    for i,k in enumerate(free):
        slot=mark(k);ob[slot+0x644]=0;put(ob,slot+0x648,k)
        for d,x0 in enumerate((ptr(k),node(free[i+1])if i+1<len(free)else 0,node(free[i-1])if i else FREES,FREES)):
            put(ob,slot+0x634+4*d,x0)
    r=keyed(seed,'extra-banks/'+str(j))
    return [ob,table,epoch,bank,*other,banks[1],*sources,word(CODE)*64,bytearray(r.randbytes(4096)),bytearray(r.randbytes(0x22f4)),bytearray(r.randbytes(0x2200))],gl

def preset(seed,j,a):
    v,gl=base(seed,j);r=keyed(seed,'battle-client/'+hex(a)+'/'+str(j))
    if a in (CLUSTER,UPDATE):return cluster_inputs(v,gl,r,a,j)
    ob,b,q,player=v[0],v[13],v[14],v[15]
    def assign(p,n):put(b,p-LOCAL,n)
    stage=j%6;side=j&1;key={ACT:77,SLOT:0,BEGIN:44,FINISH:45}[a];queue=(j+j//6)%5
    for k in range(12):
        i=28+520*k
        put(q,i,MASK);put(q,i+4,0)
        if queue==3 or queue==4 and k<3:put(q,i,k+1);put(q,i+4,2)
    if queue in (1,2):put(q,28,key);put(q,32,58+queue)
    chosen=ORIGIN if (j//2)%2 else BANK2
    for off,val in [(0xcc,side),(0xd0,CTX)]:assign(SELF+off,val)
    old=(j//6)%3
    children=[]
    if a!=ACT:
        for k in (1,2,5):put(ob,mark(k)+0x540,0)
        if old==2:
            for ancestor,child in [(5,1),(1,2)][:j%3]:
                put(ob,mark(ancestor)+0x540,ptr(child)+0x52c)
                off=mark(child)+0x52c
                ob[off:off+16]=word(ptr(child))+word(0)+word(ptr(ancestor)+0x53c)+word(0)
                children.append(child)
        before=get(ob,mark(5)+0x4d8)
        handle=[0,before^0x10000,before][old]
    if a==ACT:
        left,right=r.randrange(16),r.randrange(16)
        mode=(3,3,0,1,2,-1)[stage];args=(mode,)
        for addr,x0 in [(SELF+0xb0,left),(SELF+0xb4,right),(CTX+4,EFFECT),(CTX+24,ALERT),(CTX+44,LEVELS),
                        (ALERT+16,ORIGIN),(EFFECT+72,BANK2),(PAUSED+0x140,r.getrandbits(22))]:assign(addr,x0)
        for k in (56,60):assign(LEVELS+k,r.choice([-2147483648,-7,0,5,7,8,2147483647]))
        active=True;symbols=[(ORIGIN,17+side+2*(mode!=3),MASK,4),(BANK2,(left,right)[side],MASK,4)]
    elif a==SLOT:
        count=j%13;active=count!=12
        for p,w in [(SELF+8,r.getrandbits(32)),(SELF+0x5c,CTX),(CTX+4,PLAYER),(CTX+32,ALERT),(ALERT+16,chosen)]:assign(p,w)
        put(player,0x2070,r.choice((0,0,1,-1,2)))
        for k in range(12):
            s=0x1290+k*0x128
            put(player,s,0 if k==count or k>count and j&1 else r.randint(1,3))
            put(player,s+0xdc,handle if k==count else 0)
        args=tuple([r.choice([0,-2147483648,2147483647,-350,r.getrandbits(32)])for _ in range(4)]+[r.randrange(32)])
        symbols=[(chosen,args[-1],14,0)]
    else:
        side=r.choice([0,1,0,-1,2])
        phase=(0,0,0,1,2,-1)[stage];age=(-1,0,-3,0,-1,13)[stage]
        active=phase==0 and (a==FINISH or age<0)
        for p,w in [(SELF+0xcc,side),(SELF+0x110,phase),(SELF+0x8c,age),(SELF+0x108,handle),(CTX+4,EFFECT),(EFFECT+0x44,chosen)]:assign(p,w)
        target=SELF+0x9c if j%5==0 else POS
        for i in range(3):assign(target+4*i,fbits(r.uniform(-480,480)))
        args=()if a==FINISH else(target,)
        symbols=[(chosen,9 if a==BEGIN else 10,MASK,0)]
    return tuple(map(bytes,v)),gl,dict(args=args,role=a,queue=queue,side=side,key=key,active=active,
                 index=j%13,children=children,old=old,symbols=symbols)
def oracle(start,info,output,paths):
    after,trace,result=output;a=info['role'];side=info['side']
    stats=Counter(v[0]for v in trace);paths.update(stats)
    if a in (CLUSTER,UPDATE):return cluster_check(start,info,output,paths)
    paths['active'if info['active']else 'skip']+=1
    if not info['active']:
        check(after==start and not trace and result==(MASK if a==FINISH else 0),'closed gate changed state')
        return
    owner=bytearray(start[13]);player=bytearray(start[15]);notice=bytearray(start[14])
    def setval(p,v):put(owner,p-LOCAL,v)
    def value(p):return get(owner,p-LOCAL)
    def reset(p):
        flags=value(p+16)
        if flags&1==0:setval(p+12,0);setval(p+16,flags|1)
        setval(p,MASK);setval(p+4,0);setval(p+8,0)
    def limit(p):
        v=max(0,min(7,signed(value(p))))
        setval(p,v)
        return v
    scripts=info['symbols'];created=len(scripts);args=info['args']
    check([row for row in trace if row[0]=='create']==[('create',bank,number,0,0,layer,opt)for bank,number,layer,opt in scripts],'creator ABI')
    check(all(stats[op]==created for op in ('create','take','template','run','position','attach')),'missing animation work')
    check(get(after[1],4)==ptr((6,7)[created-1])+0x634,'wrong list head')
    gen=get(start[2]);handles=[]
    for k in [4,6][:created]:
        gen=(gen+1)&65535 or 1;handles.append(gen<<16|k)
        check(get(after[0],mark(k)+0x4d8)==handles[-1] and after[0][mark(k)+0x644],'wrong generation/handle')
    check(get(after[2])==gen,'wrong final generation')
    for bank,index in ((ORIGIN,3),(BANK2,9)):
        issued=sum(v[0]==bank for v in scripts)
        check(get(after[index],0x238)==(get(start[index],0x238)+issued)&MASK,'resource issue count')
    check(after[10:13]==start[10:13] and after[6]==start[6],'template or speed changed')
    for t,index in ((3,4),(4,5)):
        block=bytearray(start[index]);v=get(block,4)
        for _ in range(trace.count(('next',t))):
            v=v*48271%2147483647;put(block,4,v);put(block,20,v)
        check(after[index]==block,'stream advancement')
    if a!=ACT:
        check([ev[1]for ev in trace if ev[0]=='child']==[ptr(k)for k in info['children']],'descendant order')
        for k in (5,1,2):
            offset=mark(k)+0x578
            target=1 if info['old']==2 and (k==5 or k in info['children'])else get(start[0],offset)
            check(get(after[0],offset)==target,'wrong old object')
    if a==ACT:
        check(get(after[0],0x710)==side and result==0,'attack owner')
        for k,val in [(0xac,handles[0]),(0xa8,handles[1]),(0xb8,1),(0xbc,args[0]),(0xc0,60),(0xc4,limit(LEVELS+56)),(0xc8,limit(LEVELS+60))]:
            setval(SELF+k,val)
        setval(PAUSED+0x140,value(PAUSED+0x140)|0x40000);setval(PAUSED+0x144,40)
    elif a==SLOT:
        offset=0x1290+info['index']*0x128
        check(result==PLAYER+offset and get(after[0],mark(4)+0x618)==fbits(-999.),'slot and height')
        check([t[1]for t in trace if t[0]=='drop']==[PLAYER+offset+0xdc]and stats['lookup']==2,'retire and resolve')
        x0=get(player,0x698);dy=args[3]if get(player,0x2070) else args[1]
        y=get(player,0x69c)+(dy<<7)
        for index,val in [(0,2),(112,x0),(116,y),(120,x0),(124,y),(128,0),(132,args[1]<<7),(136,0),(140,args[3]<<7),
                          (0xdc,handles[0]),(0xfc,value(SELF+8)),(0x114,0)]:put(player,offset+index,val)
        setval(SELF+28,handles[0])
    else:
        check(result==0 and [t for t in trace if t[0]=='drop']==[('drop',SELF+0x108,int(a==FINISH))],'timing of retire')
        reset(SELF+0x88);reset(SELF+0xe8)
        if a==BEGIN:
            for d in (0,4,8):setval(SELF+0x9c+d,value(args[0]+d))
            time0,method,low,high=10,4,1.,64.
        else:
            setval(SELF+0x110,1);time0,method,low,high=50,0,64.,260.
        for k,val in [(0xfc,time0),(0x100,method),(0xd4,fbits(low)),(0xd8,fbits(high)),(0xe4,fbits(low)),(0x108,handles[0])]:setval(SELF+k,val)
    if a!=SLOT:
        key=info['key'];payload=(0 if a==ACT else 520 if side else -520)&MASK
        check([t for t in trace if t[0]=='notice']==[('notice',key,payload)],'notice identifier/argument')
        if info['queue']in (0,4):
            p=28+520*(3 if info['queue'] else 0);put(notice,p,key);put(notice,p+4,1);put(notice,p+8,payload);put(notice,0x1a88+24*key,100)
        elif info['queue']==1:
            put(notice,32,60);put(notice,36+59*4,payload)
    check(after[14]==notice and after[13]==owner and after[15]==player,'queue, owner or player drift '+str([mismatch(after[i],v) for i,v in ((13,owner),(14,notice),(15,player))]))
def invoke(c,a,seed,state,globals_,info,j):
    start_frame(c,state,globals_)
    return perform(c,dict(addr=a,ecx=SELF,args=info['args'],clobber=j,limit=400000),1)
def direct(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():connect(c)
    for a in GAMES:
        h=hex(a)
        if h not in plan['procedures']:continue
        lens={m:load('retail' if m=='R'else m)['observed'][hex(c.addr[a])]['n']for m,c in cpus.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[a],end=c.addr[a]+lens[m]-1)for m,c in cpus.items()}
        hashes={m:hashlib.sha256()for m in cpus};paths=Counter();fail=0
        for j in range(n):
            state,gl,info=preset(seed,j,a)
            actual={m:invoke(c,a,seed,state,gl,info,j)for m,c in cpus.items()}
            try:oracle(state,info,actual['R'],paths)
            except Exception as e:raise ValueError(f'{h} case {j} {e}')from e
            for m,z in actual.items():
                hashes[m].update(trace_hash(z))
                if z!=actual['R']:
                    fail+=1
                    err=errors.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(j=j,delta=reason(actual['R'],z))))
                    err['n']+=1
        groups={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m])
            groups[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,paths=paths,expected=hashes['R'].hexdigest(),hashes={m:z.hexdigest()for m,z in hashes.items()},failures=fail,
                    blocks=groups,same_observed_blocks=groups['R']==groups['A']==groups['B'],models=['native OS thread id and unlocked SRW primitives'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(r['failures']for r in obs.values())),observations=obs,differences=errors)
def cluster_inputs(v,gl,r,a,j):
    ob,b,u=v[0],v[13],v[-1];base=SELF-LOCAL;chosen=(BANK2,ORIGIN)[j&1]
    power=(-2147483648,-1,0,1,16,199,200,201,400,2147483647)[j%10]
    for addr,data in [(SELF+0x68,CTX),(CTX+4,PLAYER),(CTX+44,LEVELS),(LEVELS+0x8c,power)]:put(b,addr-LOCAL,data)
    put(u,0x44,chosen)
    for off in (0x68c,0x690,0x694):put(u,off,fbits(r.uniform(-300,300)))
    for ptr0 in (0x778,0x8a0):
        for d in (0,4):put(u,ptr0+d,r.choice([-1,0,120,32768,0x7fffffff,0x80000000,r.getrandbits(32)]))
    handles=[];kinds=[];child=False
    put(ob,mark(3)+0x540,0)
    for i,(k,off) in enumerate(zip((5,1,2),(0x60,0xa4,0xa8))):
        code=((0xa20d+i)<<16)|k
        kind=j//(3**i)%3;kinds.append(kind)
        handle=(0,code^65536,code)[kind]
        put(ob,mark(k)+0x4d8,code);ob[mark(k)+0x644]=1
        put(b,base+off,handle);handles.append(handle);put(ob,mark(k)+0x540,0)
        if kind==2 and j%4 and not child:
            child=True;put(ob,mark(k)+0x540,ptr(3)+0x52c)
            idx=mark(3)+0x52c;ob[idx:idx+16]=word(ptr(3))+word(0)+word(ptr(k)+0x53c)+word(0)
    for timer in (base+4,base+0x80):
        n=r.randrange(12)
        for off,x0 in enumerate((n-1,n,fbits(n+r.choice([0.,.25,.5])),r.randrange(3),r.getrandbits(32))):put(b,timer+4*off,x0)
    for off,x0 in [(0x6c,fbits(r.uniform(-8,20))),(0x70,fbits(r.uniform(20,80))),(0x94,r.choice([0,1,10,17])),(0x98,4 if j%2 else 0)]:put(b,base+off,x0)
    return tuple(map(bytes,v)),gl,dict(role=a,side=0,args=(),chosen=chosen,child=child,kinds=kinds,handles=handles,power=power)
def cluster_check(initial,desc,actual,paths):
    out,trace,ret=actual
    check(ret==0 and out[14:]==initial[14:],'unrelated player or notification write')
    player=initial[15];base=SELF-LOCAL
    own=bytearray(initial[13]);pool=bytearray(initial[0])
    def rd(off):return get(own,base+off)
    def wr(off,value):put(own,base+off,value)
    def set_clock(t,num):
        flags=rd(t+16)
        if not flags&1:wr(t+12,0);wr(t+16,flags|1)
        wr(t,num-1);wr(t+4,num);wr(t+8,fbits(num))
    def tick(t):
        current=signed(rd(t+4));frac=single(rd(t+8));speed=single(get(initial[6]))
        normal=f(.99)<speed<f(1.01)
        new=f(frac+(1 if normal else speed))
        wr(t,current);wr(t+4,current+1 if normal else int(new));wr(t+8,fbits(new));wr(t+12,0)
    own[base+24:base+36]=player[0x68c:0x698]
    if desc['role']==CLUSTER:
        issued=get(initial[2]);bank=desc['chosen']
        for i,(k,off) in enumerate(zip((4,6,7),(0x60,0xa4,0xa8))):
            issued=(issued+1)&65535 or 1;handle=(issued<<16)|k
            check(get(out[0],mark(k)+0x4d8)==handle and out[0][mark(k)+0x644],'triple issue')
            wr(off,handle)
            old=mark((5,1,2)[i])+0x578
            check(get(out[0],old)==(1 if desc['kinds'][i]==2 else get(pool,old)),'handle validity')
        check(get(out[2])==issued and get(out[1],4)==0,'unconsumed slot')
        check([e for e in trace if e[0]=='create']==[('create',bank,11,0,0,MASK,0)]*3,'wrong triple creation')
        check([e[2]for e in trace if e[0]=='lookup']==desc['handles'],'lookup order')
        check([e[1]for e in trace if e[0]=='child']==([ptr(3)]if desc['child']else []),'satellite children')
        check([e[1]for e in trace if e[0]=='drop']==[SELF+0x60],'main retirement')
        if desc['child']:check(get(out[0],mark(3)+0x578)==1,'child not retired')
        for i,p in [(3,ORIGIN),(9,BANK2)]:check(get(out[i],0x238)==(get(initial[i],0x238)+3*(p==bank))&MASK,'wrong library count')
        power=desc['power'];bounded=max(0,min(200,power));put(own,LEVELS-LOCAL+0x8c,bounded)
        paths['below'if power<0 else 'above'if power>200 else 'inside']+=1
        for off,val in [(0x94,10),(0x98,4),(0x6c,fbits(1)),(0x7c,fbits(1)),(0x70,fbits(f(f(bounded*40)/100))),(0x30,0)]:wr(off,val)
        set_clock(4,0);set_clock(0x80,0)
    else:
        total=rd(0x94);radius=single(rd(0x70));expected=[('step',0x402c30,SELF+0x6c)]
        if total:
            expected.append(('step',0x4026c0,SELF+0x80));tick(0x80)
            if signed(rd(0x84))>=total:set_clock(0x80,total);wr(0x94,0)
            else:
                t=f(single(rd(0x88))/total)
                if rd(0x98)==4:t=f(1-f(f(1-t)*f(1-t)))
                start=single(rd(0x6c));radius=f(f(f(radius-start)*t)+start)
                wr(0x7c,fbits(radius))
        paths['moving'if rd(0x94)else 'arrived']+=1
        wr(0x9c,fbits(radius));tick(4)
        for i in range(2):
            for k in (0,4):wr(0xac+i*12+k,fbits(f(signed(get(player,0x778+0x128*i+k)))/128))
            wr(0xb4+i*12,0)
        for i,(k,off)in enumerate(zip((5,1,2),(0x18,0xac,0xb8))):
            expected.extend([('lookup',POOL,desc['handles'][i])]*2)
            if desc['kinds'][i]!=2:continue
            start=mark(k)
            pool[start+0x614:start+0x620]=own[base+off:base+off+12]
            put(pool,start+0x54,fbits(radius));put(pool,start+0x58,fbits(radius))
        expected.append(('step',0x4026c0,SELF+4))
        check(list(trace)==expected and out[0]==pool and out[1:13]==initial[1:13],'real update path '+str(trace)[:255])
    check(out[13]==own,'wrong cluster owner '+str(mismatch(out[13],own)))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
