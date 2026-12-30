"""Direct and nested card refresh with real tree visibility and pose lookups.
No program, clock, drawing, or external service is supplied to either execution."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
REFRESH,ROTATE,PREVIOUS=0x4dd130,0x4dd460,0x4dd3f0
CHILD,SHOW,HIDE,POSE=0x4caed0,0x4cb450,0x4cb420,0x4c1c20
WATCH=DATA+0x1000
ITEMS=0x400
RECORDS=0x2800
BANK=0x3800
ENTRY=0x4000
MEM=0x6000
POOL=0x10000000
TABLE=POOL+0x64c0780
WIDTH=0x64c
END=0x754+195*WIDTH
def offset(i):return 0x754+WIDTH*i
def slot(i):return POOL+offset(i)
def setup(c,a):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(POOL,0x50000,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[0x5d19bc],word(POOL))
    c.calls_seen=[];c.outside=[]
    def write(v,ty,p,n,val,u):
        if STACK-65536<=p and p+n<=STACK:return
        if WATCH<=p and p+n<=WATCH+0x288:return
        if POOL<=p and p+n<=POOL+END:return
        c.outside.append((p,n))
    def note(v,p,n,key):
        cx=v.reg_read(CX);sp=v.reg_read(SP)
        if key==POSE:c.calls_seen.append(('pose',cx,*struct.unpack('<2I',c.read(sp+4,8))))
        elif key==CHILD:c.calls_seen.append(('child',cx,*struct.unpack('<2I',c.read(sp+4,8))))
        elif key==PREVIOUS:c.calls_seen.append(('previous',cx,get(c.read(sp+4,4))))
        elif key==REFRESH:c.calls_seen.append(('refresh',cx))
        else:c.calls_seen.append(('show'if key==SHOW else'hide',cx))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for key in (CHILD,SHOW,HIDE,POSE,PREVIOUS,REFRESH):
        p=c.addr[key];v.hook_add(UC_HOOK_CODE,note,key,begin=p,end=p)
    c.n=load('plan')['procedures'][hex(a)]['length'] if c.mode=='R'else c.img.procs[c.addr[a]][0][1]
    p=c.addr[a];v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def generate(seed,j):
    r=keyed(seed,'view/'+str(j));data=bytearray(r.randbytes(MEM));pool=bytearray(END)
    n=(0,1,2,3,5,8,20,39,65,66)[j%10]
    entries=[ITEMS+128*i for i in range(n)];r.shuffle(entries)
    put(data,0x1c,0);put(data,0x20,WATCH+entries[0]+12 if n else 0);put(data,0x2c,n)
    selected=r.randrange(n) if n and j%6 else None
    if n and j%3==1:selected=0
    put(data,0x80,0 if selected is None else WATCH+entries[selected])
    for i,item in enumerate(entries):
        node=WATCH+item+12
        previous=WATCH+entries[i-1]+12 if i else WATCH+0x1c
        following=WATCH+entries[i+1]+12 if i+1<n else 0
        struct.pack_into('<4I',data,item+12,node-12,following,previous,WATCH+0x1c)
        put(data,item+0x4c,WATCH+RECORDS+i*32);put(data,RECORDS+i*32+24,r.randrange(80))
        ok=bool(n>=65 or j%7!=0 and (i==selected or r.randrange(2)))
        put(data,item+0x54,8 if ok else 0)
    put(data,BANK+0x20c,80 if j%5 else 0);put(data,BANK+0x220,WATCH+ENTRY)
    for k in range(80):
        for p in [28,32,56,60,64,68,72,76,80,84]:put(data,ENTRY+88*k+p,fbits(r.uniform(.25,250.)))
    tables=b''.join(word(WATCH+BANK if k<2 else 0)for k in range(4))
    for i in range(65):
        root=i*3
        h=(0x32100000|root)
        mode=(j+i)%11
        put(data,0x84+4*i,0 if mode==0 else h^0x10000 if mode==1 else h)
        for k in range(3):
            pos=offset(root+k);p=slot(root+k)
            pool[pos+0x644]=1;put(pool,pos+0x4d8,h+k)
            pool[pos+0x4b5]=(i+j+k)%2
            put(pool,pos+0x1c,(i+j+k)%3)
            ident=0 if not k else 6 if (i+j+k)%6==1 else 6-k
            struct.pack_into('<h',pool,pos+0x45c,ident)
            struct.pack_into('<4I',pool,pos+0x53c,p,0,0,0)
            struct.pack_into('<4I',pool,pos+0x54c,p,0,0,0)
        p=offset(root);put(pool,p+0x540,slot(root+1)+0x54c)
        put(pool,offset(root+1)+(0x540 if mode%3==0 else 0x550),slot(root+2)+0x54c)
    return bytes(data),bytes(pool),tables
def projected(before,tag):
    data,pool,tables=before
    d=bytearray(data);b=bytearray(pool);stats=Counter();calls=[]
    def select(current):
        rows=[];p=get(d,0x20)
        while p:
            rows.append(get(d,p-WATCH));p=get(d,p-WATCH+4)
        start=rows.index(current)if current else 0
        for i in range(1,len(rows)+1):
            r=rows[(start-i)%len(rows)]
            if get(d,r-WATCH+0x54)&8:return r if r!=current else 0
        return 0
    def apply_pose(k,frame):
        addr=offset(k);ref=ENTRY+frame*88
        calls.append(('pose',WATCH+BANK,slot(k),frame))
        if not get(d,BANK+0x20c):stats['empty_bank']+=1;return
        put(b,addr+0x24,frame)
        for i,p in enumerate((56,60,64,60,56,68,64,68)):put(b,addr+0x3ac+4*i,get(d,ref+p))
        identity=struct.pack('<16f',*(float(i%5==0)for i in range(16)))
        b[addr+0x3d4:addr+0x454]=identity*2
        for i,size,den,scale in [(0,76,32,80),(1,72,28,84)]:
            v=single(get(d,ref+size));put(b,addr+0x74+i*4,fbits(v))
            put(b,addr+0x3d4+20*i,fbits(v/256))
            put(b,addr+0x414+20*i,fbits(single(fbits(v/single(get(d,ref+den))))*single(get(d,ref+scale))))
        b[addr+0x5b4:addr+0x5f4]=b[addr+0x3d4:addr+0x414]
        stats['posed']+=1
    def display(i,record):
        root=i*3;at=0x84+i*4
        handle=get(d,at);valid=bool(handle and get(b,offset(root)+0x4d8)==handle)
        if valid:
            for k in range(3):
                b[offset(root+k)+0x4b5]=int(bool(record))
                if k:calls.append(('show' if record else 'hide',slot(root+k)))
        if not record:return
        for sid in (5,4):
            calls.append(('child',WATCH+at,sid,0))
            if not valid:put(d,at,0);stats['invalid']+=1;continue
            for k in (root+1,root+2):
                if struct.unpack_from('<h',b,offset(k)+0x45c)[0]!=sid:continue
                if get(tables,4*get(b,offset(k)+0x1c)):
                    apply_pose(k,get(d,get(d,record-WATCH+0x4c)-WATCH+24))
                else:stats['missing_bank']+=1
                break
            else:stats['missing_child']+=1
    selected=get(d,0x80);ret=None
    if tag==ROTATE:
        calls.append(('previous',WATCH,selected));selected=select(selected);ret=int(bool(selected))
        if not selected:
            stats['unchanged']+=1
            return bytes(d),bytes(b),calls,ret,stats
        put(d,0x80,selected);stats['changed']+=1
    calls.append(('refresh',WATCH));display(0,selected)
    i=0;item=selected
    if not item:stats['hidden']+=1
    while item and i<64:
        item=select(item)
        if not item or item==selected:break
        put(d,0x188+4*i,item);display(i+1,item);i+=1
    stats['full']+=int(i==64);stats['shown']+=i
    for j in range(i,64):display(j+1,0);put(d,0x188+4*j,0)
    return bytes(d),bytes(b),calls,ret,stats
def play(c,a,j,state):
    data,pool,tables=state
    c.write(WATCH,data);c.v.mem_write(POOL,pool);c.v.mem_write(TABLE,tables)
    c.calls_seen.clear();c.outside.clear()
    got=c.call(a,ecx=WATCH,args=(j*31,)if a==ROTATE else (),clobber=j,limit=1200000)
    check(not c.outside and c.read(TABLE,len(tables))==tables,'bad card view state')
    return c.read(WATCH,MEM),c.read(POOL,END),c.calls_seen[:],got if a==ROTATE else None
def encode(s):return s[0]+s[1]+repr(s[2:]).encode()
def direct(seed,n):
    faults={};obs={}
    for a in (REFRESH,ROTATE):
        h=hex(a);plan,cpu=start()
        for c in cpu.values():setup(c,a)
        wanted=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpu};stats=Counter();failed=0
        for j in range(n):
            before=generate(seed,j);goal=projected(before,a);stats.update(goal[4]);expect=encode(goal[:4]);wanted.update(expect)
            for m,c in cpu.items():
                seen=play(c,a,j,before);captured=encode(seen);hashes[m].update(captured)
                if seen!=goal[:4]:
                    failed+=1
                    trouble=next(([k,x,y]for k,(x,y)in enumerate(zip(goal[2],seen[2]))if x!=y),None)
                    d=faults.setdefault(h,{}).setdefault(m,dict(case=j,n=0,first=mismatch(expect,captured),trace=trouble,counts=[len(goal[2]),len(seen[2])],returns=[goal[3],seen[3]]));d['n']+=1
        blocks={m:c.seen(a,c.n) for m,c in cpu.items()}
        obs[h]=dict(cases=n,failures=failed,models=[],paths=stats,expected=wanted.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=faults,summary=dict(roots=2,cases=2*n,invocations=6*n,failures=sum(v['failures']for v in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
