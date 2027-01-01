"""Launch and restore the five two-animation Bomb operators using archived independent inputs."""
import sys
sys.path[:0]=['/judge','/libpy']
from deployment_inputs import *
import deployment_probe as former
import wk_starts_support as support
from wk_marker_probe import rd,service_writes,first_delta
RAN,TOU,SANAE,TSU,ORIN=0x418e60,0x4244f0,0x417f10,0x41d650,0x41bf70
BIND,SCALE,CHARGE=support.BIND,support.SCALE,support.CHARGE
ROLES=(RAN,TOU,SANAE,ORIN,TSU)
def prepare_case(c,plan):
    stock.setup(c);c.guard=c.addr[GUARD];c.mutex[c.guard]=2
    for p,n in [(c.guard,48),(c.addr[NOTICE],0x22f4),(c.addr[SCENE],4),(c.addr[SIDES],120)]:side_ops.write_pages(c,p,n)
    c.regions.extend([(BASE,344),(STAT_A,0x240),(CONTROL,0x200),(STATUS,0x400),(ENEMIES,0x200),(c.addr[NOTICE],0x22f4),(BOARD,0x100),(c.guard,48)])
    c.ticket=None;c.releases=[];c.touch=[];c.load_order=[];c.writes=[]
    def observe(vm,k,p,n,val,_):
        offset=p-CLOCK_OWNER
        if k==UC_MEM_READ:
            if n==4 and offset in (4,0xc4):c.load_order.append(('r',offset))
            return
        check(0<=offset<=c.width-n,'owner width')
        c.touch.append((offset,n))
        if offset in (0,4,0xc8,0xf0,0xfc,0x120,0x12c):c.load_order.append(('w',offset))
    c.v.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,observe,begin=BASE,end=BASE+343)
    def writes(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        value&=(1<<(n*8))-1
        if p==CLOCK_OWNER+0xc4:
            check(n==4 and value==c.addr[SIDES]+c.side*60,'wrong side store')
            value=SIDES+c.side*60
        for a,w in ((NOTICE,0x22f4),(RNG3,24),(RNG4,24),(SPEED,4),(LOCK,48),(CREATION,48)):
            if c.addr[a]<=p<c.addr[a]+w:p+=a-c.addr[a];break
        c.writes.append((p,n,value))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    def trace(vm,p,n,a):
        sp=vm.reg_read(SP);obj=vm.reg_read(CX)
        if a==DISPOSE:c.callsites.append(('dispose',obj))
        elif a==CREATE:check(rd(c,sp+32)==0,'direct object')
        elif a==0x4bb8d0:
            check(obj==c.addr[NOTICE],'notification receiver')
            c.callsites.append(('notification',rd(c,sp+4),rd(c,sp+8)))
        elif a==BIND:c.callsites.append(('bind',obj,rd(c,sp+4)))
        elif a==SCALE:c.callsites.append(('amount',obj,rd(c,sp+4),rd(c,sp+8)))
    for h in (DISPOSE,CREATE,0x4bb8d0,BIND,SCALE):
        p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,trace,h,begin=p,end=p)
    for i,h in enumerate(ROLES):
        t=TABLE if h==CHARGE else STARTS[h][0];slot=BIND if h==CHARGE else h
        if c.mode=='R':check(t+4 in c.img.reloc and rd(c,t+4)==slot,'old role slot')
        else:
            # Only the observed start slot is supplied. Other members are never used.
            address=c.img.symbols['??_7'+({0x41d650:'BombTsukasaInf',0x4244f0:'BombToutetsuInf'}[h])+'@@6B@'];check(rd(c,address+4)==c.addr[slot],'actual true role vtable startup')
        c.addr[t]=t if c.mode=='R'else address
def fire(c,h,q,rows=None):
    if rows is None:rows=arrange(c,q)
    c.side=q['side'];c.writes.clear();c.os.clear()
    if h in ROLES:check(rd(c,rd(c,CLOCK_OWNER)+4)==c.addr[h],'wrong role receiver')
    z=perform(c,dict(addr=h,ecx=CLOCK_OWNER,args=(c.side,)if h in ROLES else(),limit=600000,clobber=q['j']),1)
    mem,trace,result=z;after=list(mem)
    check(not c.releases and c.read(c.addr[SIDES],120)==q['actors'] and all(c.read(p,WIDTH)==v for p,v in q['templates'].items()),'unrelated service')
    for ix in (3,4):
        stream=bytearray(rows[ix+1]);value=get(stream,4)
        for _ in range(trace.count(('next',ix))):
            value=value*48271%2147483647;put(stream,4,value);put(stream,20,value)
        check(after[ix+1]==stream,'wrong RNG')
    check(rows[6]==after[6],'global speed')
    if c.mode=='R':
        if h in ROLES:
            check(result==0,'activation return')
            former.activation(c,h,q,rows,after)
        else:former.monitor(c,h,q,rows,after,result)
    tab=q['table']
    check(rd(c,CLOCK_OWNER)==c.addr[tab] and rd(c,CLOCK_OWNER+0xc4)==c.addr[SIDES]+60*c.side,'stored role')
    after[OWNER]=paint(paint(after[OWNER],16,tab),16+0xc4,SIDES+60*c.side)
    for i in range(2):
        off=16+0x6c*i+0x68
        check(get(after[ROWS],off)==c.addr[SIDES]+60*i,'panel side')
        after[ROWS]=paint(after[ROWS],off,SIDES+60*i)
    return (tuple(after),trace,result,tuple(c.touch),tuple(c.load_order)),tuple(c.writes)
def direct(seed,n,prior=False):
    plan,cs=start();obs={};bad={}
    for c in cs.values():prepare_case(c,plan)
    for h in ROLES:
        key=hex(h);stats=Counter();length={};hooks={}
        for m,c in cs.items():
            p=c.addr[h];length[m]=plan['procedures'][key]['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length[m]-1)
        hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2));pr=hashlib.sha256();fail=0
        for j in range(n):
            q=initialize_case(seed,j,h)
            for m,c in cs.items():
                try:out,w=fire(c,h,q)
                except Exception as ex:raise ValueError(f'{h:x} {m} {j} {ex}')from ex
                hashes[m].update(trace_hash(out));writes[m].update(repr(w).encode())
                if m=='R':
                    ref=out;rw,count=service_writes(w,c.os);pr.update(repr(rw).encode())
                    stats['lock_pairs']+=count
                elif ref!=out or w!=rw:
                    fail+=1
                    d=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=dict(j=j,state=reason(ref[:3],out[:3]),
                       writes=first_delta(rw,w)if rw!=w else None,access=[ref[4],out[4]] if ref[4]!=out[4]else None)))
                    d['n']+=1
            stats['side_'+str(q['side'])]+=1;stats['visible_'+str(int(q['active']))]+=1
            stats['delete_'+str(q['flag']&1)]+=1;stats['rng4_calls']+=ref[1].count(('next',4))
            for t in ('create','dispose','delayed','immediate','release'):stats[t]+=sum(e[0]==t for e in ref[1])
            stats['was_live']+=int(get(q['rows'][OWNER],16+0x78)==LIVE)
            if h==ORIN:
                x=single(q['velocity']);stats['left'if x<-f32(.1)else'right'if x>f32(.1)else'center']+=1
        blocks={}
        for m,c in cs.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,length[m])
        obs[key]=dict(cases=n,paths=stats,hashes={m:a.hexdigest()for m,a in hashes.items()},expected=hashes['R'].hexdigest(),failures=fail,
              blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=plan['procedures'][key]['details'].get('models',[]),
              writes={m:x.hexdigest()for m,x in writes.items()},with_private_lock=pr.hexdigest())
    if not prior:
        tests,err=support.run(seed,n,(BIND,SCALE));obs.update(tests);bad.update(err)
    return dict(summary=dict(cases=n*len(obs),invocations=3*n*len(obs),roots=len(obs),failures=sum(t['failures']for t in obs.values())),observations=obs,differences=bad)
if __name__=='__main__':
    seed=sys.argv[1];n=int(sys.argv[2]);mode=sys.argv[3]
    if mode=='base':
        obs,bad=support.run(seed,n);result=dict(summary=dict(roots=3,cases=n*3,invocations=n*9,failures=sum(t['failures']for t in obs.values())),observations=obs,differences=bad)
    else:result=direct(seed,n,mode=='earlier')
    print(json.dumps(result))
