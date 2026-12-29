"""Observe two failing lock paths and a pending-owner loop. Never execute an exception or hang the host."""
import sys
sys.path[:0]=['/judge','/libpy']
from retire_probe import *
def edges(seed,n):
    plan,cpus=start();stats=Counter();errors={};r=keyed(seed,'shutdown-failure')
    scores={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256()
    for c in cpus.values():setup(c)
    for j in range(n):
        kind=('nonrecursive','saturated','pending')[j%3]
        code=(5,6,None)[j%3]
        depth=(r.randrange(1,6),0x7ffffffe,0)[j%3]
        buf=bytearray(r.randbytes(SIZE))
        owner=ORIGIN+0x1220
        put(buf,OBJ+0x55c,0 if code else ORIGIN+0x1400);put(buf,OBJ+0x570,owner if code else 0)
        out=buf.copy()
        events=[('shutdown',OBJ)]
        if code:events.extend([('enter',depth),('error',code)])
        else:
            for k,value in [(0x570,0),(0x574,0),(0x4d8,0),(0x2c,-1)]:put(out,OBJ+k,value)
        expect.update(bytes(out)+repr((events,kind,depth)).encode());stats[kind]+=1
        for m,c in cpus.items():
            lock=prime(c,buf,depth,[owner]if code else[])
            if code==5:lock=paint(lock,0,2);c.v.mem_write(c.lock,lock)
            try:c.call(SHUT,ecx=BASE,limit=900,clobber=j)
            except ValueError as exc:
                check(str(exc)=='stack or return error '+hex(SHUT),'different halted call '+str(exc))
            else:raise ValueError('unexpected successful return on '+kind)
            pc=c.v.reg_read(IP)
            if code:
                check(pc==c.addr[ERROR] and c.fault==code,'did not reach required exception boundary')
            else:
                check(c.addr[SHUT]<=pc<c.addr[SHUT]+plan['procedures'][hex(SHUT)]['length'],'unexpected stall')
                op=next(dis.disasm(c.img.read(pc,8),pc))
                check(op.mnemonic=='jmp'and op.operands[0].imm==pc and c.fault is None,'not the same pending state')
            data=c.read(ORIGIN,SIZE);held=c.read(c.lock,48)
            scores[m].update(data+repr((c.trace,kind,get(held,44))).encode())
            if data!=out or c.trace!=events or held!=lock or c.released or c.stray:
                errors.setdefault(m,dict(case=j,mode=kind,wrong_memory=mismatch(out,data),guard_byte=mismatch(held,lock),observed=c.trace.copy(),wanted=events))
    return dict(summary=dict(cases=n,roots=1,invocations=sum(c.calls for c in cpus.values()),failures=len(errors),additional_credit=0),
        paths=stats,expected=expect.hexdigest(),hashes={m:h.hexdigest()for m,h in scores.items()},differences=errors)
if __name__=='__main__':print(json.dumps(edges(sys.argv[1],int(sys.argv[2]))))
