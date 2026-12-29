"""Correct submitted cursor, ring bytes, pending texturing and the switch used on the next live request.
Observe all seven callers at real device boundaries. The device itself only records requests."""
import sys
sys.path[:0]=['/judge','/libpy']
from tinted_probe import *
def series(seed,i):
    r=keyed(seed,'ring-'+str(i))
    st,path=generate(r,5*(i%3),PATH)
    check(path["number"]==2+i%3,"bounded polyline")
    b=bytearray(st[0]);b[ANM-DATA]=0
    cache=bytearray(st[2]);cache[6]=3
    initial=(bytes(b),st[1],bytes(cache),word(i%7+1),st[4],word(COLORED-480)+word(FIRST),word(1),st[7])
    order=[LAYER,LINE,POINT,TRI,FRAME]if i&1 else[LINE,LAYER,TRI,POINT,FRAME]
    steps=[(PATH,path)]+[(a,generate(r,i+j,a)[1])for j,a in enumerate(order)]+[(LAYER,generate(r,i+8,LAYER)[1])]
    return initial,steps
def trajectory(c,i,st,steps,counts):
    load_rot(c,st)
    initial=state_rot(c)
    def play(t):
        a,q=t
        before=state_rot(c);want=forecast(before,q,a)
        output=apply(c,a,q,i);error=audit(want,output)
        if error:raise ValueError((hex(a),i,error))
        return sha(stamp(*output[:3])),want[4]['draws']
    head=play(steps[0]);mid=state_rot(c)
    tail=[play(t)for t in steps[1:]];final=state_rot(c)
    check(head[1]==1 and sum(q[1]for q in tail)==6 and not tail[-1][1],'wrong capacity sequence')
    check(get(mid[6])==1 and not get(final[6])and get(final[5])==COLORED-(5-steps[0][1]['number'])*20,'wrong cursor')
    load_rot(c,initial)
    wrong=play(steps[-2]);stale=state_rot(c)
    check(wrong!=head and stale!=mid,'inactive prediction')
    for field,k in [('cursor',5),('vertices',7),('flag',6),('pending',3)]:
        incomplete=list(initial);incomplete[k]=stale[k]
        load_rot(c,tuple(incomplete))
        check((play(steps[0]),state_rot(c))!=(head,mid),'omitted '+field)
        counts['omitted_'+field]+=1
    load_rot(c,initial)
    check(play(steps[0])==head and state_rot(c)==mid,'entry correction')
    check([play(t)for t in steps[1:]]==tail and state_rot(c)==final,'late ring divergence')
    counts['restored']+=1
    load_rot(c,mid)
    guess=play(steps[-2]);check(guess!=tail[0],'ineffective second guess')
    load_rot(c,mid)
    check([play(t)for t in steps[1:]]==tail and state_rot(c)==final,'middle correction')
    counts['midpoint']+=1
    return repr((head,tail,wrong,guess)).encode()+b''.join(final)
def rewind(seed,n):
    plan,cpus=start();counters=Counter();hashes={k:hashlib.sha256()for k in cpus}
    for c in cpus.values():setup_rot(c)
    for j in range(n):
        state,steps=series(seed,j)
        for m,c in cpus.items():
            try:value=trajectory(c,j,state,steps,counters)
            except Exception as ex:raise ValueError((m,j,str(ex)))from ex
            if m=='R':want=value
            check(value==want,'different draw trajectory')
            hashes[m].update(value)
        counters['layer_first'if j&1 else'line_first']+=1
    result={k:h.hexdigest()for k,h in hashes.items()}
    return dict(summary=dict(cases=n,windows=n,roots=len(EVERY),invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
        history=counters,hashes=result,expected=result['R'],differences={})
if __name__=='__main__':print(json.dumps(rewind(sys.argv[1],int(sys.argv[2]))))
