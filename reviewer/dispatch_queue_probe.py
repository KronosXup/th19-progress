"""Queue compaction, marking, append and actual layer callbacks.
Opaque rendering and projection only record their inputs. No display or native APIs."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
ROOTS={0x401ae0,0x4e5640,0x4e5750,0x4e5800,0x4e6b60,0x4e6c30,0x4e6d60,0x4e6d80,0x4e6da0,0x4e6e90,0x4e6ef0,0x4e6f00}
A=DATA+256
SCREEN=0x62bb40
G=0xbd4
QUEUE=DATA+0x4000
END=0x197b8
ITEMS=0xc78
STRIDE=316
TOTAL=0x19778
MODE=0x4dd
PT=DATA+0x2100
TXT=DATA+0x2200
CHOICE=DATA+0x2400
ENV=0x2800
COUNT=A+0x64c0f64
RING=A+0x80c0f68
PORT=0x3500000
DEV=DATA+0x1000
VT=DATA+0x1300
SLOTS={44:3,47:2,83:5,89:2}
PENDING=0x5d1a34
PROJECT=0x535ac0
SUBMIT=0x4e5850
VISIT=0x4e6b60
ARGS={**SLOTS,PROJECT:2,SUBMIT:1,VISIT:1}
CAMERAS=[0x2d4+396*j for j in range(4)]
SHIFT=[2,-1,0,3,-3,2,-2,0,2,2]
def context(a,sel,flag,q,remote):
    return (sel,flag,q,*struct.unpack('<5I',a),*struct.unpack('<3I',remote))
def setup(c):
    v=c.v;g=c.addr[SCREEN]
    for k in (COUNT,RING):v.mem_map(k&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_protect(g&~4095,((g+G+4095)&~4095)-(g&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(PORT,b'\xcc'*4096)
    v.mem_write(c.addr[0x5d19bc],word(A));v.mem_write(c.addr[PENDING],word(QUEUE))
    c.bad=[];c.ev=[]
    def guard(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==QUEUE+MODE and n==1:c.ev.append(('mode',val&255))
        if not any(start<=p and p+n<=start+sz for start,sz in c.writable):c.bad.append((hex(p),n))
    def observe(vm,p,n,method):
        sp=v.reg_read(SP);args=list(struct.unpack('<'+'I'*ARGS[method],c.read(sp+4,4*ARGS[method])))
        if method in SLOTS:
            check(args[0]==DEV,'wrong device')
            if method in (44,47):args[-1]-=g
        elif method==PROJECT:
            args=[val-g for val in args]
        else:
            check(vm.reg_read(CX)==QUEUE,'queue receiver changed')
            if method==SUBMIT:
                args[0]-=QUEUE+ITEMS
                check(0<=args[0]<320*STRIDE and args[0]%STRIDE==0,'invalid record pointer')
        cur=get(c.read(g+0x904,4))-g
        check(cur in CAMERAS,'view outside camera list')
        state=context(c.read(A+0xc0,20),cur,get(c.read(g+0x908,4)),c.read(QUEUE+MODE,1)[0],c.read(COUNT,4)+c.read(RING,8))
        c.ev.append((method,tuple(args),state))
        if method==VISIT:return # continue into the real function
        v.reg_write(CX,0x33440000|len(c.ev));v.reg_write(DX,0x44660000|len(c.ev))
        v.reg_write(AX,c.result);v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for i in ARGS:
        if i in SLOTS:
            addr=PORT+8*i;c.addr[addr]=addr
        else:addr=c.addr[i]
        v.hook_add(UC_HOOK_CODE,observe,i,begin=addr,end=addr)
def fixture(r,j,a):
    env=bytearray(r.randbytes(ENV));screen=bytearray(r.randbytes(G));q=bytearray(r.randbytes(END))
    for slot in range(90):put(env,VT-DATA+4*slot,PORT+8*slot if slot in SLOTS else 0)
    put(env,DEV-DATA,VT);put(screen,8,DEV);put(screen,0x904,r.choice(CAMERAS))
    count=r.choice([0,1,2,7,11,17])
    if a in (0x4e5750,0x4e6f00,0x4e6c30):count=r.choice([0,1,2,20,73,318,319,320,321,730,r.randint(1,319)])
    elif j%127==0:count=r.choice([319,320,355])
    put(q,TOTAL,count)
    layer=r.choice([0,1,2,3,4,-1,10])
    current=DATA+0x3500;start=DATA+0x3400
    pending=r.choice([0,0,1,3,4095,0x80000000,MASK])
    extra=bytearray(word(pending)+word(current)+word(start))
    scale=fbits(r.choice([0.,0.75,1.,1.5,2.,-2.5,1.1]))
    length=r.choice([0,1,2,19,127,254,255,j%256])
    env[TXT-DATA:TXT-DATA+length+1]=bytes(r.randrange(1,256)for _ in range(length))+b'\0'
    for k in (0,4,8):put(env,PT-DATA+k,fbits(r.randint(-50000,50000)/13))
    for index in range(min(count,320)):
        at=ITEMS+index*STRIDE
        put(q,at+300,layer if j%6==0 else r.randint(-1,5))
        lifetime=0 if j%7==0 else (1 if j%7==1 else r.choice([-1,0,1,2,3,90,0x7fffffff]))
        put(q,at+304,lifetime)
    if j%13==0:put(q,0x197b4,MASK)
    xs=r.randint(-20,20);tick=r.choice([-2147483648,-8,-3,-1,0,1,2,3,4,7,2147483647]);off=r.choice([-2,-1,0,*range(1,10)])
    root=CHOICE-DATA;entries=r.randrange(18)
    put(env,root,xs if j%3 else xs+1);put(env,root+0xd4,entries)
    for i in range(17):put(env,root+0x90+i*4,xs+1+i)
    if entries and j%4==0:put(env,root+0x90+r.randrange(entries)*4,xs)
    out=env.copy();view=screen.copy();dest=q.copy();post=extra.copy();events=[];tag=[]
    def record(method,*args):
        check(get(view,0x904)in CAMERAS,'invalid expected view')
        events.append((method,args,context(out[0x1c0:0x1d4],get(view,0x904),get(view,0x908),dest[MODE],post)))
    def flush():
        if not get(post):return
        record(89,DEV,0x144)
        record(83,DEV,4,2*get(post)&MASK,get(post,8),28)
        put(out,0x1c0,get(out,0x1c0)+1);put(post,8,get(post,4));put(post,0,0)
    def select(index,alternate=False):
        pos=CAMERAS[index];put(view,0x904,pos)
        record(PROJECT,pos,pos+(0x11c if alternate else 0xe0));flush()
        record(44,DEV,2,pos+0x60);record(44,DEV,3,pos+0xa0)
        out[0x1c4:0x1cc]=view[pos+0x14c:pos+0x154]
        record(47,DEV,pos+(0x11c if alternate else 0x104))
        if not alternate:out[0x1c4:0x1cc]=view[pos+0x15c:pos+0x164]
        x0=single(fbits(signed(get(view,pos+0xfc))))
        put(out,0x1cc,fbits(x0-156.0 if alternate else x0))
        put(out,0x1d0,fbits(signed(get(view,pos+0x100))))
        put(view,0x908,0)
    def visit(which):
        record(VISIT,which&MASK)
        for i in range(min(320,count)):
            if get(q,ITEMS+i*STRIDE+300)==which&MASK:record(SUBMIT,i*STRIDE)
        flush();select(2)
    def change(value):dest[MODE]=value;events.append(('mode',value))
    params=dict(ecx=QUEUE);ret=None;real_view=False
    if a==0x4e5640:
        params=dict(ecx=PT,edx=xs&MASK,args=(CHOICE,tick,off),pop=0)
        if any(signed(get(env,root+0x90+4*i))==xs for i in range(entries)):
            fg,bg=0xff808080,0x40ffffff;tag.append('matched_list')
        elif signed(get(env,root))!=xs:fg,bg=0xff808060,0xff404040;tag.append('other')
        else:
            rem=tick%4 if tick>=0 else -((-tick)%4)
            if tick==0:fg,bg=0xffffff80,0xff000000;tag.append('first_tick')
            elif rem<2:fg,bg=0xff000000,0xffffff80;tag.append('dark')
            else:fg,bg=0xffffff80,0xffffffff;tag.append('bright')
            if off>0:
                tag.append('shift'+str(off))
                for k in [PT-DATA,PT-DATA+4]:put(out,k,fbits(single(get(env,k))+SHIFT[off]*0.5))
        put(dest,TOTAL+4,fg);put(dest,TOTAL+8,bg)
    elif a in (0x4e5750,0x4e6f00):
        kept=[]
        for i in range(min(count,320)):
            k=ITEMS+STRIDE*i;after=signed(get(q,k+304))-1
            put(dest,k+304,after)
            if after>=0:kept.append(bytes(dest[k:k+STRIDE]))
        dest[ITEMS:ITEMS+STRIDE*len(kept)]=b''.join(kept);put(dest,TOTAL,len(kept))
        tag.append('empty' if not kept else 'all_living' if len(kept)==min(count,320) else 'mixed')
        if a==0x4e6f00:
            params=dict(args=(QUEUE,),pop=0);ret=1;put(dest,0x197b4,get(q,0x197b4)+1)
            if get(dest,0x197b4)==0:tag.append('wrap')
    elif a==0x4e6c30:
        params['args']=(PT,TXT)
        if count<320:
            pos=ITEMS+STRIDE*count
            dest[pos:pos+length+1]=env[TXT-DATA:TXT-DATA+length+1]
            for k in (0,4,8):put(dest,pos+256+k,fbits(single(scale)*single(get(env,PT-DATA+k))))
            for target,origin in [(268,4),(272,12),(276,16),(280,52),(288,20),(292,32),(296,28),(300,36),(304,40),(308,44),(312,48)]:
                put(dest,pos+target,get(q,TOTAL+origin))
            put(dest,TOTAL,count+1);tag.append('append')
            if length in (0,255):tag.append('size'+str(length))
        else:tag.append('saturated')
    else:
        ret=1;real_view=True
        if a>=0x4e6d60:params=dict(args=(QUEUE,),pop=0)
        if a==0x401ae0:
            params=dict(args=(j%4,));select(j%4);ret=None
        elif a==VISIT:params['args']=(layer,);visit(layer)
        elif a in (0x4e6e90,0x4e5800):
            select(0);flush();change(2);visit(1);change(0);flush();select(2)
        elif a==0x4e6da0:select(2,True);visit(2);select(2)
        elif a==0x4e6ef0:visit(0)
        else:select(2);visit(4 if a==0x4e6d60 else 3)
    if count>320:tag.append('cap')
    if count==0:tag.append('zero')
    if count==320:tag.append('full')
    values=(env,screen,q,extra,scale)
    expected=pack(out,view,dest,post,ret,events)
    return values,expected,params,events,ret,real_view,tag,r.getrandbits(32)
def pack(env,g,q,n,ret,events):
    return bytes(env)+bytes(g)+bytes(q)+bytes(n)+(word(ret)if ret is not None else b'')+repr(events).encode()
def run(seed,n,big):
    plan,cpus=start();obs={};errors={};total=0
    for c in cpus.values():setup(c)
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h)
        expect=hashlib.sha256();seen={};stats=Counter();hashes={m:hashlib.sha256()for m in cpus}
        num=big if a in (0x4e5750,0x4e6f00,0x4e6c30)else n
        failures=0
        for j in range(num):
            (env,g,q,remote,scale),wanted,params,want,ret,view,paths,result=fixture(r,j,a)
            guard=r.randbytes(16);expect.update(wanted);total+=1
            stats.update(paths);stats.update(str(t[0])for t in want)
            for m,c in cpus.items():
                v=c.v;c.ev.clear();c.result=result;global_view=c.addr[SCREEN]
                allowed=[]
                if view:allowed=[(A+0xc0,20),(RING,8),(COUNT,4),(global_view+0x904,8),(QUEUE+MODE,1)]
                if a==0x4e5640:allowed=[(PT,8),(QUEUE+TOTAL+4,8)]
                if a in (0x4e5750,0x4e6f00):allowed=[(QUEUE+ITEMS,320*STRIDE+4),(QUEUE+0x197b4,4)]
                if a==0x4e6c30:allowed=[(QUEUE+ITEMS,320*STRIDE+4)]
                c.writable=allowed
                c.write(DATA,env);c.write(QUEUE-16,guard+q+guard)
                v.mem_write(c.addr[0x62eeb0],word(scale))
                v.mem_write(global_view,paint(g,0x904,get(g,0x904)+global_view))
                v.mem_write(COUNT,bytes(remote[:4]));v.mem_write(RING,bytes(remote[4:]))
                args=dict(params)
                if a==0x401ae0:args['ecx']=global_view
                value=c.call(a,**args,limit=200000,clobber=j)
                post=c.read(global_view,G);offset=get(post,0x904)-global_view
                check(offset in CAMERAS,'invalid view result')
                post=paint(post,0x904,offset)
                data=pack(c.read(DATA,ENV),post,c.read(QUEUE,END),c.read(COUNT,4)+c.read(RING,8),None if ret is None else value,c.ev)
                hashes[m].update(data)
                check(c.read(QUEUE-16,16)==guard==c.read(QUEUE+END,16),'queue boundary')
                check(get(c.read(c.addr[0x5d19bc],4))==A and get(c.read(c.addr[PENDING],4))==QUEUE and get(c.read(c.addr[0x62eeb0],4))==scale,'unexpected global mutation')
                if data!=wanted or c.bad:
                    failures+=1;at=mismatch(data,wanted)
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=at,outside=c.bad[:4],expected=want[:5],actual=c.ev[:5],near=None if at is None else [wanted[at:at+8].hex(),data[at:at+8].hex()],result=[ret,value]))
                    c.bad.clear()
        for m,c in cpus.items():
            def length(p):
                if m!='R':return c.img.procs[c.addr[p]][0][1]
                if p==0x46d433:return 0x46d48d-p
                if p in (PROJECT,SUBMIT):return 551 if p==PROJECT else 4699
                return plan['procedures'][hex(p)]['length']
            more=[(PORT+8*i,1)for i in SLOTS]if view else []
            if view:more+=[(p,length(p))for p in [VISIT,0x401ae0,PROJECT,SUBMIT,0x535a50,0x4ca360]if p!=a]
            if a==0x4e6f00:more.append((0x4e5750,length(0x4e5750)))
            if a==0x4e6c30:more.append((0x46d433,length(0x46d433)))
            if view:
                for t in (PROJECT,SUBMIT):
                    check(not any(c.addr[t]<p<c.addr[t]+length(t) for p,k in c.blocks),"unexpected renderer execution")
            seen[m]=c.seen(a,length(a),more)
        obs[h]=dict(cases=num,failures=failures,models=row['details'].get('models',[]),paths=stats,expected=expect.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values()),virtual_slots=sorted(SLOTS),monitored=['projection','submission']))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
