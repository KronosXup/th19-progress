"""Six quad adapters, aligned preparation, submission and real six-vertex allocation.

Run the R image and each new image independently. Three unimplemented preparation methods
are explicit boundary models. All aligned preparation, screen composition, submission,
render-state handling and queue allocation execute in the individual images.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
import materials_probe as M
from collections import Counter
MATRIX,CHECKED,LEFT,RIGHT,PLAIN,SNAP=0x4c7410,0x4c81e0,0x4c8700,0x4c8740,0x4c8cb0,0x4c8cf0
PREM,PREC,PREA,PREB,QUEUE,SUBMIT=0x4c7460,0x4c8210,0x4c8780,0x4c8d30,0x4c92d0,0x4c9380
ROOTS=(MATRIX,CHECKED,LEFT,RIGHT,PLAIN,SNAP,PREB,QUEUE)
PREPS={MATRIX:PREM,CHECKED:PREC,LEFT:PREA,RIGHT:PREA,PLAIN:PREB,SNAP:PREB}
Q,SELECTED,SCALE,VIEWS=0x5c5510,0x62c444,0x62eeb0,0x62ce48
VIEW=DATA+0x3800;RELATED=DATA+0x4100;PARENT=DATA+0x4800
COLOR=M.COLORED+12;RING=M.RING;BUF=M.BUFFER;A=M.ANM;ITEM=M.ITEM
EXTRA=[(Q,112),(SELECTED,4),(VIEW,0x18c),(SCALE,4),(VIEWS,16),(COLOR,8),
    (RELATED,0x634),(PARENT,0x634),(BUF,0x800),(RING-224,224)]
def initial_quad():
    return (bytes(16)+word(MASK)+bytes(8))*4
def scene(verts):
    a=bytearray(verts)
    for i in range(4):
        put(a,28*i+12,fbits(1.))
        put(a,28*i+20,fbits(i&1));put(a,28*i+24,fbits(i>>1))
    return bytes(a)
def translated(c,p):
    return c.addr[p]if p in (Q,SELECTED,SCALE,VIEWS)else p
def setup(c,plan):
    v=c.v;v.hook_del(c.hook);M.setup(c)
    v.mem_map((RING&~4095)-4096,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.q=c.addr[Q];c.trace=[];c.steps={};c.size={};c.info={}
    c.ext=[(translated(c,p),n)for p,n in EXTRA]
    for p,n in c.ext[:5]:
        if DATA<=p and p+n<=DATA+LIMIT:continue
        check(p>=c.img.code_end,'mapped data boundary')
        v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    check(c.read(c.q,112)==initial_quad(),'stored vertex data')
    for i in range(4):
        for k in (0,12):check(c.addr[Q+28*i+k]==c.q+28*i+k,'vertex field offset')
    if c.mode=='R':
        # Verify actual initialization instructions without using the resulting bytes on another CPU.
        c.allowed=[(c.q,112)]
        v.reg_write(CX,0);v.emu_start(0x4d1256,0x4d12be,count=40)
        order=[12+28*i for i in (3,2,1,0)]+[28*i+n for i in range(4)for n in (20,24)]
        check(v.reg_read(IP)==0x4d12be and not c.bad and c.read(Q,112)==scene(initial_quad()) and
               c.writes==[(Q+o,4,get(scene(initial_quad()),o))for o in order],'scene initialization')
    def visit(v,p,n,h):
        base=c.addr[h];check(base<=p and p+n<=base+c.size[h],'root extent')
        c.steps[h].add((p-base,n))
    for h in ROOTS:
        p=c.addr[h];c.size[h]=plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[p][0][1]
        c.steps[h]=set();v.hook_add(UC_HOOK_BLOCK,visit,h,begin=p,end=p+c.size[h]-1)
    def monitor(v,pc,n,h):
        sp=v.reg_read(SP);obj=v.reg_read(CX)
        def args(count):return struct.unpack('<'+'I'*count,c.read(sp+4,4*count))
        def boundary(pop,value):
            target=get(c.read(sp,4));check(c.img.code(target),'model outside real caller')
            v.reg_write(AX,value);v.reg_write(CX,MASK-19);v.reg_write(DX,MASK-57)
            v.reg_write(SP,sp+4+4*pop);v.reg_write(IP,target)
        if h in (PREA,PREB):
            item,*ptr=args(5)
            check(obj==A and item==ITEM and ptr==[c.q+i*28 for i in range(4)],'preparation arguments')
            c.trace.append((h,item,tuple(p-c.q for p in ptr)))
            if h==PREA:boundary(5,c.info['reply'])
        elif h in (PREM,PREC):
            check(args(1)==(ITEM,),'matrix item')
            if h==PREM:check(obj==A,'matrix owner')
            c.trace.append((h,ITEM))
            boundary(1,c.info['error'] if h==PREC else c.info['reply'])
        elif h==SUBMIT:
            item,flags=args(2)
            check(obj==A and item==ITEM,'submit receiver')
            c.trace.append((h,item,flags,c.read(c.q,112).hex()))
            if c.info['status_only']:boundary(2,c.info['reply'])
        elif h==QUEUE:
            check(obj==A and args(1)==(c.q,),'vertex append parameters')
            c.trace.append((h,c.read(c.q,112).hex(),get(c.read(RING,4))))
        elif h in (0x404050,0x404230):
            check(obj in (ITEM,PARENT,RELATED),'transform receiver')
            c.trace.append((h,obj,c.read(args(1)[0],12).hex() if h==0x404050 else ''))
        elif h in (M.BLEND,M.FLUSH,M.LOOKUP,M.STAGE):
            check(obj==A,'draw state receiver')
            c.trace.append((h,()))
    for h in (PREA,PREB,PREM,PREC,SUBMIT,QUEUE,0x404050,0x404230,M.BLEND,M.FLUSH,M.LOOKUP,M.STAGE):
        p=c.addr[h];v.hook_add(UC_HOOK_CODE,monitor,h,begin=p,end=p)
def sample(seed,j,h):
    r=keyed(seed,'quad/'+str(h)+'/'+str(j))
    state,params=M.new(r,j,M.STRIP);state=list(map(bytearray,state))
    b=state[0];off=ITEM-DATA;owner=A-DATA
    other=[bytearray(r.randbytes(n))for p,n in EXTRA]
    verts=other[0];view=other[2]
    put(other[1],0,VIEW)
    view[0x104:0x114]=struct.pack('<4I',10,14,640,480)
    put(other[3],0,fbits([1.,1.25,.5,2.,.875][j%5]))
    other[4][:]=struct.pack('<4i',16,18,328,18)
    put(other[5],4,(j//2)%2)
    # Initial positions are the inputs supplied at the three preparation boundaries.
    x=(154.,-1550.,145.,2610.,70.,63.5,10.,115.,76.,161.5,100.,30.)[j%12]
    y=(62.,78.,-2300.,21.,1860.,44.,14.,355.,53.5,138.5,18.25,250.)[j%12]
    for i in range(4):
        verts[28*i:28*i+28]=struct.pack('<ffffIff',x+(i&1)*32.,y+(i>>1)*48.,r.uniform(-8.,8.),
            r.choice([0.,-0.,.25,2.,1.]),r.getrandbits(32),r.uniform(-4.,4.),r.uniform(-5.,6.))
    if j%5==2:verts[:]=scene(verts)
    for i,f in enumerate(([0.,0.,0.,0.] if j%12 in (5,6,9) else
                          [r.randint(-4,4)/4,r.randint(-4,4)/4,r.randint(-3,3),r.randint(-4,4)])):
        put(b,owner+0xc4+i*4,fbits(f))
    def position(buff,k,level):
        for at in (0x30,0x34,0x38,0x614,0x618,0x61c,0x4a0,0x4a4,0x4a8):put(buff,k+at,fbits(r.uniform(-9.,10.)))
        for at in (0x54,0x58,0x5c,0x60):put(buff,k+at,fbits(r.choice([1.,-1.,.625,2.,1.5])))
        put(buff,k+0x44,fbits(r.uniform(-5.,5.)))
        put(buff,k+0x4bc,(2 if j%4 in (1,2)else 0)|(0x40000 if j%3 else 0)|(0x100 if j%7==6 else 0)|(0x100000 if j%3!=2 else 0))
        buff[k+0x4cd]=(j//4+level)%3;buff[k+0x4ce]=(j+level)%7
        put(buff,k+0x564,PARENT if level==0 and j%3==1 else 0)
        put(buff,k+0x568,RELATED if level==0 and j%4 else 0)
    position(other[6],0,2);position(other[7],0,1);position(b,off,0)
    put(b,off+0x30,fbits(x));put(b,off+0x34,fbits(y))
    put(b,off+0x74,fbits(r.randint(1,74)));put(b,off+0x78,fbits(r.randint(1,83)))
    for k in (0x6c,0x70,0x7c,0x80,0x84,0x88,*range(0x3ac,0x3cc,4)):put(b,off+k,fbits(r.uniform(-3.,3.)))
    b[off+0x4c6]=[0,1,2,3,4,17][(j//3)%6];b[off+0x4c7]=j%3;b[off+0x4c8]=(j//3)%3
    index=get(b,off+0x24)
    for k in (0x24,0x28,0x2c,0x30):put(b,M.META-DATA+88*index+k,fbits(r.uniform(-1.,1.7)))
    put(state[3],0,j%4);cursor=[BUF+168*(j%4),RING-168,RING-196,RING-112,BUF][j%5]
    put(state[4],0,cursor);put(state[4],4,BUF)
    params.update(error=([0,1,MASK,0x80000001,0][j%5]),status_only=(h in PREPS and j%17==8))
    return tuple(map(bytes,state+other)),params
def restore(c,s,q):
    c.info=q;c.count=q['count'];c.result=q['reply']
    M.load_state(c,s[:7])
    for (p,n),value in zip(c.ext,s[7:]):
        check(len(value)==n,'buffer length');c.v.mem_write(p,value)
    c.allowed=[(A,1),(A+0xbc,8),(M.CACHE,20),(M.PENDING,4),(RING,12),(ITEM+0x584,48),(ITEM+0x624,4),
               (c.q,112),(BUF,0x800),(RING-224,224)]
def current(c):return M.current(c)+tuple(c.read(p,n)for p,n in c.ext)
def step(c,h,j):
    c.trace.clear();c.writes.clear();c.bad.clear();c.events.clear()
    args=(c.q,)if h==QUEUE else (ITEM,*(c.q+28*i for i in range(4)))if h==PREB else (ITEM,)
    ret=c.call(h,ecx=A,args=args,limit=250000,clobber=j)
    check(not c.bad,'outside writes '+str(c.bad[:3]))
    check(get(c.read(c.addr[M.GLOBAL],4))==A and get(c.read(c.addr[M.DEVICE],4))==M.DEV,'changed binding')
    writes=tuple((Q+p-c.q if c.q<=p<c.q+112 else p,n,x)for p,n,x in c.writes)
    return current(c),None if h==PREB else ret,tuple(c.trace),tuple(c.events),writes
def verify_case(before,q,h,z,stats):
    s,ret,trace,device,writes=z;calls=[a[0]for a in trace]
    if h in PREPS:
        check(calls[0]==PREPS[h]and calls.count(PREPS[h])==1,'preparation dispatch')
        if h==CHECKED and q['error']:
            check(ret==MASK and len(trace)==1 and before==s and not writes and not device,'premature submit')
            stats['denied']+=1;return
        edge=next(a for a in trace if a[0]==SUBMIT)
        check(edge[1]==ITEM and edge[2]==int(h==SNAP)and calls.count(SUBMIT)==1,'wrapper mode')
        if h==MATRIX:
            check([p for p,n,v in writes[-4:]]==[Q+28*i+12 for i in (3,2,1,0)]and all(get(s[7],i*28+12)==fbits(1.)for i in range(4)),'restored rhw')
        if q['status_only']:
            stats['status']+=1;check(ret==q['reply']and not device and QUEUE not in calls,'native return forwarding');return
        check(ret==0,'submission return')
        geom=b''.join(s[7][k*28:k*28+12]for k in range(4))
        check(s[0][ITEM-DATA+0x584:ITEM-DATA+0x5b4]==geom,'four projected positions')
        if QUEUE not in calls:
            check(M.BLEND not in calls and not device,'clip dispatch')
            stats['clipped']+=1;return
        check(calls[-1]==QUEUE and M.BLEND in calls and M.STAGE in calls,'submission calls')
        stats['on_screen']+=1;stats['device']+=int(bool(device))
        stats['color'+str(s[0][ITEM-DATA+0x4c6])]+=1
    elif h==PREB:
        check(calls[:2]==[PREB,0x404050]and not device,'axis composition')
        check(all(s[7][28*i+12:28*i+28]==before[7][28*i+12:28*i+28]for i in range(4)),'extra axis writes')
        stats['parents']+=int(0x404230 in calls);stats['scale'+str(s[0][ITEM-DATA+0x4ce])]+=1
        for c in (0,1):stats['pivot'+str(c)+'_'+str(s[0][ITEM-DATA+0x4c7+c])]+=1
        return
    check(calls[-1]==QUEUE,'triangle append')
    _,raw,p=trace[-1];vertices=bytes.fromhex(raw)
    if p+168>=RING:
        stats['capacity']+=1
        check(get(s[4])==p and (ret==1 if h==QUEUE else True),'capacity check')
    else:
        stats['written']+=1
        segment,base=(15,BUF)if p<RING-224 else(16,RING-224)
        check(get(s[4])==p+168 and s[segment][p-base:p-base+168]==vertices[:84]+vertices[28:]and
              (ret==0 if h==QUEUE else True),'triangles or stride')
def digest(z):return hashlib.sha256(b''.join(z[0])+repr(z[1:]).encode()).digest()
def first_diff(x,y):
    a,b=x[-1],y[-1];d=next((i for i,(u,v)in enumerate(zip(a,b))if u!=v),min(len(a),len(b)))
    return dict(memory=[(i,mismatch(r,t))for i,(r,t)in enumerate(zip(x[0],y[0]))if r!=t],
        fields=[i for i in range(1,len(x))if x[i]!=y[i]],at=d,
        ref_addrs=[list(r[:2])for r in a[d:d+43]],new_addrs=[list(r[:2])for r in b[d:d+43]],original=a[d:d+4],observed=b[d:d+4],
        call=mismatch(x[2],y[2]) if x[2]!=y[2]else None,device=mismatch(x[3],y[3])if x[3]!=y[3]else None)
def direct(seed,n):
    plan,cpus=start();results={};failures={}
    for c in cpus.values():setup(c,plan)
    for h in ROOTS:
        key=hex(h);stats=Counter();hs={m:hashlib.sha256()for m in cpus};ws={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            s,q=sample(seed,j,h)
            for m,c in cpus.items():
                restore(c,s,q);z=step(c,h,j)
                if m=='R':verify_case(s,q,h,z,stats);expected=z
                if z!=expected:
                    r=failures.setdefault(key,{}).setdefault(m,dict(n=0,j=j,only_order=0,first=first_diff(expected,z)))
                    r['n']+=1;r['only_order']+=int(z[:-1]==expected[:-1])
                hs[m].update(digest(z));ws[m].update(repr(z[-1]).encode())
        blocks={}
        for m,c in cpus.items():
            hit=sorted(c.steps[h]);blocks[m]=dict(blocks=hit,body=c.size[h],covered=len({a+i for a,b in hit for i in range(b)}))
        models=[]if h in (PREB,QUEUE)else['device methods and return propagation']
        if h in (MATRIX,CHECKED,LEFT,RIGHT):models.append('matrix or corner preparation')
        results[key]=dict(cases=n,failures=len(failures.get(key,{})),models=models,paths=stats,
            hashes={m:s.hexdigest()for m,s in hs.items()},expected=hs['R'].hexdigest(),
            writes={m:s.hexdigest()for m,s in ws.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(results),cases=len(results)*n,invocations=sum(c.calls for c in cpus.values()),failures=len(failures)),
        observations=results,differences=failures)


def valid_window(seed,j):
    state,q=sample(seed,j,SNAP)
    q.update(error=0,status_only=False)
    st=list(map(bytearray,state));b=st[0];i=ITEM-DATA
    put(st[2],0,MASK)
    put(st[3],0,0)
    put(st[4],0,BUF);put(st[4],4,BUF)
    for k in range(4):
        put(b,A-DATA+0xc4+4*k,0);put(st[7],k*28+12,fbits(.375))
    put(b,i+0x564,0);put(b,i+0x568,0);b[i+0x4cd]=0;b[i+0x4ce]=0
    for k in (0x4a0,0x4a4,0x614,0x618,0x84,0x88):put(b,i+k,0)
    for k in (0x54,0x58,0x5c,0x60):put(b,i+k,fbits(1.))
    put(b,i+0x30,fbits(251.25));put(b,i+0x34,fbits(183.75))
    meta=M.META-DATA+88*get(b,i+0x24)
    for k in (0x24,0x28):put(b,meta+k,0)
    for k in (0x2c,0x30):put(b,meta+k,fbits(1.))
    return tuple(map(bytes,st)),q
def history(seed,n):
    plan,cpus=start();hist=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c,plan)
    for j in range(n):
        data,q=valid_window(seed,j)
        for m,c in cpus.items():
            restore(c,data,q)
            initial=current(c);check(initial==data,'snapshot start')
            one=step(c,SNAP,j);mid=current(c)
            check(one[0]==mid and any(k[0]==QUEUE for k in one[2]),'missing first submit')
            two=step(c,QUEUE,j+1);three=step(c,MATRIX,j+2)
            check(get(three[0][4])==BUF+3*168,'cursor after three submissions')
            restore(c,initial,q)
            wrong=step(c,PLAIN,j)
            early=step(c,QUEUE,j+1);late=step(c,MATRIX,j+2)
            check(one[0]!=wrong[0] and late[0]!=three[0],'ineffective prediction')
            restore(c,initial,q)
            check(step(c,SNAP,j)==one and step(c,QUEUE,j+1)==two and step(c,MATRIX,j+2)==three,'corrected state')
            hist['corrected']+=1
            restore(c,mid,q)
            check(step(c,QUEUE,j+1)==two and step(c,MATRIX,j+2)==three,'midpoint')
            hist['midpoint']+=1
            records=[digest(z)for z in (one,two,three,wrong,early,late)]
            for label,index in [('omitted_vertices',7),('omitted_cursor',4),('omitted_material',2)]:
                failed=list(initial);failed[index]=three[0][index]
                restore(c,failed,q)
                other=step(c,SNAP,j)
                check(other!=one and (other[0]!=one[0] or other[3]!=one[3]),'undetected '+label)
                records.append(digest(other));hist[label]+=1
            if m=='R':baseline=records
            check(records==baseline,'cross-image replay mismatch')
            hs[m].update(b''.join(records))
    hashes={m:d.hexdigest()for m,d in hs.items()}
    return dict(summary=dict(roots=4,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=hist,
       expected=hashes['R'],hashes=hashes,differences={})
if __name__=='__main__':
    test=history if sys.argv[3]=='history'else direct
    print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
