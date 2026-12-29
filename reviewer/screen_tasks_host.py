"""Derived by screen_tasks_environment, identical renderer, additional isolated task and storage locks."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_probe import *
def setup(c,task_hook,task_write):
    v=c.v;g=c.addr[GRAPH]
    for base,n in [(0,4096),(BANK&~4095,8192),(RING&~4095,4096)]:v.mem_map(base,n,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,8192,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(PORT,b'\xcc'*8192)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    for k,n in [(GRAPH,G),(RNG,24),(LOCK,48)]:
        lo=c.addr[k];check(lo>=c.img.code_end,'nonwritable location')
        v.mem_protect(lo&~4095,((lo+n+4095)&~4095)-(lo&~4095),UC_PROT_READ|UC_PROT_WRITE)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'speed reference')
    c.logs=[];c.bad=[];c.trace=[];c.depth=0;c.held=False;c.os=Counter()
    def guard(vm,t,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.task_mode:return task_write(c,p,n,val)
        if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:return
        for base,size,region in c.allowed:
            if base<=p and p+n<=base+size:
                c.trace.append((region,p-base,n,val&((1<<(8*n))-1)))
                return
        c.bad.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    def observe(vm,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if c.task_mode:return task_hook(c,k)
        if k in (ENTER,LEAVE):
            check(get(c.read(sp+4,4))==c.addr[LOCK],'foreign lock')
            c.depth+=1 if k==ENTER else -1
            check(c.depth==int(k==ENTER),'lock depth')
            c.logs.append((k,))
        elif k==NEXT:
            check(cx==c.addr[RNG],'foreign RNG')
            c.logs.append((k,get(c.read(cx+4,4)),c.read(OBJ+0x30,20).hex()))
        elif k==TICK:
            check(cx==OBJ+0x30,'foreign tick')
            c.logs.append((k,c.read(OBJ+0x18,44).hex()))
        elif k==DRAW:
            c.logs.append((k,c.read(cx,16).hex(),v.reg_read(DX)))
        else:
            count=2 if k==PROJ else DEVICE[k]
            args=list(struct.unpack('<'+'I'*count,c.read(sp+4,4*count)))
            if k==PROJ:args=[val-g for val in args]
            else:
                check(args[0]==DEV,'device receiver')
                if k in (44,47):args[-1]-=g
                if k==83 and args[1]==5:
                    check(args[2]==2 and args[4]==20 and sp<args[3]<=STACK-80,'vertex count or stride')
                    args[3]=c.read(args[3],80).hex()
            ptr=get(c.read(g+0x904,4))-g
            check(ptr in ACTIVE,'invalid view')
            c.logs.append((k,tuple(args),c.read(ANM+0xc0,20).hex(),ptr,get(c.read(g+0x908,4)),c.read(BANK,20).hex(),c.read(COUNT,4).hex(),c.read(RING,8).hex()))
            v.reg_write(CX,0x12340000|len(c.logs));v.reg_write(DX,0xbcde0000|len(c.logs))
            v.reg_write(AX,c.reply);v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,get(c.read(sp,4)))
    for k in (ENTER,LEAVE,NEXT,TICK,DRAW,PROJ,*DEVICE):
        if k in DEVICE:
            p=PORT+8*k;c.addr[p]=p
        else:p=c.addr[k]
        v.hook_add(UC_HOOK_CODE,observe,k,begin=p,end=p)
    if c.mode=='R':
        def os(v,p,n,k):
            sp=v.reg_read(SP)
            if k:
                actual=get(c.read(sp+4,4))-8
                if c.task_mode:
                    check(actual in (0x62ad18,0x62ad48)and (actual in c.held_tasks)==(k==2),'OS task lock mismatch')
                    if k==1:c.held_tasks.append(actual)
                    else:check(c.held_tasks.pop()==actual,'out-of-order native release')
                else:
                    check(actual==LOCK and c.held==(k==2),'OS lock mismatch')
                    c.held=k==1
            c.os[k]+=1
            v.reg_write(AX,41 if not k else 0);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
        for j,name in enumerate(KERNEL):
            q=[a for a,item in c.img.imports.items()if item==('kernel32.dll',name)]
            check(len(q)==1,'OS entry')
            p=NATIVE+16*j;v.mem_write(q[0],word(p));v.hook_add(UC_HOOK_CODE,os,j,begin=p,end=p)
