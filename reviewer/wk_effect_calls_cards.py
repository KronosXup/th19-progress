"""Additional input-only tests for object slot 65535 and nested card retirement.
No call injection, runtime code edits, modified catalog, or prepared return value."""
import sys
sys.path[:0]=['/judge','/libpy']
from cards_probe import *

LAST=0xffff
def with_last(case,j):
    state,gl,args=case
    buf=list(state)
    pool=bytearray(state[0]);free=bytearray(state[1])
    old=get(free,4)
    check(old==ptr(4)+0x634,'free head')
    last=bytearray(pool[mark(4):mark(5)])
    put(last,0x4dc,LAST)
    struct.pack_into('<4I',last,0x634,ptr(LAST),old,FREES,FREES)
    last[0x644]=0
    put(last,0x648,LAST)
    put(pool,mark(4)+0x63c,ptr(LAST)+0x634)
    put(free,4,ptr(LAST)+0x634)
    # Exercise both group selectors, linked and empty first lists, and traversal of group zero.
    put(pool,0x710,j%2)
    for k in range(4):
        slot=mark(k);head=0x714+(k//2)*32+8*(k%2)
        node=ptr(k)+0x50c
        present=(j//2+k)%3!=0
        put(pool,head,node if present else 0)
        put(pool,head+4,node if present else 0)
        put(pool,slot+0x4d8,0x41a30000|k)
        put(pool,slot+0x4dc,k);pool[slot+0x644]=1
        put(pool,slot+0x508,GROUPS+(k//2)*32)
        struct.pack_into('<4I',pool,slot+0x50c,ptr(k),0,0,0)
    buf[0],buf[1]=bytes(pool),bytes(free)
    buf.append(bytes(last))
    return tuple(buf),gl,args

def with_children(case,j,a):
    state,gl,args=case
    buf=list(state)
    pool=bytearray(state[0]);menu=bytearray(state[9])
    if a==RING:
        put(menu,0x17b8,6)
        args=dict(args,args=(AT,(0,38,1,37,19,j%39)[j%6]))
    if a==ARRANGE:
        put(menu,0x3a4,(1,2,3,5,8)[j%5])
        args=dict(args,args=(AT,j%2),fp=(0,0,fbits((8.,128.,512.)[j%3]),fbits((0.,32.,72.,156.)[j%4])))
    for k in range(39):put(menu,0x3b0+4*k,READY if k==0 else 0)
    for k in [0,1,2,3,5]:
        p=mark(k)
        put(pool,p+0x578,0)
        put(pool,p+0x4d8,0x87650000|k);put(pool,p+0x4dc,k);pool[p+0x644]=1
        struct.pack_into('<4I',pool,p+0x53c,ptr(k),0,0,0)
    # Existing icon 5 owns 0 and 1. Object 0 also owns 2, then 2 owns 3.
    for owner,kids in [(5,(0,1)),(0,(2,)),(2,(3,))]:
        put(pool,mark(owner)+0x540,ptr(kids[0])+0x54c)
        for i,k in enumerate(kids):
            prev=ptr(kids[i-1])+0x54c if i else ptr(owner)+0x53c
            following=ptr(kids[i+1])+0x54c if i+1<len(kids)else 0
            struct.pack_into('<4I',pool,mark(k)+0x54c,ptr(k),following,prev,0)
            put(pool,mark(k)+0x564,ptr(owner))
    buf[0],buf[9]=bytes(pool),bytes(menu)
    buf.append(bytes(STEP))
    return tuple(buf),gl,args

def direct(seed,n):
    plan,cpu=start()
    for c in cpu.values():
        setup(c,plan)
        check(ptr(LAST)&~4095==FREES&~4095 and ptr(LAST)+STEP<=FREES,'pool geometry')
        c.regions.append((ptr(LAST),STEP))
        check(tuple(row[0] for row in c.catalog[:39])==tuple(range(39)),'unexpected catalog order')
    diffs={};obs={}
    for a in (DIRECT_CARD,RING,ARRANGE):
        h=hex(a);stats=Counter();failed=0
        actual={m:hashlib.sha256() for m in cpu}
        for j in range(n):
            raw=fixture(seed,j,a)
            case=with_last(raw,j)if a==DIRECT_CARD and j%4!=3 else (raw[0]+(bytes(STEP),),raw[1],raw[2]) if a==DIRECT_CARD else with_children(raw,j,a)
            hi=(((get(case[0][2])+1)&65535)or 1)<<16
            menu,issued,positions,poses,signals,ret,paths=modeled(case,a)
            stats.update(paths)
            if a==DIRECT_CARD and j%4!=3:
                handle=hi|LAST;poses=[(ORIGIN,ptr(LAST),poses[0][-1])]
                stats['list_group_'+str(j%2)]+=1
            elif a==DIRECT_CARD:
                handle=hi|4;stats['ordinary_slot']+=1
            else:stats['retired_tree']+=1
            for m,c in cpu.items():
                out,observed,result=invoke(c,case,a)
                data=b''.join(out)+repr((observed,result,c.signals,c.poses,c.positions)).encode()
                if m=='R':
                    expected=data
                    check(out[9]==menu and ret==result,'menu or return changed')
                    check((poses,positions,signals)==(c.poses,c.positions,c.signals),'changed pose or signal')
                    if a==DIRECT_CARD:
                        check(get(out[10],RETURN-WATCH)==handle,'wrong handle')
                        if j%4!=3:
                            check(get(out[-1],0x4d8)==handle and out[-1][0x644] and get(out[-1],0x4dc)==LAST,'last slot not issued')
                            check(get(out[0],0x71c+32*(j%2))==ptr(LAST)+0x50c,'object not at head of second list')
                            check(get(out[1],4)==ptr(4)+0x634,'next free slot')
                    else:
                        check(all(get(out[0],mark(k)+0x578)==1 for k in (0,1,2,3,5)),'unretired child')
                actual[m].update(data)
                if data!=expected:
                    failed+=1
                    d=diffs.setdefault(h,{}).setdefault(m,dict(case=j,n=0,first=mismatch(expected,data)))
                    d['n']+=1
        blocks={m:c.seen(a,plan['procedures'][h]['length'] if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cpu.items()}
        hashes={m:x.hexdigest()for m,x in actual.items()}
        obs[h]=dict(cases=n,failures=failed,paths=stats,models=plan['procedures'][h]['details']['models'],
            hashes=hashes,expected=hashes['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=3,cases=n*3,invocations=sum(c.calls for c in cpu.values()),failures=sum(q['failures']for q in obs.values())),
        differences=diffs,observations=obs,additional_credit=0)

if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
