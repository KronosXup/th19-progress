"""Execute the complete activation slot against three live numeric banks. Check the previous
owner, the fresh slot, both random streams, side strength and the exact time initialization."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
import spawn_check as stock
import bloom_clocks as side_ops
ROOTS={0x416d50:(15,20,4,64,0x416e80),0x417840:(15,20,4,14,0x417980),
       0x4184a0:(16,60,2,128,0x418600),0x419360:(11,30,6,30,0x4194d0),0x41b920:(11,30,6,48,0x41ba80)}
SIDES=0x5d1a60
DISPOSE=0x4cb3d0
CLOCK_OWNER=DATA+0x24100
BASE=CLOCK_OWNER-16
EXTENT=0xa0+32
PLAYER_A=DATA+0x30000
STAT_A=DATA+0x2a000
PATTERNS=DATA+0x12000
def initialize(c,plan):
    stock.setup(c);side_ops.verify_tables(c,plan)
    c.regions.extend([(BASE,EXTENT),(STAT_A,0x240)])
    def event(vm,p,n,key):
        if key==DISPOSE:c.callsites.append(('dispose',vm.reg_read(CX)))
        if key==CREATE:
            sp=vm.reg_read(SP)
            check(get(c.read(sp+32,4))==0,'unexpected direct output')
    for k in (DISPOSE,CREATE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    for a,(script,frames,mode,value,upd)in ROOTS.items():
        reg=plan['procedures'][hex(a)]['details']
        check((reg['animation'],reg['frames'],reg['method'],reg['scale'])==(script,frames,mode,value),'source description')
        check(int(reg['table'],16)==side_ops.UPDATES[upd],'incorrect neighboring slot')
def supply(seed,j,key):
    script,n,mode,value,t=ROOTS[key]
    r=keyed(seed,hex(key)+'/'+str(j))
    data,glob,_,_,meta=seed_state(seed,j,CREATE)
    rows=list(data);ob=bytearray(rows[0]);bank=bytearray(rows[3])
    loc=ORIGINALS-ORIGIN+meta['chosen']*WIDTH
    template=bytearray(bank[loc:loc+WIDTH])
    put(template,0x28,script);put(bank,SCRIPTS-ORIGIN+4*script,CODE);put(bank,0x210,PATTERNS)
    # Preserve the earlier generation in a different live slot.
    old=0x87650005;choice=j%5
    handle=(0,old,old^0x10000,old,old)[choice]
    ob[mark(5)+0x644]=int(choice!=3)
    for i in (5,8):
        put(ob,mark(i)+0x540,0);put(ob,mark(i)+0x578,0)
    if choice==4:
        put(ob,mark(5)+0x540,PREVIOUS)
        put(bank,PREVIOUS-ORIGIN,ptr(8));put(bank,PREVIOUS-ORIGIN+4,0)
    side=j//3%2;actors=bytearray(120);stats=bytearray(r.randbytes(0x240))
    strength=[-2147483648,-1,0,1,50,100,199,200,201,2147483647,r.randint(-200,400),r.randint(0,200)][j%12]
    positions=[];put(stats,side*0x120+0x8c,strength)
    for i in range(2):
        put(actors,60*i,i);put(actors,60*i+4,PLAYER_A+i*0x10000);put(actors,60*i+0x2c,STAT_A+0x120*i)
        pos=struct.pack('<3f',r.uniform(-176,176),r.uniform(0,448),r.uniform(-1,1));positions.append(pos)
    state=bytearray(r.randbytes(EXTENT))
    put(state,16,side_ops.UPDATES[t]);put(state,16+0x60,handle)
    put(state,16+0x64,side);put(state,16+0x68,SIDES+60*side)
    for off in (4,0x80):
        count=r.randint(-2,120)
        for k,val in enumerate([count-1,count,fbits(count+.375),r.choice([0,1,MASK]),r.getrandbits(32)]):put(state,16+off+4*k,val)
    rows[0]=bytes(ob);rows[3]=bytes(bank);rows.extend([bytes(state),bytes(stats)])
    return tuple(rows),glob,meta,bytes(actors),tuple(positions),bytes(template),strength,side,choice
def place(c,key,case):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    rows=list(data);tab=side_ops.UPDATES[ROOTS[key][4]]
    rows[-2]=paint(paint(rows[-2],16,c.addr[tab]),16+0x68,c.addr[SIDES]+60*side)
    start_frame(c,rows,glob)
    c.v.mem_write(c.addr[SIDES],actors)
    for i,pos in enumerate(positions):
        p=PLAYER_A+i*0x10000
        c.write(p+0x44,word(ORIGIN if side==i else 0));c.write(p+0x68c,pos)
    c.write(PATTERNS+ROOTS[key][0]*WIDTH,template)
    return rows
def init_clock(b,offset):
    if get(b,offset+16)&1==0:
        put(b,offset+12,0);put(b,offset+16,get(b,offset+16)|1)
    put(b,offset,MASK);put(b,offset+4,0);put(b,offset+8,0)
def wanted(rows,key,case):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    script,n,mode,value,t=ROOTS[key];x=max(0,min(strength,200))
    state=bytearray(rows[-2]);stats=bytearray(rows[-1]);high=((meta['generation']+1)&65535)or 1;handle=high<<16|4
    put(stats,side*0x120+0x8c,x)
    for off,z in [(0x60,handle),(0x94,n),(0x98,mode),(0x6c,fbits(1)),(0x70,fbits(x*value/100))]:put(state,16+off,z)
    init_clock(state,16+0x80);state[16+0x18:16+0x24]=positions[side]
    if key==0x417840:put(state,16+0x1c,0);put(state,16+0x9c,fbits(1))
    if key==0x419360:put(state,16+0x7c,fbits(1))
    if key in (0x4184a0,0x419360,0x41b920):init_clock(state,16+4)
    return state,stats,handle
def valid(c,key,case,rows,result):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    script,n,mode,value,t=ROOTS[key]
    state,stats,handle=wanted(rows,key,case)
    check(result==0 and not c.bad and not c.held and c.read(0,4)==word(MASK),'bad activation writes, handler or result '+str(c.bad[:4]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'stale guard')
    check(c.read(PATTERNS+script*WIDTH,WIDTH)==template and c.read(c.addr[SIDES],120)==actors,'changed input')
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
        stream=bytearray(rows[area]);seed=get(stream,4)
        for _ in range(ev.count(('next',ix))):
            seed=(seed*48271)%2147483647
            put(stream,4,seed);put(stream,20,seed)
        check(after[area]==stream,'wrong random stream evolution')
    tab=side_ops.UPDATES[t];after[-2]=paint(paint(after[-2],16,tab),16+0x68,SIDES+60*side)
    return tuple(after),tuple(ev),result
def activate(c,key,case,j):
    rows=place(c,key,case);p=get(c.read(CLOCK_OWNER,4))
    check(get(c.read(p+8,4))==c.addr[key],'wrong method')
    result=c.call(key,CLOCK_OWNER,clobber=j,limit=300000)
    return valid(c,key,case,rows,result)
def run(seed,count):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():initialize(c,plan)
    for a in ROOTS:
        h=hex(a);row=plan['procedures'][h];n=row['length'];traces={};stats=Counter()
        sums={m:hashlib.sha256()for m in cpus};bad=0
        for m,c in cpus.items():
            p=c.addr[a];size=n if m=='R'else c.img.procs[p][0][1]
            traces[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1),size)
        for j in range(count):
            q=supply(seed,j,a)
            for m,c in cpus.items():
                try:out=activate(c,a,q,j)
                except Exception as e:raise ValueError((m,h,j,c.callsites[:8],str(e)))from e
                if m=='R':ref=out
                sums[m].update(trace_hash(out))
                if ref!=out:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,delta=reason(ref,out)))
            stats['old_'+str(q[-1])]+=1;stats['side_'+str(q[-2])]+=1;stats['strength_'+('low'if q[-3]<0 else 'high' if q[-3]>200 else 'in')]+=1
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
