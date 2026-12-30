"""Diagnostic of 549830 from entry to just after its call to 537750.
Stop the original CPU at 5498A5 without changing the executable. No parent credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_gauge_rows_probe import *
MASTER=0x549830;AFTER=0x5498a5
PLAYER=DATA+0x41000;Q=DATA+0x30000;OWNER=DATA+0x3a000;CHARGE=OWNER+0x80
RESERVE_INDEX=0x40ff90
def configure_call(c):
    setup(c)
    c.v.mem_map(POOL+0x6000,((mark(CAPACITY)+4095)&~4095)-0x6000,UC_PROT_READ|UC_PROT_WRITE)
    c.regions[0]=(POOL,mark(CAPACITY))
    for p,n in [(SCENE_PTR,4),(SIDE_ARRAY,120),(SECONDARY_PTR,4)]:protect(c,c.addr[p],n)
    c.regions.extend([(SCENE,0x500),(PROFILE,0x400),(c.addr[SIDE_ARRAY],120),(c.addr[SCENE_PTR],4),
                      (c.addr[SECONDARY_PTR],4),(SECONDARY+0x197b8,4),(EXTRA,0x300),(TEMPLATE,22*WIDTH),
                      (Q,0x903c),(OWNER,0x100),(PLAYER,0x14c48)])
    if c.mode!='R':c.addr[MASTER]=c.img.symbols['?apply_life_loss@Player@@QAEXXZ']
    else:
        code=c.read(AFTER-5,5)
        check(code[0]==0xe8 and AFTER+signed(get(code,1))==LOSS,'wrong retail boundary')
    def watch(v,p,n,k):
        sp=v.reg_read(SP)
        if k==CREATE:
            a=struct.unpack('<8I',c.read(sp+4,32))
            c.trace.append(('request',v.reg_read(CX),*a[2:]))
        else:c.trace.append((hex(k),v.reg_read(CX)))
    for h in [CREATE,LOSS,LIFE,RESERVE_INDEX]:
        p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,watch,h,begin=p,end=p)
def make_case(seed,j):
    raw,gl,params,info=fixture(seed,j,LOSS)
    state=list(raw);r=keyed(seed,'consume-call/'+str(j))
    q=bytearray(r.randbytes(0x903c));p=bytearray(r.randbytes(0x14c48));owner=bytearray(r.randbytes(0x100))
    put(p,0x14c44,OWNER);struct.pack_into('<3f',p,0x68c,r.randrange(640),r.randrange(480),0.)
    put(owner,0x28,Q);put(owner,0x2c,PROFILE+info['slot']);put(owner,0x34,CHARGE if j%3 else 0)
    put(owner,0x80+0x38,127+j)
    put(q,0x10,ORIGIN)
    cursor=(0,1,1023,1022,511)[j%5];put(q,0x20,cursor)
    valid=(0,1,2,5,1024)[(j//2)%5]
    for i in range(1024):
        h=0x650000+(i%6) if i<valid else 0x660000 if j%3 else 0
        put(q,0x24+4*((cursor+i+1)%1024),h)
    bank=bytearray(state[3]);put(bank,0x20c,22);put(bank,SCRIPTS-ORIGIN+4*21,get(bank,SCRIPTS-ORIGIN+4*18))
    templ=bytearray(state[16]);templ.extend(bytes(WIDTH));templ.extend(templ[18*WIDTH:19*WIDTH])
    put(templ,21*WIDTH+0x28,21);struct.pack_into('<h',templ,21*WIDTH+0x45c,21)
    state[3],state[16]=bytes(bank),bytes(templ)
    state.extend([bytes(q),bytes(owner),bytes(p)])
    return tuple(state),gl,params,dict(info,cursor=cursor,valid=valid)
def evaluate(c,case):
    raw,gl,params,info=case
    prep=list(raw);prep[9]=translate(raw[9],SIDE_ARRAY,c.addr[SIDE_ARRAY])
    start_frame(c,tuple(prep),gl);c.trace=[]
    if c.mode=='R':
        # Normal R entry register image. Only the end address differs from a standalone call.
        v=c.v;sp=STACK-256;v.mem_write(sp-256,bytes(256)+word(STOP))
        for reg,val in [(SP,sp),(CX,PLAYER),(AX,0),(DX,0),(x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80)]:
            v.reg_write(reg,val)
        c.calls+=1;v.emu_start(MASTER,AFTER,count=2000000)
        check(v.reg_read(IP)==AFTER,'missed consumer boundary')
    else:c.call(MASTER,PLAYER,limit=2000000)
    check(not c.bad and not c.held and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unbalanced memory or guard')
    data=[c.read(p,n)for p,n in c.regions];data[9]=translate(data[9],c.addr[SIDE_ARRAY],SIDE_ARRAY)
    return (tuple(data),tuple(c.callsites),None),tuple(c.trace)
def validate_caller(case,value):
    before,gl,params,info=case;wanted=expected(case)
    (after,events,_),steps=value
    player=before[19];actor=bytearray(before[18]);queue=bytearray(before[17])
    cursor=info['cursor'];serial=get(before[2])
    if get(actor,0x34):put(actor,0xb8,get(actor,0xb8)-20)
    actions=[(hex(RESERVE_INDEX),Q)]
    # 40FF90 returns the prior position when the new slot is empty or
    # resolves. Only a nonzero stale token is erased and skipped.
    success=False
    for _ in range(1024):
        index=cursor;cursor=(cursor+1)%1024
        put(queue,0x20,cursor);token=get(queue,0x24+4*cursor)
        if token==0 or 0x650000<=token<0x650006:
            success=True
            break
        put(queue,0x24+4*cursor,0)
    if success:
        serial=((serial+1)&65535)or 1
        put(queue,0x24+4*index,serial<<16|24)
        actions.append(('request',ORIGIN,21,PLAYER+0x68c,0,MASK,0,0))
    actions.append((hex(LOSS),PROFILE+info['slot']))
    if info['present']:actions.append((hex(LIFE),SCENE+info['row']))
    check(steps==tuple(actions),'caller trace '+str((steps,actions)))
    check(after[17]==queue and after[18]==actor and after[19]==player,'caller or queue '+str((mismatch(after[17],queue),mismatch(after[18],actor),mismatch(after[19],player))))
    check(get(after[2])==serial and after[9]==wanted[0]and after[10]==wanted[1],'life debit')
def direct(seed,n):
    plan,cpu=start();stats=Counter();dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():configure_call(c)
    for j in range(n):
        case=make_case(seed,j)
        for m,c in cpu.items():
            try:value=evaluate(c,case)
            except Exception as exc:raise ValueError((j,m,str(exc),c.trace,c.callsites[-4:]))from exc
            if m=='R':
                validate_caller(case,value);ref=value
                stats['created'if any(k[0]=='request'for k in value[1])else'exhausted']+=1
                stats['scene' if case[-1]['present']else'no_scene']+=1
            check(ref==value,'caller divergence '+str((m,j,reason(ref[0],value[0]),ref[1],value[1])))
            dig[m].update(digest(value))
    hashes={m:h.hexdigest()for m,h in dig.items()};check(len(set(hashes.values()))==1,'consumer hash mismatch')
    return dict(summary=dict(roots=0,cases=n,invocations=n*3,failures=0),interval=['0x549830','0x5498a5'],paths=stats,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
