"""51BB00, active transition, cap award and paused branch. Reuse the original motion fixtures and oracle.
No emulated target calls other than the process allocator and uncontended Windows lock imports."""
import sys
sys.path[:0]=['/judge','/libpy']
from transits_probe import *
import transits_probe as tr
import spawn_check as stock
REQ=0x51bb00;ALLOC=0x4d6b50;MUTEX=0x62ad48;NEW=0x47a4d0;RESERVE=0x4633bd
CLEAR_MOVE=0x4111e0;AWARD=0x548bc0;MULTIPLY=0x42fb80;NOTICE=0x40b500;LOOK=0x40fb70
LEVEL=0x62b250;MODE=0x62b254
PANEL=DATA+0x6a000;STATS=PANEL+0x100;CHAIN=EXTRA+0x88;PREVIOUS=EXTRA+0x180
NODE=OBJ+0x40;HEAP_WIDTH=0xa0
def rd(c,p):return get(c.read(p,4))
def gauge(i):return actor(i)+0x2278
def setup(c,plan):
    stock.setup(c);v=c.v
    c.extra=[];c.seq=[];c.flow=[];c.writes=[]
    c.arena=None if c.mode=='R'else c.img.symbols['_arena']
    c.mutex[c.addr[MUTEX]]=2
    for a,n in [(c.addr[h],size)for h,size in ((MUTEX,48),(LEVEL,4),(MODE,4),(PAUSE,4),(SIDES,120),(ROUTE_OWNER,4))]+([(c.arena,12)]if c.arena else[]):
        check(a>=c.img.code_end,'data owner')
        v.mem_protect(a&~4095,((a+n+4095)&~4095)-(a&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(LOW,COUNT),(EXTRA,0x240),(c.addr[MUTEX],48),(c.addr[LEVEL],4),(c.addr[MODE],4),
                      (gauge(0),0x70),(gauge(1),0x70),(PANEL,0x180)])
    if c.arena:c.regions.append((c.arena,12))
    v.mem_write(c.addr[PAUSE],word(PAUSE_CONTEXT))
    def mark_call(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        arg=lambda i:rd(c,sp+4+4*i)
        if k in (SHORT,NEXT):
            idx={c.addr[RNG1]:1,c.addr[RNG4]:4}[cx]
            c.seq.append((k,idx,rd(c,cx+4),rd(c,cx+16)))
            c.flow.append((hex(k),idx))
        elif k==CURVE:
            frames=arg(0);ptrs=struct.unpack('<4I',c.read(sp+12,16))
            c.extra.append((k,cx,frames,*[c.read(t,12).hex()for t in ptrs]));c.flow.append((hex(k),cx,frames))
        elif k==REQ:c.flow.append((hex(k),arg(0)))
        elif k==ALLOC:c.flow.append((hex(k),arg(0),arg(1)))
        elif k==NEW:
            check(not c.used and arg(0)==HEAP_WIDTH and c.read(c.addr[MUTEX]+40,8)==word(41)+word(1),'unexpected reservation')
            c.used=HEAP_WIDTH;c.flow.append((hex(k),arg(0)))
            if c.mode=='R':
                ret=rd(c,sp);check(c.img.code(ret),'heap return');v.reg_write(AX,OBJ);v.reg_write(SP,sp+4);v.reg_write(IP,ret)
        elif k==ROUTE:c.flow.append((hex(k),cx,arg(0)))
        elif k==AWARD:c.flow.append((hex(k),cx,arg(0),arg(1)))
        elif k==NOTICE:c.flow.append((hex(k),cx,arg(0)))
        elif k==MULTIPLY:
            check(cx==c.addr[0x62b0c0],'score owner');c.flow.append((hex(k),))
        elif k in (CLEAR_MOVE,VM):c.flow.append((hex(k),cx))
        elif k==SIMPLE:c.flow.append((hex(k),cx,arg(2),arg(3)))
        elif k==LOOK:c.flow.append((hex(k),cx,arg(0)))
    for k in (REQ,ROUTE,ALLOC,NEW,SHORT,NEXT,CURVE,CLEAR_MOVE,AWARD,MULTIPLY,NOTICE,LOOK,SIMPLE,VM):
        a=c.addr[RESERVE if k==NEW and c.mode!='R'else k];v.hook_add(UC_HOOK_CODE,mark_call,k,begin=a,end=a)
    def writes(v,typ,address,width,val,_):
        if STACK-65536<=address and address+width<=STACK:return
        if not address and width==4:return
        val&=(1<<(8*width))-1
        if c.arena and address==c.arena+8:
            check(val==c.used==HEAP_WIDTH and not c.reserved,'private allocator');c.reserved=val;return
        if address==OBJ+0x9c and val:
            check(width==4 and val==c.addr[SIDES]+60*c.side,'owner publication')
            val=SIDES+60*c.side
        for h,n in [(SPEED,4),(RNG3,24),(RNG4,24),(LOCK,48),(CREATION,48),(MUTEX,48),(LEVEL,4),(MODE,4)]:
            if c.addr[h]<=address<=c.addr[h]+n-width:
                address+=h-c.addr[h];break
        c.writes.append((address,width,val))
    v.hook_add(UC_HOOK_MEM_WRITE,writes)
    v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[REQ],end=c.addr[REQ]+408)
def case(seed,j):
    # Kind 1..4 always receives a real script. Use the established animation fixtures.
    index=(j//4)*5+1+j%4
    q=tr.sample(seed,index,ROUTE);check(q['kind']in (1,2,3,4),'active route type')
    r=keyed(seed,'route-submit/'+str(j));s=q['side'];q['j']=j
    q['paused']=j%17==0;q['capped']=(j//3)%3==1
    q['active']=not q['paused']and not q['capped'];q['old']=bool(j%2)
    q['mode']=(-1,0,1,2,3,9)[(j//4)%6];q['level']=(-1,0,1,2,3)[(j//7)%5]
    info=bytearray(r.randbytes(0x240))
    for offset,value in [(0x88,0),(0x8c,PREVIOUS if q['old']else 0),(0x90,0),(0x94,CHAIN),(0x98,PREVIOUS if q['old']else CHAIN),
        (0x180,PREVIOUS-0x40),(0x184,0),(0x188,CHAIN),(0x18c,0),(0xbc,22),(0xc0,22),(0xc4,8),(0xc8,ORIGIN)]:
        put(info,offset,value)
    put(info,0xbc+4*s,8+j%3 if q['capped']else j%8)
    sides=bytearray(q['banks']);put(sides,60+0x34,PANEL);q['banks']=bytes(sides)
    account=bytearray(r.randbytes(0x180));put(account,0x34,STATS if j%13 else 0);put(account,0x40,1);put(account,0x108,(0,9999,10000,-5)[j%4])
    gauges=[]
    for i in range(2):
        g=bytearray(r.randbytes(0x70));put(g,0x50,(-3,0,238,1372,1400)[(j+i)%5]);put(g,0x64,i);put(g,0x68,SIDES+60*i);gauges.append(bytes(g))
    q['state']+= (bytes(info),LOCK_INIT,word(q['level']),word(q['mode']),*gauges,bytes(account))
    return q
def run(c,q):
    rows=list(q['state']);c.side=q['side']
    for i in range(2):rows[14+i]=paint(rows[14+i],0x68,c.addr[SIDES]+60*i)
    if c.arena:rows.append(word(OBJ)+word(HEAP_WIDTH)+word(0))
    tr.place(c,q|dict(state=tuple(rows)));v=c.v
    for i in range(2):c.write(gate(i)+0x54,word(0))
    v.mem_write(PAUSE_CONTEXT+0x140,word(0x80000 if q['paused']else 0))
    c.used=0;c.reserved=0;c.writes=[];c.flow=[];c.os.clear()
    val=c.call(REQ,ecx=0x77665500,args=(INBOX,),clobber=q['j'],limit=400000)
    check(not c.bad and not c.held and rd(c,0)==MASK and all(c.read(p,48)==LOCK_INIT for p in c.mutex),'guards '+str(c.bad[:3]))
    check(c.read(INBOX,84)==q['data']and c.read(c.addr[SIDES],120)==q['banks'],'changed input')
    after=[c.read(p,n)for p,n in c.regions]
    if c.arena:
        check(after.pop()==word(OBJ)+word(HEAP_WIDTH)+word(c.used)and c.reserved==c.used,'wrong owner')
    for i in range(2):
        check(get(after[14+i],0x68)==c.addr[SIDES]+60*i,'gauge owner')
        after[14+i]=paint(after[14+i],0x68,SIDES+60*i)
    if q['active']:
        check(get(after[OWNER],16+0x9c)==c.addr[SIDES]+60*c.side,'route side')
        after[OWNER]=paint(after[OWNER],16+0x9c,SIDES+60*c.side)
    return tuple(after),tuple(c.flow),val,tuple(c.writes),dict(c.os),tuple(c.seq),tuple(c.callsites),tuple(c.extra)
def validate(c,q,z,stats):
    rows,flow,ret,_,os,seq,calls,extra=z;start=q['state'];side=q['side']
    check(ret==0 and flow[0]==(hex(REQ),INBOX),'route return')
    stats.update(x[0]for x in flow)
    def events(k):return [e[1:]for e in flow if e[0]==hex(k)]
    if q['paused']:
        check(len(flow)==1 and rows==start,'pause guard');stats['paused']+=1;return
    if q['capped']:
        stats['saturated']+=1;expected=list(start)
        g=bytearray(start[14+side]);p=q['data'][4:16]
        level=max(0,q['level']);mode=max(0,min(q['mode'],3))
        put(g,0x50,min(1400,signed(get(g,0x50))+(50,100,120,150)[level]))
        g[0x58:0x64]=p;expected[14+side]=bytes(g);expected[12]=word(level);expected[13]=word(mode)
        check(events(AWARD)==[(gauge(side),100,INBOX+4)]and events(MULTIPLY)==[()],'cap award')
        note=(mode==0 and not side)
        check(len(events(NOTICE))==int(note),'notification')
        if note and get(start[16],0x34):
            st=bytearray(start[16]);put(st,0x108,max(0,min(10000,signed(get(st,0x108))+1)));expected[16]=bytes(st)
        check(rows==tuple(expected),'wrong cap fields '+str([(i,mismatch(a,b))for i,(a,b)in enumerate(zip(rows,expected))if a!=b]))
        return
    stats['type'+str(q['kind'])]+=1
    check(events(ALLOC)==[(HEAP_WIDTH,4)]and events(NEW)==[(HEAP_WIDTH,)],'actual allocation')
    check(events(CLEAR_MOVE)==[(OBJ+0x50,)]and events(ROUTE)==[(OBJ,INBOX)],'activation path')
    check(len(events(VM))==1,'one installed script')
    one,draws=stream(start[4],seq,1);four,_=stream(start[5],seq,4)
    check(rows[4]==one and rows[5]==four,'streams')
    w=bytearray(start[OWNER]);w[16:16+HEAP_WIDTH]=bytes(HEAP_WIDTH)
    before=list(start);before[OWNER]=bytes(w)
    data=bytearray(rows[OWNER]);check(data[16+0x40:16+0x50]==word(OBJ)+word(PREVIOUS if q['old']else 0)+word(CHAIN)+word(0),'node fields')
    data[16+0x44:16+0x50]=bytes(12)
    after=list(rows);after[OWNER]=bytes(data)
    route(c,q|dict(state=tuple(before)),tuple(after),draws)
    expected=bytearray(start[10]);put(expected,0x8c,NODE)
    if q['old']:put(expected,0x188,NODE)
    else:put(expected,0x98,NODE)
    check(rows[10]==expected,'owner list')
def projection(z):
    out=[];held=set();count=0
    for e in z[3]:
        p,n,v=e
        if p-40 in (MUTEX,LOCK,CREATION):
            check(n==4 and v in(41,MASK),'mutex owner')
            if v==41:check(p not in held,'reenter');held.add(p);count+=1;out.append((p-32,4,41))
            else:held.remove(p)
        out.append(e)
        if p-40 in (MUTEX,LOCK,CREATION)and v==MASK:out.append((p-32,4,0))
    check(not held and count==z[4].get('AcquireSRWLockExclusive',0)==z[4].get('ReleaseSRWLockExclusive',0),'system lock')
    return tuple(out)
def detail(a,b):
    k=next((j for j,(u,v)in enumerate(zip(a,b))if u!=v),min(len(a),len(b)))
    return [k,list(a[k:k+3]),list(b[k:k+3])]
def compare(seed,n):
    plan,cpus=start();stats=Counter();bad=Counter();first={}
    states={m:hashlib.sha256()for m in cpus};writes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c,plan)
    for j in range(n):
        q=case(seed,j);z={m:run(c,q)for m,c in cpus.items()};r=z['R']
        validate(cpus['R'],q,r,stats);expected=projection(r)
        for m,v in z.items():
            states[m].update(b''.join(v[0])+repr((v[1:3],v[5:])).encode());writes[m].update(repr(v[3]).encode())
            if m=='R':continue
            for key,i in [('state',0),('flow',1),('return',2),('writes',3),('rng',5),('calls',6),('extra',7)]:
                want=expected if i==3 else r[i]
                if v[i]!=want:
                    bad[m+key]+=1
                    if m+key not in first:
                        if i==0:first[m+key]=[j,[(t,mismatch(x,y))for t,(x,y)in enumerate(zip(want,v[i]))if x!=y]]
                        elif i==2:first[m+key]=[j,want,v[i]]
                        else:first[m+key]=[j,detail(want,v[i])]
    blocks={m:c.seen(REQ,409)for m,c in cpus.items()}
    return dict(credit=0,cases=n,counts=stats,wrong=bad,first=first,states={m:t.hexdigest()for m,t in states.items()},writes={m:t.hexdigest()for m,t in writes.items()},blocks=blocks)
if __name__=='__main__':print(json.dumps(compare(sys.argv[1],int(sys.argv[2]))))
