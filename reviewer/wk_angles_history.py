"""Only compare executed callers' common outputs. No credit for the animation or camera functions."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_angles_probe import *
ACT=DATA+0x100;CMD=DATA+0xa00;VIEW=DATA+0xb00;RESULT=DATA+0xb40;BYTES=0xe00
OP={126:(TAN,0x4be56e),127:(ACOS,0x4be5c2),128:(ATAN,0x4be616)}
def sample(c,j):
    vm=c.v;sp=STACK-16384-16*(j%7)
    vm.reg_write(SP,sp);vm.reg_write(x.UC_X86_REG_EBP,sp+4096)
    vm.reg_write(x.UC_X86_REG_MXCSR,0x1f80);vm.reg_write(x.UC_X86_REG_FPCW,0x037f)
    vm.reg_write(x.UC_X86_REG_FPSW,0);vm.reg_write(x.UC_X86_REG_FPTAG,0xffff);vm.reg_write(x.UC_X86_REG_EFLAGS,2)
    return sp
def run_slice(c,p,q,sp):
    c.v.emu_start(p,q,count=500000)
    check(c.v.reg_read(IP)==q and c.v.reg_read(SP)==sp,'call site return')
def command(c,buf,j,op,source,dest):
    a,site=OP[op];c.write(DATA,buf);c.route.clear()
    if c.mode=='R':
        sp=sample(c,j);vm=c.v;vm.reg_write(x.UC_X86_REG_ESI,ACT);vm.reg_write(x.UC_X86_REG_EDI,CMD)
        run_slice(c,site,site+0x47,sp)
        want=paint(buf,ACT+44-DATA,get(buf,ACT+44-DATA)+16)
    else:
        c.call(2,args=(dest,source,op),pop=0,limit=500000,clobber=j)
        want=buf
    check(c.route==[a],'unary entry selection')
    out=c.read(dest,4)
    check(c.read(DATA,BYTES)==paint(want,dest-DATA,get(out)),'unintended state change')
    return out
def project(c,buf,j,angle):
    data=paint(buf,ACT+0x54-DATA,angle);c.write(DATA,data);c.route.clear()
    if c.mode=='R':
        # Compute the two inputs on the two sides of the view-matrix call.
        # No attempt to execute or emulate the graphics API itself.
        sp=sample(c,j);vm=c.v;vm.reg_write(x.UC_X86_REG_ESI,VIEW);vm.reg_write(x.UC_X86_REG_EDI,ACT)
        run_slice(c,0x535ad8,0x535b18,sp)
        distance=word(vm.reg_read(X0+3))
        run_slice(c,0x535c6b,0x535cce,sp-16)
        check(vm.reg_read(X0)&MASK==angle,'field of view changed')
        out=distance+c.read(sp-12,4);want=data
    else:
        c.call(3,args=(RESULT,VIEW,angle),pop=0,limit=500000,clobber=j)
        out=c.read(RESULT,8);want=data[:RESULT-DATA]+out+data[RESULT-DATA+8:]
    check(c.route==[TAN] and c.read(DATA,BYTES)==want,'projection outputs')
    return out
def replay(seed,n):
    plan,cpu=start();rng=keyed(seed,'projection/angles')
    wanted=hashlib.sha256();dig={m:hashlib.sha256()for m in cpu};counts=Counter()
    for m,c in cpu.items():
        if m!='R':c.addr[2]=c.img.symbols['_apply_angle'];c.addr[3]=c.img.symbols['_project_view']
        c.route=[]
        def hit(v,p,n,x):
            cpu[x[0]].route.append(x[1])
        for a,site in OP.values():
            at=c.addr[a];c.v.hook_add(UC_HOOK_CODE,hit,(m,a),begin=at,end=at)
    for j in range(n):
        b=bytearray(rng.randbytes(BYTES));op=126+j%3
        x0=single(fbits(rng.uniform(-.95,.95)));mask=(j//3)%4
        src=ACT+0x470 if mask&2 else CMD+12
        dst=ACT+0x474 if mask&1 else CMD+8
        struct.pack_into('<HHHHff',b,CMD-DATA,op,16,0,mask,10005.,10004.)
        put(b,src-DATA,fbits(x0));put(b,ACT+44-DATA,16)
        width=320+j*7;height=239+j*9
        put(b,VIEW+8-DATA,width);put(b,VIEW+12-DATA,height)
        fov=fbits(rng.uniform(.2,2.9));predicted=fbits(single(fov)*.75)
        slope=single(fbits(math.tan(single(fov)/2)))
        first=word(fbits(NUMERIC[OP[op][0]][1](x0)))
        second=word(fbits((height//2)/slope))+word(fbits(width/height))
        wanted.update(first+second)
        for m,c in cpu.items():
            flag(c,(j//12)%2)
            a=command(c,bytes(b),j,op,src,dst)
            check(a==first,'animation arithmetic')
            y=project(c,bytes(b),j,fov);check(y==second,'camera arithmetic')
            # Both clients are replayed after a different command input and a wrong field of view.
            alternate=paint(b,src-DATA,fbits(-x0))
            neg=command(c,alternate,j,op,src,dst)
            other=project(c,bytes(b),j,predicted)
            check(neg!=first and other!=second,'bad prediction not distinguished')
            a1=command(c,bytes(b),j,op,src,dst)
            y1=project(c,bytes(b),j,fov)
            check(a1==first and y1==second,'replay diverged')
            dig[m].update(a1+y1);counts.update(['corrected_angles','corrected_view','different_angle','different_view','mask_'+str(mask),'op_'+str(op)])
    hashes={m:d.hexdigest()for m,d in dig.items()}
    check(set(hashes.values())=={wanted.hexdigest()},'caller transcripts')
    return dict(summary=dict(roots=3,cases=2*n,windows=n,invocations=18*n,failures=0),history=counts,differences={},
        expected=wanted.hexdigest(),hashes=hashes,additional_credit=0,scope='Numeric calls only. Input resolution and instruction offset on the retail side checked independently. No matrix creation.')
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
