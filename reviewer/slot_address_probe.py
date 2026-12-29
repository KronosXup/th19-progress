"""Run the selected slot, the actual guard and release paths, and their public caller.
Only the callback, OS lock result, C++ error, delete and guard finish are external.
The selected address and the guard's stored pointer always come from executed code.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from collections import Counter

SELECT,TAKE,RELEASE,DROP=0x401890,0x401850,0x40d340,0x530ba0
ROOTS=(SELECT,TAKE,RELEASE)
SLOTS,SIDES,POOL=0x62ad18,0x5d1a60,0x5d1a20
ENTER,ERROR,DELETE,FINISH=0x46230c,0x4627e2,0x4633ed,0x4018b0
PORT=0x3500000
OBJECT,VTABLE,MANAGER,GUARD=DATA+0x100,DATA+0x200,DATA+0x300,DATA+0x400
SIZE=0xc00
MAX_DEPTH=0x7fffffff


def setup(c):
    v=c.v
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    for a,n in [(SLOTS,96),(SIDES,120),(POOL,4)]:
        p=c.addr[a]
        check(p>=c.img.code_end,'unexpected global')
        for page in range(p&~4095,p+n,4096):
            v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(c.addr[SIDES]+20==c.addr[0x5d1a74],'side offset')
    c.frames={a:load('retail'if c.mode=='R'else c.mode)['observed'][hex(c.addr[a])]['n'] for a in (*ROOTS,DROP)}
    c.services={c.addr[h]:h for h in (ENTER,ERROR,DELETE,FINISH)}
    c.services[PORT]=PORT
    c.executed=set()

    def write(vm,kind,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.root==TAKE and p==GUARD and n==4 and value==c.lock:return
        if c.root!=SELECT and p==c.lock+44 and n==4 and value==MAX_DEPTH-1:return
        if c.root==DROP and p==c.side_ptr and n==4 and value==0:
            c.events.append(('clear',c.side));return
        raise ValueError('unexpected non-stack store '+repr((c.mode,hex(c.root),hex(p),n)))

    def read(vm,kind,p,n,value,_):
        if c.root==SELECT:
            check(STACK-65536<=p and p+n<=STACK,'selector read outside stack')

    def callback(vm,p,n,_):
        sp=vm.reg_read(SP)
        cx=vm.reg_read(CX)
        def arg():return get(c.read(sp+4,4))
        if p not in c.services:
            owner=next((a for a,length in c.frames.items() if c.addr[a]<=p and p+n<=c.addr[a]+length),None)
            check(owner is not None,'unexpected executed instruction '+hex(p))
            if owner==c.root:c.executed.add((p-c.addr[owner],n))
            if p!=c.addr[owner]:return
            if owner==SELECT:
                check(cx==c.base and arg()==c.index,'selector received wrong array or index')
                c.events.append(('select',arg()))
            elif owner==TAKE:
                check(arg()==c.lock,'wrong selected pointer')
                if c.root==TAKE:check(cx==GUARD,'guard object')
                else:check(STACK-65536<=cx<STACK,'guard must be local')
                c.guard=cx
                c.events.append(('take',c.index))
            elif owner==RELEASE:
                check(cx==MANAGER and arg()==c.object,'pool receiver')
                c.events.append(('release',arg()))
            else:
                check(cx==c.side,'caller side')
                c.events.append(('side',cx))
            return
        kind=c.services[p];pop=0;ret=0xc7c7c7c7
        if kind==PORT:
            check(cx==OBJECT and arg()==0,'virtual release')
            c.events.append(('virtual',arg()));pop=4
        elif kind==ENTER:
            check(c.guard is not None and get(c.read(c.guard,4))==arg()==c.lock,'lock identity before enter')
            check(get(c.read(c.lock+44,4))==c.depth,'entry depth')
            c.events.append(('enter',c.index,c.reply));ret=c.reply
        elif kind==ERROR:
            check(get(c.read(c.guard,4))==c.lock,'lost held pointer on error')
            c.events.append(('error',arg(),get(c.read(c.lock+44,4))))
            vm.emu_stop();return
        elif kind==DELETE:
            check(arg()==OBJECT and get(c.read(c.guard,4))==c.lock,'delete before guard')
            c.events.append(('delete',arg()))
        else:
            check(cx==c.guard and get(c.read(cx,4))==c.lock,'unlock of other guard')
            c.events.append(('finish',c.index))
        vm.reg_write(AX,ret);vm.reg_write(CX,0x11113579);vm.reg_write(DX,0x22222468)
        vm.reg_write(SP,sp+4+pop);vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_CODE,callback)
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    v.hook_add(UC_HOOK_MEM_READ,read)


def scenario(r,a,j):
    # The depth field is an input at the modeled lock boundary. No OS synchronization is claimed.
    index=j%2 if a in (SELECT,TAKE) else 1
    side=j%2
    present=(j//2)%4!=0
    obj=OBJECT if present else 0
    local=DATA+0x500+16*r.randrange(64)
    address=local+48*index
    x=bytearray(r.randbytes(SIZE));put(x,OBJECT-DATA,VTABLE);put(x,VTABLE-DATA,PORT)
    slots=bytearray(r.randbytes(96));sides=bytearray(r.randbytes(120))
    put(sides,side*60+20,obj)
    mode=(j//8)%4
    depth=MAX_DEPTH if mode==2 else r.choice((0,1,2,7,MAX_DEPTH-1))
    reply=37 if mode in (1,3) else 0
    put(slots,48*index+44,depth)
    put(x,address-DATA+44,depth)
    after=x.copy();stored=slots.copy();completed=sides.copy()
    locked=a==TAKE or (a in (RELEASE,DROP) and present)
    err=(5 if reply else 6 if depth==MAX_DEPTH else 0) if locked else 0
    log=[]
    if a==DROP:log.append(('side',side))
    if a==RELEASE or (a==DROP and present):log.append(('release',obj))
    if a in (RELEASE,DROP) and present:log.append(('virtual',0))
    if a==SELECT or (a in (RELEASE,DROP) and present):log.append(('select',index))
    if locked:
        if a==TAKE:put(after,GUARD-DATA,address)
        log.extend([('take',index),('enter',index,reply)])
        if err==6:
            if a==TAKE:put(after,address-DATA+44,depth-1)
            else:put(stored,48*index+44,depth-1)
        if err:log.append(('error',err,depth-int(err==6)))
        elif a!=TAKE:log.extend([('delete',OBJECT),('finish',index)])
    if a==DROP and not err:
        put(completed,60*side+20,0);log.append(('clear',side))
    ret=address if a==SELECT else GUARD if a==TAKE and not err else None
    params={SELECT:(local,(index,)),TAKE:(GUARD,(address,)),RELEASE:(MANAGER,(obj,)),DROP:(side,())}[a]
    return dict(x=x, slots=slots, sides=sides, after=after, stored=stored, completed=completed,
                obj=obj, side=side, index=index, local=local, reply=reply, depth=depth, locked=locked,
                err=err, ret=ret, params=params, log=log)


def encode(x,slots,sides,ret,events):
    return bytes(x)+bytes(slots)+bytes(sides)+repr((ret,events)).encode()


def test(seed,n,chain=False):
    plan,cpus=start()
    for c in cpus.values():setup(c)
    reports={}
    for a in ((DROP,) if chain else ROOTS):
        h=hex(a);r=keyed(seed,'slot/'+h);expected=hashlib.sha256()
        digests={m:hashlib.sha256() for m in cpus};stats=Counter()
        for j in range(n):
            s=scenario(r,a,j)
            want=encode(s['after'],s['stored'],s['completed'],s['ret'],s['log'])
            expected.update(want)
            if a==SELECT:stats['index_'+str(s['index'])]+=1
            elif s['err']:stats['error_'+str(s['err'])]+=1
            elif s['locked']:stats['success']+=1
            else:stats['null']+=1
            if chain:stats['side_'+str(s['side'])]+=1
            for m,c in cpus.items():
                c.root=a;c.events=[];c.guard=None
                c.side=s['side'];c.object=s['obj'];c.index=s['index'];c.depth=s['depth'];c.reply=s['reply']
                c.base=s['local'] if a in (SELECT,TAKE) else c.addr[SLOTS]
                c.lock=c.base+48*c.index
                c.side_ptr=c.addr[SIDES]+60*c.side+20
                c.write(DATA,bytes(s['x']))
                for k,v in [(SLOTS,s['slots']),(SIDES,s['sides']),(POOL,word(MANAGER))]:
                    c.v.mem_write(c.addr[k],bytes(v))
                cx,args=s['params']
                try:actual=c.call(a,cx,edx=rng_value(j),args=args,limit=180,clobber=j)
                except ValueError as e:
                    if not (s['err'] and 'stack or return error' in str(e) and c.v.reg_read(IP)==c.addr[ERROR]):raise
                    actual=None
                else:check(not s['err'],'expected throw did not happen')
                if a in (RELEASE,DROP):actual=None
                seen=encode(c.read(DATA,SIZE),c.read(c.addr[SLOTS],96),c.read(c.addr[SIDES],120),actual,c.events)
                check(get(c.read(c.addr[POOL],4))==MANAGER,'pool replacement')
                check(seen==want,repr((m,h,j,mismatch(want,seen),c.events,s['log'],actual,s['ret'])))
                digests[m].update(seen)
        blocks={}
        for m,c in cpus.items():
            pc=c.addr[a]
            local=sorted((p-pc,n) for p,n in c.blocks if pc<=p<pc+c.frames[a])
            check(all(offset+width<=c.frames[a] for offset,width in local),'block beyond body')
            blocks[m]=dict(body=c.frames[a],blocks=local,instructions=sorted(c.executed),
                covered=len({q for p,k in c.executed for q in range(p,p+k)}))
            c.executed.clear()
            c.blocks.clear()
        if a==SELECT:
            check(set(stats)=={'index_0','index_1'} and all(b['covered']==18 for b in blocks.values()),'selector coverage')
        else:
            check(all(stats[k]>0 for k in ('success','error_5','error_6')),'missing lock branch')
            if a!=TAKE:check(stats['null']>0,'missing null release')
        reports[h]=dict(cases=n,failures=0,paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            hashes={m:d.hexdigest() for m,d in digests.items()},expected=expected.hexdigest(),
            models=[] if a==SELECT else ['Lock result, stop at error, virtual dispatch, allocator and guard cleanup as applicable.'])
    count=n*len(reports)
    check(sum(c.calls for c in cpus.values())==3*count,'incomplete calls')
    return dict(observations=reports,differences={},summary=dict(roots=len(reports),cases=count,invocations=3*count,failures=0),
                additional_credit=0)


def rng_value(j):
    return (0x951ab771+0x40009*j)&MASK


if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3)))
