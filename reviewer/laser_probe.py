"""Run list updates with zero through eight existing lasers, local devices only.
Exercise cursor updates from virtual callbacks and compare the actual list and every affected timer."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
BIT=0x415980
SUB=0x415bf0
BIND=0x415dc0
INSERT=0x415df0
DROP=0x530ba0
CANCEL=0x530bd0
AREA=0x530c60
CLEAR=0x530d20
CREATE=0x530df0
STYLE=0x530eb0
ROOTS={BIT,SUB,BIND,INSERT,DROP,CANCEL,AREA,CLEAR,CREATE,STYLE}
SIDES=0x5d1a60
SPEED=0x5c6418
TABLE=0x596da0
STYLES=0x5c6654
POOL=0x5d1a20
DISPOSE=0x40d340
FACTORY=[0x4160c0,0x414b70,0x414c50,0x414be0]
LABELS=[None,0x59b820,0x59b8b0,0x59b868]
AREA_PORT=0x3500020
CLEAR_PORT=0x3500040
BEGIN_PORT=0x3500060
B=DATA+0x100
LEN=0x7400
M=B+0x80
HEAD=M+0x10
PROVIDER=B+0x400
POS=B+0x600
REF=B+0x700
VT=B+0x1100
PARAM=B+0x1300
CLOCK=B+0x1500
SLOTS=[B+0x2000+i*0x900 for i in range(9)]
NEW=SLOTS[-1]
PICK={AREA_PORT:4,CLEAR_PORT:2,BEGIN_PORT:1,DISPOSE:1,**{a:1 for a in FACTORY}}
AUX={DISPOSE:84,0x4160c0:160,0x414b70:112,0x414c50:112,0x414be0:112}
def u(b,p):return get(b,p-B)
def put1(b,p,*vals):
    for i,v in enumerate(vals):put(b,p+4*i-B,v)
def state(b,p):
    return tuple(u(b,t)for t in [M+0x34,M+0x38,M+0x3c,*[M+0x24+4*i for i in range(4)],M+0x40,M+0x44,M+0x48,p+0x94,p+0x834,p+0x838,p+0x83c,p+0x840,p+0x844,p+0x85c])
def cursor(b):return M+0x24+u(b,M+0x34)*4
def attach(b,v):
    node=v+8;first=u(b,HEAD+4)
    put1(b,node,v,first,HEAD,0)
    if first:put1(b,first+8,node)
    put1(b,HEAD+4,node);put1(b,HEAD+12,HEAD)
    if u(b,HEAD+16)==HEAD:put1(b,HEAD+16,node)
    put1(b,M+0x38,u(b,M+0x38)+1)
def restart(b,p):
    flags=u(b,p+0x844)
    if not flags&1:put1(b,p+0x840,0,flags|1)
    put1(b,p+0x834,-1,0,0);put1(b,p+0x85c,0)
def arith(x):return single(fbits(x))
def fixture(r,a,j,styles):
    buf=bytearray(r.randbytes(LEN));sides=bytearray(r.randbytes(120))
    n=j%9;player=(j//2)%2
    count=n;serial=r.choice([0,-1,65534,65535,65536,65537,120000,0x7ffffffe])
    if a==CREATE:count=r.choice([n,0,1,511,512,513])
    for t in [0,60]:put(sides,t+20,M if (j+t)%4 else 0)
    depth=(j//9)%4
    put1(buf,M+0x34,depth,n,serial)
    put1(buf,HEAD,0,0,0,HEAD,HEAD)
    put1(buf,VT+5*4,BEGIN_PORT);put1(buf,VT+12*4,AREA_PORT);put1(buf,VT+17*4,CLEAR_PORT)
    for p in SLOTS:
        put1(buf,p,VT);put1(buf,p+0x1c,r.choice([0,1,2,3,0,MASK]));put1(buf,p+0x844,r.getrandbits(32))
    for p in SLOTS[:n][::-1]:attach(buf,p)
    put1(buf,M+0x38,count)
    for t in range(4):put1(buf,M+0x24+t*4,r.choice([0,0,SLOTS[0]+8,SLOTS[1]+8]))
    if j%3==0:put1(buf,M+0x24+4*depth,0)
    put1(buf,REF+0x620,NEW)
    for k in [0,4,8]:put1(buf,POS+k,fbits(r.uniform(-800,800)))
    style=(j//85)%48;variant=(j//5)%17;field=j%5
    put1(buf,NEW+0x874,style,variant)
    radius=fbits(r.choice([0.,1.,-3.5,8.,37.,r.uniform(0,640)]))
    mode=r.getrandbits(32);arg=r.choice([0,1])
    request=r.choice([0,1,2,3,4,MASK])
    factory_result=NEW if j%7 else 0
    init_status=r.choice([0,0,1,90,-1,-2])&MASK
    perturb=j%11==0
    results={p:r.randrange(40)for p in SLOTS}
    # If a callback changes the cursor it can skip a node, or stop the traversal.
    update={p:(0 if (i+j)%17==0 else (SLOTS[i+2]+8 if i+2<n else 0) if (i+j)%13==0 else None)for i,p in enumerate(SLOTS[:n])}
    velocity=fbits(r.choice([0.,-1.,.5,.99,.99001,1.,1.00999,1.01,2.,3.,1.5]))
    use_speed=j%5!=0
    dt=r.choice([-500,-1,0,1,5,1000,r.randint(-9000,9000)])
    put1(buf,CLOCK,r.getrandbits(32),r.getrandbits(32),fbits(r.uniform(-1e4,1e4)),r.choice([0,1,0,MASK,34]))
    out=buf.copy();after=sides.copy();ev=[];tags=[];ret=None;params=dict(ecx=M)
    if a==BIT:
        params=dict(ecx=NEW,args=(mode,));put1(out,NEW+0x8c0,(u(buf,NEW+0x8c0)&~1)|(mode&1))
    elif a==SUB:
        params=dict(ecx=CLOCK,args=(dt,))
        rate=single(velocity);delta=arith(-dt)
        if use_speed and not single(fbits(.99))<rate<single(fbits(1.01)):
            delta=arith(delta*rate);tags.append('scaled')
        elif not use_speed:tags.append('no_rate')
        else:tags.append('unit_window')
        time=arith(delta+single(u(buf,CLOCK+8)))
        put1(out,CLOCK,u(buf,CLOCK+4),int(time),fbits(time),0)
    elif a==BIND:
        params=dict(ecx=NEW,args=(player,));put1(out,NEW+0x87c,player,SIDES+60*player)
    elif a==STYLE:
        params=dict(args=(REF,field),pop=0)
        row=344*style
        if signed(get(styles,row+4))<0:ret=field;tags.append('fallback')
        else:ret=get(styles,row+4+variant*20+field*4);tags.append('lookup')
    elif a==INSERT:
        params['args']=(NEW,);attach(out,NEW);tags.append('nonempty' if n else 'empty')
    elif a==DROP:
        params=dict(ecx=player)
        obj=get(after,player*60+20)
        if obj:ev.append(('drop',PROVIDER,obj))
        put(after,player*60+20,0)
    elif a==CREATE:
        params['args']=(request,PARAM);ret=0
        if count>=512:tags.append('saturated')
        else:
            serial=max(serial+1,65536);put1(out,M+0x3c,serial)
            if request>=4:ret=serial;tags.append('unsupported')
            else:
                ev.append(('factory',request,serial,0 if not request else LABELS[request]))
                if factory_result:
                    put1(out,NEW+0x94,serial)
                    ev.append(('init',NEW,PARAM,state(out,NEW)))
                    if perturb:put1(out,M+0x3c,serial+1)
                    if signed(init_status)>=0:
                        attach(out,NEW);ret=u(out,M+0x3c);tags.append('created')
                    else:tags.append('init_failure')
                else:tags.append('pool_empty')
    else:
        if a==CANCEL:params['args']=(mode,r.getrandbits(32));ret=1
        elif a==AREA:
            params['args']=(POS,0,arg)
            params['fp']=(r.getrandbits(32),r.getrandbits(32),radius);ret=0
        else:ret=0
        if u(out,cursor(out)):
            if depth==3:tags.append('depth_cap')
            depth=min(depth+1,3);put1(out,M+0x34,depth)
        current=u(out,HEAD+4)
        put1(out,cursor(out),u(out,current+4) if current else 0)
        if a==AREA:out[M+0x40-B:M+0x4c-B]=buf[POS-B:POS+12-B]
        while current:
            p=u(out,current)
            if a==CLEAR or u(out,p+0x1c)!=1:
                if a==CLEAR:restart(out,p)
                actual=(POS,radius,0,arg) if a==AREA else(1 if a==CLEAR else mode,0)
                ev.append(('contact'if a==AREA else'cancel',p,actual,state(out,p)))
                if a==AREA:ret+=results[p]
                if update[p] is not None:put1(out,cursor(out),update[p]);tags.append('redirected')
            else:tags.append('inactive')
            current=u(out,cursor(out))
            if current:put1(out,cursor(out),u(out,current+4))
        put1(out,cursor(out),0);put1(out,M+0x34,max(depth-1,0))
    commands=dict(radii=results,redirect=update,factory=factory_result,status=init_status,mutation=perturb)
    return buf,sides,params,commands,ret,velocity,use_speed,out,after,ev,tags
def setup(c):
    v=c.v
    check(get(c.read(c.addr[TABLE],4))==c.addr[SPEED],'different speed pointer target')
    check(c.addr[SIDES]+20==c.addr[SIDES+20],'different side table')
    check(c.read(c.addr[SPEED],4)==word(fbits(1)),'different initial rate')
    p=c.addr[SIDES]
    v.mem_protect(p&~4095,((p+120+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(0x3500000,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(0x3500000,b'\xcc'*4096)
    for k in [AREA_PORT,CLEAR_PORT,BEGIN_PORT]:c.addr[k]=k
    c.log=[];c.outside=[]
    def guard(vm,k,z,n,val,_):
        if STACK-65536<=z and z+n<=STACK:return
        if B<=z and z+n<=B+LEN:return
        if c.entry==DROP and z in (p+20,p+80) and n==4:return
        c.outside.append([z,n])
    def invoke(vm,z,n,k):
        esp=vm.reg_read(SP);obj=vm.reg_read(CX)
        args=struct.unpack('<'+'I'*PICK[k],c.read(esp+4,4*PICK[k]))
        commands=c.commands;ret=0x7ee70033
        check(len(c.log)<20,'iteration did not terminate')
        if k==DISPOSE:
            check(obj==PROVIDER,'wrong disposer')
            c.log.append(('drop',obj,args[0]))
        elif k in FACTORY:
            kind=FACTORY.index(k)
            if not kind:check(args[0]==M,'different line constructor input')
            else:check(obj==PROVIDER and args[0]==c.addr[LABELS[kind]],'wrong factory arguments')
            c.log.append(('factory',kind,get(c.read(M+0x3c,4)),0 if not kind else LABELS[kind]))
            ret=commands['factory']
        else:
            check(obj in SLOTS,'foreign object')
            snap=c.read(B,LEN);before=state(snap,obj)
            if k==BEGIN_PORT:
                c.log.append(('init',obj,args[0],before))
                if commands['mutation']:c.write(M+0x3c,word(u(snap,M+0x3c)+1))
                ret=commands['status']
            else:
                c.log.append(('contact' if k==AREA_PORT else'cancel',obj,args,before))
                ret=commands['radii'][obj]
                update=commands['redirect'][obj]
                if update is not None:
                    check(u(snap,M+0x34)<4,'invalid callback position')
                    c.write(cursor(snap),word(update))
        vm.reg_write(CX,0x11330000);vm.reg_write(DX,0x22117700);vm.reg_write(AX,ret)
        vm.reg_write(X0,0x7fc13355);vm.reg_write(X0+1,0x7fc100ff);vm.reg_write(X0+2,0x7f817788)
        vm.reg_write(SP,esp+4+4*len(args));vm.reg_write(IP,get(c.read(esp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for target in PICK:
        loc=c.addr[target];v.hook_add(UC_HOOK_CODE,invoke,target,begin=loc,end=loc)
def encode(buf,sides,events,ret):
    return bytes(buf)+bytes(sides)+(word(ret)if ret is not None else b'')+repr(events).encode()
def run(seed,n):
    plan,cpus=start()
    styles={m:c.read(c.addr[STYLES]-4,48*344)for m,c in cpus.items()}
    check(len(set(styles.values()))==1,'style data differs')
    for c in cpus.values():setup(c)
    obs={};diff={};total=0
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);count=max(n,4080) if a==STYLE else n
        stats=Counter();hashes={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();fails=0
        for j in range(count):
            vals=fixture(r,a,j,styles['R'])
            buf,side,params,commands,ret,speed,enabled,out,post,events,tags=vals
            expected=encode(out,post,events,ret);ref.update(expected);total+=1
            stats.update(tags);stats.update(e[0]for e in events)
            edge=r.randbytes(16)
            for m,c in cpus.items():
                c.commands=commands;c.entry=a;c.log.clear();c.outside.clear()
                c.write(B-16,edge+buf+edge)
                for t,content in [(SIDES,bytes(side)),(POOL,word(PROVIDER)),(SPEED,word(speed)),(TABLE,word(c.addr[SPEED]if enabled else 0))]:c.v.mem_write(c.addr[t],content)
                result=c.call(a,**params,clobber=j)
                data=c.read(B,LEN)
                if a==BIND:
                    off=NEW+0x880-B
                    check(get(data,off)==c.addr[SIDES]+60*params['args'][0],'wrong side reference')
                    data=paint(data,off,SIDES+get(data,off)-c.addr[SIDES])
                after=encode(data,c.read(c.addr[SIDES],120),c.log,None if ret is None else result)
                hashes[m].update(after)
                check(c.read(B-16,16)==edge==c.read(B+LEN,16),'write past test objects')
                if after!=expected or c.outside:
                    fails+=1;at=mismatch(after,expected)
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,offset=at,outside=c.outside[:3],want=events[:3],actual=c.log[:3],result=[ret,result],near=[expected[at:at+10].hex(),after[at:at+10].hex()]if at is not None else []))
        seen={}
        for m,c in cpus.items():
            def length(p):
                if p in [CLEAR_PORT,AREA_PORT,BEGIN_PORT]:return 1
                if m!='R':return c.img.procs[c.addr[p]][0][1]
                return AUX[p] if p in AUX else plan['procedures'][hex(p)]['length']
            allowed={DROP:[DISPOSE],CREATE:[*FACTORY,BEGIN_PORT,INSERT],AREA:[AREA_PORT],CLEAR:[CLEAR_PORT],CANCEL:[CLEAR_PORT]}.get(a,[])
            for t in set(allowed)&AUX.keys():check(not any(c.addr[t]<p<c.addr[t]+length(t)for p,l in c.blocks),'escaped monitor')
            seen[m]=c.seen(a,length(a),[(k,length(k))for k in allowed])
        obs[h]=dict(cases=count,failures=fails,models=row['details'].get('models',[]),paths=stats,expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=diff,summary=dict(cases=total,invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(v['failures']for v in obs.values()),resource_records='48 by 17 by 5',modeled=['factory','registration cleanup','virtual initialization/contact/cancel']))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
