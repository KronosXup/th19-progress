"""Observe the real non-returning branch up to entry into the C++ runtime, with no unwinding."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE

EXIT=0x4027a0
FAILURE=0x462a12
TEXT=0x5a72c4
MESSAGE=b'invalid array<T, N> subscript\0'
LIMITS={0x40b4b0:16,0x40f810:16,0x50d080:8,0x50d0f0:8,0x50d380:30}


def observe(c):
    c.events=[];c.writes=[];c.arrival=[]
    check(c.read(c.addr[TEXT],len(MESSAGE))==MESSAGE,'diagnostic literal')
    def on_code(vm,ip,n,_):
        sp=vm.reg_read(SP)
        if ip==c.addr[FAILURE]:
            c.events.append(('crt',))
            c.arrival.append((sp,get(c.read(sp,4)),get(c.read(sp+4,4))))
            vm.emu_stop()
        elif c.addr[EXIT]<=ip<c.addr[EXIT]+10:
            if ip==c.addr[EXIT]:
                c.enter=(sp,c.read(sp,8),tuple(vm.reg_read(k) for k in (AX,CX,DX,*SAVED)))
            c.events.append(('exit',ip-c.addr[EXIT],n))
        else:
            pc=c.addr[c.caller]
            check(c.caller!=EXIT and pc<=ip<pc+c.size,'unregistered caller path')
            c.events.append(('caller',ip-pc,n))
    def on_write(vm,kind,p,n,value,_):
        check(STACK-65536<=p and p+n<=STACK,'unexpected data write')
        if c.enter is not None:
            c.writes.append((p,n,value&MASK))
    c.v.hook_add(UC_HOOK_CODE,on_code)
    c.v.hook_add(UC_HOOK_MEM_WRITE,on_write)


def test(seed,count,chain=False):
    plan,cpus=start()
    for c in cpus.values():observe(c)
    calls=LIMITS if chain else {EXIT:0}
    result={}
    for a,limit in calls.items():
        h=hex(a);r=keyed(seed,'diagnostic/'+h)
        size=plan['procedures'][h]['length']
        recorded={m:hashlib.sha256()for m in cpus}
        paths={m:set()for m in cpus}
        expected=hashlib.sha256()
        for j in range(count):
            invalid=[limit,limit+1,127,256,65535,0x7fffffff,0x80000000,MASK][j%8]
            src=DATA+0x12000
            params={EXIT:(),0x40b4b0:(invalid,),0x40f810:(invalid,0),0x50d080:(invalid,5,19,src),
                    0x50d0f0:(invalid,src),0x50d380:(invalid,)}[a]
            cx=DATA+0x20+4*r.randrange(128) if chain else r.getrandbits(32)
            dx=r.getrandbits(32);buf=r.randbytes(128)
            wanted=buf+MESSAGE+word(10)+word(8)+word(j)
            expected.update(wanted)
            for key,c in cpus.items():
                c.caller=a;c.size=size;c.enter=None
                c.events.clear();c.arrival.clear();c.writes.clear()
                c.write(DATA,buf);c.write(src,b'nonempty\0')
                try:c.call(a,cx,dx,params,limit=160,clobber=j)
                except ValueError as e:check('stack or return error' in str(e),'execution failed '+str(e))
                else:raise ValueError('runtime exit unexpectedly returned')
                check(c.v.reg_read(IP)==c.addr[FAILURE] and len(c.arrival)==1 and c.enter is not None,'not at C++ diagnostic')
                first,stack,regs=c.enter
                sp,ret,msg=c.arrival[0]
                check(first-sp==8 and ret==c.addr[EXIT]+10 and msg==c.addr[TEXT],'wrong runtime arguments')
                check(c.read(first,8)==stack and get(stack)==(c.addr[a]+size if chain else STOP),'wrong caller return')
                check(regs==tuple(c.v.reg_read(k)for k in (AX,CX,DX,*SAVED)),'exit clobber')
                check(c.writes==[(first-4,4,msg),(first-8,4,ret)],'unexpected push sequence')
                check(c.events[-3:]==[('exit',0,5),('exit',5,5),('crt',)] and
                      all(z[0]=='caller' for z in c.events[:-3]),'incorrect diagnostic route')
                if chain:check(c.events[-4]==('caller',size-5,5),'caller did not invoke diagnostic')
                measured=c.read(DATA,len(buf))+c.read(msg,len(MESSAGE))+word(ret-c.addr[EXIT])+word(first-sp)+word(j)
                check(measured==wanted,'diagnostic or state drift')
                recorded[key].update(measured)
                paths[key].add(tuple(c.events))
        paths={m:sorted(v) for m,v in paths.items()}
        check(paths['A']==paths['B']==paths['R'],'different instruction path')
        blocks={}
        for k,c in cpus.items():
            check(all(p==c.addr[FAILURE] or c.addr[EXIT]<=p and p+n<=c.addr[EXIT]+10
                      or c.addr[a]<=p and p+n<=c.addr[a]+size for p,n in c.blocks),'unexpected escape')
            local=sorted((p-c.addr[a],n) for p,n in c.blocks if c.addr[a]<=p<c.addr[a]+size)
            c.blocks.clear()
            blocks[k]=dict(body=size,blocks=local,covered=len({b for p,n in local for b in range(p,p+n)}))
        check(blocks['R']==blocks['A']==blocks['B'],'branch drift')
        if not chain:check(blocks['R']['covered']==10,'incomplete exit')
        result[h]=dict(cases=count,failures=0,models=['C++ runtime entry is a stop boundary. No exception unwinding.'],
            expected=expected.hexdigest(),hashes={k:d.hexdigest()for k,d in recorded.items()},
            blocks=blocks,same_observed_blocks=True,traces=paths['R'],stopped_before_runtime=count)
    n=count*len(calls)
    check(sum(c.calls for c in cpus.values())==n*3,'missing invocation')
    return dict(summary=dict(cases=n,roots=len(calls),invocations=3*n,failures=0),
                observations=result,differences={},additional_credit=0)


if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3)))
