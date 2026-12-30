"""The two real initialization calls and four by-value callers. Restore the unselected track as well."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_vector_ops_probe import *
def run(seed,n):
    q=replay(seed,n)
    p,cpus=start();rng=keyed(seed,'two adjacent movement tracks')
    true=hashlib.sha256();actual={m:hashlib.sha256()for m in cpus}
    history=Counter(q['history']);position=0x30c;end=position+208;size=end+32
    for m,c in cpus.items():
        if m!='R':c.addr[2]=c.img.symbols['_reset_tracks']
        c.seq=[]
        def enter(v,ip,l,c):c.seq.append(v.reg_read(CX))
        c.v.hook_add(UC_HOOK_CODE,enter,c,begin=c.addr[TRACK],end=c.addr[TRACK])
    for j in range(n):
        buf=bytearray(rng.randbytes(size));buf[position+104+j%104]=1
        middle=buf[:position]+bytes(104)+buf[position+104:]
        want=buf[:position]+bytes(208)+buf[end:]
        true.update(middle+want+want)
        for m,c in cpus.items():
            c.write(DATA,buf);c.seq.clear()
            if m=='R':
                # 411581 is the first CALL; ESI and ECX still refer to the owner and absolute track.
                vm=c.v;sp=STACK-4096-4*(j%16);vm.reg_write(SP,sp)
                vm.reg_write(x.UC_X86_REG_ESI,DATA);vm.reg_write(CX,DATA+position)
                vm.emu_start(0x411581,0x411591,count=128)
                check(vm.reg_read(IP)==0x411591 and vm.reg_read(SP)==sp and vm.reg_read(x.UC_X86_REG_ESI)==DATA,'owner stack')
            else:
                c.call(2,args=(DATA+position,),pop=0,clobber=j,limit=128)
            pair=c.read(DATA,size)
            check(pair==want and c.seq==[DATA+position,DATA+position+104],'not the two registered methods')
            c.write(DATA,buf)
            c.call(TRACK,DATA+position);seen=c.read(DATA,size)
            check(seen==middle,'first track overwrote relative')
            c.call(TRACK,DATA+position+104);predicted=c.read(DATA,size)
            check(predicted==want and predicted!=seen,'missed speculative write')
            c.write(DATA,seen[:position+104]+predicted[position+104:])
            check(c.read(DATA,size)!=middle,'omitted relative track undetected')
            c.write(DATA,seen)
            check(c.read(DATA,size)==middle,'half-step restore')
            c.call(TRACK,DATA+position+104);last=c.read(DATA,size)
            check(last==want and c.seq[2:]==[DATA+position,DATA+position+104,DATA+position+104],'replay')
            actual[m].update(seen+pair+last)
            history['two_tracks']+=1;history['miss_relative']+=1
    hashes={m:v.hexdigest() for m,v in actual.items()}
    check(set(hashes.values())=={true.hexdigest()},'track transcript')
    # Count the two member entries and three direct calls in each image. The wrapper gets no entry credit.
    return dict(summary=dict(roots=2,cases=2*n,windows=2*n,invocations=3*13*n,failures=0),history=history,
        differences={},sites=q['sites'],additional_credit=0,expected=sha((q['expected']+true.hexdigest()).encode()),
        hashes={m:sha((q['hashes'][m]+hashes[m]).encode()) for m in hashes},scope='Four divide call sites and two track constructor calls. No whole actor initialization.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
