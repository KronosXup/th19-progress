"""Controlled item command sequences, including omission of the stream or both list and slots.
The prediction and the corrected input always start from the same pre-command state."""
import sys
sys.path[:0]=['/judge','/libpy']
from drops_probe import *
def snap(c):
    return {p:c.read(p,z)for p,z in [(ACTOR,SIZE),(AT,12),(WATCH,0x700),(POOL,POOL_SIZE),(BAG_HEAD,0xc0),
        (c.addr[RNG1],24),(c.addr[RNG4],24),(c.addr[LOCK],48),(c.addr[METER]+0x190,4),(c.addr[SIDES],120),(0,4)]}
def reset(c,s):
    for p,x in s.items():c.v.mem_write(p,x)
    check(snap(c)==s,'restore mismatch')
def vector_input(j,pred):
    first=9+j%6;kind=9+(j+2)%6
    return [(RELOAD,(),()),(0x40f870,(first,),()),(0x40f860,(int(j%2==1),),()),(0x40f840,(0,),()),
        (0x40f9b0,(kind,1 if pred else 2),()),(0x40f990,(first,1 if pred else j%3),()),
        (0x40f920,(12+j,),()),(0x40f900,(),(0x719a032,fbits(12. if pred else 26.),fbits(31.-j%11))),(ALL,(AT,),())]
def expected(state,point,inputs,observers):
    actor,header,slots,stream,meter=state
    x=actor.copy();h=header.copy();pool=slots.copy();rng=stream.copy()
    history=[];events=[];created=[];paths=Counter()
    def issue(k,xyz,spatial):
        events.append(('issue',k,'local' if spatial else 'input',xyz,MASK,fbits(-PI/2),fbits(2.2),0,0,MASK))
        put(h,0x88,get(h,0x88)+1)
        if 9<=k<=14 and get(h,SPECIAL+4):
            p=get(h,SPECIAL+4)
            model_slot(pool,h,p,k,xyz,fbits(-PI/2),fbits(2.2),0,MASK,paths)
            created.append(p)
    def step():
        value=get(rng,4)
        events.extend([('next',1,value),('enter',),('leave',)])
        value=(value*48271)%2147483647
        put(rng,4,value);put(rng,20,value)
        return rnd(value%get(rng,16))
    limit=rnd(get(rng,16))
    def angle():return rnd(PI*rnd(rnd(step()/rnd(rnd(limit/2.)-1.))-1.))
    draws=0
    for a,args,fp in inputs:
        if a==RELOAD:x[8:0x5c]=bytes(84);put(x,0xb0,0);clock(x,0xb4)
        elif a==0x40f840:put(x,12,args[0]*7)
        elif a==0x40f860:put(x,8,args[0])
        elif a==0x40f870:put(x,4,args[0])
        elif a==0x40f900:put(x,0xc8,fp[1]);put(x,0xcc,fp[2])
        elif a==0x40f990:put(x,0x58+args[0]*4,args[1])
        elif a==0x40f9b0:put(x,4+args[0]*4,args[1])
        elif a==0x40f920:put(x,0xb0,args[0]);clock(x,0xb4)
        else:
            check(a==ALL and get(x,0xb8)==0 and get(x,0xb0)>0,'unexpected inputs')
            issue(get(x,4),point,False)
            t=angle()
            for i in range(1,21):
                count=get(x,4+i*4)+get(x,0x58+i*4)
                check(count<8,'invalid command sequence')
                for _ in range(count):
                    draws+=1
                    scale=rnd(rnd(rnd(step()/rnd(limit-1.0))*.5)+.5)
                    dx=rnd(math.cos(t)*single(get(x,0xc8)));dy=rnd(math.sin(t)*single(get(x,0xcc)))
                    pos=(fbits(rnd(dx*scale)+single(point[0])),fbits(rnd(dy*scale)+single(point[1])),fbits(single(point[2])+0.))
                    issue(i,pos,True)
                    t=wrap(rnd(rnd(t+rnd(PI/2))+rnd(angle()/4)))
            for k in range(observers):events.append(('notify',WATCH+0x180+k*32,AT,ACTOR+8,sha(bytes(x))))
            x[8:0x5c]=bytes(84);put(x,4,0)
        history.append(encode(x,h,pool,rng,meter,events))
    check(len(created)>=2 and len([z for z in events if z[0]=='next'])==1+2*draws,'incomplete coverage')
    return history,created,draws,get(h,0x88),get(rng,4)
def run_sequence(c,plan,inputs,edge):
    hist=[];c.ops.clear();c.issue_log.clear();c.created.clear();c.outside.clear()
    origin=snap(c)
    for a,args,fp in inputs:
        c.call(a,ACTOR,args=args,fp=fp,limit=180000)
        hist.append(encode(*observe(c,edge)))
        check(not c.outside,'emulated write beyond the active reward objects')
        measure(c,plan,a)
    current=snap(c)
    check(all(current[p]==b for p,b in origin.items()if p not in (ACTOR,POOL,BAG_HEAD,c.addr[RNG1])),'unrelated state mutation')
    return hist,c.created[:],len(c.issue_log)-1,get(current[BAG_HEAD],0x88),get(current[c.addr[RNG1]],4)
def run(seed,n):
    plan,cpus=start();ref=hashlib.sha256();scores={m:hashlib.sha256()for m in cpus};stats=Counter();faults={}
    for c in cpus.values():setup(c,plan)
    r=keyed(seed,'special-drop-rollback')
    for j in range(n):
        body=bytearray(r.randbytes(SIZE));put(body,0,j%2);body[0x58:0xac]=bytes(84)
        while True:
            h,pool=initialize(r,j)
            if get(h,SPECIAL+16) in SLOTS[2:5]:break
        stream=bytearray(struct.pack('<6I',0,r.randrange(1,2147483647),91,17,0xffff00,0))
        point=tuple(fbits(r.uniform(-120,120))for _ in range(3))
        initial=(body,h,pool,stream,j)
        truth=vector_input(j,False);prediction=vector_input(j,True)
        actual=expected(initial,point,truth,j%4);speculative=expected(initial,point,prediction,j%4)
        check(actual[0]!=speculative[0],'indistinguishable prediction')
        ref.update(b''.join(actual[0]));stats['scattered']+=actual[2];stats['live']+=len(actual[1])
        edge=r.randbytes(16)
        for m,c in cpus.items():
            prepare(c,initial,point,make_watch(j%4),edge)
            before=snap(c)
            direct=run_sequence(c,plan,truth,edge);after=snap(c)
            reset(c,before)
            predicted=run_sequence(c,plan,prediction,edge);stale=snap(c)
            reset(c,before);c.v.mem_write(c.addr[RNG1],stale[c.addr[RNG1]])
            missed=run_sequence(c,plan,truth,edge)
            check(missed[4]!=actual[4]and missed[0][-1]!=actual[0][-1]and missed[3]==actual[3],'stale stream not detected')
            stats['omitted_rng1']+=1
            reset(c,before)
            for p in (BAG_HEAD,POOL):c.v.mem_write(p,stale[p])
            missed=run_sequence(c,plan,truth,edge)
            check(missed[1]!=actual[1] and missed[3]!=actual[3] and missed[4]==actual[4],'stale reward state not detected')
            stats['omitted_list_and_storage']+=1
            reset(c,before)
            replay=run_sequence(c,plan,truth,edge)
            check(snap(c)==after and direct==replay,'replay state or trace differs')
            for label,x,y in [('direct',direct,actual),('replay',replay,actual),('predicted',predicted,speculative)]:
                if x!=y:
                    faults.setdefault(m,dict(window=j,phase=label,first=next((i for i in range(len(x[0]))if x[0][i]!=y[0][i]),None),want=y[1:],observed=x[1:]))
            stats['restored']+=1;scores[m].update(b''.join(replay[0]))
    return dict(summary=dict(cases=n,windows=n,roots=9,invocations=sum(c.calls for c in cpus.values()),failures=len(faults),additional_credit=0),history=stats,
       hashes={m:h.hexdigest()for m,h in scores.items()},expected=ref.hexdigest(),differences=faults,
       domain='Synthetic inputs, live special slots, ordinary free list empty. Compare every step, the initial draw and two further RNG1 draws per scattered item.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
