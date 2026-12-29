"""Two panel factories, active selector and shared task enable procedure. No graphics or network."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
import screen_tasks_vm as tasks
from screen_tasks_probe import seed_lists
from collections import Counter
from unicorn import UC_HOOK_BLOCK
A,B,INIT_PANEL,ENABLE=0x51e0f0,0x5364e0,0x40a700,0x409d50
SCHEDULE,CLEAR=0x412e70,0x465370
INFO={A:(0x1d0,0x5a8608,0x5d1bdc,0x51db60,0x51db50,0x51e5a0),
      B:(0x1c0,0x5a899c,0x5d1bf0,0x5360f0,0x5360e0,0x536960)}
GLOBALS=(0x5d1bdc,0x5d1bf0)
TOTAL=1024
EMPTY=((),(),(),0,0)
ORIGIN=DATA+0x4800
def layout(reg):
    ids,sizes,items,used,n=reg
    check(len(ids)==len(sizes)==n and n<=32 and used<=TOTAL,'ownership')
    return word(n)+b''.join(map(word,ids))+bytes(128-4*n),word(POOL)+word(TOTAL)+word(used)+word(n)+b''.join(map(word,sizes))+bytes(128-4*n)
def bind(c,plan):
    c.task_mode=True;c.held_tasks=[];c.locks=[];c.tasks=[];c.new=0;c.private=[]
    c.reverse={c.addr[k]:k for fields in INFO.values()for k in fields[1:]}
    c.positions={c.addr[k]:k for k in GLOBALS};c.ops=[];c.fill=None;c.clear_returns=set()
    check(len(c.reverse)==10,'service aliases')
    for fields in INFO.values():
        table=fields[1]
        for i,key in enumerate(plan['anchors'][hex(table)]['pointers']):
            addr=c.addr[table]+4*i
            check(get(c.read(addr,4))==c.addr[int(key,16)]and addr in c.img.reloc,'method mapping')
        check(get(c.read(c.addr[table]+4,4))==c.addr[ENABLE],'method slot')
    def protect(p,n):
        check(p>=c.img.code_end,'data page')
        c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    for a in (CHAIN,ALLOC):protect(c.addr[a],48)
    for p in c.positions:protect(p,4)
    if c.mode!='R':
        c.store=c.img.symbols['_ownership'];c.heap=c.img.symbols['_screen_heap']
        protect(c.store,132);protect(c.heap,144)
    def monitor(q,p,n,x):
        if q.fill:
            first,length,bytes0,ret=q.fill
            check(first<=p and p+n<=first+length and x==0,'outside requested zero area')
            bytes0.update(range(p-first,p-first+n));return
        if any(q.addr[k]<=p and p+n<=q.addr[k]+48 for k in (CHAIN,ALLOC)):return
        if q.mode!='R'and(q.store<=p and p+n<=q.store+132 or q.heap<=p and p+n<=q.heap+144):return
        value=x&((1<<(8*n))-1)
        if p in q.positions:
            check(n==4 and value==POOL,'invalid publish')
            q.ops.append(('register',q.positions[p],value));q.trace.append(('publish',q.positions[p],value));return
        if MANAGER<=p and p+n<=MANAGER+MN:
            q.ops.append(('list',p-MANAGER,n,value));return
        check(POOL<=p and p+n<=POOL+TOTAL,'outside panel '+hex(p))
        if q.root in INFO:
            check(any(base<=p and p+n<=base+sz for base,sz in zip(q.addresses,q.sizes)),'unowned offset')
            if p==POOL or p in [item+8 for item in q.tasks]:value=q.reverse[value]
        q.ops.append(('write',p-POOL,n,value))
    def finish(v,p,n,_):
        if c.fill and c.fill[3]==p:
            first,length,seen,_=c.fill;c.fill=None
            check(seen==set(range(length)) and c.read(first,length)==bytes(length),'incomplete clear')
    def observe(q,k):
        v=q.v;sp=v.reg_read(SP)
        def arg(i):return get(q.read(sp+4*i,4))
        if k==CLEAR:
            dst,n=arg(1),arg(3);ret=arg(0)
            check(not q.fill and not arg(2)and 0<n<=128 and POOL<=dst<=POOL+TOTAL-n,'fill bounds')
            if ret not in q.clear_returns:
                v.hook_add(UC_HOOK_CODE,finish,begin=ret,end=ret);q.clear_returns.add(ret)
            q.trace.append(('clear',dst-POOL,n));q.ops.append(('clear',dst-POOL,n));q.fill=dst,n,set(),ret
        elif k==INIT_PANEL:
            check(v.reg_read(CX)==POOL+0x28,'selection receiver')
            q.trace.append(('select',0x28))
        elif k==NATIVE_NEW:
            n=arg(1);ptr=POOL+q.used
            check(q.locks==[ALLOC] and q.read(q.addr[ALLOC]+40,8)==word(41)+word(1),'unguarded heap')
            check(n in (40,INFO[q.root][0])and q.used+aligned(n)<=TOTAL and ptr not in q.addresses and q.new<32,'size')
            q.addresses.append(ptr);q.sizes.append(n);q.new+=1;q.used+=aligned(n)
            if n==40:q.tasks.append(ptr)
            q.trace.append((k,n,ptr))
            if q.mode=='R':v.reg_write(AX,ptr);v.reg_write(SP,sp+4);v.reg_write(IP,arg(0))
        elif k==SCHEDULE:
            check(not q.locks and len(q.tasks)==2 and q.read(POOL+8,8)==b''.join(map(word,q.tasks)),'before publish')
            check(q.read(q.addr[INFO[q.root][2]],4)==word(POOL),'unpublished global')
            q.trace.append(('post',q.reverse[arg(1)],get(q.read(POOL+0x24,4))))
            v.reg_write(AX,0x991834);v.reg_write(CX,0x856721);v.reg_write(DX,0x5c5432)
            v.reg_write(SP,sp+12);v.reg_write(IP,arg(0))
        else:tasks.hook(q,k)
    host.setup(c,observe,monitor)
    for k in (CLEAR,INIT_PANEL,NATIVE_NEW,SCHEDULE,TASK_NEW,ALLOCATE,ADD_STEP,ADD_DRAW):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,a:observe(c,a),k,begin=p,end=p)
    c.v.hook_del(c.hook)
def install(c,state):
    buf,manager,globals_,reg=state
    ids,sizes,active,c.used,c.new=reg
    c.addresses=list(ids);c.sizes=list(sizes);c.tasks=list(active)
    b=bytearray(buf)
    if ids:
        for off in [0,*(p-POOL+8 for p in active)]:put(b,off,c.addr[get(b,off)])
    c.write(POOL,b);c.write(MANAGER,manager)
    for h,value in zip(GLOBALS,globals_):c.v.mem_write(c.addr[h],word(value))
    for h in (CHAIN,ALLOC):c.v.mem_write(c.addr[h],INIT)
    c.v.mem_write(c.addr[MM],word(MANAGER))
    if c.mode!='R':
        a,b=layout(reg);c.v.mem_write(c.store,a);c.v.mem_write(c.heap,b)
def snapshot(c):
    check(not c.fill and not c.bad and not c.held_tasks and not c.locks and c.read(0,4)==word(MASK),'state leak')
    check(c.read(c.addr[MM],4)==word(MANAGER)and all(c.read(c.addr[k],48)==INIT for k in (CHAIN,ALLOC)),'manager')
    if c.mode!='R':check((c.read(c.store,132),c.read(c.heap,144))==layout(book(c)),'heap mismatch')
    else:check(c.os[1]==c.os[2]==sum(i[0]==ENTER for i in c.trace),'lock behavior')
    b=bytearray(c.read(POOL,TOTAL))
    if c.addresses:
        for off in [0,*(p-POOL+8 for p in c.tasks)]:put(b,off,c.reverse[get(b,off)])
    return bytes(b),c.read(MANAGER,MN),tuple(get(c.read(c.addr[k],4))for k in GLOBALS),book(c)
def begin(c,h):
    c.root=h;c.trace.clear();c.ops.clear();c.os.clear();c.private.clear();c.bad.clear()
def execute(c,h,origin):
    begin(c,h)
    v=c.call(h,ecx=origin if h==B else (POOL+0x28 if h==INIT_PANEL else POOL),limit=70000)
    return snapshot(c),None if h==ENABLE else v,tuple(c.trace)
def source(r,j,h):
    b=bytearray(r.randbytes(TOTAL));mgr=bytes(seed_lists(r,j));other=(r.getrandbits(32),r.getrandbits(32))
    if h==ENABLE:
        put(b,8,POOL+0x280);put(b,12,POOL+(0x280 if j%3==0 else 0x2c0))
        for k in (0x284,0x2c4):put(b,k,(get(b,k)&~2)|(j&2))
    if j%5 in (0,1)and h==INIT_PANEL:
        b[0x28:0x100]=bytes([0 if j%5==0 else 255])*0xd8
    return (bytes(b),mgr,other,EMPTY),[ORIGIN,0,ORIGIN+0x80,r.getrandbits(32)][j%4]
def expect(initial,h,origin,paths):
    pool,mgr,g,reg=initial;p=bytearray(pool);m=bytearray(mgr);changes=list(g);ops=[]
    def choose():
        ops.append(('select',0x28));p[0x28:0x100]=bytes(0xd8)
        put(p,0x30,999);put(p,0xf8,1)
        for k in (0x34,0x74,0xb8):ops.append(('clear',k,64))
    if h==INIT_PANEL:choose();result=POOL+0x28
    elif h==ENABLE:
        result=None;ids=(get(p,8),get(p,12));paths['alias'if ids[0]==ids[1]else 'separate']+=1
        for at in ids:put(p,at-POOL+4,get(p,at-POOL+4)|2)
    else:
        size,table,target,step,draw,job=INFO[h]
        def allocation(width,slot):
            ops.extend(((ALLOCATE,width,4),(ENTER,ALLOC),(NATIVE_NEW,width,slot),(LEAVE,ALLOC)))
        allocation(size,POOL);p[:size]=bytes(size);put(p,0,table);put(p,4,2);choose()
        ops.extend([('clear',size-132,128),('publish',target,POOL)])
        changes[GLOBALS.index(target)]=POOL
        for i,(method,rank)in enumerate(((step,16),(draw,90))):
            pos=size+48*i;addr=POOL+pos;link=addr+20
            if not i:ops.append((TASK_NEW,step))
            allocation(40,addr)
            ops.extend([(ADD_DRAW if i else ADD_STEP,addr,rank),(ENTER,CHAIN),(LEAVE,CHAIN)])
            prev=20+i*40
            while get(m,prev+4):
                off=get(m,prev+4)-MANAGER
                level=signed(get(m,get(m,off)-MANAGER))
                if level>=rank:break
                prev=off
            nxt=get(m,prev+4);paths['head'if prev==20+i*40 else 'middle'if nxt else 'tail']+=1
            if nxt:put(m,nxt-MANAGER+8,link)
            put(m,prev+4,link)
            for z,v in enumerate((rank,1,method,0,0,addr,nxt,MANAGER+prev,0,POOL)):put(p,pos+4*z,v)
            put(p,8+i*4,addr)
        ids=(POOL,POOL+size,POOL+size+48)
        reg=(ids,(size,40,40),ids[1:],size+96,3)
        ops.append(('post',job,0))
        put(p,0x24,1);put(p,0x14,-1)
        if h==B:put(p,0x128,origin)
        result=POOL;paths['zero'if not origin else 'owner']+=1
    return (bytes(p),bytes(m),tuple(changes),reg),result,tuple(ops)
def encode(z):
    p,m,g,k=z[0]
    return p+m+repr((g,k,z[1],z[2])).encode()
def direct(seed,n):
    plan,cs=start();obs={};errors={}
    for c in cs.values():bind(c,plan)
    for h in (INIT_PANEL,ENABLE,A,B):
        k=hex(h);r=keyed(seed,'panel/'+k);stats=Counter();truth=hashlib.sha256()
        hashes={m:hashlib.sha256()for m in cs};length={}
        for m,c in cs.items():
            a=c.addr[h];length[m]=plan['procedures'][k]['length']if m=='R'else c.img.procs[a][0][1]
            c.hook=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=a,end=a+length[m]-1)
        for j in range(n):
            state,arg=source(r,j,h);want=expect(state,h,arg,stats);truth.update(encode(want))
            for m,c in cs.items():
                install(c,state);actual=execute(c,h,arg);hashes[m].update(encode(actual))
                if m=='R':baseline=tuple(c.ops)
                if actual!=want or tuple(c.ops)!=baseline:
                    at=next((w for w,(a,b)in enumerate(zip(c.ops,baseline))if a!=b),min(len(c.ops),len(baseline)))
                    info=dict(case=j,offset=[mismatch(a,b)for a,b in zip(actual[0][:2],want[0][:2])],event=actual[1:]if actual[1:]!=want[1:]else None,
                         writes_equal=tuple(c.ops)==baseline,same_final=actual==want,index=at,expected=baseline[at:at+4],got=c.ops[at:at+4])
                    check(m!='R','original mismatch '+str((k,info)))
                    z=errors.setdefault(k,{}).setdefault(m,dict(first=info,n=0));z['n']+=1
        blocks={}
        for m,c in cs.items():c.v.hook_del(c.hook);blocks[m]=c.seen(h,length[m])
        obs[k]=dict(cases=n,failures=len(errors.get(k,{})),paths=stats,models=plan['procedures'][k]['details']['models'],
            hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=4,cases=n*4,invocations=sum(c.calls for c in cs.values()),failures=len(errors)),observations=obs,differences=errors)
CALLS={A:0x555dda,B:0x55a850}
CHOOSE=0x40a670
def attach_client(c,ref):
    for h,call in CALLS.items():
        if c.mode!='R':
            for page in (call&~4095,h&~4095):
                c.v.mem_map(page,4096,UC_PROT_READ|UC_PROT_EXEC)
                c.v.mem_write(page,ref.read(page,4096))
        check(c.read(call,5)==ref.read(call,5) and c.read(call,1)==b'\xe8' and
              (get(c.read(call+1,4))+call+5)&MASK==h,'retail linkage')
    def stop(v,p,n,_):
        if p==c.stop:v.emu_stop()
    c.stop=None
    for p in (*CALLS,*(k+5 for k in CALLS.values())):c.v.hook_add(UC_HOOK_CODE,stop,begin=p,end=p)
def client(c,h,origin):
    begin(c,h)
    v=c.v;sp=STACK-2064;guard=word(0x1856c128)
    v.mem_write(sp,guard);saved=(origin,0xecffd3,0x98be40,sp+0x400)
    for q,x0 in zip(SAVED,saved):v.reg_write(q,x0)
    for q,x0 in ((SP,sp),(CX,origin),(DX,0x530364),(AX,0x191861),(x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80)):v.reg_write(q,x0)
    call=CALLS[h];c.stop=h
    v.emu_start(call,STOP,count=4)
    check(v.reg_read(IP)==h and v.reg_read(SP)==sp-4 and get(c.read(sp-4,4))==call+5 and v.reg_read(CX)==origin,'client ABI')
    c.stop=call+5;v.emu_start(c.addr[h],STOP,count=70000);c.calls+=1;c.stop=None
    check(v.reg_read(IP)==call+5 and v.reg_read(SP)==sp and c.read(sp,4)==guard and
          tuple(v.reg_read(q)for q in SAVED)==saved,'client return')
    return snapshot(c),v.reg_read(AX),tuple(c.trace)
def choice(c,h,index):
    begin(c,CHOOSE);owner=get(c.read(c.addr[INFO[h][2]],4))
    check(owner==POOL,'global owner missing')
    ret=c.call(CHOOSE,ecx=owner+0x28,args=(index,))
    check(not c.trace and c.ops==[('write',0x28,4,ret)],'selection use')
    return snapshot(c),ret,()
def enable(c,h):
    table=get(c.read(POOL,4))
    check(table==c.addr[INFO[h][1]]and get(c.read(table+4,4))==c.addr[ENABLE],'dispatch')
    return execute(c,ENABLE,0)
def pick(state,index):
    b,m,g,k=state;x0=max(0,min(index,998))
    return (paint(b,0x28,x0),m,g,k),x0,()
def history(seed,n):
    plan,cs=start();r=keyed(seed,'panel-clients');counts=Counter();history=Counter()
    for c in cs.values():bind(c,plan);attach_client(c,cs['R'].img)
    hashes={m:hashlib.sha256()for m in cs};ref=hashlib.sha256()
    for j in range(n):
        h=(A,B)[j%2];state,owner=source(r,j,h)
        index=(-1,2000,38,997)[j//2%4]
        expected=expect(state,h,owner,Counter());selected=pick(expected[0],index)
        active=expect(selected[0],ENABLE,0,Counter())
        counts['receiver'if h==B else 'global']+=1
        predicted=(selected[1]+11)%999
        for z in (expected,selected,active):ref.update(encode(z))
        for m,c in cs.items():
            install(c,state);got=client(c,h,owner);mid=got[0]
            actual=choice(c,h,index);last=enable(c,h)
            check((got,actual,last)==(expected,selected,active),'caller and activation')
            for z in (got,actual,last):hashes[m].update(encode(z))
            install(c,mid);wrong=choice(c,h,predicted);bad=enable(c,h)
            check(wrong!=actual and bad!=last,'prediction')
            install(c,state)
            check(client(c,h,owner)==got and choice(c,h,index)==actual and enable(c,h)==last,'from start');history['corrected']+=1
            install(c,mid);check(choice(c,h,index)==actual and enable(c,h)==last,'from panel');history['midpoint']+=1
            initial=actual[0]
            install(c,(paint(initial[0],0x28,wrong[1]),*initial[1:]))
            check(enable(c,h)[0][0]!=last[0][0],'missing current index');history['omitted_choice']+=1
            b=mid[0];task_pos=INFO[h][0]
            for off in (task_pos+4,task_pos+52):b=paint(b,off,get(bad[0][0],off))
            install(c,(b,*mid[1:]))
            check(choice(c,h,index)[0][0]!=actual[0][0],'missing task activation');history['omitted_enable']+=1
    return dict(summary=dict(roots=5,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),
           history=history,paths=counts,hashes={m:v.hexdigest()for m,v in hashes.items()},expected=ref.hexdigest(),differences={})
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
