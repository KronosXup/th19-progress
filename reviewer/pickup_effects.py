"""Compare complete item actions to an independently driven composition of their original lower operations.
A separate reference CPU executes the known calls. No state is copied from that CPU into a candidate."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
import spawn_check as spawn
OFFER=0x520960
ACTIVATE=0x520a60
INSTALL=0x403f70
PATTERNS=0x59afc0
ITEM=DATA+0x4e000
CONTROL=DATA+0x50000
PANEL=CONTROL+0x80
LARGE=CONTROL+0x81570c
TEMP=CONTROL+0x400
AREA_SIZE=0xcf0
ROOTS={OFFER,ACTIVATE}
def initialize(c):
    spawn.setup(c)
    v=c.v
    p=c.addr[NOTE];v.mem_protect(p&~4095,((p+0x22f4+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(LARGE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(LARGE,word(ORIGIN))
    c.regions.extend([(ITEM,AREA_SIZE),(CONTROL,0x100),(p,0x22f4),(TEMP,4)])
    def notice(v,p,n,_):
        check(v.reg_read(CX)==c.addr[NOTE],'wrong notification owner')
        c.callsites.append(('notify',*struct.unpack('<II',c.read(v.reg_read(SP)+4,8))))
    addr=c.addr[QUEUE];v.hook_add(UC_HOOK_CODE,notice,begin=addr,end=addr)
    return c
def prepare(seed,j,key,table):
    state,glob,params,_,info=seed_state(seed,j,CREATE);data=list(state)
    r=keyed(seed,'effect-'+str(j)+'-'+str(key));kind=j%22 if key==OFFER else (j%8)+1
    value=r.choice([-1,0,1,9,16,48,74,89]);use=kind in (1,2,4,5,6,7,15,16,17,18,19)
    notice=(74 if kind in (4,5)else 48 if kind not in (1,2)else value)if use else -1
    item=bytearray(r.randbytes(AREA_SIZE));control=bytearray(r.randbytes(256))
    put(control,0,CONTROL);put(control,0x28,PANEL);put(control,0x90,ORIGIN)
    put(item,0xccc,kind);put(item,0xce4,value);put(item,0xcec,CONTROL)
    for k in [0xc80,0xc84,0xc88]:put(item,k,fbits(r.uniform(-530.,530.)))
    bank=bytearray(data[3]);n=info['chosen']
    template=bytearray(bank[ORIGINALS-ORIGIN+n*WIDTH:ORIGINALS-ORIGIN+(n+1)*WIDTH])
    script=94 if key==OFFER else get(table,kind*8)
    check(script<160,'unknown pattern')
    put(template,0x28,script);put(bank,SCRIPTS-ORIGIN+4*script,CODE)
    item[0x14:0x14+WIDTH]=data[0][mark(4):mark(4)+WIDTH]
    if key==ACTIVATE:
        put(item,0x578,0);put(item,0x57c,0)
    data[3]=bytes(bank)
    queue=bytearray(r.randbytes(0x22f4))
    for k in range(12):
        off=28+520*k;put(queue,off,100+k);put(queue,off+4,0)
    if j%13<12:
        off=28+520*(j%13)
        put(queue,off,notice if j%3 and notice>=0 else -1);put(queue,off+4,r.choice([0,1,59,60]))
    data.extend([bytes(item),bytes(control),bytes(queue),word(0xdead30f0)])
    return tuple(data),glob,script,bytes(template),kind,use,notice
def load_state(c,inputs):
    data,glob,script,template,*_=inputs
    start_frame(c,data,glob)
    c.write(ORIGINALS+script*WIDTH,template)
def collect(c):
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'unexpected write, exception or lock')
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock state changed')
    return tuple(c.read(p,k)for p,k in c.regions[:-1]),tuple(c.callsites),0
def lower(c,key,inputs):
    load_state(c,inputs)
    data,glob,script,template,kind,use,notice=inputs
    if key==OFFER:
        if use:
            layer=get(data[3])
            ret=c.call(CREATE,ORIGIN,args=(TEMP,layer,94,ITEM+0xc80,0,MASK,0,0),limit=300000)
            check(ret==TEMP,'handle result')
            if notice>=0:c.call(QUEUE,c.addr[NOTE],args=(notice,0))
    else:
        # Evaluating an independent lower-level invocation for the expected outcome only.
        c.call(INSTALL,ORIGIN,args=(ITEM+0x14,script),limit=300000)
    actual,calls,result=collect(c)
    if key==ACTIVATE:
        lst=list(actual);b=bytearray(lst[-3]);put(b,0xcc8,2);put(b,0x674,-1);b[0xafc]=0
        lst[-3]=bytes(b);actual=tuple(lst)
    check(c.read(ORIGINALS+script*WIDTH,WIDTH)==template,'changed script template')
    return actual,calls,result
def run(seed,n):
    plan,cpus=start();model=Raw('R',plan)
    for c in [*cpus.values(),model]:initialize(c)
    table=model.read(model.addr[PATTERNS],128)
    check(all(c.read(c.addr[PATTERNS],128)==table for c in cpus.values()),'different pattern table')
    obs={};diff={};total=0
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];ref=hashlib.sha256();sums={m:hashlib.sha256()for m in cpus};fails=0;stats=Counter()
        hooks={};lens={}
        for m,c in cpus.items():
            p=c.addr[a];lens[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+lens[m]-1)
        for j in range(n):
            inp=prepare(seed,j,a,table);data,_,script,source,kind,create,sound=inp;total+=1
            expected=lower(model,a,inp);ref.update(trace_hash(expected))
            stats.update(z[0]for z in expected[1]);stats['kind_'+str(kind)]+=1
            if a==OFFER:
                check(sum(z[0]=='create'for z in expected[1])==int(create)and sum(z[0]=='notify'for z in expected[1])==int(sound>=0),'wrong event oracle')
            else:check(get(expected[0][-3],0xcc8)==2,'missing active state')
            for m,c in cpus.items():
                load_state(c,inp);ret=c.call(a,ITEM,clobber=j,limit=320000)
                observed=collect(c);observed=(observed[0],observed[1],ret)
                check(c.read(TEMP,4)==data[-1] and c.read(ORIGINALS+script*WIDTH,WIDTH)==source,'temporary or template mutation')
                sums[m].update(trace_hash(observed))
                if observed!=expected:
                    fails+=1;diff.setdefault(h,{}).setdefault(m,dict(index=j,kind=kind,reason=reason(expected,observed)))
        seen={}
        for m,c in cpus.items():c.v.hook_del(hooks[m]);seen[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,failures=fails,models=row['details'].get('models',[]),expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in sums.items()},paths=stats,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=total,invocations=sum(c.calls for c in cpus.values()),lower_invocations=model.calls,failures=sum(q['failures']for q in obs.values())),observations=obs,differences=diff,os=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
