"""Independent offset and lifecycle checks for the short ECL-facing storage methods.
Use fresh guard bytes, realistic bounded slots, and the actual two sides of every bounds check.
Unknown argument meanings are never inferred from an unobserved register."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
A=DATA+0x1000
SIZE=0x7400
OBJECT=0x100
ARG=0x5160
NODES=0x52c0
SCENE=0x5500
WORLD=0x5900
COUNTERS=0x5c00
LARGE=0x11900000
REMOTE=LARGE+0xff8e8
ERROR=0x4027a0
ROUND=0x62ba8c
LOOKUP=0x40fb70
FLOAT_CASES=(0x40f490,0x40f520,0x40f530,0x40f540,0x40f550)
def enemy(i):return A+0x10000+0x7000*i
def init(c):
    c.escape=[];c.invalid=0;v=c.v
    v.mem_map(REMOTE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    level=c.addr[ROUND];check(level>=c.img.code_end,'writable region')
    v.mem_protect(level&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    for h,k in ((0x5d1a50,SCENE),(0x5d1a54,WORLD),(0x5d1bd8,COUNTERS)):
        v.mem_write(c.addr[h],word(A+k))
    def write(v,t,p,n,value,unused):
        if STACK-65536<=p and p+n<=STACK:return
        if A<=p and p+n<=A+SIZE:return
        if p in (REMOTE,level)and n==4:return
        c.escape.append((hex(p),n))
    def limit(v,p,n,unused):
        c.invalid+=1;v.emu_stop()
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    v.hook_add(UC_HOOK_CODE,limit,None,begin=c.addr[ERROR],end=c.addr[ERROR])
def draw(r):return r.choice([MASK,0,1,7,8,0x7fffffff,0x80000000,999,1000,r.getrandbits(32)])
def request(r,j,a,q,src):
    kind=q['kind'];x=bytearray(src);n=draw(r);fp=();params=();p=OBJECT;this=A+p
    result=None;remote=r.randbytes(36);level=draw(r);ids=[];result_width=32;offset=q.get('offset',0)
    if kind=='index':
        count=q['limit']or(8 if q['stride']==0x88 else 16)
        index=j%count;params=(index,);result=this+q['stride']*index
    if kind in ('store','set_index','set_round','set_scene_field','choose','color_scalar','byte'):params=(n,)
    if kind in ('default_pair','copy_pair','copy_vector'):
        loc=A+ARG if j%11 else this+offset
        if kind=='default_pair'and j%3==1:loc=0
        params=(loc,)
    if kind=='start_value':
        params=(n,r.getrandbits(32),A+ARG,A+ARG+(0 if j%3==0 else 4))
        put(x,p+0x24,r.getrandbits(32));put(x,p+0x20,r.getrandbits(32))
    if kind=='cap':put(x,p+0x1a0,draw(r));put(x,p+0x1a8,r.randrange(0,1<<31))
    if kind in ('get_index','set_index'):this=LARGE
    if kind=='color_component':params=(j%3,n)
    if kind=='increase':
        this=A+COUNTERS;params=(j%8,);put(x,COUNTERS+0xbc+params[0]*4,draw(r))
    if kind=='scene_flag':this=A+WORLD;put(x,WORLD+0x140,r.getrandbits(32))
    if kind=='enemy_flag':put(x,p+0x63a0,r.getrandbits(32))
    if kind=='cycle':
        ix=j%256;mod=1+(j//5)%256;v=r.randrange(0,1<<31)
        params=(ix,);put(x,p+0x9b4,mod);put(x,p+0x5b4+4*ix,v);put(x,p+0x1b4+4*(v%mod),n)
    if a in FLOAT_CASES:
        raw=fbits(r.choice([0.,-0.,.5,-23.125,4096.,r.uniform(-8000.,8000.)])) if kind=='subtract_time'else r.getrandbits(32)
        fp=(r.getrandbits(32),raw)
        if kind=='subtract_time':put(x,p+12,A+ARG);put(x,ARG,fbits(r.uniform(-8000,8000)))
    if kind in ('count_targets','has_id'):
        count=j%10;pool=r.sample(range(9),count);cursor=p+0x4b4c
        put(x,cursor+4,A+NODES if count else 0);put(x,cursor+16,A+NODES+16*(count-1)if count else A+cursor)
        depth=r.randrange(4);put(x,cursor+0x24,depth)
        for i in range(4):put(x,cursor+20+i*4,A+NODES+16*r.randrange(count)if count and r.randrange(2)else 0)
        key=r.choice([0,1,2,3,r.getrandbits(32)])
        if kind=='has_id':params=(key,);result_width=8
        for slot,index in enumerate(pool):
            q0=NODES+slot*16
            x[q0:q0+16]=word(enemy(index))+word(A+q0+16 if slot+1<count else 0)+word(A+q0-16 if slot else A+cursor)+word(A+cursor)
            health=r.choice([-1,0,1,-500,250]);flags=r.choice([0,1,16,32,0x1000,r.getrandbits(32)])
            ident=r.choice([key,1,2,MASK,r.getrandbits(32)])
            ids.append((enemy(index),health,flags,ident))
    y=x.copy();later=remote;final=level
    if kind=='store':put(y,p+offset,n)
    elif kind=='clear':put(y,p+offset,0)
    elif kind=='byte':y[p+offset]=n&255
    elif kind=='scalar':put(y,p+offset,fp[1])
    elif kind=='default_pair':y[p+offset:p+offset+8]=bytes(8)
    elif kind in ('copy_pair','copy_vector'):
        k=8 if kind=='copy_pair'else 12;start=params[0]-A
        y[p+offset:p+offset+k]=x[start:start+k]
    elif kind=='color_component':
        put(y,p+0x64,get(y,p+0x64)|1);put(y,p+0x54+4*params[0],n);result=n
    elif kind=='color_scalar':put(y,p+0x64,get(y,p+0x64)&~1);put(y,p+0x60,n)
    elif kind=='start_value':
        put(y,p+0x28,n);put(y,p+0x2c,params[1])
        put(y,p,get(x,ARG));put(y,p+4,get(x,params[3]-A));put(y,p+16,get(x,ARG))
        flags=get(x,p+0x24)
        if not flags&1:put(y,p+0x20,0)
        put(y,p+0x24,flags|1);put(y,p+0x14,-1);put(y,p+0x18,0);put(y,p+0x1c,0)
    elif kind=='cap':
        result=min(max(0,signed(get(x,p+0x1a0))),get(x,p+0x1a8));put(y,p+0x1a0,result)
    elif kind=='choose':result=max(-1,min(7,signed(n)))&MASK;put(y,p+0x54,result)
    elif kind=='increase':
        dest=COUNTERS+0xbc+4*params[0];put(y,dest,get(x,dest)+1)
    elif kind=='get_index':result=get(remote,16)
    elif kind=='set_index':later=paint(remote,16,n)
    elif kind=='cycle':result=n
    elif kind=='scene_flag':put(y,WORLD+0x140,get(x,WORLD+0x140)|0x20000)
    elif kind=='enemy_flag':put(y,p+0x63a0,get(x,p+0x63a0)|0x200)
    elif kind=='subtract_time':put(y,ARG,fbits(single(get(x,ARG))-single(fp[1])))
    elif kind=='set_scene_field':put(y,SCENE+0x2e8,n)
    elif kind=='set_round':final=min(999,max(0,signed(n)));put(y,WORLD+0x3c,n)
    elif kind in ('has_id','count_targets'):
        if kind=='has_id':result=int(bool(key)and any(z[3]==key for z in ids))
        else:result=sum(not(mask&0x31)and v<=0 for _,v,mask,_ in ids)
        if kind=='count_targets'or key:
            if get(x,cursor+20+4*depth):depth=min(depth+1,3)
            put(y,cursor+20+depth*4,0);put(y,cursor+0x24,max(0,depth-1))
    else:check(kind=='index','missing behavior '+kind)
    return (bytes(x),remote,level,ids),dict(ecx=this,args=params,fp=fp,clobber=j),bytes(y)+later+word(final)+(b''if result is None else word(result)),result,result_width
def install(c,data):
    x,remote,level,ids=data
    c.write(A,x);c.v.mem_write(REMOTE-16,remote);c.v.mem_write(c.addr[ROUND],word(level))
    for q,health,flags,ident in ids:
        c.write(q+0x635c,word(health));c.write(q+0x639c,word(flags));c.write(q+0x6858,word(ident))
def read(c,result):
    return c.read(A,SIZE)+c.read(REMOTE-16,36)+c.read(c.addr[ROUND],4)+(b''if result is None else word(result))
def check_rejections(c,a,limit,n):
    invalid=set([limit,limit+1,255,65535,0x7fffffff,0x80000000,0xffffffff])
    before=read(c,None);base=c.addr[a]
    for key in sorted(invalid):
        mark=c.invalid
        try:c.call(a,A+OBJECT,args=(key,))
        except ValueError as e:check('stack or return error'in str(e),'unexpected CPU failure')
        else:raise ValueError('out of bound index returned')
        check(not c.escape and read(c,None)==before and c.invalid==mark+1 and c.v.reg_read(IP)==c.addr[ERROR],'invalid error path')
    check(all(q==c.addr[ERROR]or(base<=q and q+s<=base+n)for q,s in c.blocks),'error path escaped')
    negative=sorted((q-base,s)for q,s in c.blocks if base<=q<base+n);c.blocks.clear()
    return dict(invalid=sorted(invalid),negative=negative)
def exercise(seed,n,absent=False):
    plan,cpus=start();obs={};errors={};totals=Counter();all_bad={}
    bodies={m:load('retail'if m=='R'else m)['observed']for m in cpus}if not absent else None
    for c in cpus.values():init(c)
    for h,t in plan['procedures'].items():
        if int(h,16) in stream.ROOTS:continue
        a=int(h,16);q=t['details'];r=keyed(seed,h);source=r.randbytes(SIZE)
        hashes={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();failed=0
        for j in range(n):
            before,params,want,expected,width=request(r,j,a,q,source)
            ref.update(want);totals['cases']+=1
            for m,c in cpus.items():
                install(c,before);value=c.call(a,**params)
                result=read(c,None if expected is None else value&((1<<width)-1))
                hashes[m].update(result)
                if result!=want or c.escape:
                    failed+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=mismatch(want,result),expected=expected,result=value,invalid=c.escape[:2]))
                    c.escape.clear()
        blocks={};rejections={}
        for m,c in cpus.items():
            # The same independent instruction-boundary measurement used by scene_path and dual_measured.
            length=t['length']if absent else bodies[m][hex(c.addr[a])]['n']
            blocks[m]=c.seen(a,length)
            if q.get('limit'):
                rejections[m]=check_rejections(c,a,q['limit'],length)
                visited=set(i for j,w in blocks[m]['blocks']+rejections[m]['negative']for i in range(j,j+w))
                check(visited==set(range(length)),'missed branch bytes in '+h)
                totals['rejected_calls']+=len(rejections[m]['invalid'])
        if rejections:all_bad[h]=rejections
        obs[h]=dict(cases=n,failures=failed,models=[],expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'] and (not rejections or rejections['R']==rejections['A']==rejections['B']))
    totals['invocations']=sum(c.calls for c in cpus.values())-totals['rejected_calls']
    totals['roots']=len(obs);totals['failures']=sum(x['failures']for x in obs.values())
    return dict(summary=totals,observations=obs,differences=errors,bounds_rejection=all_bad)

import wk_stream_probe as stream

def joint(seed,legacy,count):
    prior=exercise(seed,legacy)
    incoming=stream.direct(seed,count)
    check(len(prior['observations'])==44 and not prior['observations'].keys()&incoming['observations'].keys(),'joint inventory')
    summary=prior['summary']+Counter(incoming['summary'])
    summary['failures']=prior['summary']['failures']+incoming['summary']['failures']
    return dict(observations=prior['observations']|incoming['observations'],parts=[prior['summary'],incoming['summary']],
                differences=prior['differences']|incoming['differences'],bounds_rejection=prior['bounds_rejection'],summary=summary)

if __name__=='__main__':print(json.dumps(joint(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
