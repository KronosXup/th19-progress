"""Observe linked dispatch and real direct-child propagation for eight caller methods."""
import sys
sys.path[:0]=['/judge','/libpy']
from partners_probe import *
THREE,PAGES,TEXT,ONE,REMOVE,INDEXED,LEAVE,NEXT_STATE=SMALL=(0x4080e0,0x409d60,0x40a320,0x40a460,0x4107f0,0x4315b0,0x5346e0,0x534740)
LABEL_REF=0x5d1a34
LABEL=DATA+0x12000
FIRST=LABEL+0x19770
STATUS=0x6386b0
M=0x900
def init(c):
    c.events=[];c.outside=[];v=c.v
    v.mem_write(c.addr[ANM],word(BASE+MAN));v.mem_write(c.addr[LABEL_REF],word(LABEL))
    check(c.addr[STATUS+4]==c.addr[STATUS]+4 and c.addr[STATUS+8]==c.addr[STATUS]+8,'split status references')
    start=c.addr[STATUS];v.mem_protect(start&~4095,((start+12+4095)&~4095)-(start&~4095),UC_PROT_READ|UC_PROT_WRITE)
    def inspect(vm,p,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        if k==LOOK:
            check(cx==BASE+MAN,'invalid lookup receiver');c.events.append(('lookup',get(c.read(sp+4,4))))
        elif k==ACTION:c.events.append(('signal',*struct.unpack('<2I',c.read(sp+4,8))))
        else:
            obj,code=struct.unpack('<2I',c.read(sp+4,8));c.events.append(('action',LEAVES.index(k)+3,obj-BASE,code))
    def store(vm,k,p,n,val,_):
        if any(q<=p and p+n<=q+w for q,w in [(STACK-65536,65536),(BASE,SIZE),(start,12),(FIRST,0x60)]):return
        c.outside.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,store)
    for k in (LOOK,ACTION,*LEAVES):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,inspect,k,begin=p,end=p)
def case(r,j,src,a):
    b,kids=fixture(r,j,src);b=bytearray(b);label=bytearray(r.randbytes(0x60));table=bytearray(r.randbytes(12))
    args=();events=[];stats=Counter()
    def key():return r.choice(CHOICES)
    for i in range(3):put(table,4*i,key())
    put(label,0x50,key())
    if a==PAGES:
        n=[-1,0,1,2,7,9,12,17,35][j%9] if j%257 else 512
        put(b,M+0x3a4,n);put(b,M+0x3ac,key())
        for i in range(n):put(b,M+0x3b0+4*i,key())
        stats['max_count'if n==512 else 'empty_count'if n<=0 else'populated']+=1
    elif a==INDEXED:
        idx=[-0x80000000,-1,0,31,r.randrange(32)][j%5]
        if idx>=0:put(b,M+0x628+4*idx,key())
        args=(idx,)
    elif a in (ONE,THREE):put(b,M,key())
    elif a in (LEAVE,NEXT_STATE):put(b,M+0xbc8,[0,1,2,-1,1][j%5])
    before=(bytes(b),bytes(label),bytes(table))
    def send(k,n):
        events.extend([('signal',k,n),('lookup',k)]);stats['code_'+str(n)]+=1
        if k not in INDEX:stats['invalid']+=1;return
        root=INDEX[k];stats['live']+=1
        for entry in [root,*kids[root]]:
            offset=slot(entry);leaf=get(b,offset+0x604)
            if leaf:events.append(('action',leaf,offset,n));stats['callbacks']+=1
            put(b,offset+0x454,n)
    if a in (THREE,ONE):send(get(b,M),3 if a==THREE else 1)
    if a==PAGES:
        send(get(b,M+0x3ac),2)
        for i in range(n):send(get(b,M+0x3b0+4*i),4)
    if a==TEXT:
        for off,v in [(0x7c,-1),(0x80,0xff000000),(0x84,fbits(1)),(0x88,fbits(1)),(0x90,0),(0x94,0),(0x98,0),(0x9c,0),(0xa0,0),(0xa4,1),(0xa8,1),(0xac,0),(0xb0,9)]:
            put(label,off-0x70,v)
    if a==REMOVE:send(get(label,0x50),1);put(label,0x50,0)
    if a==INDEXED and idx>=0:
        pos=M+0x628+4*idx;send(get(b,pos),1);put(b,pos,0)
    if a in (LEAVE,NEXT_STATE) and get(b,M+0xbc8)==1:
        for i in range(3):send(get(table,4*i),1 if a==LEAVE else 2)
        table[:]=bytes(12);put(b,M+0xbc8,0 if a==LEAVE else 2)
    return before,args,encode(bytes(b+label+table),events,None),events,stats
def exercise(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():init(c)
    for a in SMALL:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);hs={m:hashlib.sha256()for m in cpus}
        ref=hashlib.sha256();stats=Counter();bad=0
        for j in range(n):
            (b,label,table),args,want,events,t=case(r,j,src,a);stats.update(t);ref.update(want)
            for m,c in cpus.items():
                c.write(BASE,b);c.write(FIRST,label);c.v.mem_write(c.addr[STATUS],table);c.events.clear()
                c.call(a,BASE+M,args=args,limit=500000,clobber=j)
                data=encode(c.read(BASE,SIZE)+c.read(FIRST,0x60)+c.read(c.addr[STATUS],12),c.events,None);hs[m].update(data)
                if data!=want or c.outside:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,offset=mismatch(data,want),trace=[c.events[:3],events[:3]],outside=c.outside[:2]))
                    c.outside.clear()
        seen={}
        for m,c in cpus.items():
            def size(p):
                if m!='R':return c.img.procs[c.addr[p]][0][1]
                return plan['procedures'][hex(p)]['length']if hex(p)in plan['procedures']else plan['anchors'][hex(p)]['body']
            seen[m]=c.seen(a,size(a),[(t,size(t))for t in (ACTION,LOOK,*LEAVES)]if a!=TEXT else [])
        obs[h]=dict(cases=n,failures=bad,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'],models=[],paths=stats,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in hs.items()})
    return dict(summary=dict(cases=n*len(SMALL),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]))))
