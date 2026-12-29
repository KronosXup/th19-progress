"""A reachable ordinary reward, its two programs, the nearest query and the return to free list.
Compare to independent low-level calls on a separate reference CPU. The actual three paths run freely."""
import sys
sys.path[:0]=['/judge','/libpy']
from pickup_effects import *
import pickup_lists as lists
import math
HEAD=BAG+0xff858
SIDES=0x5d1a60
METER=0x62b0c0
POINT=CONTROL+0x50
FREE=HEAD+40
KINDS=[1,2,3,4,5,6,7,8,15,16,17,18,19,20,21]
def attach_cpu(c):
    initialize(c)
    c.v.mem_map(HEAD&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_protect((c.addr[METER]+0x190)&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(HEAD,0xb8),(c.addr[SIDES],120),(c.addr[METER]+0x190,4)])
def fixture(seed,j,table):
    data,glob,_,template,*_=prepare(seed,j,OFFER,table)
    r=keyed(seed,'live-reward-'+str(j));kind=KINDS[j%len(KINDS)]
    owner=j%2;option=r.choice([0,0,0,1,2,-1]);sound=r.choice([-1,0,1,7,48,74,89])
    start_data=list(data);item=bytearray(data[9]);control=bytearray(data[10]);bank=bytearray(data[3])
    requests=r.randrange(65535);remainder=r.randrange(10);meter=r.choice([0,1,2,10,-1,100000])
    xyz=[fbits(r.choice([-256.,-192.,-191.99,0.,192.,260.,r.uniform(-300,300)])),fbits(r.uniform(-250,250)),fbits(r.uniform(-140,40))]
    for k,v in enumerate(xyz):put(control,0x50+4*k,v)
    put(control,0,CONTROL);put(control,0x28,PANEL);put(control,0x90,ORIGIN)
    raw_side=bytearray(r.randbytes(120));put(raw_side,owner*60,CONTROL);put(raw_side,owner*60+40,PANEL)
    region=bytearray(r.randbytes(0xb8))
    for k in (0,40,80):
        put(region,k+4,0);put(region,k+16,HEAD+k)
        for t in range(5):put(region,k+20+4*t,0)
    put(region,40+4,ITEM);put(region,40+16,ITEM);put(region,0x80,requests)
    put(region,0x84,remainder);put(region,0xa8,owner);put(region,0xac,CONTROL)
    for k,v in enumerate([ITEM,0,FREE,FREE,FREE]):put(item,k*4,v)
    put(item,0xc7c,0);put(item,0xcc8,0);put(item,0xcec,0)
    slot=data[0][mark(4):mark(4)+WIDTH]
    item[0x14:0x14+WIDTH]=slot;item[0x648:0x648+WIDTH]=slot
    offer=kind<=20
    effective=6 if kind==15 else kind
    if kind==20:effective=2;offer=(max(0,min(meter,99999))+remainder+1)>=10
    patterns=[94]
    if offer and effective<16:patterns+=list(struct.unpack_from('<II',table,effective*8))
    copies={}
    for k in patterns:
        check(k<160,'nonexistent item script')
        tmp=bytearray(template);put(tmp,0x28,k);copies[k]=bytes(tmp)
        put(bank,SCRIPTS-ORIGIN+4*k,CODE)
    start_data[3]=bytes(bank);start_data[9]=bytes(item);start_data[10]=bytes(control)
    start_data.extend([bytes(region),bytes(raw_side),word(meter)])
    angle=fbits(r.uniform(-math.pi,math.pi));speed=fbits(r.choice([0.125,2.2,1.0,-1.25,3.]))
    args=(kind,POINT,r.getrandbits(32),angle,speed,option&MASK,r.getrandbits(32),sound&MASK)
    return tuple(start_data),glob,copies,args,offer,effective,owner,patterns
def place(c,inputs):
    data,glob,copies,*_=inputs
    start_frame(c,data,glob)
    for script,src in copies.items():c.write(ORIGINALS+script*WIDTH,src)
def read_state(c,reward,owner,allow_temp=False):
    data=[c.read(p,n)for p,n in c.regions]
    check(not c.held and not c.bad and c.read(0,4)==word(MASK),'foreign write, lock or frame')
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock state not restored')
    if reward:
        check(get(data[9],0xcec)==c.addr[SIDES]+owner*60,'wrong live owner')
        data[9]=paint(data[9],0xcec,SIDES+owner*60)
    if not allow_temp:check(data[12]==word(0xdead30f0),'private result location changed')
    del data[12]
    return tuple(data),tuple(c.callsites),reward
def expect_live(c,inputs):
    data,glob,copies,args,success,kind,owner,patterns=inputs
    place(c,inputs)
    raw=bytearray(data[9]);head=bytearray(data[13]);meter=signed(get(data[15]))
    request,position,color,angle,speed,flags,extra,last=args
    if request<=20:put(head,0x80,get(head,0x80)+1)
    if request==20:
        meter=min(99999,max(0,meter));total=1+get(head,0x84)+meter
        put(head,0x84,0 if total>=10 else total)
    if success:
        put(head,44,0);put(head,56,FREE);put(head,4,ITEM);put(head,12,HEAD);put(head,16,ITEM)
        put(raw,4,0);put(raw,8,HEAD);put(raw,12,0)
        x=single(get(data[10],0x50));x=max(-192.,min(192.,x))
        for k,v in [(0xcc8,1),(0xc80,fbits(x)),(0xc84,get(data[10],0x54)),(0xc88,0),
            (0xc8c,fbits(math.cos(single(angle))*single(speed))),(0xc90,fbits(math.sin(single(angle))*single(speed))),(0xc94,0),
            (0xce4,last),(0xc98,0),(0xcd4,0),(0xcd8,flags),(0xccc,kind),(0xce8,owner),(0xcec,c.addr[SIDES]+60*owner),
            (0xca0,-1),(0xca4,0),(0xca8,0)]:put(raw,k,v)
        if not get(raw,0xcb0)&1:put(raw,0xcac,0);put(raw,0xcb0,get(raw,0xcb0)|1)
        c.write(ITEM,raw)
        if flags==0 and kind in (1,2,4,5,6,7,16,17,18,19):
            check(c.call(CREATE,ORIGIN,args=(TEMP,get(data[3]),94,ITEM+0xc80,0,MASK,0,0),limit=300000)==TEMP,'creation return')
            event=signed(last)if kind in (1,2)else 74 if kind in (4,5)else 48
            if event>=0:c.call(QUEUE,c.addr[NOTE],args=(event,0))
        if kind<16:
            for vm,id in zip([0x14,0x648],patterns[1:]):c.call(INSTALL,ORIGIN,args=(ITEM+vm,id),limit=280000)
            raw=bytearray(c.read(ITEM,AREA_SIZE));put(raw,0x4c0,color);put(raw,0xc7c,0)
        else:
            for vm in (0x14,0x648):put(raw,vm+0x2c,MASK);raw[vm+0x4b4]=0
        put(raw,0xcd0,0);put(raw,0xce0,extra)
    c.write(ITEM,raw);c.v.mem_write(HEAD,bytes(head));c.v.mem_write(c.addr[METER]+0x190,word(meter))
    x=read_state(c,ITEM if success else 0,owner,True)
    if not success:return x,None,None
    # The intrusive release clears the owner before pushing back. The old last pointer
    # is a distinct observation and not repaired by this test.
    b=bytearray(x[0][9]);put(b,0xcc8,0);put(b,8,FREE)
    put(head,4,0);put(head,44,ITEM);put(head,52,FREE);put(head,56,ITEM)
    return x,bytes(b),bytes(head)
def run(seed,n):
    plan,cpus=start();oracle=Raw('R',plan)
    for c in [*cpus.values(),oracle]:attach_cpu(c)
    table=oracle.read(oracle.addr[PATTERNS],128)
    stats=Counter();errors={};ref=hashlib.sha256();seen={m:hashlib.sha256()for m in cpus}
    for j in range(n):
        inputs=fixture(seed,j,table)
        initial,glob,templates,args,created,kind,owner,patterns=inputs
        expected,after,target=expect_live(oracle,inputs)
        ref.update(trace_hash(expected))
        stats['kind_'+str(args[0])]+=1
        stats['created'if created else'not_created']+=1
        stats.update(t[0] for t in expected[1])
        if created:ref.update(after);ref.update(target)
        for m,c in cpus.items():
            place(c,inputs)
            val=c.call(ISSUE,BAG,args=args,limit=640000)
            outcome=read_state(c,val,owner)
            seen[m].update(trace_hash(outcome))
            check(all(c.read(ORIGINALS+i*WIDTH,WIDTH)==src for i,src in templates.items()),'template changed')
            if outcome!=expected:
                errors.setdefault(m,dict(case=j,kind=kind,phase='issue',first=reason(expected,outcome)))
            ret=c.call(lists.NEAR,BAG,args=(POINT,),fp=(0,0,fbits(1024.)))
            check(ret==(ITEM if created else 0),'bad initial query')
            if created:
                c.call(lists.RETURN,ITEM,limit=40000)
                check(c.call(lists.NEAR,BAG,args=(POINT,),fp=(0,0,fbits(1024.)))==0,'returned item still selectable')
                new=c.read(ITEM,AREA_SIZE);head=c.read(HEAD,len(target))
                check(get(new,0xcec)==c.addr[SIDES]+owner*60,'invalid saved side')
                new=paint(new,0xcec,SIDES+owner*60)
                if new!=after or head!=target:errors.setdefault(m,dict(case=j,kind=kind,phase='return',first=[mismatch(new,after),mismatch(head,target)]))
                seen[m].update(new);seen[m].update(head)
            check(not c.bad and not c.held,'state escaped')
    return dict(summary=dict(roots=3,invocations=sum(c.calls for c in cpus.values()),cases=n,oracle_calls=oracle.calls,failures=len(errors),additional_credit=0),
        paths=stats,hashes={m:d.hexdigest()for m,d in seen.items()},expected=ref.hexdigest(),differences=errors,
        domain='One ordinary free item. Positive kind 1..8 or 15..21. Real template and runtime operations, numeric fixture programs only. No physical rendering.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
