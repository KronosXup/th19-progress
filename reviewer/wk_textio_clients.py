"""Isolated native calling contexts: one full scalar dispatch and two bounded paths.
No code or operands are changed. Each CPU executes its own callee at the observed boundary."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_textio_probe import *
SP0=STACK-2304;FRAME=SP0+512;END_LENGTH=0x437a00
SITES={UNITS:(0x4380d0,0x4380f3),TAG:(0x440f30,0x440f88),PACK:(0x440bd0,0x440be2)}
def build(c,original,h):
    c.v.hook_del(c.hook);c.index=None;c.steps=[]
    if h==PACK:W.setup(c)
    else:
        c.log=[];c.outer=[]
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK))
    if c.mode!='R':
        pages={UNITS:[0x437000,0x438000,0x441000],TAG:[0x440000,0x441000,0x5c3000],PACK:[0x440000]}[h]
        for p in pages:
            c.v.mem_map(p,4096,UC_PROT_READ|(UC_PROT_EXEC if p<0x500000 else 0))
            c.v.mem_write(p,original.read(p,4096))
    def visit(v,p,n,_):
        if p==c.index:v.emu_stop();return
        c.steps.append(p)
    c.v.hook_add(UC_HOOK_CODE,visit)
def reach(c,pc,target):
    c.steps.clear();c.index=target;c.v.emu_start(pc,STOP,count=100000)
    check(c.v.reg_read(IP)==target,'calling context stopped at '+hex(c.v.reg_read(IP)))
    c.index=None
def run(seed,n):
    plan=load('plan');results={m:hashlib.sha256()for m in 'RAB'};stats=Counter()
    for h in SITES:
        cs={m:Raw(m,plan)for m in 'RAB'}
        for c in cs.values():build(c,cs['R'].img,h)
        r=keyed(seed,'client/'+hex(h))
        for j in range(n):
            b,params,out,ret,log,edges,reads=sample(r,h,j if h==UNITS else j%30 if h==PACK else 1024+j,Counter())
            initial=bytearray(b);want=bytearray(out)
            if h==UNITS:
                text=[b'\xe0\xa0\x80',b'\xf0\x9f\x90\x89',b'\x81X',b'A\0BC',b'\xc0x',b'\xe4\xb8\xad\xe6\x96\x87',b''][j%7]
                p=INPUT;W.fill(initial,p,text+b'\0');want=initial.copy();k=-1 if (j//7)%2 else len(text)
                lim=text.find(0)if k<0 and b'\0'in text else len(text)
                ret=length(text[:lim],True)[0];W.write(want,X+12,ret)
                stack=word(STOP)+word(p)+word(k);args=(p,lim)
                stats['terminated'if k<0 else'explicit']+=1
            elif h==TAG:
                a,flag=params['args'];index=j%23
                W.fill(initial,INPUT+index,bytes([a&255]));W.fill(want,INPUT+index,bytes([a&255]))
                stack=b''.join(map(word,[STOP,INPUT,ord('b'),0,flag,index]));args=(a&255,flag)
                stats['marker'if flag&255 else'plain']+=1
            else:
                args=(*params['args'][:2],0)
                W.write(initial,W.Y,args[1]);W.write(want,W.Y,args[1])
                stack=word(STOP);stats['bit_array']+=1
            edge=r.randbytes(16)
            for m,c in cs.items():
                v=c.v;c.entry=h;begin(c,bytes(initial),edge);c.log.clear()
                v.mem_write(SP0-1024,bytes(1824));v.mem_write(SP0,stack)
                for i,reg in enumerate(SAVED):v.reg_write(reg,0xa2123456+i*4)
                v.reg_write(x.UC_X86_REG_EFLAGS,2);v.reg_write(SP,SP0);v.reg_write(CX,X)
                if h==PACK:
                    v.reg_write(x.UC_X86_REG_EBP,FRAME);v.reg_write(x.UC_X86_REG_EDI,X)
                    v.reg_write(x.UC_X86_REG_ESI,INPUT);v.reg_write(AX,ord('o'))
                    v.mem_write(FRAME-20,word(4)+word(W.Y-4))
                pc,site=SITES[h]
                reach(c,pc,h)
                sp=v.reg_read(SP);saved=tuple(v.reg_read(reg)for reg in SAVED)
                check(c.steps[-1]==site and c.read(sp,4+len(args)*4)==b''.join(map(word,[site+5,*args])),'missing actual call or bad arguments')
                if h!=UNITS:check(v.reg_read(CX)==X,'wrong writer')
                reach(c,c.addr[h],site+5)
                check(c.steps[0]==c.addr[h]and saved==tuple(v.reg_read(reg)for reg in SAVED),'register change')
                check(v.reg_read(SP)==sp+4*(1+(0 if h==UNITS else len(args))),'caller cleanup')
                if h==UNITS:
                    check(v.reg_read(AX)==ret,'size return')
                    reach(c,site+5,END_LENGTH)
                    check(v.reg_read(CX)==X and c.read(v.reg_read(SP),8)==word(0x438106)+word(ret),'reserved capacity argument')
                elif h==TAG:
                    reach(c,site+5,STOP)
                    check(v.reg_read(SP)==SP0+24 and v.reg_read(AX)&255==1 and c.read(0,4)==word(MASK),'typed return')
                else:check(v.reg_read(SP)==SP0,'array cleanup')
                check(not c.outer and tuple(c.log)==log and c.read(W.MEM-16,W.SIZE+32)==edge+bytes(want)+edge,'caller state')
                results[m].update(bytes(want)+repr((args,c.log,ret)).encode())
    hashes={m:h.hexdigest()for m,h in results.items()}
    return dict(summary=dict(roots=3,cases=3*n,invocations=9*n,failures=0),history=stats,sites=SITES,
                hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
