"""Independently verify all 19 factory slots. The allocator terminal receives an arena
address only for the original. Each linked client advances its own checked arena."""
import sys
sys.path[:0]=['/judge','/libpy']
from deployment_probe import *
import deployment_probe as previous
PICK=0x4ed7d0
READY=0x4ed6d0
ROSTER=0x5a02d0
HEAP=0x4633bd
ALLOCATE=0x4d6b50
FILL=0x465370
OBJECT=DATA+0x25200
OUTER=OBJECT-16
FAC=[0x53c280,0x53d7a0,0x53e5c0,0x53e990,0x53f820,0x540910,0x541980,0x542080,0x542450,
     0x542860,0x542c90,0x543050,0x543490,0x5437e0,0x543b60,0x543ed0,0x544230,0x544570,0x5449f0]
BEG=[0x53c7d0,0x53dc50,0x417f10,0x418e60,0x53fe30,0x540f00,0x41b5c0,0x41bf70,0x41d650,
     0x41ed00,0x420c80,0x4228b0,0x4244f0,0x4259e0,0x427020,0x428d60,0x42a910,0x42bd50,0x42cf70]
ACTORS={**STARTS,
 0x53c7d0:(0x5a8b50,19,16,120,250,224,128,32,16,300),
 0x53dc50:(0x5a8c28,23,18,180,350,64,16,0,0,252),
 0x53fe30:(0x5a8e68,15,12,120,300,100,128,400,128,308),
 0x540f00:(0x5a8f24,14,11,200,370,80,80,16,16,300),
 0x41b5c0:(0x5a8f90,15,12,120,300,80,80,16,16,300),
 0x4259e0:(0x5a94e4,15,12,240,480,48,96,0,0,288)}
ALT=set(BEG)-set(STARTS);SPECIAL=ALT-{0x4259e0}
FRESH=[x for x in BEG if x in ALT]+[FAC[j]for j in (0,1,4,6,7,11,12,14,15,16)]+[PICK]
def initialize(c,plan):
    previous.prepare(c,plan)
    check(all(v in c.addr for v in FAC+BEG)and all(hex(v)in plan['procedures']for v in FRESH),'wrong dispatch coverage')
    for i,a in enumerate(FAC):
        p=c.addr[ROSTER]+4*i
        check(get(c.read(p,4))==c.addr[a] and p in c.img.reloc and c.img.code(c.addr[a]),'factory pointer')
        actual=ACTORS[BEG[i]]
        if BEG[i]in ALT:
            t=c.addr[actual[0]]
            check(get(c.read(t,4))==c.addr[desc(actual[-1])]and get(c.read(t+4,4))==c.addr[BEG[i]],'wrong activation slots')
            for j in range(7):
                x=t+4*j
                if c.mode=='R'or j<2:check(x in c.img.reloc and c.img.code(get(c.read(x,4))),'bad method')
                else:check(not get(c.read(x,4))and x not in c.img.reloc,'undeclared method')
    check(not get(c.read(c.addr[ROSTER]+76,4))and c.addr[ROSTER]+76 not in c.img.reloc,'unexpected last slot')
    c.heap=c.img.symbols['_factory_heap'] if c.mode!='R'else None
    if c.heap:side_ops.write_pages(c,c.heap,16)
    c.effects=[];c.visits=[];c.extent=0;c.allocating=False
    def observed(v,k,p,n,val,_):
        if not OBJECT<=p<=OBJECT+c.extent-n:c.bad.append(('attack write',p-OBJECT,n))
        if c.allocating:c.effects.append((p-OBJECT,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observed,begin=OUTER,end=OUTER+343)
    def before(v,p,n,key):
        sp=v.reg_read(SP);this=v.reg_read(CX)
        if key==HEAP:
            ret,size=struct.unpack('<II',c.read(sp,8))
            check(c.img.code(ret)and size==c.extent and c.read(c.guard+40,8)==word(41)+word(1),'allocation ownership')
            check(not c.effects and not c.allocating,'unexpected allocation')
            c.visits.append(('allocate',size))
            if c.mode=='R':
                v.reg_write(AX,OBJECT);v.reg_write(SP,sp+4);v.reg_write(IP,ret)
        elif key==ALLOCATE:
            size,align=struct.unpack('<II',c.read(sp+4,8))
            check(size==c.extent and align==4,'size or alignment')
            c.visits.append(('resource',size,align))
        elif key==FILL:
            addr,value,size=struct.unpack('<III',c.read(sp+4,12))
            if addr==OBJECT:
                check(not value and size==c.extent,'initial clear')
                c.visits.append(('clear',size))
        elif key==0x417520:
            check(this==OBJECT and c.read(OBJECT,c.extent)==bytes(c.extent),'initial region not cleared')
            c.visits.append(('construct',))
        elif key in FAC:
            c.visits.append(('factory',key,get(c.read(sp+4,4))))
        elif key in BEG:
            check(this==OBJECT,'wrong receiver')
            which=get(c.read(sp+4,4));t=get(c.read(OBJECT,4));actual=ACTORS[key]
            check(t==c.addr[actual[0]]and get(c.read(t+4,4))==p,'dispatch or actor type')
            if c.visits:
                check(c.read(OBJECT+4,c.extent-4)==bytes(c.extent-4),'uninitialized owner')
                check(c.read(c.guard,48)==LOCK_INIT,'allocator held before activation')
            c.visits.append(('begin',key,which))
            c.allocating=True
    for k in (HEAP,ALLOCATE,FILL,0x417520,*FAC,*BEG):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,before,k,begin=p,end=p)
    return c
def sample(seed,j,key,slot=None):
    if slot is None:slot=FAC.index(key)if key in FAC else BEG.index(key)if key in BEG else j%19
    name=BEG[slot];tab,first,second,*misc,z=ACTORS[name]
    q=initialize_case(seed+'/'+hex(key),j,0x417520)
    r=keyed(seed,'selector/'+str(j)+'/'+hex(key))
    # Independent new destination, optionally with an existing base object at CLOCK_OWNER.
    side=q['side'];g=CONTROL+256*side;f=q['rows'];bank=bytearray(f[3])
    old=next(iter(q['templates'].values()));source={}
    for k in (first,second):
        put(bank,SCRIPTS-ORIGIN+4*k,CODE)
        source[PATTERNS+WIDTH*k]=paint(old,0x28,k)
    f[3]=bytes(bank);q['templates']=source
    ctrl=bytearray(f[CONTROLS]);stats=bytearray(f[STATS]);prev=key==PICK and bool(j//2%2)
    for i in range(2):
        for off,u in ((0x14,CLOCK_OWNER if i==side and prev else 0),(0x18,0),(0x38,i),(0x3c,SIDES+60*i)):
            put(ctrl,256*i+off,u)
    profile=0x120*side
    put(stats,profile+0xc,slot if slot or not j%3 else -7)
    put(stats,profile+0x74,[-1,0,1,3,7,9][j//4%6])
    put(stats,profile+0x8c,[-1,0,1,99,100,200,201][j//3%7])
    if key==PICK:put(stats,profile+0x68,1+(j//3)%10)
    # The gate passes its own side to the constructor. 4ED7D0 later reloads
    # the profile and uses the profile's owner for the display row. Vary both.
    panel_owner=side ^ ((j//4)%2)
    for i in range(2):put(stats,0x120*i+0xc0,panel_owner if i==side else 1-panel_owner)
    q['panel_owner']=panel_owner
    f[STATS]=bytes(stats);f[CONTROLS]=bytes(ctrl)
    initial=bytearray(r.randbytes(344))
    if key in BEG:
        put(initial,16,tab)
        for k,off in enumerate((0x78,0x7c,*((0x100,0x104)if key==0x4259e0 else()))):
            put(initial,16+off,[0,LIVE,LIVE^0x10000][(k+j)%3])
    q.update(key=key,start=name,slot=slot,existing=prev,new_table=tab,allocated=z,
             guard=g,new_state=bytes(initial))
    return q
def place(c,q):
    check(len(c.regions)==17,'layout drift')
    rows=arrange(c,q)
    c.extent=q['allocated'];c.allocating=False;c.visits.clear();c.effects.clear()
    ctrl=bytearray(rows[CONTROLS])
    for i in range(2):
        put(ctrl,256*i+0x3c,c.addr[SIDES]+60*i)
        c.write(ENEMIES+i*256+0x4b78,word(1))
    c.write(BOARD+0x310,word(0))
    c.write(CONTROL,ctrl);rows[CONTROLS]=bytes(ctrl)
    initial=q['new_state']
    if q['key']in BEG:initial=paint(initial,16,c.addr[q['new_table']])
    c.write(OUTER,initial)
    if c.heap:
        c.v.mem_write(c.heap,word(OBJECT)+word(352)+bytes(8))
    return rows,initial
def reset_events(c):
    clear(c);c.allocating=False;c.visits.clear();c.effects.clear()
def execute(c,q):
    key=q['key'];side=q['side']
    params=dict(args=(side,),ecx=OBJECT if key in BEG else 0x4bed5432)
    if key in FAC:params["pop"]=0
    if key==PICK:params=dict(ecx=q['guard'])
    saved=c.regions.copy()
    c.regions.append((OUTER,344))
    if c.ticket:c.regions.append((c.ticket,12))
    if c.heap:c.regions.append((c.heap,16))
    try:result=c.call(key,clobber=q['j'],limit=1000000,**params)
    finally:c.regions=saved
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'escaped guard '+str(c.bad[:3]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'locks')
    return result
