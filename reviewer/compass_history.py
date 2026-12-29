"""Bind -> issue -> clear -> release for each declared slot set.
Restore before issue, and separately while the slot is live. Compare the emitted changes
before considering any unchanged bytes, so negative controls require an observed effect."""
import sys
sys.path[:0]=['/judge','/libpy']
from compass_probe import *
BASE_OPS=0x5a8b20
RELEASE=0x46338c
BIND=0x4177d0
CLEAR=0x416fc0
def open_pool(c,plan):
    initialize(c,plan)
    c.ticket=None
    if c.mode!='R':
        c.ticket=c.img.symbols['_release_ticket']
        side_ops.write_pages(c,c.ticket,12)
    c.released=[]
    def give_back(vm,p,n,_):
        sp=vm.reg_read(SP)
        ret,ptr_,length=struct.unpack('<3I',c.read(sp,12))
        check(c.img.code(ret)and ptr_==CLOCK_OWNER and length==c.extent and not c.released,'release identity')
        check(get(c.read(ptr_,4))==c.addr[BASE_OPS],'release before table reset')
        c.released.append((ptr_,length))
        if c.mode=='R':
            vm.reg_write(AX,0x257a0987);vm.reg_write(CX,0x72568381);vm.reg_write(DX,0x76582187)
            vm.reg_write(SP,sp+4);vm.reg_write(IP,ret)
    p=c.addr[RELEASE]
    c.v.hook_add(UC_HOOK_CODE,give_back,begin=p,end=p)
def clear_log(c):
    c.callsites.clear();c.reads.clear();c.writes.clear();c.bad.clear();c.draws.clear();c.released.clear()
def snapshot(c):
    extra=[(c.addr[SIDES],120),(0,4),(c.pattern,WIDTH)]
    for i in (0,1):
        p=PLAYER_A+0x10000*i
        extra.extend(((p+0x44,4),(p+0x68c,12),(p+VELOCITY,4)))
    if c.ticket:extra.append((c.ticket,12))
    return tuple((p,c.read(p,n))for p,n in c.regions+extra)
def restore(c,state,omit=0):
    for p,b in state:
        if p!=omit or not omit:c.v.mem_write(p,b)
    clear_log(c)
    if not omit:check(snapshot(c)==state,'incomplete snapshot')
def digest(c,a,side,result,base=False):
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'boundary crossed '+repr(c.bad[:2]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'guard drift')
    states=[c.read(p,n)for p,n in c.regions]
    block=states[-2];table=BASE_OPS if base else SCENES[a][0]
    check(get(block,16)==c.addr[table] and get(block,16+0x68)==c.addr[SIDES]+60*side,'wrong owner')
    states[-2]=paint(paint(block,16,table),16+0x68,SIDES+60*side)
    return trace_hash((states,c.callsites,result,c.released))
def bind_owner(c,a,j,case):
    side=case[-2]
    tab,d,z,script,*_=SCENES[a];c.pattern=PATTERNS+script*WIDTH;c.extent=z
    rows=place(c,a,case);clear_log(c)
    if c.ticket:c.v.mem_write(c.ticket,word(CLOCK_OWNER)+word(z)+word(0))
    c.write(CLOCK_OWNER+0x64,word(1-side)+word(c.addr[SIDES]+60*(1-side)))
    c.write(CLOCK_OWNER+0x60,word(0))
    old=c.read(BASE,WIDTH_MAX+32)
    target(c,1,a)
    r=c.call(BIND,CLOCK_OWNER,args=(side,),clobber=j)
    expected=bytearray(old);init_clock(expected,16+4)
    put(expected,16+0x64,side);put(expected,16+0x68,c.addr[SIDES]+60*side)
    check(not r and not c.callsites and not c.released and c.read(BASE,len(expected))==expected,'side binding')
    check(all(k==9 or data==c.read(*c.regions[k])for k,data in enumerate(rows)),'binding modified environment')
    check(not c.bad,'invalid binding write')
    clear_log(c)
def fire(c,a,case,j,strict=True):
    target(c,2,a);clear_log(c)
    rows=[c.read(p,n)for p,n in c.regions]
    ret=c.call(a,CLOCK_OWNER,clobber=j,limit=300000)
    if strict:validate(c,a,case,rows,ret)
    check(not ret and not c.released,'unexpected release or return')
    vals=tuple(get(c.read(CLOCK_OWNER+k,4))for k in (0x60,0x70,0x34))
    check(vals[0]==get(c.read(ptr(4)+0x4d8,4))and vals[0]&65535==4,'no active animation')
    return digest(c,a,case[-2],ret),vals,c.callsites.count(('next',4)),c.read(c.addr[RNG4],24)
def retire(c,a,side,j,live=True):
    clear_log(c);target(c,6,a)
    token=get(c.read(CLOCK_OWNER+0x60,4))
    ret=c.call(CLEAR,CLOCK_OWNER,clobber=j,limit=100000)
    check(not ret and not c.released and not get(c.read(CLOCK_OWNER+0x60,4)),'handle not cleared')
    check(get(c.read(ptr(4)+0x578,4))==int(live)and bool(token)==live,'retirement not observable')
    check(c.callsites[:2]==[('dispose',CLOCK_OWNER+0x60),('lookup',POOL,token)],'retire order '+repr(c.callsites[:4]))
    return digest(c,a,side,ret)
def finish(c,a,side,j,flag):
    clear_log(c);target(c,0,a)
    before=c.read(BASE,WIDTH_MAX+32)
    if c.ticket:c.regions.append((c.ticket,12))
    ret=c.call(SCENES[a][1],CLOCK_OWNER,args=(flag,),clobber=j)
    if c.ticket:
        c.regions.pop()
        expected=word(0 if flag&1 else CLOCK_OWNER)+word(c.extent)+word(flag&1)
        check(c.read(c.ticket,12)==expected,'unconsumed release ticket')
    check(c.released==([(CLOCK_OWNER,c.extent)]if flag&1 else [])and ret==CLOCK_OWNER,'delete flag')
    check(c.read(BASE,len(before))==paint(before,16,c.addr[BASE_OPS]),'release wrote unrelated data')
    return digest(c,a,side,ret,True)
def timeline(c,a,j,case,seen):
    side=case[-2];flag=j%4
    bind_owner(c,a,j,case)
    saved=snapshot(c);inp=digest(c,a,side,0)
    base,values,draws,rng=fire(c,a,case,j)
    after_issue=snapshot(c);done=retire(c,a,side,j)
    closed=finish(c,a,side,j,flag);end=snapshot(c)
    restore(c,saved)
    # Both changes are prediction inputs. No generated game state is copied between CPUs.
    opposing=0 if case[-3]>100 else 200
    c.write(STAT_A+0x120*side+0x8c,word(opposing))
    velocity=PLAYER_A+0x10000*side+VELOCITY
    c.write(velocity,word(fbits(1 if branch(case[2]['velocity'][side])!=1 else -1)))
    pred,alt,dummy,dummy_state=fire(c,a,case,j,False)
    check(pred!=base and alt[1]!=values[1],'unchanged predicted strength')
    if SCENES[a][-2]:check(values[2]!=alt[2],'unchanged predicted direction')
    retire(c,a,side,j);finish(c,a,side,j,flag)
    restore(c,saved,STAT_A)
    strength,miss,*_=fire(c,a,case,j,False)
    check(strength!=base and miss[1]==alt[1],'omitted strength passed')
    seen['omitted_strength']+=1
    restore(c,saved,GEN)
    generation,miss,*_=fire(c,a,case,j,False)
    check(generation!=base and values[0]!=miss[0],'omitted generation passed')
    seen['omitted_generation']+=1
    random_miss=b''
    if draws:
        restore(c,saved,c.addr[RNG4])
        random_miss,miss,again,now=fire(c,a,case,j,False)
        check(again==draws and random_miss!=base and now!=rng,'omitted random state passed')
        seen['omitted_rng4']+=1
    restore(c,saved)
    result=fire(c,a,case,j)
    check(result==(base,values,draws,rng) and snapshot(c)==after_issue,'activation correction')
    seen['entry_restored']+=1
    departed=retire(c,a,side,j)
    check(departed==done,'early departure')
    # Deliberately retain the zero identifier from the premature departure.
    restore(c,after_issue,BASE)
    check(c.read(BASE,WIDTH_MAX+32)==paint(dict(after_issue)[BASE],16+0x60,0),'lost more than identifier')
    missing=retire(c,a,side,j,False)
    check(missing!=done,'absent handle not detected')
    seen['omitted_handle']+=1
    restore(c,after_issue)
    check(retire(c,a,side,j)==done and finish(c,a,side,j,flag)==closed and snapshot(c)==end,'retirement correction')
    seen['path_restored']+=1;seen['deleted']+=flag&1
    return inp+base+done+closed+pred+strength+generation+random_miss+missing
def run_history(seed,n):
    plan,cpus=start()
    for c in cpus.values():open_pool(c,plan)
    seen=Counter();sums={m:hashlib.sha256()for m in cpus}
    for k,a in enumerate(SCENES):
        for i in range(n):
            j=i+k*n
            case=list(sample(seed,i,a));case[-1]=0
            for m,c in cpus.items():
                try:
                    t=timeline(c,a,j,case,seen)
                    if m=='R':original=t
                    check(t==original,'cross-build divergence')
                    sums[m].update(t)
                except Exception as e:raise ValueError((m,hex(a),i,str(e)))from e
            seen[hex(a)]+=1
    full=len(SCENES)*n
    check(all(seen[t]==3*full for t in ('entry_restored','path_restored','omitted_strength','omitted_handle','omitted_generation')) and seen['omitted_rng4'] and seen['deleted'],'incomplete trials')
    hands={m:h.hexdigest()for m,h in sums.items()}
    return dict(summary=dict(roots=18,cases=full,windows=full,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),history=seen,expected=hands['R'],hashes=hands,differences={},
                domain='Live slots 1, 2, 6, 0. Outside allocation and update slot 3 excluded. Reference OS imports and sized-delete terminal modeled.')
if __name__=='__main__':print(json.dumps(run_history(sys.argv[1],int(sys.argv[2]))))
