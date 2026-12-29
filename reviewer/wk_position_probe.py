"""Observe position publication, prior-handle lifetime, and timers around real pool operations."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *

TWIN,LATE=0x41e5e0,0x42e6c0
O=SELF-LOCAL
def positioned(c):
    connect(c)
    def write(v,k,p,n,x,_):
        c.callsites.append(('owner',p-SELF,n,x&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write,begin=SELF,end=SELF+0x13f)
    def script_write(v,k,p,n,x,_):c.callsites.append(('operand',p-CODE,n,x&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,script_write,begin=CODE,end=CODE+0x1000-1)
    def resolve(v,p,n,_):
        address=SELF+(0xd4 if c.role==TWIN else 0x114)
        c.callsites.append(('before-resolve',get(c.read(address,4)),get(c.read(SELF+0xd8,4))))
    c.v.hook_add(UC_HOOK_CODE,resolve,begin=c.addr[LOOKUP],end=c.addr[LOOKUP])

def fixture(seed,a,j,force=False):
    v,gl=base(seed,j);ob,own,user=v[0],v[13],v[15]
    r=keyed(seed,'pos/%x/%d'%(a,j))
    bank=(ORIGIN,BANK2)[(j//3)&1]
    put(own,O+0xd0,CTX);put(own,CTX-LOCAL+4,PLAYER);put(user,0x44,bank)
    coords=[]
    for axis in range(3):
        bits=[0,0x80000000,1,0x80000001,fbits(r.uniform(-400,400)),fbits(-.25),fbits(31.5)][(j+axis*3)%7]
        coords.append(bits);put(user,0x68c+4*axis,bits)
    old=0x819e0005;upper=0x71230001;kind=j%3
    handle=(0,old^0x10000,old)[kind]
    put(own,O+0xd4,handle);put(own,O+0xd8,upper)
    for k,t in ((1,upper),(5,old)):
        put(ob,mark(k)+0x4d8,t);ob[mark(k)+0x644]=1
    child=kind==2 and bool((j//3)&2)
    for k in (1,3,5):
        put(ob,mark(k)+0x540,0);put(ob,mark(k)+0x578,0)
    if child:
        put(ob,mark(5)+0x540,ptr(3)+0x52c)
        i=mark(3)+0x52c;ob[i:i+16]=word(ptr(3))+word(0)+word(ptr(5)+0x53c)+word(0)
    block=0 if a==TWIN or force else (0,1,0,-1,0,0x80000000,0,17)[j%8]
    if a==LATE:put(own,O+0x11c,block)
    bits=(j//2)%4
    for k,t in enumerate([(0xf0,0x120),(0x88,0xe8)][int(a==LATE)]):
        put(own,O+t+12,0xabcd0000|j)
        put(own,O+t+16,r.getrandbits(31)*2+((bits>>k)&1))
    paused=bool((j//12)&1)
    put(own,PAUSED-LOCAL+0x140,(get(own,PAUSED-LOCAL+0x140)&~2)|(2*paused))
    if j%11==0:put(v[2],0,0xffff)
    return tuple(map(bytes,v)),gl,dict(role=a,chosen=bank,args=(),old=handle,kind=kind,child=child,active=block,flags=bits,inline=j%12==8,paused=paused)
def enter(c,state,globals_,meta,j):
    c.role=meta['role'];return invoke(c,c.role,'',state,globals_,meta,j)
def validate(s,meta,z,counters):
    out,events,ret=z
    a=meta['role'];twin=a==TWIN
    if meta['active']:
        check(ret==MASK and not events and s==out,'active gate did work')
        counters['closed']+=1;return
    counters['open']+=1;counters['flags'+str(meta['flags'])]+=1
    bank=meta['chosen'];counters['bank'+str(int(bank==BANK2))]+=1
    check(ret==0 and s[14:]==out[14:]and s[6:9]==out[6:9]and s[10:13]==out[10:13],'return or unrelated region')
    want=bytearray(s[13]);xyz=s[15][0x68c:0x698]
    ix=0x18 if twin else 0x108
    want[O+ix:O+ix+12]=xyz
    counters['signed_zero']+=int(word(0x80000000) in [xyz[i:i+4]for i in (0,4,8)])
    gen=get(s[2]);issued=[];slots=(4,6)if twin else(4,)
    for k in slots:
        gen=((gen+1)&65535)or 1;issued.append((gen<<16)|k)
        off=mark(k)
        check(get(out[0],off+0x4d8)==issued[-1]and out[0][off+0x644] and out[0][off+0x614:off+0x620]==xyz,'missing position or allocation')
    counters['wrap']+=int(get(s[2])==0xffff)
    check(get(out[2])==gen and get(out[1],4)==ptr(7 if twin else 6)+0x634,'wrong epoch/free head')
    expected_banks=[bytearray(s[i])for i in (3,9)]
    selected=int(bank==BANK2);book=expected_banks[selected]
    put(book,0x238,get(book,0x238)+len(slots))
    writes=[]
    if meta['paused']:
        counters['paused']+=1
        check(not any(e[0]in ('next','operand')for e in events),'script ran through pause')
    if meta['inline'] and not meta['paused']:
        # The unmasked destinations are operands in the shared command buffer.
        code=expected_banks[0];offset=CODE-ORIGIN
        stream,limit=get(s[4],4),get(s[4],16)
        ids=(13,12) if twin else (10,)
        check(events.count(('next',3))==len(ids),'script draw count '+str((meta,[e for e in events if e[0] not in ('owner','enter','leave')],get(s[4],4),get(out[4],4),get(s[5],4),get(out[5],4))))
        for script in ids:
            stream=stream*48271%2147483647
            scale=single(get(s[10+selected],script*WIDTH+0x494))
            value=f(f(f(stream%limit)/f(f(limit)-1.))*scale)
            put(code,offset+8,10)
            put(code,offset+24,fbits(f(single(get(code,offset+24))+value)))
            put(code,offset+40,get(code,offset+40)-1)
            writes.extend(('operand',where,4,get(code,offset+where))for where in (8,24,40))
        counters['script_writes']+=3*len(ids)
    check([e for e in events if e[0]=='operand']==writes,'script write trace '+str((meta,writes,[e for e in events if e[0]=='operand'])))
    for idx,expected in zip((3,9),expected_banks):
        if out[idx]!=expected:
            raise ValueError('unexpected bank differences '+str((idx,meta,[(hex(i),x,y) for i,(x,y) in enumerate(zip(expected,out[idx]))if x!=y][:18])))
    for stream,idx in ((3,4),(4,5)):
        expected=bytearray(s[idx])
        for _ in range(events.count(('next',stream))):
            x=get(expected,4)*48271%2147483647
            put(expected,4,x);put(expected,20,x)
        check(out[idx]==expected,'RNG state')
    def clock(off,t):
        p=O+off;flags=get(want,p+16)
        if not flags&1:put(want,p+12,0);put(want,p+16,flags|1)
        put(want,p,t-1);put(want,p+4,t);put(want,p+8,fbits(t))
    def matches(kind):return [e for e in events if e[0]==kind]
    expected_seq=['create','drop','lookup','create'] if twin else ['create','lookup']
    check([e[0]for e in events if e[0]in ('create','drop','lookup')]==expected_seq,'call order')
    create=matches('create')
    check(create==[('create',bank,i,SELF+24 if twin else 0,0,MASK,0)for i in ((13,12)if twin else (10,))],'bank/script/position')
    counters['create']+=len(create)
    if twin:
        put(want,O+0xd8,issued[0]);put(want,O+0xd4,issued[1])
        check(matches('before-resolve')==[('before-resolve',meta['old'],issued[0])],'upper publication')
        check([e[1]for e in matches('drop')]==[SELF+0xd4]and [e[2]for e in matches('lookup')]==[meta['old']],'release target')
        check(get(out[0],mark(5)+0x578)==int(meta['kind']==2) and not get(out[0],mark(1)+0x578),'retire lower only')
        check(get(out[0],mark(3)+0x578)==int(meta['child'])and matches('child')==([('child',ptr(3))]if meta['child']else []),'child lifetime')
        counters['old'+str(meta['kind'])]+=1;counters['child']+=int(meta['child'])
        line,duration,first,last=0xdc,170,20,420
        clock(0x120,170)
    else:
        check([e[1]for e in matches('before-resolve')]==issued and [e[2]for e in matches('lookup')]==issued and not matches('child'),'handle publication')
        put(want,O+0x11c,1);put(want,O+0x114,issued[0]);clock(0x88,0)
        line,duration,first,last=0xd4,90,1,320
    for n,y in ((0,fbits(first)),(4,fbits(last)),(16,fbits(first)),(40,duration),(44,4)):put(want,O+line+n,y)
    clock(line+20,0)
    check(out[13]==want,'bad owner '+str(mismatch(want,out[13])))

def direct(seed,count):
    plan,cs=start();obs={};bad={}
    for c in cs.values():positioned(c)
    for h in (TWIN,LATE):
        a=hex(h);paths=Counter();hashes={m:hashlib.sha256()for m in cs};failed=0
        sizes={m:load('retail'if m=='R'else m)['observed'][hex(c.addr[h])]['n']for m,c in cs.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[h],end=c.addr[h]+sizes[m]-1)for m,c in cs.items()}
        for j in range(count):
            state,g,t=fixture(seed,h,j)
            for m,c in cs.items():
                got=enter(c,state,g,t,j)
                if m=='R':
                    ref=got;validate(state,t,ref,paths)
                elif got!=ref:
                    err=bad.setdefault(a,{}).setdefault(m,dict(n=0,first=dict(case=j,diff=reason(ref,got))))
                    err['n']+=1;failed+=1
                hashes[m].update(trace_hash(got))
        blocks={}
        for m,c in cs.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,sizes[m])
        obs[a]=dict(cases=count,failures=failed,paths=paths,models=['thread identity and SRW lock calls'],blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes={m:t.hexdigest()for m,t in hashes.items()},expected=hashes['R'].hexdigest())
    return dict(summary=dict(cases=count*2,roots=2,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),differences=bad,observations=obs)

def extra_slot(state):
    # Reserve a fourth valid node. Even a deliberately stale list has enough room for the two allocations.
    z=list(state);pool=bytearray(state[0]);links=bytearray(state[1])
    put(links,16,ptr(8)+0x634);put(pool,mark(7)+0x638,ptr(8)+0x634)
    for i,x in enumerate((ptr(8),0,ptr(7)+0x634,FREES)):put(pool,mark(8)+0x634+4*i,x)
    pool[mark(8)+0x644]=0;put(pool,mark(8)+0x648,8)
    z[0]=bytes(pool);z[1]=bytes(links)
    return tuple(z)

def history(seed,n):
    plan,cs=start();hashes={m:hashlib.sha256()for m in cs};totals=Counter()
    for c in cs.values():positioned(c)
    for j in range(n):
        a=(TWIN,LATE)[j%2]
        k=8+24*(j//4)if j%4<2 else 12*(2*(j//4)+1)+3+(j//4)%4
        state,g,t=fixture(seed,a,k,force=True);state=extra_slot(state)
        expected={}
        for m,c in cs.items():
            start_frame(c,state,g)
            save=tuple(c.read(p,l)for p,l in c.regions)
            def call(data):return enter(c,data,g,t,j)
            main=call(save)
            if m=='R':validate(save,t,main,Counter())
            alternative=list(save)
            alternative[15]=paint(save[15],0x68c,get(save[15],0x68c)^0x80000000)
            prediction=call(alternative)
            check(prediction[0][13]!=main[0][13],'position sign not observable')
            fixed=call(save)
            check(main==fixed,'restore failed')
            totals['corrected']+=1
            def compare(label,observed):
                h=trace_hash(observed)
                if m=='R':expected[label]=h
                else:check(h==expected[label],'state crosscheck '+label)
                hashes[m].update(h)
            compare('restored',fixed);compare('wrong input',prediction)
            for role in ['owner','generation','free']+(['script']if t['inline']else []):
                stale=list(save)
                if role=='owner':
                    off=O+(0xd4 if a==TWIN else 0x11c)
                    stale[13]=paint(save[13],off,get(prediction[0][13],off))
                elif role=='generation':stale[2]=prediction[0][2]
                elif role=='free':
                    stale[1]=paint(save[1],4,get(prediction[0][1],4))
                    head=7 if a==TWIN else 6
                    stale[0]=paint(save[0],mark(head)+0x63c,FREES)
                else:
                    mem=bytearray(save[3]);offset=CODE-ORIGIN
                    mem[offset:offset+44]=prediction[0][3][offset:offset+44]
                    stale[3]=bytes(mem)
                observed=call(stale)
                check(observed!=fixed and observed[1]!=fixed[1],'omission missed '+role)
                if role=='script':check(observed[0][3]!=fixed[0][3],'script must diverge')
                if role=='free':check(observed[0][1]!=fixed[0][1],'list head must differ')
                if role=='generation':check(observed[0][13]!=fixed[0][13],'stale issued handle')
                totals['omitted_'+role]+=1;compare(role,observed)
    return dict(summary=dict(cases=n,windows=n,roots=2,invocations=sum(c.calls for c in cs.values()),failures=0),
                history=totals,expected=hashes['R'].hexdigest(),hashes={k:d.hexdigest()for k,d in hashes.items()},
                differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history' else direct)(sys.argv[1],int(sys.argv[2]))))
