"""Exercise real Bank allocation, command dispatch, owner fields and notice queue together."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *
CHARGED,FIXED=0x421f80,0x422150
OFF=SELF-LOCAL
def attach(c):
    connect(c)
    p=c.addr[CREATE]
    def enter(vm,p,n,_):
        sp=vm.reg_read(SP)
        check(STACK-65536<=get(c.read(sp+4,4))<STACK,'output temporary')
        # The nominal resource slot is not consumed. Still compare its caller-provided value.
        c.callsites.append(('resource',get(c.read(sp+8,4)),get(c.read(sp+32,4))))
    c.v.hook_add(UC_HOOK_CODE,enter,begin=p,end=p)
    def observe(vm,k,p,n,v,_):
        c.callsites.append(('owner',p-SELF,n,v&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observe,begin=SELF,end=SELF+0x137)
    top=c.addr[NOTICE]
    def queue(vm,k,p,n,v,_):
        c.callsites.append(('queue',p-top,n,v&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,queue,begin=top,end=top+0x22f3)
    check(get(c.read(c.addr[0x5c4e0a]+41*20,4))&65535==100,'lifetime')
def fixture(seed,j,h,history=False):
    v,g=base(seed,j);r=keyed(seed,'activated/'+str(j))
    b,q,player=v[13:];bank=(ORIGIN,BANK2)[(j//5)%2]
    level=(-2147483648,-1,0,1,17,100,199,200,201,2147483647)[(j//4)%10]
    active=0 if history else (0,1,0,0xffffffff,0,0x80000000,0,0)[j%8]
    for p,x in ((SELF+0xcc,(0,1,-1,3)[(j//7)%4]),(SELF+0xd0,CTX),(SELF+0x110,active),
                (CTX+4,PLAYER),(CTX+44,LEVELS),(LEVELS+0x8c,level),(PLAYER+0x44,bank)):
        if p>=PLAYER:put(player,p-PLAYER,x)
        else:put(b,p-LOCAL,x)
    for i in range(3):
        put(player,0x68c+4*i,(0,0x80000000,1,fbits(r.uniform(-320,320)),fbits(.9))[(j+i)%5])
    for i,p in enumerate([0x88,0xf0]):
        put(b,OFF+p+16,r.getrandbits(31)*2+((j//3>>i)&1))
    for i in range(12):put(q,28+520*i,i+1);put(q,32+520*i,0)
    row=28+520*(j%12);shape=0 if history else (j//3)%5
    if shape==0:put(q,row,MASK)
    elif shape in (1,2,3):put(q,row,41);put(q,row+4,(0,59,60)[shape-1])
    if j%17==0:put(v[2],0,0xffff)
    if history:put(b,PAUSED-LOCAL+0x140,0)
    return tuple(map(bytes,v)),g
def invoke_action(c,h,s,g,j):
    return invoke(c,h,'',s,g,dict(args=(j*670093&MASK,)if h==CHARGED else()),j)
def validate(h,s,z,paths):
    out,ev,ret=z
    check(ret==0,'wrong return')
    if h==CHARGED and get(s[13],OFF+0x110):
        check(out==s and not ev,'active charge should exit');paths['skip']+=1;return
    paths['active']+=1
    b=bytearray(s[13]);q=bytearray(s[14]);player=s[15]
    check(out[6:9]==s[6:9] and out[10:13]==s[10:13] and out[15]==player,'input damage')
    def set_at(k,x):put(b,OFF+k,x)
    def clock(off):
        flags=get(b,OFF+off+16)
        paths[f'clock{off}_{flags&1}']+=1
        if not flags&1:set_at(off+12,0);set_at(off+16,flags|1)
        set_at(off,MASK);set_at(off+4,0);set_at(off+8,0)
    fixed=h==FIXED
    if fixed:set_at(0x110,1)
    position=player[0x68c:0x698];b[OFF+0x9c:OFF+0xa8]=position;clock(0x88)
    bank=get(player,0x44);script=10 if fixed else 8
    sequence=((get(s[2])+1)&65535)or 1
    leading=get(s[1],4)-0x634
    slot=(leading-ptr(0))//STEP
    check(slot in (4,6,7)and ptr(slot)==leading,'valid head')
    identity=(sequence<<16)|slot
    set_at(0xd4 if fixed else 0x134,identity)
    check(get(out[2])==sequence and get(out[1],4)==get(s[0],mark(slot)+0x638) and
          get(out[0],mark(slot)+0x4d8)==identity and out[0][mark(slot)+0x644] and
          out[0][mark(slot)+0x614:mark(slot)+0x620]==position,'pool allocation')
    paths['wrap']+=int(get(s[2])==0xffff)
    for idx,addr in ((3,ORIGIN),(9,BANK2)):
        check(get(out[idx],0x238)==(get(s[idx],0x238)+int(bank==addr))&MASK,'bank counter')
    for alias,region in ((3,4),(4,5)):
        before=bytearray(s[region])
        for _ in range(ev.count(('next',alias))):
            after=get(before,4)*48271%2147483647
            put(before,4,after);put(before,20,after)
        check(out[region]==before,'random state')
    if not fixed:
        raw=signed(get(b,LEVELS-LOCAL+0x8c));power=min(200,max(0,raw))
        put(b,LEVELS-LOCAL+0x8c,power)
        paths['low' if raw<0 else 'high'if raw>200 else 'inside']+=1
        if raw in (0,200):paths['at'+str(raw)]+=1
    for p,x in ((0x104,60 if fixed else 10),(0x108,4),(0xdc,fbits(1.)),(0xec,fbits(1.)),
        (0xe0,fbits(128. if fixed else f(f(power*48.)/100.)))):set_at(p,x)
    clock(0xf0)
    pan=520 if get(b,OFF+0xcc) else -520;paths['side'+str(int(pan>0))]+=1
    check([e for e in ev if e[0] in ('create','notice')]==[('create',bank,script,SELF+0x9c,0,MASK,0),('notice',41,pan&MASK)],'true factory and notice')
    check([e for e in ev if e[0]=='resource']==[('resource',SELF+(0x90 if fixed else 0x8c),0)],'nominal resource slot')
    check(all(sum(e[0]==op for e in ev)==1 for op in ('take','template','run','position','attach')),'missing native code')
    for i in range(12):
        p=28+520*i;value=signed(get(q,p));n=get(q,p+4)
        if value<0:
            put(q,p,41);put(q,p+4,1);put(q,p+8,pan);put(q,0x1a88+41*24,100)
            paths['insert']+=1;break
        if value==41:
            if n<60:put(q,p+4,n+1);put(q,p+8+4*n,pan)
            paths['count'+str(n)]+=1;break
    else:paths['saturated']+=1
    check(out[13]==b and out[14]==q,'owner/notice '+str((mismatch(b,out[13]),mismatch(q,out[14]))))
def direct(seed,count):
    plan,cs=start();obs={};bad={}
    for c in cs.values():attach(c)
    for h in (CHARGED,FIXED):
        key=hex(h);stats=Counter();hashes={m:hashlib.sha256()for m in cs}
        lengths={m:load('retail'if m=='R'else m)['observed'][hex(c.addr[h])]['n']for m,c in cs.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[h],end=c.addr[h]+lengths[m]-1)for m,c in cs.items()}
        for j in range(count):
            s,g=fixture(seed,j,h)
            for m,c in cs.items():
                run=invoke_action(c,h,s,g,j)
                if m=='R':ref=run;validate(h,s,ref,stats)
                elif run!=ref:
                    z=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=dict(case=j,difference=reason(ref,run))));z['n']+=1
                hashes[m].update(trace_hash(run))
        blocks={}
        for m,c in cs.items():c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,lengths[m])
        obs[key]=dict(cases=count,paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=len(bad.get(key,{})),
         expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},models=['native thread and SRW primitives'])
    return dict(summary=dict(roots=2,cases=count*2,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations=obs,differences=bad)

def history(seed,n):
    _,cpus=start();stats=Counter();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():attach(c)
    for j in range(n):
        s,g=fixture(seed,j,CHARGED,True)
        for m,c in cpus.items():
            start_frame(c,s,g)
            own=tuple(c.read(p,b)for p,b in c.regions)
            def run(h,st):
                z=invoke_action(c,h,st,g,j)
                if m=='R':validate(h,st,z,Counter())
                return z
            opening=run(CHARGED,own)
            midpoint=tuple(c.read(p,b)for p,b in c.regions)
            check(opening[0]==midpoint,'state after creation')
            fixed=run(FIXED,midpoint)
            skipped=run(CHARGED,fixed[0])
            check(skipped[0]==fixed[0] and not skipped[1],'follow-up must reject')
            forecast=list(own)
            power=LEVELS-LOCAL+0x8c
            updated=paint(own[13],power,200 if signed(get(own[13],power))<100 else 0)
            forecast[13]=paint(updated,OFF+0xcc,int(not get(own[13],OFF+0xcc)))
            forecast[15]=paint(own[15],0x68c,get(own[15],0x68c)^0x80000000)
            wrong=run(CHARGED,tuple(forecast));after_wrong=run(FIXED,wrong[0])
            check(wrong[0][14]!=midpoint[14] and wrong[0][13]!=midpoint[13],'forecast did not change position/queue')
            corrected=run(CHARGED,own)
            check(corrected==opening and run(FIXED,corrected[0])==fixed,'replay')
            stats['corrected']+=1
            check(run(FIXED,midpoint)==fixed,'midpoint')
            stats['midpoint']+=1
            for field in ('active','generation','notice','power'):
                stale=list(own)
                if field=='active':stale[13]=paint(own[13],OFF+0x110,get(after_wrong[0][13],OFF+0x110))
                if field=='generation':stale[2]=after_wrong[0][2]
                if field=='notice':stale[14]=after_wrong[0][14]
                if field=='power':stale[13]=paint(own[13],power,get(wrong[0][13],power))
                changed=run(CHARGED,tuple(stale))
                check(changed!=opening and changed[0][14 if field=='notice'else 13]!=midpoint[14 if field=='notice'else 13],
                      'undetected '+field)
                stats['omitted_'+field]+=1
                hashes[m].update(trace_hash(changed))
            for z in (opening,fixed,skipped,wrong,after_wrong):hashes[m].update(trace_hash(z))
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=stats,
        expected=hashes['R'].hexdigest(),hashes={m:z.hexdigest()for m,z in hashes.items()},differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
