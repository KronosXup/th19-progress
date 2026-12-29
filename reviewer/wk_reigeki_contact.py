"""Replay the exact AREA slice of laser-1 on the linked EX code and check its historical digest."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import laser_probe as L
def observe(c):
    a=c.addr[L.SIDES];v=c.v
    check(get(c.read(c.addr[L.TABLE],4))==c.addr[L.SPEED],'speed pointer')
    v.mem_protect(a&~4095,((a+120+4095)&~4095)-(a&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(L.AREA_PORT&~4095,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.hook_del(c.hook);p=c.addr[L.AREA]
    v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+180)
    def touched(vm,op,z,n,x,_):
        check((STACK-65536<=z and z+n<=STACK)or(L.B<=z and z+n<=L.B+L.LEN),'write out of bounds')
    def target(vm,z,n,_):
        sp=vm.reg_read(SP);obj=vm.reg_read(CX)
        check(obj in L.SLOTS and len(c.actions)<20 and p<=get(c.read(sp,4))<p+181,'unexpected callback')
        args=struct.unpack('<4I',c.read(sp+4,16));snap=c.read(L.B,L.LEN)
        c.actions.append(('contact',obj,args,L.state(snap,obj)))
        update=c.commands['redirect'][obj]
        if update is not None:
            check(L.u(snap,L.M+0x34)<4,'nested cursor')
            c.write(L.cursor(snap),word(update))
        vm.reg_write(CX,0x11330000);vm.reg_write(DX,0x22117700);vm.reg_write(AX,c.commands['radii'][obj])
        vm.reg_write(X0,0x7fc13355);vm.reg_write(X0+1,0x7fc100ff);vm.reg_write(X0+2,0x7f817788)
        vm.reg_write(SP,sp+20);vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,touched)
    v.hook_add(UC_HOOK_CODE,target,None,begin=L.AREA_PORT,end=L.AREA_PORT)
def replay(seed,n):
    plan,cpus=start();h=hex(L.AREA)
    for c in cpus.values():observe(c)
    rng=keyed(seed,h);expected=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    stats=Counter()
    for j in range(n):
        b,s,params,commands,ret,speed,enabled,after,sides,events,tags=L.fixture(rng,L.AREA,j,None)
        want=L.encode(after,sides,events,ret)
        stats.update(tags);stats.update(e[0]for e in events);expected.update(want)
        edge=rng.randbytes(16)
        for m,c in cpus.items():
            c.commands=commands;c.actions=[];c.write(L.B-16,edge+b+edge)
            for k,data in [(L.SIDES,bytes(s)),(L.SPEED,word(speed)),(L.TABLE,word(c.addr[L.SPEED]if enabled else 0))]:
                c.v.mem_write(c.addr[k],data)
            result=c.call(L.AREA,**params,clobber=j)
            got=L.encode(c.read(L.B,L.LEN),c.read(c.addr[L.SIDES],120),c.actions,result)
            check(got==want and c.read(L.B-16,16)==edge==c.read(L.B+L.LEN,16),'contact regression '+m+' '+str(j))
            hashes[m].update(got)
    blocks={m:c.seen(L.AREA,plan['procedures'][h]['length']if m=='R'else c.img.procs[c.addr[L.AREA]][0][1])for m,c in cpus.items()}
    return dict(cases=n,paths=stats,expected=expected.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},failures=0,
                models=plan['procedures'][h]['details']['models'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
