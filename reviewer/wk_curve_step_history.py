"""Run pan and tilt together through the original channel owner; replay predicted and corrected states."""
import sys
sys.path[:0]=['/judge','/libpy']
from tween_probe import *
from unicorn import UC_HOOK_CODE
STEP,CHANNEL=0x402c30,0x4bc9a0
PAN,TILT=0x34c,0x37c
U,V=0x3cc,0x3d0
def initial(seed,j):
    r=keyed(seed,'curve-window/'+str(j))
    data=bytearray(r.randbytes(N))
    a=OBJ-BASE0
    for off,kind in PLACEMENTS.items():
        put(data,a+off+20*TYPES[kind][0]+20,0)
    begin=r.randrange(-64,32);left=r.randrange(1,20);right=r.randrange(-13,0)
    v0=r.randrange(3,30);velocity=r.randrange(1,6)
    for off,values,limit,mode in [(PAN,(begin,begin+64,left,right,begin),4,8),(TILT,(v0,velocity,0,0,v0),-1,7)]:
        base=a+off
        for i,v in enumerate(values):put(data,base+4*i,fbits(v))
        for i,v in enumerate((-1,0,0,0,j&1,limit,mode)):put(data,base+20+4*i,v)
    return bytes(data),(begin,left,right,v0,velocity)
def model(q,k):
    start,left,right,origin,step=q;t=min(k,4)*.25
    pos=start*(t-1)**2*(2*t+1)+(start+64)*(3-2*t)*t*t+left*(1-t)**2*t+right*(t-1)*t*t
    return fbits(pos),fbits(origin+step*k)
def attach(c):
    c.seen_steps=[];c.active_calls=0
    def enter(v,p,n,_):
        sp=v.reg_read(SP);caller=get(c.read(sp,4))
        check(c.addr[CHANNEL]<=caller<c.addr[CHANNEL]+c.channel_len,'caller entry')
        c.seen_steps.append(v.reg_read(CX)-OBJ);c.active_calls+=1
    p=c.addr[STEP]
    c.v.hook_add(UC_HOOK_CODE,enter,begin=p,end=p)
def tick(c,state,speed,j):
    c.seen_steps.clear();c.write(BASE0,state);c.v.mem_write(c.addr[SPEED],word(fbits(speed)))
    c.call(CHANNEL,ecx=OBJ,clobber=j,limit=180000)
    check(not c.bad and get(c.read(c.addr[SPEED],4))==fbits(speed),'writes')
    out=c.read(BASE0,N);which=[o for o in (PAN,TILT)if get(state,OBJ-BASE0+o+40)!=0]
    check(c.seen_steps==which,'channel order '+repr((c.seen_steps,which)))
    return out
def simulate(c,b,q,j):
    records=[];a=OBJ-BASE0
    def run(prev,s,k=None):
        z=tick(c,prev,s,j+len(records))
        if k is not None:
            actual=(get(z,a+U),get(z,a+V));wanted=model(q,k)
            check(actual==wanted,'curve values '+str((j,k,actual,wanted)))
            check(get(z,a+PAN+40)==(4 if k<4 else 0),'expiry')
        records.append(hashlib.sha256(z).digest());return z
    first=run(b,1.,1);second=run(first,1.,2)
    third=run(second,1.,3);end=run(third,1.,4)
    tail=run(end,1.,5)
    wrong=run(first,.5);prediction=run(wrong,1.)
    check(wrong!=second and prediction!=third and get(wrong,a+U)!=get(second,a+U),'speed change missed')
    check(run(first,1.,2)==second and run(second,1.,3)==third and run(third,1.,4)==end and run(end,1.,5)==tail,'corrected history')
    for off,key in [(PAN+20,U),(TILT,V)]:
        bad=bytearray(first);lo=a+off;width=20 if key==U else 4
        bad[lo:lo+width]=prediction[lo:lo+width];z=run(bytes(bad),1.)
        check(get(z,a+key)!=get(second,a+key),'stale member')
    check(run(b,1.,1)==first,'start state')
    return b''.join(records)
def windows(seed,n):
    p,cs=setup()
    for c in cs.values():
        c.channel_len=p['procedures'][hex(CHANNEL)]['length']if c.mode=='R'else c.img.procs[c.addr[CHANNEL]][0][1]
        attach(c)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        b,q=initial(seed,j)
        for m,c in cs.items():
            proof=simulate(c,b,q,j)
            if m=='R':goal=proof
            else:check(proof==goal,'channel history '+str((j,m)))
            hashes[m].update(proof)
    values={k:v.hexdigest()for k,v in hashes.items()}
    visits={m:c.active_calls for m,c in cs.items()}
    check(len(set(visits.values()))==len(set(values.values()))==1,'caller variation')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),
        expected=values['R'],hashes=values,visits=visits,history=dict(corrected=n,stale_clock=n,stale_value=n,wrong_speed=n),
        differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(windows(sys.argv[1],int(sys.argv[2]))))
