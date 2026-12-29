"""Exercise a live acceleration update, traversal and reflection on the same bytes.
Input sequences specify the operation order. The whole game dispatcher is outside this test."""
import sys
sys.path[:0]=['/judge','/libpy']
from borders_probe import *
import acceleration_probe as movement
def fixture(a,r,j):
    p=P+16*(j%23)
    b,_,v=scene(r,a,j);b=bytearray(b);queue=notice_input(r,0,42)
    start={LEFT:(-180.,144.,4),RIGHT:(180.,144.,8),TOP:(-60.,-36.,1),BOTTOM:(-60.,484.,2)}
    x,y,mask=start[a]
    for k,val in [(0x650,x),(0x654,y),(0x65c,1.5),(0x660,-1.5),(0x664,.5),(0x668,.25),(0x670,0.)]:
        put(b,16+k,fbits(val))
    for k,val in [(SIX+60,mask),(SIX+52,0),(SIX+56,1),(FOUR+64,0),(0x6bc,42),(0x6a8,0x1000|4|(1<<21))]:put(b,16+k,val)
    m=movement.LONG[j%2];offset=0xae8+movement.INDEX[m]*80
    for k,val in ((0,-1),(4,0),(8,0),(12,0),(16,1),(20,fbits(.5)),(40,fbits(.25)),(44,fbits(-.5)),(48,fbits(.75)),(52,20)):put(b,16+offset+k,val)
    idx,entry=v[2:4]
    return p,bytes(b),queue,(idx,entry),m,offset
def snapshot(c,p):
    return c.read(p-16,SIZE+32),c.read(c.notice,N),c.read(c.addr[movement.SPEED],4)
def restore(c,p,t):
    c.write(p-16,t[0]);c.v.mem_write(c.notice,t[1]);c.v.mem_write(c.addr[movement.SPEED],t[2])
    check(snapshot(c,p)==t,'restore drift')
def track(c,a,j,source,hist):
    p,b,q,location,m,off=source;idx,entry=location
    other={LEFT:RIGHT,RIGHT:LEFT,TOP:BOTTOM,BOTTOM:TOP}[a]
    wide=(400.,620.,idx,entry,96.,96.)
    narrow=(200.,360.,idx,entry,8.,16.)
    predicted=(248.,440.,idx,entry,24.,28.)
    c.write(p-16,b);c.v.mem_write(c.notice,q);c.v.mem_write(c.addr[movement.SPEED],word(fbits(1.)))
    def accelerate(speed):
        before=c.read(p-16,SIZE+32);expected_step=movement.expected(m,before,speed)
        observed=movement.observe(c,m,p,speed,j)
        check(not movement.verify(observed,expected_step),'wrong acceleration in chain')
        return sha(movement.enc(*observed[:3]))
    def trace(view):
        context(c,p,view)
        output=[];kinds=Counter()
        for method in (CROSS,a,other):
            before,queue,_=snapshot(c,p)
            target,cat=expected(method,before,queue,view,c.duration)
            value=observe(c,method,p,j)
            if target!=value:raise ValueError((hex(method),diff(target,value)))
            kinds.update(cat)
            output.append((method,sha(encode(value)),tuple(c.marks)))
        return output,kinds
    initial=snapshot(c,p)
    point=accelerate(.5)
    live=trace(wide);mid=snapshot(c,p)
    crossed=trace(narrow);turn=snapshot(c,p)
    stop=accelerate(1.5);end=snapshot(c,p)
    check(live[1]['visible']==1 and live[1]['inside']==2 and crossed[1]['reflected']==1 and
          crossed[1]['fresh']==1 and crossed[1]['last']==1,'unexpected active sequence '+str((live[1],crossed[1])))
    restore(c,p,initial)
    wrong_speed=accelerate(2.)
    wrong=trace(narrow);stale=snapshot(c,p)
    check(wrong!=live and point!=wrong_speed,'ineffective prediction')
    for label,k,n in [('position',0x650,8),('flags',0x6a8,8),('clock',off,20),('queue',None,N)]:
        restore(c,p,initial)
        if k is None:c.v.mem_write(c.notice,stale[1])
        else:c.write(p+k,stale[0][16+k:16+k+n])
        recovered=accelerate(.5)
        check((recovered,trace(wide),snapshot(c,p))!=(point,live,mid),'omitted '+label)
        hist['omitted_'+label]+=1
    restore(c,p,initial)
    check(accelerate(.5)==point and trace(wide)==live and snapshot(c,p)==mid,'at start')
    check(trace(narrow)==crossed and snapshot(c,p)==turn and accelerate(1.5)==stop and snapshot(c,p)==end,'complete trajectory')
    hist['restored']+=1
    restore(c,p,mid)
    wrong_turn=trace(predicted)
    check(wrong_turn!=crossed and snapshot(c,p)!=turn,'ineffective midpoint')
    restore(c,p,mid)
    check(trace(narrow)==crossed and snapshot(c,p)==turn and accelerate(1.5)==stop and snapshot(c,p)==end,'midpoint trajectory')
    hist['midpoint']+=1
    return repr((point,live,crossed,stop,wrong,wrong_speed,wrong_turn)).encode()+b''.join(end)
def run_history(seed,n):
    plan,cpus=start();hashes={m:hashlib.sha256()for m in cpus};hist=Counter()
    for c in cpus.values():movement.prepare(c);setup(c,plan,False)
    for a in FACES:
        r=keyed(seed,'approach-'+hex(a))
        for j in range(n):
            source=fixture(a,r,j)
            for m,c in cpus.items():
                try:got=track(c,a,j,source,hist)
                except Exception as ex:raise ValueError((m,hex(a),j,str(ex)))from ex
                if m=='R':want=got
                check(got==want,'changed motion or queue')
                hashes[m].update(got)
            hist[hex(a)]+=1;hist[hex(source[4])]+=1
    d={m:t.hexdigest()for m,t in hashes.items()}
    return dict(summary=dict(cases=4*n,windows=4*n,roots=7,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
        history=hist,hashes=d,expected=d['R'],differences={})
if __name__=='__main__':print(json.dumps(run_history(sys.argv[1],int(sys.argv[2]))))
