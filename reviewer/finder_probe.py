"""Run actual handle lookup, recursive attachment and screen composition.
The old nonrotating inputs remain separate. The second pass also exercises
rotated parent chains and the registered draw slot. No returned value or
object state is fed back from the reference into a compiled machine."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_enemy_effects_probe import *
import wk_enemy_effects_probe as H
CALLBACK=0x515360;DRAW=0x4c50f0;SCENE=0x5d1a50;OWNER_SCENE=DATA+0x13000
ROTATE=0x404050;COMPOSE=0x404230;SIN=0x404450;COS=0x404420
def configure(c,p):
    H.setup(c,PLACE,p);c.path=[];c.extra=set()
    c.v.mem_write(c.addr[SCENE],word(OWNER_SCENE));c.write(OWNER_SCENE+0x310,word(OWNER))
    if c.mode=='R':
        check(get(c.read(0x596470+5*4,4))==CALLBACK,'drawing selector')
        c.addr[DRAW]=DRAW
    def event(v,pc,size,h):
        if h in (SIN,COS):c.path.append((h,v.reg_read(X0)&MASK))
        elif h==CALLBACK:c.path.append((h,get(c.read(v.reg_read(SP)+4,4))))
        else:c.path.append((h,v.reg_read(CX)))
    for h in (CALLBACK,ROTATE,COMPOSE,SIN,COS):
        at=c.addr[h];c.v.hook_add(UC_HOOK_CODE,event,h,begin=at,end=at)
    at=c.addr[CALLBACK];c.extra_size=400 if c.mode=='R'else c.img.procs[at][0][1]
    def mark(v,pc,size,_):c.extra.add((pc-at,size))
    c.v.hook_add(UC_HOOK_BLOCK,mark,begin=at,end=at+c.extra_size-1)
def fixture(seed,j):
    prior=H.fixture(seed,j,PLACE);data=bytearray(prior[0]);r=keyed(seed,'scene.overlay:'+str(j))
    for k in range(9):
        i=H.slot(k);flags=get(data,i+0x4bc)
        if j%3:put(data,i+0x4bc,(flags | 2)&~0x100)
        put(data,i+0x44,fbits(r.uniform(-6.28,6.28)))
    put(data,TARGET-P+0x5fc,5)
    # The real dispatch invokes its draw slot before the inactive-state
    # exit, so the probe does not need a mocked device or matrix handler.
    data[TARGET-P+0x4b4]=0
    return (bytes(data),*prior[1:])
def play(c,t,j,route):
    if route=='member':
        c.path.clear();data,trace=H.execute(c,PLACE,t)
        return data,trace,tuple(c.path)
    data,_,scale,view,args,writes,paths=t
    c.v.mem_write(c.addr[MAG],scale);c.v.mem_write(c.addr[ORIGIN],view)
    guard=b'V'*16;c.write(P-16,guard+data+guard)
    c.trace.clear();c.path.clear();c.bad.clear()
    outer=route=='retail';a=DRAW if outer else CALLBACK
    status=c.call(a,args=(TARGET,),pop=int(outer),limit=250000,clobber=j)
    check(status==(MASK if outer else 0) and not c.bad and c.read(P-16,16)==c.read(P+SIZE,16)==guard,'outer status or writes')
    check(get(c.read(c.addr[SCENE],4))==OWNER_SCENE and get(c.read(OWNER_SCENE+0x310,4))==OWNER,'scene changed')
    check(c.path and c.path[0]==(CALLBACK,TARGET),'missing scene entry')
    check(c.read(c.addr[MAG],4)==scale and c.read(c.addr[ORIGIN],16)==view,'global side effect')
    return c.read(P,SIZE),tuple(c.trace),tuple(c.path[1:])
def run(seed,count,extra):
    p,cpus=start();old={m:hashlib.sha256()for m in cpus};new={m:hashlib.sha256()for m in cpus}
    stats=Counter();paths=Counter();differences={}
    for c in cpus.values():configure(c,p)
    for j in range(count):
        case=H.fixture(seed,j,PLACE)
        for m,c in cpus.items():
            buf,trace=H.execute(c,PLACE,case)
            if m=='R':
                check(buf==case[1],'wrong retail projection '+str(j))
                ref=buf,trace;paths.update(case[-1])
            elif ref!=(buf,trace):differences.setdefault(m+'_old',dict(case=j,byte=mismatch(ref[0],buf),trace=ref[1]!=trace))
            old[m].update(buf+repr(trace).encode())
    blocks={m:c.seen(PLACE,c.n)for m,c in cpus.items()}
    for j in range(extra):
        case=fixture(seed,j)
        for m,c in cpus.items():
            member=play(c,case,j,'member');draw=play(c,case,j+2000,'callback')
            check(member==draw,'member and draw differ '+m+' '+str(j))
            if j%7==0:check(draw==play(c,case,j+23,'callback'),'overlay rollback')
            if m=='R':
                check(play(c,case,j+91,'retail')==member,'dispatch changed')
                stats['from_renderer']+=1;stats['replayed']+=int(j%7==0)
                hits=Counter(x[0] for x in draw[2]);check(hits[SIN]==hits[COS],'unpaired rotation')
                stats['sin_cos']+=hits[SIN];stats['composed_ancestors']+=hits[COMPOSE]
                stats['inactive_target_only_after_callback']+=int(hits[ROTATE]>0)
                ref=draw
            elif draw!=ref:
                differences.setdefault(m+'_new',dict(case=j,byte=mismatch(ref[0],draw[0]),trace=ref[1:]!=draw[1:]))
            new[m].update(draw[0]+repr(draw[1:]).encode())
    scene={}
    for m,c in cpus.items():
        hit=set(i for k,sz in c.extra for i in range(k,k+sz))
        check(all(0<=i<c.extra_size for i in hit),'draw interval')
        scene[m]=dict(body=c.extra_size,covered=len(hit))
    return dict(summary=dict(cases=count+extra,legacy=count,expanded=extra,invocations=sum(c.calls for c in cpus.values()),failures=len(differences)),
        paths=paths,counts=stats,blocks=blocks,reported_draw_only=scene,hashes={m:x.hexdigest()for m,x in old.items()},
        extended_hashes={m:x.hexdigest()for m,x in new.items()},differences=differences,credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
