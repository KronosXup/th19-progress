"""Boundary slots for 5142F0. The initial links are supplied before the call.
Both bank creations, epoch transitions, lookups and visibility writes run in each image."""
import sys,itertools
sys.path[:0]=['/judge','/libpy']
from wk_gauge_rows_probe import *
HIGH=ptr(65534)
def setup_edges(c):
    prepare(c,SHOW)
    p=HIGH&~4095;end=FREES&~4095
    c.v.mem_map(p,end-p,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.append((HIGH,2*STEP));c.nulls=0
    def clear(v,p,n,s):c.nulls+=1
    check(c.n==757,'wrong parent')
    x=c.addr[SHOW]+0x133;c.v.hook_add(UC_HOOK_CODE,clear,begin=x,end=x)
def one(seed,j,k,generation,group,present,nested,side):
    raw,gl,params,info=fixture(seed,12*j+(4-3*side if nested else 3*side),SHOW)
    check(info['nested']==bool(nested),'nested selector')
    q=list(raw);ob=bytearray(q[0]);table=bytearray(q[1]);high=bytearray(2*STEP)
    # Reserve only low, unreferenced slots or the two high boundary slots as first entry.
    put(ob,0x710,group)
    for i in range(4):
        off=0x714+(i//2)*32+(i%2)*8;old=16+i
        put(ob,off,ptr(old)+0x50c if present else 0);put(ob,off+4,ptr(old)+0x50c if present else 0)
        struct.pack_into('<4I',ob,mark(old)+0x50c,ptr(old),0,0,0)
        put(ob,mark(old)+0x508,GROUPS+(i//2)*32)
    order=[k]+[idx for idx in range(24,CAPACITY)if idx!=k]
    for i,u in enumerate(order):
        data,off=(high,ptr(u)-HIGH)if u>=65534 else(ob,mark(u))
        put(data,off+0x648,u);put(data,off+0x4dc,u);data[off+0x644]=0
        struct.pack_into('<4I',data,off+0x634,ptr(u),ptr(order[i+1])+0x634 if i+1<len(order) else 0,ptr(order[i-1])+0x634 if i else FREES,FREES)
    put(table,4,ptr(order[0])+0x634);put(table,16,ptr(order[-1])+0x634)
    q[0],q[1],q[2]=bytes(ob),bytes(table),word(generation)
    q[9]=paint(q[9],info['row']+0x44,0);q[10]=paint(q[10],info['slot']+0xbc,0);q.append(bytes(high))
    return (tuple(q),gl,params,info),order
def examine(seed,n):
    plan,cpu=start();stats=Counter();dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():setup_edges(c)
    tests=list(itertools.product((24,25,65534,65535),(0,65534,65535,MASK),(0,1),(0,1),(0,1),(0,1)))
    check(n==len(tests),'partial grid')
    for j,t in enumerate(tests):
        k,epoch,group,present,nested,side=t
        case,order=one(seed,j,*t)
        before,gl,params,info=case
        for m,c in cpu.items():
            value=run(c,case);(after,calls,ret),seq,hides=value
            if m=='R':
                serial=epoch
                for i in range(2):
                    for _ in range(1+nested):serial=((serial+1)&65535)or 1
                    slotno=order[(1+nested)*i];token=serial<<16|slotno
                    buf,p=(after[-1],ptr(slotno)-HIGH)if slotno>=65534 else(after[0],mark(slotno))
                    check(get(after[9],info['row']+0x44+i*4)==token and get(buf,p+0x4d8)==token,'unpublished marker')
                    check(('lookup',POOL,token)in calls and not buf[p+0x4b5] and not buf[p+0x4cd],'marker not resolved')
                    check(buf[p+0x614:p+0x620]==struct.pack('<3f',476. if side else 164.,16.,0.),'marker position')
                check(get(after[2])==serial and get(after[1],4)==ptr(order[2+2*nested])+0x634,'generation or free')
                check(len(hides)==nested*2,'child visibility')
                stats['slot_'+str(k)]+=1;stats['side_'+str(side)]+=1;stats['group_'+str(group)]+=1
                stats['nested'if nested else'plain']+=1;stats['occupied'if present else'empty']+=1
                ref=value
            check(ref==value,'edge result changed')
            dig[m].update(digest(value))
    hashes={m:h.hexdigest()for m,h in dig.items()};blocks={m:c.seen(SHOW,c.n) for m,c in cpu.items()}
    check(len(set(hashes.values()))==1 and blocks['R']==blocks['A']==blocks['B'],'edge drift')
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),paths=stats,hashes=hashes,blocks=blocks,null_visits={m:c.nulls for m,c in cpu.items()},expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(examine(sys.argv[1],int(sys.argv[2]))))
