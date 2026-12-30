"""Live angle inheritance, packed geometry, submitted quads and rewind.
The only replaced calls are the existing device methods from materials_probe.
wk_quads.setup is deliberately NOT used: never intercept a preparation call."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_quads_probe import *
import wk_quads_probe as quads
import math
SELECT=0x4ca2e0
ANGLES=0x404ae0
NORMAL=0x404a70
PROJECT=0x404050
PARENT_PROJECT=0x404230
SIN=0x47a070
COS=0x47a0c0
OUTPUT=DATA+0x9000
ROOTS=(PREA,SELECT,LEFT,RIGHT,ANGLES)
PI=single(fbits(math.pi))
def init(c,plan):
    v=c.v;v.hook_del(c.hook);M.setup(c)
    v.mem_map((RING&~4095)-4096,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.q=c.addr[Q];c.ext=[(translated(c,p),n)for p,n in EXTRA]+[(OUTPUT-16,80)]
    c.trace=[];c.steps={};c.size={}
    for p,n in c.ext[:5]:
        if DATA<=p and p+n<=DATA+LIMIT:continue
        check(p>=c.img.code_end,'immutable code and tables')
        v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    check(c.read(c.q,112)==initial_quad(),'original global quad')
    for i in range(4):
        for k in (0,12):check(c.addr[Q+28*i+k]==c.q+28*i+k,'vertex binding')
    def cover(v,p,n,h):
        delta=p-c.addr[h]
        check(delta>=0 and delta+n<=c.size[h],'bad execution boundary '+hex(h))
        if h==SELECT and c.size[h]==124:check(delta+n<=106,'executed selector alignment or table')
        c.steps[h].add((delta,n))
    for h in (*ROOTS,NORMAL,PREB,PROJECT,PARENT_PROJECT):
        key=hex(h);p=c.addr[h]
        row=plan['procedures'].get(key)or plan['anchors'][key]
        c.size[h]=row['pdb']if c.mode=='R'else c.img.procs[p][0][1]
        c.steps[h]=set();v.hook_add(UC_HOOK_BLOCK,cover,h,begin=p,end=p+c.size[h]-1)
    def visit(v,p,n,h):
        sp=v.reg_read(SP);obj=v.reg_read(CX)
        def args(k):return struct.unpack('<'+'I'*k,c.read(sp+4,k*4))
        if h in (PREA,PREB):
            item,*dst=args(5)
            origin,step=(OUTPUT,12)if c.root==SELECT else(c.q,28)
            check(item==ITEM and dst==[origin+i*step for i in range(4)],'four output positions')
            c.trace.append((h,item,tuple(x-origin for x in dst)))
        elif h in (SIN,COS):
            raw=c.read(sp+4,8);val=struct.unpack('<d',raw)[0]
            check(math.isfinite(val),'non-finite trig input')
            c.trace.append((h,raw.hex()))
        elif h==NORMAL:c.trace.append((h,v.reg_read(X0)&MASK))
        elif h==SELECT:
            check(obj==ITEM and args(1)==(OUTPUT,),'packed output address')
            c.trace.append((h,c.read(ITEM+0x4b7,1)[0]))
        elif h in (ANGLES,PROJECT,PARENT_PROJECT):
            check(obj in (ITEM,PARENT,RELATED),'ancestor address')
            c.trace.append((h,obj,c.read(args(1)[0],12).hex()if h==PROJECT else ''))
        elif h==SUBMIT:
            item,flags=args(2);check(item==ITEM and obj==A,'submit owner')
            c.trace.append((h,item,flags,c.read(c.q,112).hex()))
        elif h==QUEUE:
            check(args(1)==(c.q,)and obj==A,'queue destination')
            c.trace.append((h,c.read(c.q,112).hex(),get(c.read(RING,4))))
        else:
            check(obj==A,'material owner')
            c.trace.append((h,()))
    for h in (PREA,PREB,SELECT,ANGLES,NORMAL,PROJECT,PARENT_PROJECT,SIN,COS,SUBMIT,QUEUE,M.BLEND,M.FLUSH,M.LOOKUP,M.STAGE):
        pos=c.addr[h];v.hook_add(UC_HOOK_CODE,visit,h,begin=pos,end=pos)
def fixture(seed,j,h):
    st,q=quads.sample(seed,j,h);q.update(status_only=False,error=0)
    arrays=list(map(bytearray,st));b=arrays[0];i=ITEM-DATA
    r=keyed(seed,'corner/inputs/'+str(h)+'/'+str(j))
    def angle(k):
        return (0.,-0.,PI,-PI,-.5,.25,.125,7.,-9.,31.,-44.,74*PI,-76*PI,r.uniform(-12.,12.),r.uniform(-60.,60.))[k%15]
    for level,(buf,off)in enumerate(((b,i),(arrays[14],0),(arrays[13],0))):
        for axis in range(3):put(buf,off+0x3c+4*axis,fbits(angle(j+level*2+axis*3)))
    put(b,i+0x564,(0,PARENT,PARENT,PARENT,PARENT)[j%5])
    put(arrays[14],0x564,RELATED if j%4 in (0,2)else 0)
    put(arrays[13],0x564,0)
    if j%13==8:put(arrays[14],0x4bc,get(arrays[14],0x4bc)|0x100)
    mat=M.META-DATA+88*get(b,i+0x24)
    put(b,mat+0x34,fbits(angle(2*j+1)))
    b[i+0x4b7]=(0,1,2,3,4,1,0,1,255,1,2,3,1,0,1,1)[j%16]
    a=r.randbytes(16);z=r.randbytes(16)
    target=bytes(48)if j%2==0 else struct.pack('<12f',*(r.uniform(-15.,15.)for k in range(12)))
    arrays.append(a+target+z)
    return tuple(map(bytes,arrays)),q
def reload(c,s,q):
    quads.restore(c,s,q)
    for addr in (ITEM,PARENT,RELATED):c.allowed.extend(((addr+0x3c,12),(addr+0x628,12)))
    c.allowed.append((OUTPUT,48))
def single_step(c,h,j):
    c.root=h;c.trace.clear();c.events.clear();c.writes.clear();c.bad.clear()
    args=(ITEM,*(c.q+28*k for k in range(4)))if h==PREA else (OUTPUT,)if h==SELECT else ()if h==ANGLES else (ITEM,)
    ret=c.call(h,ecx=ITEM if h in (ANGLES,SELECT)else A,args=args,limit=300000,clobber=j)
    check(not c.bad,'unaccounted writes '+str(c.bad[:4]))
    check(get(c.read(c.addr[M.GLOBAL],4))==A and get(c.read(c.addr[M.DEVICE],4))==M.DEV,'binding change')
    writes=tuple((Q+p-c.q if c.q<=p<c.q+112 else p,n,x)for p,n,x in c.writes)
    return current(c),ret if h in (ANGLES,LEFT,RIGHT)else None,tuple(c.trace),tuple(c.events),writes
def f32(v):return single(fbits(v))
def normalize(v):
    for _ in range(34):
        if v>PI:v=f32(v-2*PI)
        elif v<-PI:v=f32(v+2*PI)
        else:break
    return v
def validate(before,q,h,z,stats):
    s,ret,path,device,writes=z;calls=[t[0]for t in path];i=ITEM-DATA
    check(s[-1][:16]==before[-1][:16] and s[-1][-16:]==before[-1][-16:],'packed output guards')
    if h==SELECT:
        shape=before[0][i+0x4b7];stats['mode_'+str(shape)]+=1
        check(path[0]==(SELECT,shape)and s[7]==before[7]and not device,'selector changed quad')
        if shape>3:
            check(calls==[SELECT] and s==before and not writes,'unsupported shape wrote data')
            return
        check(calls[1]==(PREA if shape==1 else PREB),'selector branch')
        check(not any(p<OUTPUT+48 and p+n>OUTPUT and (p<OUTPUT or p+n>OUTPUT+48) for p,n,_ in writes),'packed range')
    else:check(s[-1]==before[-1],'unrelated packed output changed')
    if h in (LEFT,RIGHT):quads.verify_case(before,q,h,z,stats)
    if h==PREA:
        check(calls[0]==PREA and calls.count(PREA)==1 and not device and SUBMIT not in calls,'direct preparation')
        check(all(before[7][28*k+12:28*k+28]==s[7][28*k+12:28*k+28]for k in range(4)),'UV or colour side effect')
    if h==ANGLES:check(ret==ITEM+0x628 and calls[0]==ANGLES and not device,'angle storage')
    if h==ANGLES or PREA in calls:
        parents=[]
        def inherited(addr):
            segment,off={ITEM:(0,i),PARENT:(14,0),RELATED:(13,0)}[addr]
            b=before[segment];next_obj=get(b,off+0x564)
            raw=struct.unpack_from('<3f',b,off+0x3c)
            if next_obj and not (get(b,off+0x4bc)&0x100):
                parents.append(next_obj)
                out=tuple(f32(a+b)for a,b in zip(raw,inherited(next_obj)))
                own=tuple(normalize(v)for v in raw)
            else:own=out=raw
            check(s[segment][off+0x3c:off+0x48]==struct.pack('<3f',*own),'per-object angle writeback')
            check(s[segment][off+0x628:off+0x634]==struct.pack('<3f',*out),'inherited angle result')
            return out
        value=inherited(ITEM);stats['ancestors_'+str(len(parents))]+=1
        check(calls.count(NORMAL)==len(parents)*3,'three single-axis reductions')
        if h!=ANGLES:
            material=M.META-DATA+88*get(before[0],i+0x24);r=single(get(before[0],material+0x34))
            angle=normalize(f32(value[2]+r));trig=[t for t in path if t[0]in (SIN,COS)]
            check(trig[:2]==[(op,struct.pack('<d',angle).hex())for op in (SIN,COS)],'orientation after texture')
            stats['trig_pairs']+=len(trig)//2;stats['guard_limit']+=int(abs(angle)>PI)
            stats['scale_'+str(before[0][i+0x4ce])]+=1
            stats['pivot_'+str(before[0][i+0x4c7])+'_'+str(before[0][i+0x4c8])]+=1
    if h in (PREA,SELECT):
        size,buf=(12,s[-1][16:64])if h==SELECT else (28,s[7])
        z0,z1,z2=(single(get(before[0],i+k))for k in (0x61c,0x38,0x4a8))
        depth=fbits(f32(f32(z0+z1)+z2))
        check(all(get(buf,k*size+8)==depth for k in range(4)),'unscaled depth')
def run(seed,n):
    plan,cpus=start();issues={};result={}
    for c in cpus.values():init(c,plan)
    for h in ROOTS:
        k=hex(h);stats=Counter();digests={m:hashlib.sha256()for m in cpus};logs={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            data,q=fixture(seed,j,h)
            for m,c in cpus.items():
                reload(c,data,q);z=single_step(c,h,j)
                if m=='R':
                    validate(data,q,h,z,stats);expected=z
                if z!=expected:
                    record=issues.setdefault(k,{}).setdefault(m,dict(case=j,total=0,order_only=0,first=quads.first_diff(expected,z)))
                    record['total']+=1;record['order_only']+=int(z[:-1]==expected[:-1])
                digests[m].update(quads.digest(z));logs[m].update(repr(z[-1]).encode())
        result[k]=dict(cases=n,paths=stats,hashes={m:d.hexdigest()for m,d in digests.items()},writes={m:d.hexdigest()for m,d in logs.items()})
    coverage={}
    for h in (*ROOTS,NORMAL,PREB,PROJECT,PARENT_PROJECT):
        line=coverage[hex(h)]={}
        for m,c in cpus.items():
            length=plan['procedures'][hex(h)]['length']if h!=NORMAL else 104
            hit=sorted(c.steps[h]);seen={a+i for a,b in hit for i in range(b)}
            line[m]=dict(covered=len(seen),pdb=c.size[h],body=length if m=='R'or h!=PREB else c.size[h],blocks=hit)
    return dict(summary=dict(roots=len(ROOTS),cases=n*len(ROOTS),failures=len(issues),invocations=sum(c.calls for c in cpus.values())),observations=result,coverage=coverage,differences=issues,models=['material device endpoints','candidate portable trig'],credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
