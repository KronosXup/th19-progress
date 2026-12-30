"""Observe real child lookup and scalar/position updates on a fixed, acyclic graph.
No API emulation or feedback from the reference. Non-rotating parent transforms only."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
SHIFT,REBUILD,PLACE=0x50f780,0x50f8a0,0x50fe60
FIRST,CHILD,FIND=0x4cb8b0,0x4cb0a0,0x4caed0
G,MAG,ORIGIN=0x5d19bc,0x62eeb0,0x62ce48
P=DATA+0x1000
OWNER=P+0x4800;TARGET=P+0x5200
SIZE=0x6000
def slot(i):return 0x754+0x64c*i
def setup(c,a,plan):
    c.v.hook_del(c.hook)
    for addr,n in [(G,4),(MAG,4),(ORIGIN,16)]:
        p=c.addr[addr];c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[G],word(P));c.trace=[];c.bad=[]
    def guard(v,op,p,n,value,u):
        if STACK-65536<=p and p+n<=STACK:return
        if p==OWNER+0x88 and n==4:
            c.trace.append(('clear',value&MASK));return
        if a==SHIFT and n==4 and p in (P+slot(k)+0x470 for k in range(9)):
            c.trace.append(('write',p-P,value&MASK));return
        if a==PLACE and TARGET+0x614<=p and p+n<=TARGET+0x620:
            c.trace.append(('position',p-TARGET,n,value&((1<<(8*n))-1)));return
        c.bad.append((p,n))
    def event(v,p,n,key):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if key==FIRST:c.trace.append(('lookup',cx,get(c.read(sp+4,4))))
        else:c.trace.append((hex(key),cx,*struct.unpack('<2I',c.read(sp+4,8))))
    for k in (FIRST,CHILD,FIND):
        p=c.addr[k]
        if k in (FIRST,CHILD):
            row=plan['anchors'][hex(k)]
            check(sha(c.read(p,row['width']))==row['required_digest'],'wrong recursive helper')
        c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,guard)
    p=c.addr[a];c.n=plan['procedures'][hex(a)]['length'] if c.mode=='R' else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def fixture(seed,j,a):
    r=keyed(seed,'decoration/'+hex(a)+'/'+str(j));buf=bytearray(r.randbytes(SIZE));paths=Counter()
    ids=[(k+3)<<16|k for k in range(9)];ids[6]=0x11ffff;ids[7]=0x72ffff
    lists=[[] for _ in ids];types=[];parents=[];scale=r.choice((.5,1.,2.,4.));view=(12,-16,328,24)
    for k in range(9):
        p=slot(k);put(buf,p+0x4d8,ids[k]);buf[p+0x644]=int(k!=8)
        struct.pack_into('<4I',buf,p+0x53c,P+p,0,0,0)
        item=122+r.randrange(4)
        if a==PLACE and j%11==5 and k==0:item=-2
        types.append(item);struct.pack_into('<h',buf,p+0x45c,item)
        for offset in (0x30,0x4a0,0x614):
            struct.pack_into('<3f',buf,p+offset,*(r.randrange(-1000,1001)/8 for _ in range(3)))
        struct.pack_into('<2f',buf,p+0x54,r.choice((.125,.5,.875,1.,1.25,2.)),r.choice((.5,1.,2.)))
        buf[p+0x4ce]=r.randrange(6);buf[p+0x4cd]=r.randrange(3)
        put(buf,p+0x4bc,r.choice((0,0x100,0x40000)))
        parent=None
        if k and j%7!=0:
            parent=0 if j%7==1 else k-1 if j%7==2 else r.randrange(k)
            old=lists[parent];following=P+slot(old[0])+0x54c if old else 0
            struct.pack_into('<4I',buf,p+0x54c,P+p,following,P+slot(parent)+0x53c,0)
            if old:put(buf,slot(old[0])+0x554,P+p+0x54c)
            put(buf,slot(parent)+0x540,P+p+0x54c);old.insert(0,k)
        parents.append(parent);put(buf,p+0x564,P+slot(parent)if parent is not None else 0)
    buf[0x714:0x754]=bytes(64)
    group=(j//15)%4;head=0x714+(group//2)*32+(group%2)*8
    for i,k in enumerate((6,7)):
        struct.pack_into('<4I',buf,slot(k)+0x50c,P+slot(k),P+slot(7)+0x50c if k==6 else 0,P+slot(6)+0x50c if k==7 else 0,0)
        put(buf,head+4*i,P+slot(k)+0x50c)
    handle=[0,*ids,0x110001,0x33ffff,ids[0],ids[0],ids[0]][j%15]
    valid={ids[i]:i for i in range(8)};node=valid.get(handle)
    base=OWNER-P;put(buf,base+0x88,handle);kind=(j//2)%5;put(buf,base+0x1f0,kind)
    value=fbits(r.choice((-16.,-0.,0.,.25,65.,-90.125,1024.5,r.uniform(-500.,500.))))
    put(buf,base+0x1ec,value);side=(j//5)%4;put(buf,base+0x1b4,side)
    struct.pack_into('<3f',buf,base+0x1c8,-32.,64.,j*.25)
    out=bytearray(buf)
    def find(k,id,n):
        for i,child in enumerate(lists[k]):
            if id==-1 or types[child]==id:
                if n==0:return child
                n-=1
            match=find(child,id,n)
            if match is not None:return match
            if types[k]==-2 and i+1==len(lists[k]):return child
        return None
    if node is None:
        put(out,base+0x88,0);paths['invalid']+=1
    else:paths['chain_'+str(group)if (handle&65535)==65535 else'indexed']+=1
    writes=[]
    if a==SHIFT:
        for i in range(12):
            k=None if node is None else find(node,-1,i)
            if k is None:break
            off=slot(k)+0x470;put(out,off,fbits(single(value)+16.))
            writes.append(('write',off,get(out,off)))
            if parents[k]!=node:paths['nested']+=1
        else:raise ValueError('unbounded child walk')
        paths['writes_'+str(len(writes))]+=1
        call=dict(ecx=OWNER,args=(r.getrandbits(32),),fp=(r.getrandbits(32),value),clobber=j)
    else:
        k=None if node is None else find(node,122+kind,0)
        def xyz(k):
            p=slot(k)
            result=[sum(single(get(buf,p+field+i*4)) for field in (0x30,0x614,0x4a0))for i in range(3)]
            zoom=buf[p+0x4ce];ratio=scale if zoom in (1,3)else scale*.5 if zoom in (2,4)else 1.
            result=[v*ratio for v in result]
            flags=get(buf,p+0x4bc);vp=buf[p+0x4cd]
            if parents[k] is not None and not flags&0x100:
                parent=parents[k];other=xyz(parent);paths['parent']+=1
                if flags&0x40000:
                    for i in range(2):result[i]*=single(get(buf,slot(parent)+0x54+4*i))
                    paths['scaled_parent']+=1
                result=[x+y for x,y in zip(result,other)]
            elif vp:
                result[0]+=view[(vp-1)*2];result[1]+=view[(vp-1)*2+1];paths['viewport']+=1
            return result
        if k is None:
            pos=struct.unpack_from('<3f',buf,base+0x1c8);paths['missing']+=1
        else:
            pos=xyz(k);pos[0]*=2./scale;pos[1]*=2./scale
            width=single(get(buf,slot(k)+0x54))
            if side==1:pos[0]+=((width+.125)*32. if width<1. else 32.)-8.
            if side==0:pos[0]-=36.
            if side==2:pos[0]+=(width+.125)*16.-8.
            paths['alignment_'+str(side)]+=1
            if types[k]!=122+kind:paths['special_last']+=1
        struct.pack_into('<3f',out,TARGET-P+0x614,*pos)
        call=dict(ecx=OWNER,args=(TARGET,),clobber=j)
    return bytes(buf),bytes(out),word(fbits(scale)),struct.pack('<4i',*view),call,tuple(writes),paths
def execute(c,a,case):
    buf,out,scale,view,args,writes,paths=case
    c.v.mem_write(c.addr[MAG],scale);c.v.mem_write(c.addr[ORIGIN],view)
    red=bytes([0x53])*16;c.write(P-16,red+buf+red)
    c.trace.clear();c.bad.clear();c.call(a,limit=250000,**args)
    check(not c.bad and c.read(P-16,16)==c.read(P+SIZE,16)==red,'writes outside graph')
    check(get(c.read(c.addr[G],4))==P and c.read(c.addr[MAG],4)==scale and c.read(c.addr[ORIGIN],16)==view,'changed global')
    return c.read(P,SIZE),tuple(c.trace)
def direct(seed,n):
    observations={};diffs={};total=0
    for a in [SHIFT,PLACE]:
        h=hex(a);plan,cpu=start()
        for c in cpu.values():setup(c,a,plan)
        hashes={m:hashlib.sha256()for m in cpu};stats=Counter();bad=0
        for j in range(n):
            case=fixture(seed,j,a)
            for m,c in cpu.items():
                buf,trace=execute(c,a,case)
                if m=='R':
                    check(buf==case[1],'retail mismatch '+str((h,j,mismatch(case[1],buf),case[-1])))
                    if a==SHIFT:
                        check(tuple(x for x in trace if x[0]=='write')==case[5],'scalar order')
                        check(sum(x[0]=='lookup'for x in trace)==len(case[5])+1,'missing lookup')
                    ref=buf,trace;stats.update(case[-1])
                if (buf,trace)!=ref:
                    bad+=1
                    issue=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(ref[0],buf),ref=ref[1][:5],got=trace[:5]));issue['n']+=1
                hashes[m].update(buf+repr(trace).encode())
        blocks={m:c.seen(a,c.n)for m,c in cpu.items()};dig={m:q.hexdigest()for m,q in hashes.items()}
        observations[h]=dict(cases=n,failures=bad,paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=[]if a==SHIFT else ['nonrotating parent transforms'],expected=dig['R'],hashes=dig);total+=bad
    return dict(summary=dict(roots=2,cases=2*n,failures=total,invocations=6*n),observations=observations,differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
