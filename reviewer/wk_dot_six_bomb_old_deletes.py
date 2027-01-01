import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
from deployment_inputs import *
import deployment_probe as legacy
SELECTED=(0x417060,0x417e70,0x41aa60,0x4244c0)
def prepare(c,plan):
    stock.setup(c)
    c.regions.extend([(BASE,old.EXTENT),(STAT_A,0x240)])
    def event(vm,p,n,key):
        if key==DISPOSE:c.callsites.append(('dispose',vm.reg_read(CX)))
        if key==CREATE:
            sp=vm.reg_read(SP);check(get(c.read(sp+32,4))==0,'unexpected direct output')
    for k in (DISPOSE,CREATE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    tables={0x5a8ca0:('BombSanaeInf',0x417060),0x5a8d5c:('BombMarisaInf',0x417e70),0x5a9320:('BombSakiInf',0x4244c0)}
    ref=c.img if c.mode=='R'else Image(Path('/reference/original.exe'))
    for t,(owner,root) in tables.items():
        check(ref.ptr(t)==root and t in ref.reloc,'archived true original deleting slot')
        if c.mode=='R':c.addr[t]=t
        else:
            native=c.img.symbols['??_7'+owner+'@@6B@'];check(native in c.img.reloc and c.img.code(c.img.ptr(native)) and [x[1]for x in c.img.procs[c.img.ptr(native)]]==[38],'actual real native class provides same historical deleting boundary')
            c.addr[t]=native
    # The original archived direct call shares 252-byte teardown with another role.
    # Native candidate Marisa table has the same real body; no fabricated table or method.
    c.guard=c.addr[GUARD];c.mutex[c.guard]=2
    for p,n in [(c.guard,48),(c.addr[NOTICE],0x22f4),(c.addr[SCENE],4),(c.addr[SIDES],120)]:side_ops.write_pages(c,p,n)
    c.regions[OWNER]=(BASE,312+32)
    c.regions.extend([(CONTROL,0x200),(STATUS,0x400),(ENEMIES,0x200),(c.addr[NOTICE],0x22f4),(BOARD,0x100),(c.guard,48)])
    c.ticket=None
    if c.ticket:side_ops.write_pages(c,c.ticket,12)
    c.releases=[];c.touch=[];c.load_order=[]
    def memory(v,k,p,n,val,_):
        offset=p-CLOCK_OWNER
        if k==UC_MEM_READ:
            if n==4 and offset in (4,0xc4):c.load_order.append(('r',offset))
            return
        if not 0<=offset<=c.width-n:c.bad.append(('owner',offset,n))
        c.touch.append((offset,n))
        if offset in (0,4,0xc8,0xf0,0xfc,0x120,0x12c):c.load_order.append(('w',offset))
    c.v.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,memory,begin=BASE,end=BASE+343)
    def watch(vm,p,n,k):
        sp=vm.reg_read(SP);owner=vm.reg_read(CX)
        if k in (0x46338c,0x4633ed):
            ret,handle,size=struct.unpack('<III',c.read(sp,12))
            check(handle==CLOCK_OWNER and c.img.code(ret)and not c.releases,'unknown deletion')
            if k==0x46338c:check(size==c.width,'wrong allocation width')
            else:check(c.read(c.guard+40,8)==word(41)+word(1),'storage not guarded')
            check(get(c.read(handle,4))==c.addr[TABLE],'table still live during release')
            c.releases.append('sized'if k==0x46338c else 'unsized')
            c.callsites.append(('release',k,handle,size if k==0x46338c else 0))
            if k==0x46338c or c.mode=='R':
                vm.reg_write(AX,0x5537a9cf);vm.reg_write(DX,0x20d00d00);vm.reg_write(CX,0x948f3022)
                vm.reg_write(SP,sp+4);vm.reg_write(IP,ret)
        elif k in (0x4cb830,0x4cb7a0,0x4bb8d0):
            if k==0x4bb8d0:check(owner==c.addr[NOTICE],'request receiver')
            c.callsites.append(('notification'if k==0x4bb8d0 else 'immediate'if k==0x4cb7a0 else'delayed',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==0x4ed4a0:c.callsites.append(('bind',owner,get(c.read(sp+4,4))))
        elif k==0x4ed3d0:c.callsites.append(('amount',owner,*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==0x515200:c.callsites.append(('panel',owner))
        elif k==0x4ed640:c.callsites.append(('destroy',owner))
        elif k in DELETES:c.callsites.append(('drop',owner,k,get(c.read(sp+4,4))))
        elif k in (0x40d030,0x418420,0x41f3e0,0x4298c0,0x418490):c.callsites.append(('retire',owner,k))
    for k in (0x46338c,0x4633ed,0x4cb830,0x4cb7a0,0x4bb8d0,0x4ed4a0,0x4ed3d0,0x515200,0x4ed640,*SELECTED):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,watch,k,begin=p,end=p)
    return c

def test(seed,n):
 legacy.ALL_NEW=SELECTED
 legacy.prepare=prepare
 return legacy.run(seed,n)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
