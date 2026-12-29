"""Independently observe ten activation slots. Probe adjacent binary32 velocities,
unrelated positions, nontrivial clock flags, old handles and both axes of the scale."""
import sys
sys.path[:0]=['/judge','/libpy']
from bloom_probe import *
import bloom_probe as bloom
from unicorn import UC_HOOK_MEM_READ,UC_MEM_READ
# (table, destructor, width, numeric script, frames, method, horizontal limit,
#  vertical limit if any, angle in degrees, angle mirror if any)
SCENES={
 0x41a280:(0x5a8e38,0x41aa90,0xd4,11,30,3,32,32,0,0),
 0x41c530:(0x5a901c,0x41d620,0x124,13,10,6,50,0,6,0),
 0x41dba0:(0x5a90d8,0x41ecd0,0xa8,8,10,6,50,0,7,0xa4),
 0x421210:(0x5a92a0,0x41ecd0,0xa8,13,10,4,88,0,7,0xa4),
 0x4231f0:(0x5a935c,0x424490,0xdc,14,10,4,96,32,7,0xd8),
 0x424930:(0x5a93f8,0x41ecd0,0xa8,15,600,0,600,0,7,0xa4),
 0x4276c0:(0x5a9590,0x428d00,0xac,10,10,4,32,0,7,0xa8),
 0x42b0f0:(0x5a9714,0x417090,0xa0,10,10,4,56,0,0,0),
 0x42c530:(0x5a97d0,0x41ecd0,0xa8,12,30,4,120,0,14,0xa4),
 0x42dc80:(0x5a98b0,0x424490,0xdc,11,20,4,128,64,16,0xd8)}
WIDTH_MAX=0x124
VELOCITY=0x20f4
EDGES=[0xbdccccce,0xbdcccccd,0xbdcccccc,0x80000000,0,0x3dcccccc,0x3dcccccd,0x3dccccce,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,1,0x80000001]
def check_table(c,plan):
    for key,(tab,d,width,*_)in SCENES.items():
        details=plan['procedures'][hex(key)]['details']
        check(int(details['table'],16)==tab and details['object_bytes']==width,'slot metadata')
        real={0:d,1:0x4177d0,2:key,5:0x409900,6:0x416fc0}
        if key!=0x41c530:real.update({4:0x409900,9:0x401f20,10:0x416fc0})
        reg=plan['anchors'][hex(tab)]
        check(reg['slots']=={str(i):hex(a)for i,a in real.items()}and reg['omitted_slots']==[i for i in range(11)if i not in real],'declared subset')
        for i in range(11):
            p=c.addr[tab]+4*i;to=get(c.read(p,4))
            if i in real:
                check(p in c.img.reloc and to==c.addr[real[i]]and c.img.code(to),'wrong dispatch '+str((key,i)))
            elif c.mode=='R':
                check(p in c.img.reloc and c.img.code(to),'missing original slot')
                if i==3:check(to==int(details['next_step'],16),'neighbor slot')
            else:check(not to and p not in c.img.reloc,'unexpected candidate method')
def initialize(c,plan):
    bloom.initialize(c,plan);check_table(c,plan)
    check(c.regions[-2]==(BASE,EXTENT),'parent layout')
    c.regions[-2]=(BASE,WIDTH_MAX+32)
    c.writes=[];c.reads=[]
    def track(v,k,p,n,value,_):
        if k==UC_MEM_READ:c.reads.append((p-PLAYER_A,n))
        else:c.writes.append((p-CLOCK_OWNER,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,track,begin=BASE,end=BASE+WIDTH_MAX+31)
    for i in (0,1):
        p=PLAYER_A+i*0x10000+VELOCITY
        c.v.hook_add(UC_HOOK_MEM_READ,track,begin=p,end=p+3)
def sample(seed,j,key):
    tab,d,z,script,n,method,x,y,angle,off=SCENES[key]
    data,glob,meta,actors,positions,template,strength,side,choice=bloom.supply(seed+'/'+hex(key),j,0x416d50)
    r=keyed(seed,'bearing/'+hex(key)+'/'+str(j))
    rows=list(data);bank=bytearray(rows[3])
    tpl=paint(template,0x28,script)
    put(bank,SCRIPTS-ORIGIN+4*script,CODE);rows[3]=bytes(bank)
    # The selected slot and its neighbors start independently of the program result.
    state=bytearray(r.randbytes(32+WIDTH_MAX));state[:16+0xa0]=rows[-2][:16+0xa0]
    put(state,16,tab)
    if y:
        count=r.randint(-50,450)
        for i,v in enumerate((count-1,count,fbits(count+.375),r.choice([0,1,MASK]),r.getrandbits(32))):put(state,16+0xb0+4*i,v)
    rows[-2]=bytes(state)
    near=EDGES[(j//2+j//35)%len(EDGES)] if j%19 else fbits(r.uniform(-1,1))
    lanes=[fbits(-2),fbits(2)];lanes[side]=near;lanes[1-side]=fbits(1.5 if single(near)<=0 else -1.5)
    meta=dict(meta,velocity=tuple(lanes))
    return tuple(rows),glob,meta,actors,positions,tpl,strength,side,choice
def place(c,key,case):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    rows=list(data);tab,d,z,script,*_=SCENES[key]
    rows[-2]=paint(paint(rows[-2],16,c.addr[tab]),16+0x68,c.addr[SIDES]+60*side)
    start_frame(c,rows,glob)
    c.v.mem_write(c.addr[SIDES],actors)
    for i,pos in enumerate(positions):
        p=PLAYER_A+i*0x10000
        c.write(p+0x44,word(ORIGIN if side==i else 0));c.write(p+0x68c,pos)
        c.write(p+VELOCITY,word(meta['velocity'][i]))
    c.write(PATTERNS+script*WIDTH,template)
    c.reads.clear();c.writes.clear()
    return rows
def branch(x):
    bound=single(0x3dcccccd)
    return -1 if single(x)<-bound else int(single(x)>bound)
def rounding(v):return single(fbits(v))
def wanted(rows,key,case):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    tab,d,z,script,n,method,v,w,angle,off=SCENES[key]
    level=max(0,min(strength,200));state=bytearray(rows[-2]);stats=bytearray(rows[-1])
    handle=(((meta['generation']+1)&65535)or 1)<<16|4
    put(stats,side*0x120+0x8c,level)
    put(state,16+0x60,handle)
    for p,factor in [(0x6c,v),(0x9c,w)]:
        if not factor:continue
        initial=16 if key==0x424930 else 1
        put(state,16+p,fbits(initial));put(state,16+p+4,fbits(level*factor/100))
        if key!=0x41a280:put(state,16+p+16,fbits(initial))
        init_clock(state,16+p+20)
        put(state,16+p+40,n);put(state,16+p+44,method)
    state[16+0x18:16+0x24]=positions[side]
    if angle:
        rad=rounding(rounding(single(0x40490fdb)/180)*angle)
        heading=branch(meta['velocity'][side])*rad
        if key==0x41c530:heading-=single(0x40490fdb)/2
        put(state,16+0x34,fbits(heading))
        if off:put(state,16+off,fbits(heading))
    if key!=0x41a280:put(state,16+0x30,fbits(1 if key==0x41c530 else 0))
    init_clock(state,16+4)
    return state,stats,handle
def validate(c,key,case,rows,result):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    tab,d,z,script,n,method,v,w,angle,off=SCENES[key]
    state,stats,handle=wanted(rows,key,case)
    check(result==0 and not c.bad and not c.held and c.read(0,4)==word(MASK),'state boundary '+str(c.bad[:3]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'guard change')
    check(c.read(PATTERNS+script*WIDTH,WIDTH)==template and c.read(c.addr[SIDES],120)==actors,'input drift')
    after=list(c.read(p,n)for p,n in c.regions);ev=c.callsites;ob=after[0]
    check(after[-2]==state and after[-1]==stats,'owner or strength offset '+str((mismatch(state,after[-2]),mismatch(stats,after[-1]))))
    check(ev[0]==('dispose',CLOCK_OWNER+0x60)and ev[1]==('lookup',POOL,get(rows[-2],16+0x60))and ev[2]==('create',ORIGIN,script,0,0,MASK,0),'wrong order '+str(ev[:4]))
    check(get(ob,mark(5)+0x578)==int(choice in (1,4))and get(ob,mark(8)+0x578)==int(choice==4),'old retirement')
    check(get(after[1],4)==get(rows[0],mark(4)+0x638)and ob[mark(4)+0x644] and get(ob,mark(4)+0x4dc)==4,'slot not allocated')
    check(get(ob,mark(4)+0x4d8)==handle and get(after[2])==handle>>16,'wrong generation')
    check(get(ob,mark(4)+0x508)==GROUPS+32*meta['pref']and get(ob,mark(4)+0x57c)==0,'unexpected group')
    check(get(after[3],0x238)==(get(rows[3],0x238)+1)&MASK and after[6]==rows[6],'wrong effect count or rate')
    kinds=[i[0]for i in ev]
    check(all(kinds.count(k)==1 for k in ('take','template','run','position','attach','create','dispose')),'incorrect call count')
    check(('template',ORIGIN,ptr(4),script)in ev,'wrong numeric template')
    for ix,area in [(3,4),(4,5)]:
        stream=bytearray(rows[area]);s=get(stream,4)
        for _ in range(ev.count(('next',ix))):
            s=(s*48271)%2147483647
            put(stream,4,s);put(stream,20,s)
        check(after[area]==stream,'wrong random stream evolution')
    check(c.writes and all(0<=p and p+n<=z for p,n,_ in c.writes),'write beyond actual object')
    x=meta['velocity'][side]
    check(c.reads==[(side*0x10000+VELOCITY,4)]*(0 if not angle else 1 if branch(x)<0 else 2),'read other player or skipped threshold '+repr(c.reads))
    after[-2]=paint(paint(after[-2],16,tab),16+0x68,SIDES+60*side)
    return tuple(after),tuple(ev),result,tuple(c.reads),tuple(c.writes)
def target(c,slot,key):
    p=get(c.read(CLOCK_OWNER,4))
    check(p==c.addr[SCENES[key][0]],'wrong table')
    a=get(c.read(p+4*slot,4))
    check(a==c.addr[{0:SCENES[key][1],1:0x4177d0,2:key,6:0x416fc0}[slot]],'wrong method')
def activate(c,key,case,j):
    rows=place(c,key,case);target(c,2,key)
    result=c.call(key,CLOCK_OWNER,clobber=j,limit=300000)
    return validate(c,key,case,rows,result)
def run(seed,count):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():initialize(c,plan)
    for a in SCENES:
        h=hex(a);row=plan['procedures'][h];n=row['length'];traces={};stats=Counter()
        sums={m:hashlib.sha256()for m in cpus};bad=0
        for m,c in cpus.items():
            p=c.addr[a];size=n if m=='R'else c.img.procs[p][0][1]
            traces[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1),size)
        for j in range(count):
            q=sample(seed,j,a)
            for m,c in cpus.items():
                try:out=activate(c,a,q,j)
                except Exception as e:raise ValueError((m,h,j,c.callsites[:8],str(e)))from e
                if m=='R':ref=out
                sums[m].update(trace_hash(out))
                if ref!=out:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,delta=reason(ref[:3],out[:3])if ref[:3]!=out[:3]else ['access order',ref[3:],out[3:]]))
            side=q[-2];x=q[2]['velocity'][side]
            stats['old_'+str(q[-1])]+=1;stats['side_'+str(side)]+=1
            stats['strength_'+('low'if q[-3]<0 else 'high' if q[-3]>200 else 'in')]+=1
            stats['direction_'+str(branch(x))]+=1
            if x in EDGES:stats['velocity_'+hex(x)]+=1
            stats['rng4_calls']+=ref[1].count(('next',4))
        marks={}
        for m,c in cpus.items():
            hook,length=traces[m];c.v.hook_del(hook);marks[m]=c.seen(a,length)
        digests={m:v.hexdigest()for m,v in sums.items()}
        obs[h]=dict(cases=count,failures=bad,models=row['details']['models'],paths=stats,hashes=digests,expected=digests['R'],
            blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(roots=len(obs),cases=count*len(obs),invocations=sum(c.calls for c in cpus.values()),
                failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors,system=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
