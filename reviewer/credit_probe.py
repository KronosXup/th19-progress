"""Bit-level check of parameter switches and their actual RNG, angle, registry and reward interactions.
Only named system calls on the original side use service callbacks. Observer hooks never supply game returns."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
import math
RNG1=0x5c6620
RNG4=0x5c6638
NEXT=0x402540
LOCK=0x62aef8
ISSUE=0x521d60
NOTE=0x625440
QUEUE=0x4bb8d0
VIEW=0x62c2b8
ANM=0x5d19bc
SCENE=0x5d1a50
PROFILE=0x5d1ac8
OS_BOUNDARY=0x3500000
BASE=DATA+128
MGR=DATA+0x5000
TABLE=MGR+0x64c0780
BANK=DATA+0x4100
ENTRY=DATA+0x4400
CUR=DATA+0x5900
PROFILE_DATA=DATA+0x5e00
LIST=DATA+0x2200
VEC=DATA+0x3800
PLAYER=DATA+0x7800
BAG=DATA+0x38000
SIDE=DATA+0x6400
COUNTER=DATA+0x6800
FUTURE=DATA+0x21000
OS_NAMES=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
INTS={0:0x460,1:0x464,2:0x468,3:0x46c,8:0x48c,9:0x490,29:0x49c}
VALS={4:0x470,5:0x474,6:0x478,7:0x47c,13:0x30,14:0x34,15:0x38,23:0x3c,24:0x40,25:0x44,27:0x494,28:0x498,33:0x480,34:0x484,35:0x488}
RANDOM_MODES={'integer_operand','float_operand','credit','weighted_choice','reward_step'}
PI=single(0x40490fdb)
def rnd(v):return single(fbits(v))
def wrap(v):
    tau=rnd(2*PI)
    for i in range(34):
        if v>PI:v=rnd(v-tau)
        elif v< -PI:v=rnd(v+tau)
        else:break
    return v
def cpu_setup(c,plan):
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(0x24,word(41))
    c.v.mem_map(TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map((BAG+0xff8ac)&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.ops=[];c.os=Counter();c.held=False
    for v,n in [(LOCK,48),(RNG1,24),(RNG4,24),(ANM,4),(VIEW,72),(SCENE,4),(PROFILE,4),(NOTE,0x22f4)]:
        remote=c.addr[v]
        start=remote&~4095
        end=(remote+n+4095)&~4095
        check(start>=c.img.code_end,'global overlaps code')
        c.v.mem_protect(start,end-start,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[LOCK],LOCK_INIT)
    for a,p in [(ANM,MGR),(PROFILE,PROFILE_DATA),(SCENE,CUR)]:
        c.v.mem_write(c.addr[a],word(p))
    c.v.mem_write(CUR+0x314,word(LIST))
    c.v.mem_write(TABLE,b''.join(word(BANK+4*i)for i in range(256)))
    c.v.mem_write(PLAYER+0x14c44,word(SIDE))
    c.v.mem_write(SIDE+12,word(BAG));c.v.mem_write(SIDE+40,word(FUTURE)+word(COUNTER))
    lifetime=c.addr[0x5c4e0a]
    vector=b''.join(c.read(lifetime+i*20,2) for i in range(90))
    check(sha(vector)==plan['anchors']['0x5c4e0a']['field_sha256'],'notice limits')
    check(struct.unpack_from('<h',vector,84)[0]==100,'notice lifetime')
    def invoke(v,p,n,k):
        sp=v.reg_read(SP)
        if k==NEXT:
            q=v.reg_read(CX);a={c.addr[RNG4]:4,c.addr[RNG1]:1}
            check(q in a,'wrong stream pointer')
            c.ops.append(('next',a[q],get(c.read(q+4,4))))
        elif k==ISSUE:
            check(v.reg_read(CX)==BAG,'wrong reward pool')
            c.ops.append(('issue',*struct.unpack('<8I',c.read(sp+4,32))))
        elif k==QUEUE:
            check(v.reg_read(CX)==c.addr[NOTE],'wrong notice queue')
            c.ops.append(('notice',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k in (0x46230c,0x46231d):
            check(get(c.read(sp+4,4))==c.addr[LOCK],'different lock object')
            c.ops.append(('enter' if k==0x46230c else 'leave',))
        else:raise AssertionError('unexpected hook')
    for a in (NEXT,ISSUE,QUEUE,0x46230c,0x46231d):
        q=c.addr[a];c.v.hook_add(UC_HOOK_CODE,invoke,a,begin=q,end=q)
    if c.mode=='R':
        c.v.mem_map(OS_BOUNDARY,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os_call(v,p,n,name):
            sp=v.reg_read(SP);ret=get(c.read(sp,4));pop=0
            if name==OS_NAMES[0]:value=41
            else:
                check(get(c.read(sp+4,4))==LOCK+8,'unrelated OS lock')
                if name==OS_NAMES[1]:check(not c.held,'nested acquire');c.held=True
                elif name==OS_NAMES[2]:check(c.held,'unbalanced release');c.held=False
                else:raise ValueError(name)
                pop=4;value=0
            c.os[name]+=1
            v.reg_write(AX,value);v.reg_write(SP,sp+4+pop);v.reg_write(IP,ret)
        for j,name in enumerate(OS_NAMES):
            iat=[p for p,v in c.img.imports.items()if v==('kernel32.dll',name)]
            check(len(iat)==1,'unknown OS import')
            target=OS_BOUNDARY+0x10*j
            c.v.mem_write(iat[0],word(target))
            c.v.hook_add(UC_HOOK_CODE,os_call,name,begin=target,end=target)
def int32(b,offset):return signed(get(b,offset))
def args_for(k,j,r):
    ops=[];regions={};call={};eax=xmm=None
    def add(p,buf):
        initial=bytes(buf)
        final=bytearray(buf)
        regions[p]=(initial,final)
        return final
    streams={}
    for a in (RNG4,RNG1):
        seed=r.choice([1,2147483646,1234,0,0xffffffff,r.getrandbits(32)])
        modulus=r.choice([3,7,256,65535,0xffff00,2147483647,0xffffffff])
        streams[a]=add(('va',a),struct.pack('<6I',r.getrandbits(32),seed,r.getrandbits(32),r.getrandbits(32),modulus,r.getrandbits(32)))
    def draw(addr):
        x=streams[addr];seed=get(x,4)
        ops.extend([('next',4 if addr==RNG4 else 1,seed),('enter',),('leave',)])
        seed=seed*48271%2147483647
        put(x,4,seed);put(x,20,seed)
        return seed%get(x,16)
    def scaled(which,amplitude,symmetric):
        u=rnd(draw(which));size=rnd(get(streams[which],16))
        if symmetric:value=rnd(rnd(u/rnd(rnd(size/2)-1))-1)
        else:value=rnd(u/rnd(size-1))
        return rnd(value*amplitude)
    def float_at(buf,i):return single(get(buf,i))
    def vec():return [rnd(r.uniform(-800,800))for _ in range(3)]
    def normalize(y,at):
        y[at+0x628:at+0x634]=y[at+0x3c:at+0x48]
        up=get(y,at+0x564)
        if up and not get(y,at+0x4bc)&0x100:
            inherited=normalize(y,up-BASE)
            for i in (0,4,8):
                value=float_at(y,at+0x3c+i)
                put(y,at+0x628+i,fbits(rnd(value+float_at(y,inherited+i))))
                put(y,at+0x3c+i,fbits(wrap(value)))
        return at+0x628
    if k in ('reward_step','credit'):
        xyz=vec();add(VEC,struct.pack('<3f',*xyz))
        if k=='credit':
            counter=r.choice([0,1,-2,-1,99999998,99999999,100000000])
            b=add(COUNTER+128,word(counter))
            put(b,0,min(max(counter+1,0),99999999))
            rgba=r.getrandbits(32)
            q=bytearray(r.randbytes(0x9038))
            place=[0,1,2,23,255,1023,1024][j%7]
            for i in range(min(1024,place+1)):put(q,0x1038+32*i,2 if i<place else -1)
            y=add(FUTURE,q);typ=draw(RNG1)%8
            if place!=1024:
                base=0x1038+32*place
                put(y,base,4);put(y,base+8,0);put(y,base+12,typ)
                y[base+16:base+32]=struct.pack('<3fI',*xyz,rgba|0xff000000)
                # This address is part of the result. Compare it byte-for-byte at identical incoming ESP.
                # Never dereference it in the caller.
                put(y,base+4,0)
                call['source_field']=base+4
            call.update(ecx=PLAYER,args=(VEC,rgba))
        else:call.update(ecx=BAG,args=(VEC,))
        x=bytearray(r.randbytes(0x64))
        put(x,0,0)
        req=r.randrange(25000);rate=r.choice([0,1,5,25,45,99,100,101,300,r.randrange(20,900)])
        progress=r.choice([-1,0,1,98,99,100,r.randrange(390)])
        put(x,0x2c,req);put(x,0x3c,rate);put(x,0x40,progress)
        p=add(BAG+0xff8ac,x);progress+=rate
        while progress>=100:
            theta=rnd(rnd(scaled(RNG1,rnd(rnd(PI/180)*10),True))-rnd(PI/2))
            ops.append(('issue',9,VEC,MASK,fbits(theta),fbits(2),0,0,MASK))
            req+=1;progress-=100
        put(p,0x2c,req);put(p,0x40,progress)
        if k=='credit':
            note=bytearray(r.randbytes(0x22f4));put(note,28,-1)
            y=add(('va',NOTE),note)
            offset=int(rnd(rnd(xyz[0]*1000)/192))
            put(y,28,42);put(y,32,1);put(y,36,offset);put(y,0x1a84+42*24+4,100)
            ops.append(('notice',42,offset&MASK))
    elif k=='weighted_choice':
        raw=r.choice([-2147483648,-1,0,1,18,19,20,27,2147483647])
        select=min(19,max(0,raw));kind=r.randrange(8)
        y=add(PROFILE_DATA+12,word(raw));put(y,0,select)
        n=r.choice([1,2,4,13,127,255,256]);tab=bytearray(r.randbytes(0x58+n*8));put(tab,0,n)
        ids=[]
        for i in range(n):
            chart=select if j%2 else 19
            item=(r.randrange(1,256) if i==0 else r.randrange(256),chart if not i or r.randrange(2)else r.randrange(20),r.randrange(256),kind if not i or r.randrange(2)else r.randrange(10))
            tab[0x58+8*i:0x5c+8*i]=bytes(item)
            ids.append(item)
        add(LIST,tab);call.update(ecx=r.getrandbits(32),args=(kind,))
        weights=[w if id==select and typ==kind else 0 for w,id,_,typ in ids]
        if not sum(weights):weights=[w if id==19 and typ==kind else 0 for w,id,_,typ in ids]
        roll=draw(RNG1)%sum(weights)
        for i,w in enumerate(weights):
            if roll<w:eax=i;break
            roll-=w
    else:
        count=1+j%4 if k in ('rotation','float_operand')else 1
        x=bytearray(r.randbytes(0x634*count+32))
        for t in range(count):
            base=t*0x634;up=BASE+base+0x634 if t+1<count else 0
            put(x,base+0x564,up)
            put(x,base+0x4bc,(get(x,base+0x4bc)&~256)|(256 if j//4%7==t else 0))
            for o in VALS.values():put(x,base+o,fbits(r.uniform(-500,500)))
        put(x,0x49c,r.choice([0,1,2,7,127,256,0x7fffffff,0xffffffff]))
        call.update(ecx=BASE)
        if k in ('manager_bank','owner_bank'):
            index=j%256
            if k=='manager_bank':call.update(ecx=MGR,args=(index,))
            else:put(x,0x1c,index)
            eax=BANK+index*4
        y=add(BASE,x)
        if k=='read_angle':xmm=get(x,0x44)
        elif k=='add_angle':
            angle=r.choice([PI,-PI,0.,-0.,rnd(PI*69),rnd(-PI*70),rnd(r.uniform(-1e3,1e3))])
            shift=r.choice([0.,rnd(-angle),rnd(r.uniform(-10,10)),rnd(2**-22)])
            call.update(fp=(fbits(angle),fbits(shift)))
            xmm=fbits(wrap(rnd(angle+shift)))
        elif k=='rotation':eax=BASE+normalize(y,0)
        elif k=='layer':
            id=j%100-25 if j%2 else r.choice([-2147483648,2147483647,r.randrange(-15,90)])
            call['args']=(id,);put(y,0x18,id)
            y[0x4cd]=1 if 3<=id<=19 else 2 if 20<=id<=23 else 0
            if (20<=id<=36 or 43<=id<=51)and not get(x,0x4bc)&0x80000:y[0x4ce]=1
        elif k in ('integer_target','float_target','integer_operand','float_operand'):
            id=j%43-3
            if id in (37,38,39):id=r.randrange(-15000,20000)
            code=10000+id
            z=rnd(code+r.choice([0,.125,.5,.999]))
            if k.endswith('target'):
                integral=k=='integer_target';wordval=code if integral else fbits(z)
                bit=0 if integral else r.choice([0,1,2,8,15,16,31,r.randrange(16)])
                mask=r.choice([0,1,2,0xffff,r.getrandbits(16)])
                p=VEC+8;add(VEC,r.randbytes(8)+word(wordval)+r.randbytes(8))
                call['args']=(p,mask,bit)
                variables=INTS if integral else VALS;choice=code-10000 if integral else int(z)-10000
                eax=(BASE+variables[choice])if mask&(1<<bit) and choice in variables else p
            elif k=='integer_operand':
                call['args']=(code,);eax=code&MASK
                if id in INTS:eax=get(x,INTS[id])
                elif id in VALS and (id<=7 or id>=27):eax=int(float_at(x,VALS[id]))&MASK
                elif id==22:
                    mod=get(x,0x49c);eax=draw(RNG4)%mod if mod else 0
            else:
                call['fp']=(r.getrandbits(32),fbits(z))
                view=bytearray(r.randbytes(72))
                for off in (0,36,60):view[off:off+12]=struct.pack('<3f',*vec())
                add(('va',VIEW),view)
                sel=int(z)-10000
                if sel in INTS:value=float(int32(x,INTS[sel]))
                elif sel in VALS:value=float_at(x,VALS[sel])
                elif sel in (10,11,12,30,31,32):
                    value=scaled(RNG1 if sel>=30 else RNG4,float_at(x,0x498 if sel in (10,30)else 0x494),sel not in (11,31))
                elif 16<=sel<=18:
                    p=4*(sel-16);value=rnd(float_at(view,p)+float_at(view,p+60))
                elif 19<=sel<=21:value=float_at(view,36+(sel-19)*4)
                elif sel==22:value=rnd(draw(RNG4))
                elif sel==26:value=float_at(y,normalize(y,0)+8)
                else:value=z
                xmm=fbits(value)
        elif k=='pose':
            index=j%6;n=6 if j%4 else 0
            tab=bytearray(r.randbytes(6*88))
            rec=88*index
            for pos in (28,32,72,76,80,84):put(tab,rec+pos,fbits(r.uniform(.25,1000.)))
            b=bytearray(r.randbytes(0x240));put(b,0x20c,n);put(b,0x220,ENTRY)
            add(BANK,b);add(ENTRY,tab)
            call.update(ecx=BANK,args=(BASE,index))
            eax=0 if n else MASK
            if n:
                put(y,0x24,index)
                for offset,slot in enumerate([56,60,64,60,56,68,64,68]):put(y,0x3ac+4*offset,get(tab,rec+slot))
                identity=struct.pack('<16f',*[float(j%5==0)for j in range(16)])
                y[0x3d4:0x454]=identity*2
                for off,delta,source,scale in [(76,0,32,80),(72,4,28,84)]:
                    w=float_at(tab,rec+off);put(y,0x74+delta,fbits(w))
                    put(y,0x3d4+5*delta,fbits(w/256))
                    put(y,0x414+5*delta,fbits(rnd(w/float_at(tab,rec+source))*float_at(tab,rec+scale)))
                y[0x5b4:0x5f4]=y[0x3d4:0x414]
    return call,regions,ops,eax,xmm
def addresses(c,token):
    if isinstance(token,tuple):return c.addr[token[1]]
    return token
def coverage(c,plan,a):
    def size(t):
        if c.mode=='R':
            if hex(t)in plan['procedures']:return plan['procedures'][hex(t)]['length']
            edge=plan['anchors'][hex(t)]
            return edge['body'] if 'body'in edge else {0x46230c:17,0x46231d:30,ISSUE:1018}[t]
        return c.img.procs[c.addr[t]][0][1]
    allowed=[]
    for h,row in plan['anchors'].items():
        if row.get('scope') or int(h,16) in (0x46230c,0x46231d,ISSUE):allowed.append((int(h,16),size(int(h,16))))
    for t in (0x404ae0,0x521c60):
        if a!=t:allowed.append((t,size(t)))
    if c.mode=='R':
        for p,n in ((0x46233b,300),(0x462f2d,9),(OS_BOUNDARY,0x2000)):
            c.addr[p]=p;allowed.append((p,n))
    elif a==0x549fb0:
        # This unresolved candidate uses a compiler-generated stack check. Execute and account for it.
        guard=c.img.symbols['@__security_check_cookie@4']
        check(c.img.units['@__security_check_cookie@4']=='services.obj','unexpected guard')
        c.addr[guard]=guard;allowed.append((guard,c.img.procs[guard][0][1]))
    return c.seen(a,size(a),allowed)
def exercise(seed,count,select=None):
    plan,cpus=start()
    for c in cpus.values():cpu_setup(c,plan)
    report={};problems={};total=0;counts=Counter()
    for h,row in plan['procedures'].items():
        if select and h not in select:continue
        a=int(h,16);k=row['details']['kind'];r=keyed(seed,h)
        calls=Counter();values=hashlib.sha256();observed={m:hashlib.sha256()for m in cpus}
        bad=0;stack_lifetime=Counter();bytes_by_region=Counter();distinct=Counter()
        for j in range(count):
            args,mem,order,eax,xmm=args_for(k,j,r)
            field=args.pop('source_field',None)
            for q in order:
                calls['RNG'+str(q[1]) if q[0]=='next'else q[0]]+=1
            for m,c in cpus.items():
                for token,(initial,desired)in mem.items():c.v.mem_write(addresses(c,token),initial)
                c.ops.clear()
                try:out=c.call(a,clobber=j,limit=80000,**args)
                except Exception as e:raise RuntimeError(f'{h}: {j}, {m}, {str(e)}, calls {c.ops[:4]}')from e
                if field is not None:
                    sp=STACK-256-4*(c.calls%27);expected_ptr=((sp-4)&~15)-16
                    put(mem[FUTURE][1],field,expected_ptr)
                    stack_lifetime[(m,((sp-4)&~15)-get(c.read(FUTURE+field,4)))]+=1
                delta={}
                fp=c.v.reg_read(X0)&MASK
                if eax is not None and out!=eax:delta['eax']=[hex(eax),hex(out)]
                if xmm is not None and fp!=xmm:delta['xmm0']=[hex(xmm),hex(fp)]
                if c.ops!=order:delta['calls']=[order[:20],c.ops[:20]]
                if c.held or c.read(c.addr[LOCK],48)!=LOCK_INIT:delta['lock']='not released'
                def update(d,q,r):
                    d.update(repr(q).encode());d.update(r)
                for token,(initial,expected)in mem.items():
                    actual=c.read(addresses(c,token),len(expected))
                    if m=='R':update(values,token,expected)
                    update(observed[m],token,actual)
                    if actual!=expected:
                        offsets=[ii for ii,(w,z)in enumerate(zip(expected,actual)) if w!=z]
                        at=offsets[0]
                        for pos in offsets:
                            field_key='captured_stack_address' if token==FUTURE and field is not None and field<=pos<field+4 else 'other'
                            bytes_by_region[(m,field_key)]+=1
                        distinct[str(token)]+=1
                        delta[str(token)]=dict(offset=at,expected=expected[at:at+8].hex(),got=actual[at:at+8].hex())
                if m=='R':values.update(repr((eax,xmm,order)).encode())
                observed[m].update(repr((out if eax is not None else None,fp if xmm is not None else None,c.ops)).encode())
                if delta:
                    bad+=1
                    problems.setdefault(h,{}).setdefault(m,dict(index=j,first=delta))
            total+=1
        seen={m:coverage(c,plan,a)for m,c in cpus.items()}
        consistent=all(seen[m]['blocks']==seen['R']['blocks']for m in 'AB')
        hashes={m:u.hexdigest()for m,u in observed.items()}
        check(bool(bad)==any(t!=values.hexdigest()for t in hashes.values()),'digest checks')
        for q,num in calls.items():counts[q]+=num
        report[h]=dict(cases=count,failures=bad,models=row['details'].get('models',[]),restrictions=row['details'].get('domain'),same_observed_blocks=consistent,
          image_blocks=seen,sequence=calls,expected_hash=values.hexdigest(),hashes=hashes,changed_regions=dict(distinct),differing_bytes={m:{field:x for (mode,field),x in bytes_by_region.items() if mode==m}for m in cpus},stack_reference_offsets={m:{str(s):z for (v,s),z in stack_lifetime.items()if v==m} for m in cpus} if stack_lifetime else {})
    num=counts['RNG1']+counts['RNG4']
    check(not cpus['A'].os and not cpus['B'].os and all(cpus['R'].os[h]==num for h in OS_NAMES),'OS call counts')
    return dict(summary=dict(roots=len(report),cases=total,invocations=3*total,failed_roots=len(problems),failures=sum(d['failures']for d in report.values()),operations=counts,os=cpus['R'].os),
        observations=report,differences=problems)
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]),sys.argv[3:])))
