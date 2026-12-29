"""Run the factory, the live update slot, a corrected prediction window and a nondeleting exit.
Only player inputs and rates change during a window. No simulated tick or cross-image state import."""
import sys
sys.path[:0]=['/judge','/libpy']
from bloom_clocks import *
def canonical(c,p,tab,side):
    b=bytearray(c.read(p-16,SIZE+32))
    check(get(b,16)==c.addr[tab] and get(b,16+0x64)==side and get(b,16+0x68)==c.addr[SIDES]+60*side,'live table or side')
    put(b,16,tab);put(b,16+0x68,SIDES+60*side)
    return bytes(b)
def advance(c,p,t,side,trace,wrong=False):
    out=[];tab=UPDATES[t]
    for j,(a,b,s)in enumerate(trace):
        begin(c,'tick',p,tab)
        rate=fbits(3.)if wrong else s
        for idx,v in enumerate((a,b)):c.write(PLAYER+0x10000*idx+POINT,v)
        c.v.mem_write(c.addr[SPEED],word(rate))
        check(get(c.read(get(c.read(p,4))+12,4))==c.addr[t],'slot changed')
        before=c.read(p+8,8)
        result=c.call(t,p,edx=41+j,clobber=j)
        check(not result and not c.bad and c.read(p+4,4)==before[:4],'tick or writes')
        check(c.events==[('scale',0x6c),('lookup',0,CACHE),('lookup',0,CACHE),('tick',4)],'unexpected path')
        check(c.read(c.addr[SPEED],4)==word(rate)and c.read(c.addr[SIDES],120)==c.actors,'changed input')
        loc=canonical(c,p,tab,side);pos=(a,b)[side]
        if t==0x417980:pos=paint(pos,4,0)
        if t==0x41ba80:pos=paint(pos,4,fbits(single(get(pos,4))-160.0))
        check(loc[16+0x18:16+0x24]==pos and get(loc,16+0x9c)==0,'uninitialized motion')
        out.append(loc+word(result))
    return b''.join(out)
def snapshot(c,p):
    spans=[(p-16,SIZE+32),(c.addr[SPEED],4),(c.addr[SIDES],120),(c.lock,48),(0,4)]
    spans+=[(PLAYER+0x10000*i+POINT,12)for i in (0,1)]
    if c.heap:spans.append((c.heap,16))
    return [(addr,c.read(addr,n))for addr,n in spans]
def restore(c,p,snap,omit_age=False):
    old=c.read(p+4,20)
    for addr,b in snap:c.v.mem_write(addr,b)
    if omit_age:c.write(p+4,old)
    check(all(c.read(addr,len(b))==b for addr,b in snap if not omit_age or addr!=p-16),'incomplete snapshot')
def run_history(seed,n):
    plan,cpus=start();r=keyed(seed,'factory-history-v1');counts=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c,plan)
    for i in range(n):
        f,t,tab=PAIRS[i%len(PAIRS)];side=(i//len(PAIRS))%2
        p=DATA+0x400+16*(i%32);b=r.randbytes(SIZE+32);depth=i%3
        def step():
            def vec():return struct.pack('<3f',r.uniform(-176,176),r.uniform(-24,448),r.uniform(-1,1))
            return (vec(),vec(),fbits(r.choice([.25,.5,.99,1.,1.01,1.75,2.])))
        inputs=[step()for _ in range(4+i%8)];split=1+i%3
        for m,c in cpus.items():
            initial=factory(c,f,p,b,depth,side,i)
            prefix=advance(c,p,t,side,inputs[:split]);snap=snapshot(c,p)
            actual=advance(c,p,t,side,inputs[split:]);end=snapshot(c,p)
            restore(c,p,snap)
            wrong=advance(c,p,t,side,inputs[split:],True)
            check(wrong!=actual,'undetectable prediction')
            restore(c,p,snap,True)
            broken=advance(c,p,t,side,inputs[split:])
            check(broken!=actual,'age loss not detected')
            restore(c,p,snap)
            replay=advance(c,p,t,side,inputs[split:])
            check(actual==replay and end==snapshot(c,p),'corrected history differs')
            before=canonical(c,p,tab,side)
            release=get(c.read(get(c.read(p,4)),4));check(release==c.addr[0x417090],'release target')
            begin(c,'release',p,tab)
            ret=c.call(0x417090,p,args=(0,),clobber=i)
            check(ret==p and c.bad==[(hex(p),4)]and not c.events,'only the table can change on release')
            final=canonical(c,p,0x5a8b20,side)
            check(final==paint(before,16,0x5a8b20),'release clobber')
            data=initial+prefix+actual+wrong+broken+replay+final
            if m=='R':target=data
            check(target==data,'different trajectory '+str((i,m,mismatch(target,data))))
            hs[m].update(data)
            counts['restored']+=1;counts['omitted_age']+=1;counts['wrong_prediction']+=1
        counts[hex(t)]+=1;counts['side_'+str(side)]+=1
    digests={m:d.hexdigest()for m,d in hs.items()}
    check(counts['restored']==counts['omitted_age']==counts['wrong_prediction']==3*n and all(counts[hex(t)]for t in UPDATES),'missing window')
    return dict(summary=dict(roots=11,cases=n,invocations=sum(c.calls for c in cpus.values()),windows=n,failures=0,additional_credit=0),
                history=counts,expected=digests['R'],hashes=digests,differences={})
if __name__=='__main__':print(json.dumps(run_history(sys.argv[1],int(sys.argv[2]))))
