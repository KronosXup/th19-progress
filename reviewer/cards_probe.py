"""Paired real menu constructors with a prepopulated free list, full numeric catalog,
real object actions and caller-selected pose data. Never read or render names or art."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
import spawn_check as spawn
from collections import Counter
DIRECT_CARD,REF_CARD,PAIR,RING,ARRANGE,PAGE=ROOTS=(0x4dcbd0,0x4dcd90,0x4e09f0,0x4e0b20,0x4e0c60,0x4e0db0)
IMMEDIATE=0x4cb7a0;POSE=0x4c1c20;SIDE_WATCH=0x5d1a80;PAGE_WIDTH=0x62f4e8;CAT=0x5c5640
MENU=DATA+0x20000
WATCH=DATA+0x23000
REF=WATCH+0x200
COLUMNS=WATCH+0x1100
AT=WATCH+0x1200
RETURN=WATCH+0x1220
ENTRIES=DATA+0x28000
IDS=(13,25)
READY=0x87650005
NEW=[4,6,7,*range(9,51)]
CAPACITY=mark(51)
def f(n):return single(fbits(n))
def bits3(raw,o=0):return struct.unpack_from('<3I',raw,o)
def setup(c,plan,trace=True):
    spawn.setup(c)
    v=c.v
    v.mem_map(POOL+0x6000,((CAPACITY+4095)&~4095)-0x6000,UC_PROT_READ|UC_PROT_WRITE)
    c.regions[0]=(POOL,CAPACITY);h=c.addr[CAT];q=plan['anchors'][hex(CAT)]
    check([c.addr[k]-h for k in (CAT+4,CAT+0x4e0,CAT+41*32+4)]==[4,0x4e0,0x524],'incorrect catalog boundaries')
    numeric=b''.join(c.read(h+4+i*32,28)for i in range(41))
    check(q['stride']==32 and q['count']==41 and q['field_width']==28 and q['field_offset']==4 and sha(numeric)==q['field_sha256'],'different descriptors')
    c.catalog=tuple(struct.iter_unpack('<7i',numeric))
    c.regions.extend([(MENU,0x17d0),(WATCH,0x1400),(ENTRIES,0x58*84),
        (ORIGINALS+13*WIDTH,WIDTH),(ORIGINALS+25*WIDTH,WIDTH),(c.addr[PAGE_WIDTH],4),(c.addr[SIDE_WATCH],4)])
    for g in (PAGE_WIDTH,SIDE_WATCH):
        v.mem_protect(c.addr[g]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.positions=[];c.poses=[];c.signals=[];c.bounds=[];c.handles=[]
    def observe(vm,p,n,key):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        if key==CREATE:
            pt=get(c.read(sp+16,4))
            check(pt==AT or sp+36<=pt<=STACK-12,'bad source point')
            c.positions.append((pt==AT,*bits3(c.read(pt,12))))
        elif key==POSE:
            obj,idx=struct.unpack('<2I',c.read(sp+4,8));c.poses.append((cx,obj,idx));c.callsites.append(('pose',cx,obj,idx))
        elif key==IMMEDIATE:
            handle,sig=struct.unpack('<2I',c.read(sp+4,8));c.signals.append((handle,sig));c.callsites.append(('signal',handle,sig))
        elif key in (DIRECT_CARD,REF_CARD):
            check(cx==WATCH,'wrong menu bank')
            h,pt,code,ref=struct.unpack('<4I',c.read(sp+4,16))
            if key==REF_CARD:ref=get(c.read(ref+0x4c,4))
            if ref<DATA:
                check(0<=(ref-c.addr[CAT])//32<41 and (ref-c.addr[CAT])%32==0,'foreign record')
                ref=ref-c.addr[CAT]
            else:ref=ref-WATCH
            c.handles.append((key,code,ref,h==RETURN))
    for key in (CREATE,POSE,IMMEDIATE,DIRECT_CARD,REF_CARD):
        p=c.addr[key];v.hook_add(UC_HOOK_CODE,observe,key,begin=p,end=p)
    if trace:
        for key in ROOTS:
            p=c.addr[key];n=plan['procedures'][hex(key)]['length']if c.mode=='R'else c.img.procs[p][0][1]
            def record(vm,pos,size,addr):
                if c.current==addr:c.blocks.add((pos,size))
            v.hook_add(UC_HOOK_BLOCK,record,key,begin=p,end=p+n-1)
def fixture(seed,j,a):
    data,glob,_,_,info=seed_state(seed,j,CREATE);x=list(data);r=keyed(seed,'menu-'+str(j)+'-'+hex(a))
    ob=bytearray(x[0]);table=bytearray(x[1]);bank=bytearray(x[3])
    sample=ob[mark(4):mark(5)];ob.extend(sample*(51-N))
    for i in range(51):
        q=mark(i);put(ob,q+0x540,0);put(ob,q+0x604,0);put(ob,q+0x5f8,0)
    put(table,4,ptr(NEW[0])+0x634);put(table,16,ptr(NEW[-1])+0x634)
    for k,i in enumerate(NEW):
        off=mark(i);ob[off+0x644]=0;put(ob,off+0x648,i)
        struct.pack_into('<4I',ob,off+0x634,ptr(i),ptr(NEW[k+1])+0x634 if k+1<len(NEW)else 0,
             ptr(NEW[k-1])+0x634 if k else FREES,FREES)
    ob[mark(8)+0x644]=0;put(ob,mark(5)+0x2c,-1)
    # An integer-only program yields a visible change without a graphics backend.
    code=Script();code.emit(100,0,1,10000,301+j);code.emit(102,1,1,10000,7);code.emit(3,10)
    tape=code.finish();bank[CODE-ORIGIN:CODE-ORIGIN+len(tape)]=tape
    put(bank,0x20c,0 if j%13==0 else 84);put(bank,0x220,ENTRIES)
    source=bank[ORIGINALS-ORIGIN+info['chosen']*WIDTH:ORIGINALS-ORIGIN+(info['chosen']+1)*WIDTH]
    originals=[]
    for item in IDS:
        t=bytearray(source);put(t,0x28,item);put(bank,SCRIPTS-ORIGIN+4*item,CODE);originals.append(bytes(t))
    menus=bytearray(r.randbytes(0x17d0));aux=bytearray(r.randbytes(0x1400));entries=bytearray(r.randbytes(0x58*84))
    for i in range(84):
        p=i*0x58
        for off in [0x1c,0x20,0x38,0x3c,0x40,0x44,0x48,0x4c,0x50,0x54]:
            put(entries,p+off,fbits(r.uniform(.25,25.)))
    put(aux,0x14,ORIGIN)
    xyz=tuple(f(r.uniform(-200,180))for _ in range(3));struct.pack_into('<3f',aux,AT-WATCH,*xyz)
    extra=tuple(f(r.uniform(-80,80))for _ in range(3));struct.pack_into('<3f',menus,0x2ac,*extra)
    n=[0,1,2,3,5,8][j%6];put(menus,0x3a4,n)
    cursor=j%5-1;selected=[0,1,3,17,18,19,8][(j//2)%7];mode=(4,5,6,5,6,7)[j%6]
    selected_row=[0,38,1,37,18,j%39][(j//6)%6]
    put(menus,0x1c0,cursor);put(menus,0x3a8,selected);put(menus,0x17b8,mode)
    for i in range(39):put(menus,0x3b0+i*4,r.choice([0,READY,READY^65536,0x23ffff]))
    for i in range(8):
        p=REF+0x60*i;item=WATCH+0x900+i*32
        put(aux,p-WATCH+0x4c,item);put(aux,item-WATCH+20,r.randrange(1,83));put(menus,0xfb8+4*i,p)
    width=f(r.choice([1.,32.,100.,320.,740.]));spacing=f(r.choice([0.,4.,22.,28.,70.]))
    size=[1,2,3,5,7][j%5];items=[-1,0,1,9,14,22][j//5%6]
    if a==PAGE:
        cursor=[0,1,5,14,17,20][j//30%6]
        put(menus,0x1c0,cursor);put(menus,0x304,items)
        for i in range(max(items,0)):put(menus,0xbb0+4*i,r.choice([READY,0,0x30008]))
    signal=j//6%2;option=[0,1,17,18,19,20,-1][j//6%7]
    script=IDS[j%2];params=dict(ecx=MENU,clobber=j,limit=3000000)
    if a in (DIRECT_CARD,REF_CARD):
        params.update(ecx=WATCH,args=(RETURN,AT,script,WATCH+0x900 if a==DIRECT_CARD else REF))
    if a==PAIR:params.update(args=(option,AT))
    if a==RING:params.update(args=(AT,selected_row))
    if a==ARRANGE:params.update(args=(AT,signal),fp=(0,0,fbits(width),fbits(spacing)))
    x[0]=bytes(ob);x[1]=bytes(table);x[3]=bytes(bank)
    x.extend([bytes(menus),bytes(aux),bytes(entries),*originals,word(size),word(WATCH)])
    return tuple(x),glob,params
def modeled(case,a):
    initial,_,params=case;b=bytearray(initial[9]);aux=initial[10];stats=Counter();calls=[];poses=[];positions=[];args=params.get('args',())
    v=struct.unpack_from('<3f',aux,AT-WATCH);serial=get(initial[2]);used=[]
    def make(id,frame,pos,local):
        nonlocal serial
        serial=(serial+1)&65535 or 1
        k=NEW[len(used)];h=(serial<<16)|k;used.append((h,id))
        positions.append((not local,*[fbits(i)for i in pos]));poses.append((ORIGIN,ptr(k),frame))
        return h
    def create_pair(option):
        if get(b,0x3a8)==19:
            b[0x3b0:0x44c]=bytes(39*4);stats['clear']+=1;return
        if get(b,0x17b8)!=5:stats['skip']+=1;return
        selected=signed(get(b,0x1c0));stats['pair']+=1
        for i in range(2):
            id=signed(option)*2+i+1
            frame=5+id*2 if 0<=id<39 else 3
            h=make(25,frame,v,True);put(b,0x3b0+i*4,h)
            if abs(i-selected)<=1:calls.append((h,20+i-selected))
    ret=0
    if a in (DIRECT_CARD,REF_CARD):
        ret=RETURN;make(args[2],get(aux,0x914),v,False);stats['individual']+=1
    elif a==PAIR:create_pair(args[0])
    elif a==RING:
        if get(b,0x17b8)!=6:
            stats['chain']+=1;create_pair(get(b,0x3a8))
        else:
            k=args[1];stats['ring']+=1
            for i in range(39):
                h=make(25,5+2*i,v,True);put(b,0x3b0+4*i,h)
                if i==k:calls.append((h,20))
                elif i==(k-1)%39:calls.append((h,19))
                elif i==(k+1)%39:calls.append((h,21))
    elif a==ARRANGE:
        n=get(b,0x3a4);cap,step=map(single,params['fp'][2:]);span=f((n-1)*step)
        if cap<span:span=cap;step=f(span/(n-1));stats['narrow']+=1
        x,y,z=[f(u+w)for u,w in zip(v,struct.unpack_from('<3f',b,0x2ac))]
        x=f(x-f(span/2))
        for i in range(n):
            h=make(13,get(aux,0x914+32*i),(x,y,z),True);put(b,0x3b0+4*i,h)
            if args[1]:calls.append((h,7))
            x=f(x+step)
        stats['n_'+str(n)]+=1
    elif a==PAGE:
        size=get(initial[-2]);n=signed(get(b,0x304));p=signed(get(b,0x1c0))//size-1
        if p<0:p=0
        else:p=min(p,int(n/size)-2)
        put(b,0x2fc,p);put(b,0x300,p)
        for i in range(n):
            if i//size<p:calls.append((get(b,0xbb0+4*i),16))
        for j in range(p):
            for i in range(n):
                h=get(b,0xbb0+4*i);calls.append((h,9))
                if i//size==0:calls.append((h,11))
                elif i//size==p+2:calls.append((h,12))
        stats['positive'if p>0 else 'zero'if not p else 'negative']+=1
    stats['created']+=len(used);stats['signals']+=len(calls)
    return bytes(b),used,positions,poses,calls,ret,stats
def invoke(c,case,a):
    buf,glob,params=case
    start_frame(c,buf,glob);c.current=a
    c.positions.clear();c.poses.clear();c.signals.clear();c.handles.clear()
    v=c.call(a,**params)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'memory or lock boundary '+str(c.bad[:2]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unbalanced locks')
    out=tuple(c.read(p,n)for p,n in c.regions)
    trace=[];index=0
    for event in c.callsites:
        if event[0]=='create':
            # Normalize only a proven stack-local point, checked by value, keeping its provenance and use order.
            trace.append((*event[:3],c.positions[index],*event[4:]));index+=1
        else:trace.append(event)
    return out,(trace,c.handles[:]),v
def test(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c,plan)
    for a in ROOTS:
        h=hex(a);count=n if a in (DIRECT_CARD,REF_CARD) else max(1,n//4)if a==RING else max(1,n//2)
        hashes={m:hashlib.sha256()for m in cpus};bad=0;stats=Counter()
        for j in range(count):
            case=fixture(seed,j,a)
            menu,used,positions,poses,signals,ret,paths=modeled(case,a);stats.update(paths)
            for m,c in cpus.items():
                try:out,observed,result=invoke(c,case,a)
                except Exception as exc:raise ValueError((h,j,m,str(exc),c.callsites[-4:]))from exc
                data=b''.join(out)+repr((observed,result)).encode()
                if m=='R':expected=data
                faults={}
                for label,u,v in [('positions',positions,c.positions),('poses',poses,c.poses),('codes',signals,c.signals)]:
                    if u!=v:faults[label]=[len(u),len(v),next(([x,y]for x,y in zip(u,v)if x!=y),None)]
                if menu!=out[9]:faults['menu']=mismatch(menu,out[9])
                if ret!=result:faults['ret']=[ret,result]
                if ret and get(out[10],RETURN-WATCH)!=used[0][0]:faults['issued']=[used[0][0],get(out[10],RETURN-WATCH)]
                if data!=expected or faults:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,offset=mismatch(expected,data),faults=faults))
                hashes[m].update(data)
        visits={}
        for m,c in cpus.items():
            loc=c.addr[a];length=plan['procedures'][h]['length']if m=='R'else c.img.procs[loc][0][1]
            visits[m]=c.seen(a,length)
        records={m:d.hexdigest()for m,d in hashes.items()}
        obs[h]=dict(cases=count,failures=bad,expected=records['R'],hashes=records,models=plan['procedures'][h]['details']['models'],paths=stats,
            blocks=visits,same_observed_blocks=visits['R']==visits['A']==visits['B'])
    return dict(summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
