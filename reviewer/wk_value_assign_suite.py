"""Externally seeded probes. Compare full state, both guards, stack and return value to an independent specification."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
def limited(d,r,rounds):
    off=d['offset'];low=d['minimum'];high=d['maximum'];kind=d['kind']
    boundary=[-2147483648,-2147483647,low-2,low-1,low,low+1,0,1,high-1,high,high+1,high+2,2147483646,2147483647]
    for i in range(max(rounds,len(boundary)**2)):
        if i<len(boundary)**2:v=boundary[i%len(boundary)];x=boundary[i//len(boundary)]
        elif i%3==0:v=r.randint(low-32,high+32);x=r.randint(low-32,high+32)
        else:v=signed(r.getrandbits(32));x=signed(r.getrandbits(32))
        buf=paint(r.randbytes(off+4),off,v)
        result={'set':x,'add':signed(v+x),'increment':signed(v+1),'normalize':v}[kind]
        expected=min(high,max(low,result))
        yield buf,(() if kind=='normalize' else (x,)),paint(buf,off,expected),expected&MASK
def masks(d,r,rounds):
    for i in range(max(128,rounds)):
        k=(1<<(i//4)) if i<128 else r.getrandbits(32)
        first,common=(~k if i%2 else k),(~k if i%4>1 else k)
        if i>=128:first,common=r.getrandbits(32),r.getrandbits(32)
        buf=paint(paint(r.randbytes(20),d['offset'],first),16,common)
        yield buf,(k,),buf,int(bool((first|common)&k))
def selection(d,r,rounds):
    for i in range(max(256,rounds)):
        kind=d['kind'];buf=bytearray(r.randbytes(216))
        depth=i%16
        put(buf,0x8c,depth)
        cnt=[0,1,2,3,4,5,16,32,75,128][i%10]
        index=r.randrange(cnt) if cnt else r.randrange(30)
        put(buf,0,index);put(buf,8,cnt)
        if kind in ('push','pop'):
            out=bytearray(buf)
            if kind=='push':
                put(out,12+depth*4,index);put(out,76+depth*4,cnt);put(out,140,min(15,depth+1))
            else:
                put(out,140,max(0,depth-1))
                put(out,0,get(buf,8+4*depth) if depth else 0)
                if depth:put(out,8,get(buf,72+4*depth))
            put(out,212,0)
            yield bytes(buf),(),bytes(out),None
            continue
        wrap=r.getrandbits(1);put(buf,208,wrap)
        delta=r.choice([-2,-1,0,1,2,3,-12,17,r.randint(-100,100)])
        if kind=='select' and i%11==0:delta=r.choice([-2147483648,2147483647])
        exclude=[]
        if cnt:
            pool=list(range(cnt))
            r.shuffle(pool)
            if kind=='select':
                y=min(cnt-1,max(0,delta));exclude=pool[:r.randint(0,min(cnt-1,16))]
                while y in exclude:y=(y+1)%cnt
            else:
                def advance(pos):
                    return (pos+delta)%cnt if wrap else min(cnt-1,max(0,pos+delta))
                exclude=pool[:r.randint(0,min(cnt-1,16))]
                seen=set();y=advance(index)
                while y in exclude:
                    if y in seen:
                        exclude.remove(y);break
                    seen.add(y)
                    y=advance(y)
        else:y=delta if kind=='select' else index
        for j,value in enumerate(exclude):put(buf,144+j*4,value)
        put(buf,212,len(exclude))
        yield bytes(buf),(delta,),paint(buf,0,y),y&MASK
def exercise(seed,rounds):
    plan,cpus=start()
    all_records={};diff={};total=0;counts=collections.Counter()
    for h,row in plan['procedures'].items():
        if h in NEW_ROOTS or h in FIELD_ROOTS:continue
        a=int(h,16);r=keyed(seed,h);details=row['details'];kind=details['kind']
        choices=limited if 'maximum' in details else masks if kind=='input' else selection
        count=0;trace={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256();fails=collections.Counter()
        for j,(before,args,after,result)in enumerate(choices(details,r,rounds)):
            red=r.randbytes(32)
            initial=red[:16]+before+red[16:];want=red[:16]+after+red[16:]
            base=DATA+64+4*r.randrange(1024)
            if j%16==14:base=DATA+LIMIT-len(initial)
            if j%16==15:base=DATA
            expected.update(want+(word(result) if result is not None else b''))
            for m,cpu in cpus.items():
                cpu.write(base,initial)
                eax=cpu.call(a,base+16,edx=j,args=args,clobber=j)
                got=cpu.read(base,len(initial));trace[m].update(got+(word(eax) if result is not None else b''))
                if got!=want or result is not None and eax!=result:
                    fails[m]+=1
                    diff.setdefault(h,dict(mode=m,case=j,args=args,diff=mismatch(want,got),eax=eax,want=result))
            count+=1
        visits={k:c.seen(a,row['length'])for k,c in cpus.items()}
        if visits['A']!=visits['R'] or visits['B']!=visits['R']:diff.setdefault(h,dict(cause='different control flow'))
        digest={m:v.hexdigest() for m,v in trace.items()}
        check(fails or all(v==expected.hexdigest() for v in digest.values()),'digest disagreement')
        all_records[h]=dict(cases=count,results=digest,expected=expected.hexdigest(),kind=kind,failures=fails,executed=visits['R'],same_observed_blocks=visits['R']==visits['A']==visits['B'],image_blocks=visits)
        total+=count;counts[kind]+=count
    summary=dict(roots=len(all_records),cases=total,invocations=sum(c.calls for c in cpus.values()),by_kind=counts,failures=len(diff),services=[],executed_body_bytes=sum(x['executed']['covered'] for x in all_records.values()))
    return dict(summary=summary,observations=all_records,differences=diff)

import wk_fields_probe as field_member
FIELD_ROOTS=set(['0x412310', '0x412af0', '0x43a3e0', '0x43a410', '0x43a440', '0x43a640', '0x43a660', '0x443cc0', '0x443d10', '0x443d80', '0x443da0', '0x443dc0', '0x456d10', '0x456d20', '0x458400', '0x458430', '0x458450', '0x458470', '0x458490'])
def field_set(seed,*params):
    old=exercise(seed,*params[:-1])
    new=field_member.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==FIELD_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_value_assign_probe as fresh
NEW_ROOTS=set(['0x435a90', '0x438e40', '0x43da90', '0x447d70', '0x448300', '0x448330', '0x449100', '0x449270'])
def together(seed,*params):
    old=field_set(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
