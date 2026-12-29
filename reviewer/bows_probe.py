"""Exercise the second trajectory family. Two distinct ownership routes, full embedded state,
all 48 supported script IDs and all defaults come from local, independently initialized inputs."""
import sys
sys.path[:0]=['/judge','/libpy']
from transits_probe import *
import transits_probe as tr
from unicorn import UC_HOOK_MEM_READ
LEAD=0x51c250
PRIM=0x4186e0
TYPE=0x53bd80
COLORED=(TYPE,0x53d280,LEAD)
TYPES={PRIM:61,0x41af40:11,TYPE:None,0x53d280:63,0x53f2c0:17,LEAD:None}
VIEWS=0x23000000
CAT=0x5c6650
CODE_INDEX=DATA+0x21000
def group_view(i):return VIEWS+i*0x1000000
def boot(c,plan):
    tr.init(c);v=c.v;ix=c.addr[CAT]
    for i in range(2):v.mem_map((group_view(i)+0x81570c)&~4095,4096,UC_PROT_READ)
    declared=plan['anchors'][hex(CAT)]
    check(declared['stride']==344 and len(declared['entries'])==48,'table shape')
    values=[get(c.read(ix+i*344,4))for i in range(48)]
    check(values==declared['entries'] and len(set(values))==48,'mismatched script numbers')
    c.selected=[]
    def step(v,k,p,n,val,_):c.selected.append((p-ix,n))
    v.hook_add(UC_HOOK_MEM_READ,step,begin=ix,end=ix+48*344-1)
    v.mem_write(c.addr[PAUSE],word(PAUSE_CONTEXT))
def setup_case(plan,seed,j,a):
    q=tr.sample(seed+'|'+hex(a),j,EMBED)
    r=keyed(seed,hex(a)+'|inline|'+str(j))
    q['program_case']=j%12
    q['paused']=a==LEAD and j%13==12
    q['choice']=(j+j//48)%48
    q['id']=TYPES[a] if TYPES[a]!=None else plan['anchors'][hex(CAT)]['entries'][q['choice']]
    q['inline']=a in (TYPE,LEAD);q['local']=a in (PRIM,*COLORED)
    q['color']=r.getrandbits(32)
    q['size']=fbits([-1.,0.,.2,5.99,6.,6.000001,10.,r.uniform(0,30)][j%8])
    q['at']=0xb0 if a==LEAD else 0x13c
    request=bytearray(q['data']);put(request,0x40,q['choice'])
    # Alternate live and clear outcomes across all index/side pairs, not a fixed mask per index.
    q['clear']=(j+j//24)%6 in (1,2);q['reason']=(j+j//24)%6
    q['data']=bytes(request)
    rows=list(q['state']);bank=bytearray(rows[3]);put(bank,0x224,CODE_INDEX)
    put(bank,0x22c,int(q['reason']==2));rows[3]=bytes(bank)
    b=bytearray(rows[OWNER]);start=16+q['at'];b[start:start+WIDTH]=rows[0][mark(4):mark(4)+WIDTH]
    if a==LEAD:
        b[16:16+0xb0]=r.randbytes(0xb0)
        put(b,16+0x6e4,q['side']);put(b,16+0x6e8,SIDES+60*q['side'])
    # Poison the fifth vector. None of these direct writes may initialize it.
    where=16+(0x3c if a==LEAD else 0xb8)+48
    b[where:where+12]=point(r.uniform(1,3),-533.,23.)
    rows[OWNER]=bytes(b);q['state']=tuple(rows)
    actors=bytearray(q['banks'])
    for i in (0,1):put(actors,60*i,group_view(i))
    q['banks']=bytes(actors)
    return q
def begin(c,a,q):
    place(c,q);v=c.v
    c.selected.clear()
    c.write(CODE_INDEX,bytes(4*331));c.write(CODE_INDEX+4*q['id'],word(0 if q['reason']==1 else CODE))
    c.write(PAUSE_CONTEXT+0x140,word(0x80000 if q['paused']else 0))
    for i in (0,1):
        v.mem_write(group_view(i)+0x81570c,word(ORIGIN if q['local']and i==q['side']else 0))
        c.write(gate(i)+0x4adc,word(ORIGIN if not q['local']and i!=q['side']else 0))
def invoke(c,a,q,j):
    args=(q['side'],INBOX,INBOX+12,q['choice'],q['color'],q['size'])if a==LEAD else(INBOX,)
    ret=c.call(a,OBJ,args=args,clobber=j,limit=300000)
    check(ret==0 and not c.bad and not c.held and c.read(0,4)==word(MASK),'write or stack '+str(c.bad[:3]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock imbalance')
    check(c.read(INBOX,84)==q['data'] and c.read(c.addr[SIDES],120)==q['banks'],'input mutation')
    return ret
def run_one(c,a,q,j):
    initial=q['state'];side=q['side'];data=q['data'];ret=invoke(c,a,q,j)
    after=tuple(c.read(p,n)for p,n in c.regions)
    if q['paused']:
        check(after==initial and not c.extra and not c.callsites and not c.seq and not c.selected,'paused owner ran')
        return after,(),ret
    expected_calls=[(SETUP,OBJ)]if a!=LEAD else[]
    at=q['at']
    expected_calls.extend([(INIT,OBJ+at),(INSTALL,ORIGIN,OBJ+at,q['id'])])
    check(c.extra==expected_calls,'unexpected library or install '+str(c.extra))
    check(c.selected==([(q['choice']*344,4)]if a in (LEAD,TYPE)else[]),'lookup outside selected field '+str(c.selected[:6]))
    one,values=stream(initial[4],c.seq,1);four,other=stream(initial[5],c.seq,4)
    check(one==after[4]and four==after[5]and initial[6:9]==after[6:9],'global state')
    check([k for k,_ in values[:3]]==[SHORT,NEXT,NEXT],'draws missing')
    age=0 if a==LEAD else 0x58;time=0x14 if a==LEAD else 0x6c;path=0x3c if a==LEAD else 0xb8
    owner=bytearray(initial[OWNER]);actual=bytearray(after[OWNER])
    if a!=LEAD:
        owner[20:20+84]=data
        owner[16+0x128:16+0x138]=word(OBJ)+bytes(12)
        put(owner,16+0x774,side);put(owner,16+0x778,c.addr[SIDES]+60*side)
    else:
        put(owner,16+0xa4,q['choice']);put(owner,16+0xa8,q['color'])
        put(owner,16+0xac,fbits(min(6.,single(q['size']))))
    timer(owner,16+age)
    duration=80+values[0][1]%80 if a==PRIM else 60+values[0][1]%100
    put(owner,16+time,duration)
    fscale=single(get(q['glob'][SCALE]))
    first=project(data[:12],side,fscale);last=project(data[12:24],1-side,fscale)
    begin_at=16+(0x18 if a==LEAD else 0x70)
    end_at=16+(0x24 if a==LEAD else 0x110)
    owner[begin_at:begin_at+12]=first;owner[end_at:end_at+24]=last+data[12:24]
    bound=get(initial[4],16);u=unit(values[1][1],bound);v=unit(values[2][1],bound)
    alpha=point(u*100,200 if a==PRIM else -400);omega=point(v*100,-300 if a==PRIM else 100)
    if not q['inline']and get(data,76):
        alpha=data[24:36];omega=data[36:48]
    idx=16+path
    owner[idx:idx+48]=first+last+alpha+omega
    timer(owner,idx+60);put(owner,idx+80,duration);put(owner,idx+84,8)
    anim=16+at;area=actual[anim:anim+WIDTH];cleared=q['clear']
    check(get(after[0],0xb4)==(get(initial[0],0xb4)+int(not cleared))&MASK,'wrong manager counter')
    check(after[1:3]==initial[1:3],'pool allocation or epoch changed')
    bank=bytearray(initial[3])
    if not cleared and q['program_case']==8:
        # The existing unmasked-destination program writes its three immediates, including the loop counter.
        # Predict them from the input RNG1, independently of either the trial or reference CPU's output.
        offset=CODE-ORIGIN
        check([get(bank,offset+n)&0xffff for n in (0,16,32)]==[100,103,201],'unexpected unmasked input')
        seed=get(initial[4],4);limit=get(initial[4],16)
        for _ in range(4):seed=forward(seed)
        value=f(f(seed%limit)/f(f(limit)-1.0))
        put(bank,offset+8,10);put(bank,offset+24,fbits(1.25+value));put(bank,offset+40,1)
    check(bank==after[3],'bank write '+str(mismatch(bank,after[3])))
    if cleared:
        blank=bytearray(WIDTH)
        if a in COLORED:
            st=word(fbits(fscale*single(0x3f4ccccd)))
            blank[0x54:0x5c]=st*2;blank[0x4ac:0x4b0]=bytes((255,128,128,128));blank[0x4b9]=1
        check(blank==area,'missing script result '+str(mismatch(blank,area)))
    else:
        check(get(area,0x620)==(OBJ if a==LEAD else OBJ+4),'parameter back reference')
        check(get(area,0x28)==q['id'] and ('run',OBJ+at)in c.callsites,'script not executed')
        if a in (LEAD,TYPE):check(get(area,0x610)==(4 if a==LEAD else 5),'action selection')
        if a in COLORED:
            check(area[0x54:0x5c]==word(fbits(fscale*single(0x3f4ccccd)))*2 and area[0x4ac:0x4b0]==bytes((255,128,128,128))and area[0x4b9]==1,'color or stretch')
    # Compare the full embedded script output across processors, never copy it into a trial CPU.
    owner[anim:anim+WIDTH]=area
    check(actual==owner,'outside expected fields '+str(mismatch(owner,actual)))
    if a!=LEAD:put(actual,16+0x778,SIDES+60*side)
    return (*after[:-1],bytes(actual)),(tuple(c.extra),tuple(c.seq),tuple(c.callsites),tuple(c.selected)),ret
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():boot(c,plan)
    for a in TYPES:
        h=hex(a);row=plan['procedures'][h];stats=Counter();ids=set();bad=0;hooks={}
        digests={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];size=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1),size)
        for j in range(n):
            q=setup_case(plan,seed,j,a)
            for m,c in cpus.items():
                begin(c,a,q)
                try:actual=run_one(c,a,q,j)
                except Exception as ex:raise ValueError((h,m,j,q['id'],str(ex),str(c.callsites)[:200]))from ex
                if m=='R':ref=actual
                digests[m].update(trace_hash(actual))
                if ref!=actual:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,delta=str(reason(ref,actual))[:234]))
            stats['side_'+str(q['side'])]+=1
            stats['paused'if q['paused']else'clear'if q['clear']else'run']+=1
            if not q['paused']:ids.add(q['id'])
            stats['rng4']+=sum(p[1]==4 for p in c.seq)
            if not q['inline']:stats['supplied' if get(q['data'],76)else'generated']+=1
        blocks={}
        for m,c in cpus.items():
            hk,size=hooks[m];c.v.hook_del(hk);blocks[m]=c.seen(a,size)
        measures={m:v.hexdigest()for m,v in digests.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details']['models'],paths=stats,ids=sorted(ids),expected=measures['R'],hashes=measures,
                    blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(z['failures']for z in obs.values())),
                observations=obs,differences=errors,system=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
