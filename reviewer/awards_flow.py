"""Run consecutive award types with one set of side records and one shared score block.
Compare every state. All rewinds restore the same CPU's snapshots; negative controls omit one field."""
import sys
sys.path[:0]=['/judge','/libpy']
from awards_probe import *
def prime(j,r):
    d=bytearray(r.randbytes(SIZE));g=bytearray(r.randbytes(SIZE_SCORE))
    put(d,OWNER+0x34,A+STAT);put(d,OWNER+0x40,j%2);put(d,STAT+8,j%57)
    put(d,SIDE+0x38,A+TARGET);put(d,GAUGE+0x68,A+SIDE);put(d,GAUGE+0x64,0)
    for m in MANAGERS:
        put(d,m+0x54,1+j);put(d,m+0x4b50,0)
        for offset in range(0x4b60,0x4b74,4):put(d,m+offset,0)
    put(d,GAUGE+0x50,700);put(d,GAUGE+0x54,420)
    put(g,0x190,(0,1,2,3,4,-1,100000)[j%7]);put(g,0x194,0)
    put(g,0x1a0,75+j);put(g,0x1a8,45)
    for n,x in enumerate((1.0,j-95.,-50.25)):put(d,AT+4*n,fbits(x))
    return bytes(d),bytes(g)
def run(seed,n):
    plan,cpu=start();r=keyed(seed,'award-window');ref=hashlib.sha256();scores={m:hashlib.sha256()for m in cpu};counts=Counter()
    for c in cpu.values():
        install(c)
        if c.mode!='R':
            client=c.img.symbols['_scale_points'];check(client in c.img.starts and c.img.code(client),'missing coefficient caller')
            c.addr[client]=client
    def pack(c):return c.read(A,SIZE),c.read(c.addr[STATE],SIZE_SCORE)
    def load_state(c,d,g):
        c.write(A,d);c.v.mem_write(c.addr[STATE],bytes(g));c.events.clear()
    def act(c,a,v):
        c.events.clear();c.call(a,A+GAUGE,args=(v,A+AT));check(not c.unexpected,'foreign write')
        return encode(*pack(c),None,c.events)
    def chain(start,inputs):
        d,g=map(bytearray,start)
        for a,value in inputs:
            amt=LABELS[a];check(project(value,g,d,a),'missing charge')
            put(d,STAT+8,min(get(d,STAT+8)+amt,10000))
            calls=[('level',1),('credit',A+OWNER,amt),('lookup',A+MANAGERS[0],j+1),('lookup',A+MANAGERS[1],j+1)]
            expected=encode(d,g,None,calls);ref.update(expected)
            for m,c in cpu.items():
                actual=act(c,a,value);scores[m].update(actual)
                check(actual==expected,'mismatch '+m+' at '+str((j,hex(a),mismatch(actual,expected))))
        return bytes(d),bytes(g)
    for j in range(n):
        initial=prime(j,r)
        for c in cpu.values():
            bind(c,initial[0],(),[A+v for v in MANAGERS]);load_state(c,*initial)
        first=chain(initial,[(SMALL,j%70+1)])
        snapshots={m:pack(c)for m,c in cpu.items()}
        actions=[(BIG,j-300),(REMOTE,200-j),(SMALL,j%15)]
        direct=chain(first,actions)
        for m,c in cpu.items():load_state(c,*snapshots[m])
        predicted=chain(first,[(REMOTE,j+35),(SMALL,75)])
        check(direct!=predicted,'no actual divergence')
        for m,c in cpu.items():
            bad_actor,bad_points=pack(c)
            for label,field,size in [('side_credit',STAT+8,4),('remote_value',TARGET+0x1c,4),('bonus',0x1a0,4)]:
                d,g=map(bytearray,snapshots[m]);obj,stale=(g,bad_points)if label=='bonus'else(d,bad_actor)
                obj[field:field+size]=stale[field:field+size]
                check((d,g)!=first,'bad control is not distinct')
                load_state(c,d,g);act(c,BIG,actions[0][1])
                real=pack(c)
                load_state(c,*snapshots[m]);act(c,BIG,actions[0][1])
                check(pack(c)!=real,'failed to detect omitted '+label);counts[label]+=1
            load_state(c,*snapshots[m])
        replay=chain(first,actions)
        for m,c in cpu.items():
            check(replay==direct==pack(c),'wrong restored path');counts['restored']+=1
            d,g=map(bytearray,initial);v=100+(j%34)
            put(d,GAUGE+0x18,2*v+j%17);put(d,GAUGE+0x20,v)
            load_state(c,d,g);value=c.call(POWER,A+GAUGE)
            check(value==2 and pack(c)==(d,g),'power quotient boundary')
            counts['quotient_2']+=1
            if m!='R':
                client=c.img.symbols['_scale_points'];amount=j*251-70000
                put(d,TEMP+0x190,j%4);load_state(c,d,g)
                c.call(client,args=(A+TEMP,A+TEMP-4,amount),pop=0)
                put(d,TEMP-4,int(single(fbits(amount*coefficient(j%4)))))
                check(pack(c)==(d,g) and c.events==[('level',2)]and not c.unexpected,'external receiver')
                counts['other_client']+=1
    result={m:q.hexdigest()for m,q in scores.items()}
    check(set(result.values())=={ref.hexdigest()},'chains diverged')
    return dict(summary=dict(roots=6,windows=n,cases=n,invocations=sum(c.calls for c in cpu.values()),failures=0,additional_credit=0),
        checks=counts,expected=ref.hexdigest(),hashes=result,differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
