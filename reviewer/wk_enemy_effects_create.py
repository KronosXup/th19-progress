"""Execute the creation path and the consecutive refresh pair at 5107D8/E8 and 510B5B/6B.
Only stack-local pointers are represented by their actual input values in the cross-build trace."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
SHIFT,REBUILD,PLACE=0x50f780,0x50f8a0,0x50fe60
CHILD=0x4cb0a0;DROP_ICON=0x4cb3d0
SCENE_PTR=0x5d1a50;OWNER=DATA+0x6800;TARGET=DATA+0x7000
SCENE=DATA+0x7800;TEMPL=DATA+0x8000;WRAPPER=0x150000
def setup_create(c):
    setup(c)
    protect(c,c.addr[SCENE_PTR],4)
    c.regions.extend([(OWNER,0x200),(TARGET,WIDTH),(SCENE,0x420),(c.addr[SCENE_PTR],4),(TEMPL,WIDTH),(TEMPL+WIDTH,WIDTH)])
    if c.mode!='R':c.addr[WRAPPER]=c.img.symbols['?update_decoration@OverlayPanel@@QAEXH_N@Z']
    c.trace=[];c.local_offsets=[]
    def event(v,pc,n,key):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if key==REBUILD:
            c.local_start=sp
            c.trace.append(('build',cx,*(v.reg_read(X0+i)&MASK for i in [1,2,3]),get(c.read(sp+4,4))))
        elif key==SHIFT:
            c.trace.append(('shift',cx,v.reg_read(X0+1)&MASK))
        elif key==CREATE:
            out,file,s,point,angle,layer,opts,direct=struct.unpack('<8I',c.read(sp+4,32))
            check(STACK-65536<=out<STACK and STACK-65536<=point<=STACK-12,'escaped locals')
            coords=struct.unpack('<3I',c.read(point,12))
            c.local_offsets.append((out-c.local_start,point-c.local_start))
            c.trace.append(('create',cx,s,*coords,angle,layer,opts,direct))
        elif key==DROP_ICON:c.trace.append(('drop',cx,get(c.read(cx,4))))
        elif key==CHILD:c.trace.append(('child',cx,*struct.unpack('<2I',c.read(sp+4,8))))
    for k in [REBUILD,SHIFT,CREATE,DROP_ICON,CHILD]:
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    c.n=load('plan')['procedures'][hex(REBUILD)]['length'] if c.mode=='R' else c.img.procs[c.addr[REBUILD]][0][1]
    p=c.addr[REBUILD];c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def create_fixture(seed,j):
    raw,gl,kw,ret,info=seed_state(seed,j,CREATE)
    q=list(raw);r=keyed(seed,'assemble/'+str(j));ob=bytearray(q[0]);table=bytearray(q[1]);bank=bytearray(q[3])
    layout=r.getrandbits(32);side=j%3;right=(j//3)%2;variant=side+3*(((layout>>2)&15)+8*right)
    script=226+variant;child=122+variant;linked=j%5!=0
    owner=bytearray(r.randbytes(0x200));scene=bytearray(r.randbytes(0x420));out=r.randbytes(WIDTH)
    put(owner,0x88,(0,0x87650005,0x87660005)[(j//2)%3]);put(owner,0x1a4,layout);put(owner,0x1b4,side)
    put(owner,0x1c8,fbits(r.randrange(-500,500)/4));put(owner,0x1cc,fbits(r.randrange(-500,500)/8))
    put(owner,0x1d0,fbits(r.randrange(-20,20)/4));put(owner,0x1ec,fbits(r.randrange(1,2048)/16))
    put(scene,0x41c,ORIGIN);put(bank,0x210,TEMPL);put(bank,0x20c,298)
    old=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    templates=[]
    for n in (script,child):
        v=bytearray(bank[old:old+WIDTH]);put(v,0x28,n);put(v,0x2c,0)
        struct.pack_into('<h',v,0x45c,n);put(v,0x4bc,0);v[0x4c0]=0
        templates.append(bytes(v))
    main=Script();desc=Script()
    if linked:main.emit(500,0,0,child)
    main.emit(2,1);desc.emit(2,1)
    for n,tape,p in ((script,main.finish(),CODE),(child,desc.finish(),CODE+0x100)):
        put(bank,SCRIPTS-ORIGIN+4*n,p);bank[p-ORIGIN:p-ORIGIN+len(tape)]=tape
    free=[4,6,7]
    put(table,4,ptr(4)+0x634);put(table,16,ptr(7)+0x634)
    for k,i in enumerate(free):
        off=mark(i);put(ob,off+0x648,i);ob[off+0x644]=0;put(ob,off+0x56c,0)
        struct.pack_into('<4I',ob,off+0x634,ptr(i),ptr(free[k+1])+0x634 if k<2 else 0,ptr(free[k-1])+0x634 if k else FREES,FREES)
    put(ob,mark(5)+0x540,0);put(ob,mark(5)+0x578,0)
    q[0],q[1],q[3],q[6]=bytes(ob),bytes(table),bytes(bank),word(fbits(1.))
    q.extend([bytes(owner),out,bytes(scene),word(SCENE),*templates])
    return tuple(q),gl,dict(side=side,right=right,variant=variant,script=script,child=child,linked=linked,j=j)
def initial(c,case):
    q,gl,info=case
    c.regions[13:15]=[(TEMPL+WIDTH*info[k],WIDTH)for k in ('script','child')]
    start_frame(c,q,gl);c.trace.clear();c.local_offsets.clear()
def result(c):
    check(not c.bad and not c.held and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'write/lock escaped '+str(c.bad[:2]))
    check(get(c.read(0,4))==MASK,'SEH frame')
    state=tuple(c.read(p,n) for p,n in c.regions)
    events=tuple((k[0],k[1],k[2],'local_point',*k[4:])if k[0]=='create' else k for k in c.callsites)
    return (state,events,None),tuple(c.trace)
def execute(c,case,pair=False):
    initial(c,case);q,gl,info=case
    j=info['j'];owner=q[9];v=get(owner,0x1ec)
    if pair and c.mode!='R':
        c.call(WRAPPER,OWNER,args=(info['side'],info['right']),clobber=j,limit=500000)
    else:
        c.call(REBUILD,OWNER,args=(info['variant'],),fp=(0,get(owner,0x1c8),get(owner,0x1cc),v),clobber=j,limit=400000)
        if pair:c.call(SHIFT,OWNER,args=(j,),fp=(0,v),clobber=j,limit=100000)
    if pair:c.call(PLACE,OWNER,args=(TARGET,),clobber=j,limit=100000)
    return result(c)
def validate_case(case,value,pair=False):
    before,gl,info=case;(after,events,ret),track=value
    owner=bytearray(before[9]);old=get(owner,0x88);x,y,v=(get(owner,i)for i in (0x1c8,0x1cc,0x1ec))
    linked=info['linked'];serial=get(before[2]);events_count=Counter(k[0]for k in events)
    for i in range(1+int(linked)):serial=((serial+1)&65535) or 1
    token=(serial<<16)|4;put(owner,0x88,token);put(owner,0x1f0,info['variant'])
    check(track[:3]==(('build',OWNER,x,y,v,info['variant']),('drop',OWNER+0x88,old),('create',ORIGIN,info['script'],x,y,0,0,MASK,0,0)),'bad arguments')
    check(after[9]==owner and after[11:]==before[11:],'unexpected owner or data')
    check(events_count['take']==events_count['template']==events_count['run']==1+int(linked),'pool entry')
    check(get(after[2])==serial and get(after[0],mark(4)+0x4d8)==token,'identity')
    check(get(after[0],mark(5)+0x578)==int(old==0x87650005),'old retirement')
    if pair:check(('shift',OWNER,v)in track,'missed update')
    if linked:
        check(get(after[0],mark(4)+0x540)==ptr(6)+0x52c,'no child')
        check(get(after[0],mark(6)+0x470)==(fbits(single(v)+16.)if pair else v),'child scalar')
    if not pair:check(after[10]==before[10],'extra output')
    if pair and not linked:check(after[10][0x614:0x620]==before[9][0x1c8:0x1d4],'missing fallback')
def direct(seed,n):
    plan,cpu=start();h=hex(REBUILD)
    for c in cpu.values():setup_create(c)
    hashes={m:hashlib.sha256()for m in cpu};paths=Counter();bad=0;differences={};stack={m:Counter()for m in cpu}
    for j in range(n):
        case=create_fixture(seed,j)
        for m,c in cpu.items():
            try:v=execute(c,case)
            except Exception as exc:raise ValueError((m,j,str(exc),c.trace[-7:],c.callsites[-10:]))from exc
            if m=='R':
                validate_case(case,v);ref=v;info=case[-1]
                paths['children'if info['linked']else'empty']+=1;paths['right' if info['right']else'left']+=1
            if v!=ref:
                bad+=1;d=differences.setdefault(h,{}).setdefault(m,dict(n=0,case=j,why=reason(ref[0],v[0]),expected=ref[1][:4],got=v[1][:4]));d['n']+=1
            stack[m].update(str(t)for t in c.local_offsets)
            hashes[m].update(trace_hash(v[0])+repr(v[1]).encode())
    blocks={m:c.seen(REBUILD,c.n)for m,c in cpu.items()};dig={m:x.hexdigest()for m,x in hashes.items()}
    obs=dict(cases=n,failures=bad,blocks=blocks,local_offsets=stack,paths=paths,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'],models=['OS thread and lock'],hashes=dig,expected=dig['R'])
    return dict(summary=dict(roots=1,cases=n,failures=bad,invocations=3*n),observations={h:obs},differences=differences)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
