"""Create the bottom element from real low/high free slots. No hook changes the result."""
import sys,itertools
sys.path[:0]=['/judge','/libpy']
from wk_enemy_effects_create import *
LAST=ptr(65534)
def setup_links(c):
    setup_create(c)
    lo=LAST&~4095;hi=FREES&~4095
    c.v.mem_map(lo,hi-lo,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.append((LAST,2*STEP))
def fresh(seed,j,index,epoch,pref,occupied,kids):
    q,gl,info=create_fixture(seed,5*j+int(kids));state=list(q)
    ob=bytearray(q[0]);table=bytearray(q[1]);hi=bytearray(STEP*2)
    ob[0x714:0x754]=bytes(64);put(ob,0x710,pref)
    if occupied:
        for i,k in enumerate((2,3,5,8)):
            p=mark(k);off=0x714+32*(i//2)+8*(i%2)
            put(ob,off,ptr(k)+0x50c);put(ob,off+4,ptr(k)+0x50c)
            struct.pack_into('<4I',ob,p+0x50c,ptr(k),0,0,0)
            put(ob,p+0x508,GROUPS+(i//2)*32)
            ob[p+0x644]=1;put(ob,p+0x4dc,k);put(ob,p+0x4d8,0x87650000+k)
    numbers=[index,6,7]
    template=ob[mark(4):mark(5)]
    for i,k in enumerate(numbers):
        data,pos=(ob,mark(k)) if k<65534 else (hi,ptr(k)-LAST)
        if not i:data[pos:pos+STEP]=template
        before=FREES if not i else ptr(numbers[i-1])+0x634
        nxt=ptr(numbers[i+1])+0x634 if i+1<len(numbers)else 0
        struct.pack_into('<4I',data,pos+0x634,ptr(k),nxt,before,FREES)
        put(data,pos+0x648,k);put(data,pos+0x4dc,k);data[pos+0x644]=0
    put(table,4,ptr(index)+0x634);put(table,16,ptr(7)+0x634)
    state[0]=bytes(ob);state[1]=bytes(table);state[2]=word(epoch);state.append(bytes(hi))
    return tuple(state),gl,info
def direct(seed,n):
    plan,cpu=start();stats=Counter();dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():setup_links(c)
    grid=list(itertools.product((0,1,4,65534,65535),(0,1,65534,65535,MASK),(0,1),(False,True),(False,True)))
    check(n==len(grid),'incomplete edge coverage')
    for j,t in enumerate(grid):
        index,epoch,pref,occupied,kids=t;case=fresh(seed,j,*t)
        before,gl,info=case;serial=epoch
        for i in range(1+int(kids)):serial=((serial+1)&65535)or 1
        wanted=(serial<<16)|index
        for m,c in cpu.items():
            v=execute(c,case);(after,events,ret),trace=v
            if m=='R':
                data,pos=(after[0],mark(index))if index<65534 else(after[15],ptr(index)-LAST)
                check(get(after[2])==serial and get(after[9],0x88)==wanted and get(data,pos+0x4d8)==wanted,'published identity')
                check(get(after[9],0x1f0)==info['variant']and data[pos+0x644],'active root')
                check(get(after[0],0x714+32*pref+4)==ptr(index)+0x50c,'published list tail')
                check(get(after[1],4)==ptr(7 if kids else 6)+0x634,'free head')
                calls=[row for row in trace if row[0]=='child']
                check(calls and all(row[1]==ptr(index)for row in calls),'new root missing from lookup')
                if kids:
                    check(get(data,pos+0x540)==ptr(6)+0x52c and get(after[0],mark(6)+0x470)==get(before[9],0x1ec),'child application')
                ref=v;stats['linked'if index==65535 else'indexed']+=1
                stats['group_'+str(pref)]+=1;stats['occupied'if occupied else'empty']+=1;stats['children'if kids else'alone']+=1
            check(v==ref,'high slot mismatch')
            dig[m].update(trace_hash(v[0])+repr(v[1]).encode())
    hashes={m:d.hexdigest()for m,d in dig.items()};blocks={m:c.seen(REBUILD,c.n)for m,c in cpu.items()}
    check(len(set(hashes.values()))==1,'different placement digest')
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),paths=stats,hashes=hashes,blocks=blocks,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
