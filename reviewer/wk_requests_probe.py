"""Exercise original pair transitions and their first consumers. Private in-memory endpoints only."""
import sys
sys.path[:0]=['/judge','/libpy']
from pair_events_probe import *
from unicorn import UC_HOOK_BLOCK
from tick_probe import CURRENT,NODE,MODE
CHANGE,SEND=0x563750,0x563460
MEMORY,PMR,VFT,NEW=0x62ad48,0x4d6b50,0x5a7220,0x4633bd
VT=ORIGIN+0x1560
BLOCK=ORIGIN+SHADOW
F,L=PAIR+0x70,PAIR+0x8c
def writable(c,p,n):
    check(p>=c.img.code_end,'not data')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def attach(c):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    c.bus=[];c.held=[];c.syslocks=[];c.heap=None;c.storelog=[];c.n=0;c.permits={}
    guards={c.addr[BARRIER]:0,c.addr[MEMORY]:1}
    for h in guards:writable(c,h,48);v.mem_write(h,CLEAN)
    for key,ptr in ((OWNER,PAIR_ADDR),(STORE,STORE_PTR)):
        writable(c,c.addr[key],4);v.mem_write(c.addr[key],word(ptr))
    if c.mode!='R':
        c.heap=c.img.symbols['_factory_heap'];writable(c,c.heap,16)
    check(c.addr[VFT]+4 in c.img.reloc and get(c.read(c.addr[VFT]+4,4))==c.addr[PMR],'memory resource method')
    def guard(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK or (p==0 and n==4):return
        if any(h<=p and p+n<=h+48 for h in guards):return
        if c.heap and c.heap+8<=p and p+n<=c.heap+16:return
        if BLOCK<=p and p+n<=BLOCK+16:
            check(c.n and p+n<=BLOCK+c.n,'record beyond allocation')
            c.storelog.append((p-BLOCK,n,value&((1<<(8*n))-1)));return
        if ORIGIN<=p and p+n<=ORIGIN+REGION:
            check(c.held==[0],'unguarded owner write')
            if c.root==CHANGE:
                check(n==4 and p-ORIGIN in (L,F),'foreign transition write')
                c.bus.append(('put',p-ORIGIN,value&MASK))
            else:check(c.root==CONSUME and PAIR_ADDR<=p and p+n<=PAIR_ADDR+0x1200,'unexpected pair store')
            return
        raise ValueError('outside pair storage '+hex(p))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    def intercept(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        def arg(i):return get(c.read(sp+4*i,4))
        def done(ret=0,count=0):
            v.reg_write(AX,ret&MASK);v.reg_write(CX,0xa1122334);v.reg_write(DX,0xb6789112)
            v.reg_write(SP,sp+4+4*count);v.reg_write(IP,arg(0))
        if k in (ENTER,LEAVE):
            who=guards[arg(1)]
            if k==ENTER:
                check(not c.held or c.held==[0]and who==1,'unexpected lock nesting')
                c.held.append(who);c.bus.append(('enter',who))
            else:
                check(c.held.pop()==who and get(c.read(arg(1)+44,4))==1,'unlocked leave')
                c.bus.append(('leave',who))
            return
        check(all(get(c.read(g+44,4))==int(i in c.held)for g,i in guards.items()),'incomplete lock')
        if k==ALLOC:
            if c.root==ALLOC:check(not c.held,'direct allocation outside expected context');return
            check(c.root==CONSUME and c.held==[0],'unexpected caller')
            c.bus.append(('alloc',arg(1)));return
        if k==PMR:
            check(c.held==([]if c.root==ALLOC else [0]) and get(c.read(cx,4))==c.addr[VFT] and
                  (arg(1),arg(2))==(12 if c.root==SEND else 16,4),'incorrect allocation')
            c.bus.append(('pmr',arg(1),arg(2)));return
        if k==NEW:
            check(c.held==([1]if c.root==ALLOC else[0,1])and not c.n and arg(1)==(12 if c.root==SEND else 16),'incorrect heap')
            c.n=arg(1);c.bus.append(('new',c.n))
            if c.mode=='R':done(BLOCK)
            return
        check(c.held==[0],'outside mutex')
        if k in (CHECK,CURRENT,MODE):
            check(cx==(NODE if k==MODE else STORE_PTR+0x10),'query receiver')
            if k==CHECK:c.bus.append(('check',c.available));done(0x78561200|c.available)
            elif k==CURRENT:c.bus.append(('current',));done(NODE)
            else:c.bus.append(('mode',c.mode_value));done(c.mode_value)
        elif k==APPEND:
            check(cx==PAIR_ADDR+0xeb4 and arg(1)==BLOCK and c.n,'wrong outgoing pointer')
            c.bus.append(('append',0xeb4,c.read(BLOCK,c.n).hex()));done(count=1)
        elif k==CAPTURE:
            size,source=arg(1),arg(2)
            check(size==(12 if c.root==SEND else 16) and (STACK-65536<=source<=STACK-size or
                  PAIR_ADDR<=source<=PAIR_ADDR+0x1200-size),'event data')
            c.bus.append(('event',c.read(source,size).hex()));done(count=2)
        elif k==NOTIFY:
            check(cx==PAIR_ADDR,'notification receiver');c.bus.append(('notify',));done()
        else:raise ValueError('unexpected endpoint')
    for k in (CHECK,CURRENT,MODE,PMR,NEW,APPEND,CAPTURE,NOTIFY,ENTER,LEAVE,ALLOC):
        address=MODE if k==MODE else c.addr[k]
        v.hook_add(UC_HOOK_CODE,intercept,k,begin=address,end=address)
    if c.mode=='R':
        def os(v,p,n,k):
            sp=v.reg_read(SP)
            if k:
                i=guards[get(c.read(sp+4,4))-8]
                if k==1:check(i not in c.syslocks,'OS reentry');c.syslocks.append(i)
                else:check(c.syslocks.pop()==i,'OS release')
            v.reg_write(AX,0 if k else 41);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
        for i,name in enumerate(KERNEL):
            a,=[a for a,sym in c.img.imports.items()if sym==('kernel32.dll',name)]
            p=PORT+16*i;v.mem_write(a,word(p));v.hook_add(UC_HOOK_CODE,os,i,begin=p,end=p)
def prepare(c,h,available,level):
    c.root=h;c.available=available;c.mode_value=level;c.n=0
    c.bus.clear();c.storelog.clear()
    if c.heap:c.v.mem_write(c.heap,word(BLOCK)+word(16)+word(0)*2)
def complete(c,val):
    check(not c.held and not c.syslocks and all(c.read(c.addr[k],48)==CLEAN for k in (BARRIER,MEMORY))and
           c.read(0,4)==word(MASK)and c.read(c.addr[OWNER],4)==word(PAIR_ADDR)and c.read(c.addr[STORE],4)==word(STORE_PTR),'guard or globals')
    if c.heap:check(c.read(c.heap,16)==word(BLOCK)+word(16)+word(16 if c.n else 0)+word(int(bool(c.n))),'allocation position')
    return c.read(ORIGIN,REGION),val,tuple(c.bus),tuple(c.storelog)
def execute(c,h,args):
    value,avail,level=args;prepare(c,h,avail,level)
    if h==CONSUME:ans=c.call(h,ecx=PAIR_ADDR)
    else:ans=c.call(h,args=(value,),clobber=value,ecx=PAIR_ADDR+0x200)
    return complete(c,ans)
def template(r):
    v=bytearray(r.randbytes(REGION))
    put(v,NODE-ORIGIN,VT);put(v,VT+20-ORIGIN,MODE);return v
def allocation(n):return [('pmr',n,4),('enter',1),('new',n),('leave',1)]
def expected(raw,h,args):
    value,avail,level=args;b=bytearray(raw);logs=[('enter',0)];ret=0;stores=[]
    if h==CHANGE:
        f=get(b,F)
        if not f&0xc0:
            f=f&~0xa0|0x140
            put(b,L,value);put(b,F,f);logs.extend([('put',L,value),('put',F,f)])
        if f&0x100:
            ret=3;logs.append(('check',avail))
            if avail:logs.extend([('current',),('mode',level)])
            if not avail or level<=1:
                put(b,F,f&~0x100);logs.append(('put',F,f&~0x100))
    elif h==SEND:
        if not get(b,PAIR+0x11fc):
            packet=word(4)+word(value)+word(get(raw,PAIR+0x48)+3)
            b[SHADOW:SHADOW+12]=packet
            logs+=allocation(12)+[('append',0xeb4,packet.hex()),('event',packet.hex()),('notify',)]
            stores=[(0,4,0),(4,4,0),(8,4,0),(0,8,int.from_bytes(packet[:8],'little')),(8,4,get(packet,8))]
    else:
        check(h==ALLOC,'unknown')
        b[SHADOW:SHADOW+16]=bytes(16)
        return bytes(b),BLOCK,tuple(allocation(16)),tuple((x,4,0)for x in range(0,16,4))
    logs.append(('leave',0))
    return bytes(b),ret,tuple(logs),tuple(stores)
def encode(z):return z[0]+repr(z[1:]).encode()
def direct(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():attach(c)
    for h in (CHANGE,SEND,ALLOC):
        k=hex(h)
        if k not in plan['procedures']:continue
        row=plan['procedures'][k];r=keyed(seed,'pair-live/'+k);stats=Counter()
        hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256()
        trace={};length={}
        for m,c in cpus.items():
            p=c.addr[h];bound=row['length']
            if m!='R':
                size=c.img.procs[p][0][1]
                if h!=SEND:check(size==row['pdb'],'wrong activation PDB')
                else:bound=size
            length[m]=bound;trace[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+bound-1)
        for j in range(n):
            buf=template(r)
            bits=((j%16)<<5);side=(j//2)%2
            put(buf,F,get(buf,F)&~0x1e0|bits);put(buf,PAIR+0x11fc,side)
            put(buf,PAIR+0x48,(-3,0,1,29,0xfffffffd,0x7ffffffc,0x80000000,r.randrange(1<<20))[j%8])
            args=(r.getrandbits(32),j//16%2,(-2147483648,-1,0,1,2,3,2147483647)[j//32%7])
            state=bytes(buf);goal=expected(state,h,args);truth.update(encode(goal));stats['mask'+str(bits)]+=1
            stats['side'+str(side)]+=1
            if h==CHANGE:
                stats['answer'+str(goal[1])]+=1
                if ('check',0)in goal[2]:stats['missing']+=1
                if ('mode',args[2])in goal[2]:stats['mode'+str(args[2])]+=1
            for m,c in cpus.items():
                c.write(ORIGIN,state);v=execute(c,h,args)
                hashes[m].update(encode(v))
                if v!=goal:
                    detail=dict(i=j,offset=mismatch(goal[0],v[0]),expected=goal[1:],observed=v[1:],same_except_stores=v[:3]==goal[:3])
                    check(m!='R','model disagreement '+str((k,detail)))
                    q=errors.setdefault(k,{}).setdefault(m,dict(first=detail,n=0,state=0,width_only=0));q['n']+=1
                    q['state']+=v[0]!=goal[0];q['width_only']+=v[:3]==goal[:3]
        blocks={}
        for m,c in cpus.items():c.v.hook_del(trace[m]);blocks[m]=c.seen(h,length[m])
        obs[k]=dict(cases=n,failures=len(errors.get(k,{})),models=['query, status and event observers, OS and reference heap'],
            hashes={m:t.hexdigest()for m,t in hashes.items()},expected=truth.hexdigest(),paths=stats,blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=len(obs)*n,invocations=sum(c.calls for c in cpus.values()),failures=len(errors)),observations=obs,differences=errors)
# Exercise the selector's actual immediate pushes, the call and its conditional branch.
CHOICES={4:0x5164fa,5:0x5164f6,6:0x5164f2}
RETURN=0x516501
TOP=STACK-2048
def caller(c,reference):
    if c.mode!='R':
        for page in (0x516000,0x563000):
            c.v.mem_map(page,4096,UC_PROT_READ|UC_PROT_EXEC)
            c.v.mem_write(page,reference.read(page,4096))
    check((get(c.read(0x5164fd,4))+RETURN)&MASK==CHANGE and
          c.read(0x5164f2,23)==reference.read(0x5164f2,23),'caller span')
    c.fences=()
    def stop(v,ip,n,_):
        if ip in c.fences:v.emu_stop()
    for addr in (CHANGE,RETURN,0x516509,0x516681):c.v.hook_add(UC_HOOK_CODE,stop,begin=addr,end=addr)
def client(c,params):
    value,avail,level=params
    prepare(c,CHANGE,avail,level);v=c.v
    regs=(ORIGIN+24,ORIGIN+64,ORIGIN+40,TOP+160)
    for i,b in zip(SAVED,regs):v.reg_write(i,b)
    for a,b in ((SP,TOP),(AX,0xa5000000),(CX,0x4591),(DX,0x4567),(x.UC_X86_REG_EFLAGS,2)):v.reg_write(a,b)
    v.mem_write(TOP,word(0x5cc5ba76))
    c.fences=(CHANGE,);v.emu_start(CHOICES[value],STOP,count=12)
    check(v.reg_read(IP)==CHANGE and v.reg_read(SP)==TOP-8 and c.read(TOP-8,8)==word(RETURN)+word(value),'selector argument')
    c.fences=(RETURN,);v.emu_start(c.addr[CHANGE],STOP,count=20000);c.calls+=1
    ret=v.reg_read(AX)
    check(v.reg_read(IP)==RETURN and v.reg_read(SP)==TOP and tuple(v.reg_read(i)for i in SAVED)==regs and
          c.read(TOP,4)==word(0x5cc5ba76),'selector callee')
    c.fences=(0x516509,0x516681);v.emu_start(RETURN,STOP,count=8);c.fences=()
    check(v.reg_read(IP)==(0x516681 if ret else 0x516509),'caller branch')
    return complete(c,ret)
def history(seed,n):
    plan,cpus=start();r=keyed(seed,'real-status-to-frame')
    check(hex(ALLOC)in plan['procedures'],'requires real allocation')
    for c in cpus.values():attach(c);caller(c,cpus['R'].img)
    hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256();hist=Counter();visits=Counter()
    for j in range(n):
        state=template(r);put(state,F,(get(state,F)&~0x1e0)|0x20);put(state,L,0x6000+j)
        before,params,out,ans,log,kind,_,_=build_event(r,5+j%7+12*(j//7),CONSUME,bytes(state))
        check(kind.startswith('delivered_')and log[1][0]=='alloc','need real submission')
        args=[(4+j%3,int(j%3!=0),1+j%2),(4+(j+1)%3,0,3),(4+(j+2)%3,1,4)]
        goal=[]
        for choice in args:
            action=expected(goal[-1][0]if goal else before,CHANGE,choice)
            goal.append(action);visits['return'+str(action[1])]+=1;visits['argument'+str(choice[0])]+=1
        active=goal[-1][0]
        check(get(active,F)==((get(before,F)&~0x1a0)|0x40),'pending bit should clear')
        out=paint(paint(out,F,get(active,F)|0x400),L,get(active,L))
        log=log[:2]+allocation(16)+log[2:]
        sequence=[(q,4,0)for q in range(0,16,4)]+[(q,8,int.from_bytes(out[SHADOW+q:SHADOW+q+8],'little'))for q in (0,8)]
        goal.append((out,ans,tuple(log),tuple(sequence)))
        for z in goal:truth.update(encode(z))
        for m,c in cpus.items():
            def run(i=0):
                v=[client(c,a)for a in args[i:]]
                v.append(execute(c,CONSUME,(0,0,0)))
                return v
            c.write(ORIGIN,before);observed=run()
            for i,(z,t)in enumerate(zip(observed,goal)):
                if z!=t:raise ValueError('pair caller '+str((j,m,i,mismatch(z[0],t[0]),z[1:],t[1:])))
                hashes[m].update(encode(z))
            c.write(ORIGIN,before);wrong=client(c,args[2]);check(wrong!=observed[0],'prediction not distinct')
            c.write(ORIGIN,before);check(run()==observed,'correction');hist['corrected']+=1
            mid=observed[0][0]
            c.write(ORIGIN,mid);check(run(1)==observed[1:],'middle');hist['midpoint']+=1
            c.write(ORIGIN,paint(before,F,get(observed[2][0],F)))
            check(client(c,args[0])[1]!=observed[0][1],'lost transition bits');hist['omitted_flags']+=1
            c.write(ORIGIN,paint(mid,L,get(before,L)))
            check(client(c,args[1])[0]!=observed[1][0],'lost local selection');hist['omitted_selection']+=1
            count=count_pos(0)
            c.write(ORIGIN,paint(observed[2][0],count,get(observed[3][0],count)))
            check(execute(c,CONSUME,(0,0,0))[0]!=observed[-1][0],'lost queue count');hist['omitted_pending']+=1
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=hist,
        caller=visits,differences={},hashes={m:x.hexdigest()for m,x in hashes.items()},expected=truth.hexdigest())
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
