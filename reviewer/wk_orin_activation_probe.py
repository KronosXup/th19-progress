"""EXOrinInf slot 4: real animation allocation, issue, and both independent timers.
Role and aura have distinct owner pointers, banks and positions to expose a wrong receiver."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *
import wk_chargefx_probe as effects
from wk_marker_probe import rect,clock,rd,service_writes,first_delta,protect
START,EX_TABLE,AURA_TABLE=0x41d020,0x5a906c,0x5a901c
WAVE,UPDATE_SAT,CONTACT=0x41d1b0,0x41c9c0,0x41ca40
AURA=LOCAL+0xa00
AURA_SIDE=LOCAL+0xc00
METER=DATA+0x38000
ROLLER=DATA+0x39000
HOST=DATA+0x40000
SHOTS=HOST+0x22f8
BANK_CFG=DATA+0x56500
RULE=DATA+0x56800
LEVEL=0x62b250
NOTICE_ID=30
def connect_role(c,plan,ref):
    effects.connect(c)
    for k,target in [(EX_TABLE+16,START),(EX_TABLE+44,WAVE),(AURA_TABLE+16,UPDATE_SAT),(AURA_TABLE+28,CONTACT)]:
        check(k in ref.reloc and ref.ptr(k)==target,'table drift')
    check(plan['procedures'][hex(START)]['details']['table']==hex(EX_TABLE),'wrong table')
    c.regions.extend([(METER,0x300),(ROLLER,0x200),(HOST,0x15800),(BANK_CFG,0x200),(RULE,0x100),(c.addr[LEVEL],4)])
    protect(c,c.addr[LEVEL],4)
    c.time=struct.unpack('<h',c.read(c.addr[rect.TIMES]+20*NOTICE_ID,2))[0]
    c.stores=[];c.width=plan['procedures'][hex(START)]['length'] if c.mode=='R'else c.img.procs[c.addr[START]][0][1]
    def watch(vm,kind,pc,n,value,_):
        if STACK-65536<=pc and pc+n<=STACK:return
        if pc==0 and n==4:return
        value&=(1<<(8*n))-1
        for t,width in ((RNG3,24),(RNG4,24),(CREATION,48),(LOCK,48),(SPEED,4),(NOTICE,0x22f4),(LEVEL,4)):
            if c.addr[t]<=pc<c.addr[t]+width:pc+=t-c.addr[t];break
        c.stores.append((pc,n,value))
    def observe(vm,pc,n,h):
        sp=vm.reg_read(SP)
        if h==CREATE and rd(c,sp+4)==AURA+0xd4:raise ValueError('expected local animation handle')
        if h==CREATE:check(rd(c,sp+32)==0 and rd(c,sp+4)>=STACK-65536 and rd(c,sp+4)<STACK,'launch result ABI')
        if h==0x54f990:c.callsites.append(('schedule',vm.reg_read(CX),*struct.unpack('<3I',c.read(sp+4,12))))
        if h==0x50d640:c.callsites.append(('children',vm.reg_read(CX)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
    for h in (CREATE,0x54f990,0x50d640):
        pc=c.addr[h];c.v.hook_add(UC_HOOK_CODE,observe,h,begin=pc,end=pc)
def case(seed,j,live=False):
    raw,g,_=effects.preset(seed,j,ACT)
    b=list(map(bytearray,raw));a=b[13];player=b[15]
    r=keyed(seed,'orin-begin/'+str(j));side=j&1
    bank=ORIGIN if (j//2)%2 else BANK2
    def w(p,v):put(a,p-LOCAL,v)
    for p,v in [(SELF,EX_TABLE),(SELF+0xcc,side),(SELF+0xd0,CTX),(CTX+4,HOST),(CTX+0x18,ALERT),
                (CTX+0x38,METER),(ALERT+0x8c,AURA),(AURA,AURA_TABLE),(AURA+0x68,AURA_SIDE),
                (AURA_SIDE+4,PLAYER),(AURA+0xc8,(j//4)&7),(SELF+0xfc,(j//9)&7),
                (AURA+0xc4,7),(SELF+0xf8,3),(AURA+0xa0,0),(AURA+0xd4,0),(AURA+0xd8,fbits(28.))]:w(p,v)
    put(player,0x44,bank)
    player[0x68c:0x698]=struct.pack('<3f',r.uniform(-120,125),r.uniform(30,420),r.uniform(-2,3))
    # Distinct activation and motion fields. The parent EX wave does not own the contact bank.
    meter=bytearray(0x300);controller=bytearray(0x200);host=bytearray(0x15800)
    cfg=bytearray(0x200);rule=bytearray(0x100)
    put(meter,0x18,SELF);put(meter,0x1f4,side)
    put(controller,0xcc,CTX);put(controller,0x8c,AURA)
    put(host,0x44,BANK2 if bank==ORIGIN else ORIGIN);put(host,0x22f8+0x1293c,CTX)
    put(host,0x22f8+0x1290c,BANK_CFG)
    for i in range(16):put(cfg,0xf0+i*4,RULE)
    rule[0]=255
    for off,val in ((0,0),(4,1),(8,fbits(1.)),(12,0),(16,1)):w(SELF+0x88+off,val)
    a[SELF-LOCAL+0x60:SELF-LOCAL+0x88]=bytes(40)
    w(SELF+0x70,SELF+0x60);w(SELF+0xd8,3)
    b[14]=bytearray(rect.queue(r,j,NOTICE_ID))
    if live:b[6]=bytearray(word(fbits(1.)))
    b.extend([meter,controller,host,cfg,rule,bytearray(word(j%4))])
    return tuple(map(bytes,b)),g,dict(j=j,side=side,bank=bank)

def frame(c,b,g,d,h=START):
    c.os.clear();c.stores.clear()
    start_frame(c,b,g)
    z=perform(c,dict(addr=h,ecx=SELF,clobber=d['j'],limit=450000),1)
    return z,tuple(c.stores)

def inspect(b,d,result,stats,timer):
    out,events,ret=result;side=d['side'];bank=d['bank']
    check(ret==0 and out[15:]==b[15:]and out[10:13]==b[10:13]and out[6:9]==b[6:9],'unrelated side state')
    pan=int(f(f((-100. if side==0 else 100.)*1000.)/192.))&MASK
    check(events[0]==('notice',NOTICE_ID,pan),'notification arguments')
    check([e for e in events if e[0]=='create']==[('create',bank,12,0,0,MASK,0)],'wrong player bank or template')
    paths=Counter(ev[0]for ev in events)
    check(all(paths[k]==1 for k in ('take','template','run','position','attach','notice')),'missing real initialization')
    notice=rect.expected_queue(b[14],NOTICE_ID,pan,{NOTICE_ID:timer},stats)
    check(out[14]==notice,'notice state')
    gen=((get(b[2])+1)&65535)or 1;handle=(gen<<16)|4
    check(get(out[2])==gen and get(out[0],mark(4)+0x4d8)==handle and out[0][mark(4)+0x644]and get(out[1],4)==ptr(6)+0x634,'issued handle')
    for address,i in ((ORIGIN,3),(BANK2,9)):
        check(get(out[i],0x238)==(get(b[i],0x238)+(address==bank))&MASK,'issue count')
    for stream,i in ((3,4),(4,5)):
        expected=bytearray(b[i]);value=get(expected,4)
        for _ in range(events.count(('next',stream))):
            value=value*48271%2147483647;put(expected,4,value);put(expected,20,value)
        check(out[i]==expected,'random stream')
    expected=bytearray(b[13])
    for off,val in [(0xd4,handle),(0xcc,60),(0xd0,4),(0xa4,fbits(1.)),(0xa8,fbits(500.)),(0xb4,fbits(1.)),(0xa0,60)]:
        put(expected,AURA-LOCAL+off,val)
    expected[AURA-LOCAL+0xdc:AURA-LOCAL+0xe8]=b[15][0x68c:0x698]
    for pointer,n,label in [(AURA+0xb8,0,'radius'),(SELF+0xec,1,'alternate')]:
        stats[label+('_warm' if get(expected,pointer-LOCAL+16)&1 else '_cold')]+=1
        clock(expected,pointer-LOCAL,n)
    check(out[13]==expected,'aura or owner '+str(mismatch(out[13],expected)))
    stats['side_'+str(side)]+=1;stats['source_'+hex(bank)]+=1
    stats['rollover']+=gen==1

def direct(seed,n):
    plan,cs=start()
    for c in cs.values():connect_role(c,plan,cs['R'].img)
    h=hex(START);blocks={};hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[START],end=c.addr[START]+c.width-1)for m,c in cs.items()}
    hashes,stores=({m:hashlib.sha256()for m in cs}for _ in range(2));expected=hashlib.sha256()
    stats=Counter();bad={}
    for j in range(n):
        b,g,d=case(seed,j)
        for m,c in cs.items():
            try:
                z,writes=frame(c,b,g,d)
                inspect(b,d,z,stats if m=='R'else Counter(),c.time)
                hashes[m].update(trace_hash(z));stores[m].update(repr(writes).encode())
                if m=='R':
                    target=z;order,count=service_writes(writes,c.os)
                    expected.update(repr(order).encode());stats['locks']+=count
                elif z!=target or writes!=order or c.os:
                    entry=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,detail=reason(target,z),order=first_delta(order,writes))))
                    entry['n']+=1
            except Exception as e:raise ValueError(f'{h}/{m}/{j} {e}')from e
    for m,c in cs.items():
        c.v.hook_del(hooks[m]);blocks[m]=c.seen(START,c.width)
    fail=sum(item['n']for item in bad.get(h,{}).values())
    row=dict(cases=n,failures=fail,paths=stats,models=plan['procedures'][h]['details']['models'],
             expected=hashes['R'].hexdigest(),hashes={m:x1.hexdigest()for m,x1 in hashes.items()},
             writes={m:x1.hexdigest()for m,x1 in stores.items()},with_private_lock=expected.hexdigest(),
             blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=fail),observations={h:row},differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
