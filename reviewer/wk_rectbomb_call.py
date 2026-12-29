"""Check the horizontal submitter at the exact 4EEB30 call site. No device API is entered."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_rectbomb_probe import *
PC=0x4eecbc
SITE=0x4eecce
SP0=STACK-2400;FRAME=SP0+600
def setup(c,plan,ref):
    init(c,plan)
    if c.mode!='R':
        for a in (0x4ee000,0x4bb000):
            c.v.mem_map(a,4096,UC_PROT_READ|UC_PROT_EXEC);c.v.mem_write(a,ref.read(a,4096))
        check(not c.img.base<=NOTICE<c.img.base+len(c.img.data),'overlapping views')
        c.v.mem_map(NOTICE&~4095,0x3000,UC_PROT_READ|UC_PROT_WRITE)
        c.q=NOTICE
    def stop(vm,p,n,_):
        if p==c.until:vm.emu_stop()
    for p in (PAN,SITE+5):c.v.hook_add(UC_HOOK_CODE,stop,begin=p,end=p)
def run(seed,n):
    plan,cs=start();r=keyed(seed,'position/71');hs={m:hashlib.sha256()for m in cs};stats=Counter()
    for c in cs.values():setup(c,plan,cs['R'].img)
    lifetime={71:struct.unpack('<h',cs['R'].read(TIMES+20*71,2))[0]}
    for j in range(n):
        b=queue(r,j,71);a=f(r.choice([-192.,192.,0.,-0.,0.192,-0.192,r.uniform(-250,250)]))
        v=int(f(f(a*1000.)/192.))&MASK
        expect=expected_queue(b,71,v,lifetime,stats)
        for m,c in cs.items():
            c.entry=PAN;c.writes=[];c.events=[];vm=c.v
            vm.mem_write(c.q,b);vm.mem_write(O+0x650,word(fbits(a)))
            vm.mem_write(FRAME-4,word(O));vm.mem_write(SP0,word(0x42521831))
            vm.reg_write(SP,SP0);vm.reg_write(x.UC_X86_REG_EBP,FRAME);vm.reg_write(x.UC_X86_REG_MXCSR,0x1f80)
            c.until=PAN;vm.emu_start(PC,STOP,count=30)
            check(vm.reg_read(IP)==PAN and vm.reg_read(CX)==NOTICE and vm.reg_read(SP)==SP0-8 and
                 vm.reg_read(X0+2)&MASK==fbits(a) and c.read(SP0-8,8)==word(SITE+5)+word(71),'caller setup')
            saved=[vm.reg_read(k)for k in SAVED]
            c.until=SITE+5;vm.emu_start(c.addr[PAN],STOP,count=4000)
            check(vm.reg_read(IP)==SITE+5 and vm.reg_read(SP)==SP0 and g(c,SP0)==0x42521831 and
                  [vm.reg_read(k)for k in SAVED]==saved,'ABI restoration')
            check(c.events==[('notice',71,v)]and c.read(NOTICE,QUEUE_SIZE)==expect,'queue consumer')
            hs[m].update(expect+repr((c.writes,c.events)).encode())
    out={m:t.hexdigest()for m,t in hs.items()};check(len(set(out.values()))==1,'write order')
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=0),hashes=out,expected=out['R'],history=stats,differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
