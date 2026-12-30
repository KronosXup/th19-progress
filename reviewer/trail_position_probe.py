"""Real x86 coordinate updates, including inherited rotation. Every side
uses its own code, its own sine/cosine and its own hierarchy. No interventions
inside a call. Compare argument order, writes, state and rollback results."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
COMPOSE,TRANSFORM,WORLD=0x404230,0x404050,0x405560
SIN,COS=0x404450,0x404420
MAG,VIEW=0x62eeb0,0x62ce48
ITEM=DATA+0x2000
OUT=DATA+0x10000
STRIDE=0x634
ROOTS=(COMPOSE,TRANSFORM)

def prepare(c):
    for h,n in ((MAG,4),(VIEW,16)):
        p=c.addr[h];check(p>=c.img.code_end,'globals')
        c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    def write(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(OUT<=p and p+n<=OUT+12,'write outside result '+hex(p))
        c.writes.append((p-OUT,n,val&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    def visit(v,p,size,a):
        if a in (SIN,COS):
            c.trace.append((a,v.reg_read(X0)&MASK));return
        obj=v.reg_read(CX);check(ITEM<=obj<ITEM+5*STRIDE and (obj-ITEM)%STRIDE==0,'bad receiver')
        arg=get(c.read(v.reg_read(SP)+4,4))
        check(arg==OUT or STACK-65536<=arg<=STACK-12,'bad coordinate destination')
        c.trace.append((a,(obj-ITEM)//STRIDE,arg==OUT,c.read(arg,12).hex() if a==TRANSFORM else ''))
    for a in (*ROOTS,SIN,COS):
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,visit,a,begin=p,end=p)
def scenario(seed,h,j):
    r=keyed(seed,'projection:%x:%d'%(h,j))
    count=1+(j//8)%5
    objects=bytearray(r.randbytes(5*STRIDE))
    mag=(.5,1.,1.25,2.,.875)[(j//23)%5]
    offsets=struct.pack('<4i',*[r.randrange(-200,201) for _ in range(4)])
    for i in range(count):
        base=i*STRIDE
        for a in (0x30,0x34,0x38,0x614,0x618,0x61c,0x4a0,0x4a4,0x4a8):
            put(objects,base+a,fbits(r.uniform(-480,480)))
        for a in (0x54,0x58):put(objects,base+a,fbits(r.choice([-2.,-.25,0.,.5,1.,1.25,2.])))
        theta=(0.,-0.,1.5707963,-3.1415927,r.uniform(-6.29,6.29),.125,r.uniform(-4,4))[(j//3+i)%7]
        put(objects,base+0x44,fbits(theta))
        flags=((j&1)*2|((j>>1)&1)*0x40000|((j>>2)&1)*0x100) if not i else r.choice([0,2,0x40000,0x40002,0x100])
        put(objects,base+0x4bc,flags)
        objects[base+0x4ce]=(j//5+2*i)%7;objects[base+0x4cd]=(j//7+i)%3
        put(objects,base+0x564,ITEM+(i+1)*STRIDE if i+1<count else 0)
    point=struct.pack('<3f',*[r.uniform(-40,40)for _ in range(3)])
    return bytes(objects),word(fbits(mag)),offsets,point
def invoke(c,h,t,j):
    objects,mag,offsets,point=t
    c.write(ITEM,objects);c.write(OUT-16,bytes(16)+point+bytes(16))
    c.v.mem_write(c.addr[MAG],mag);c.v.mem_write(c.addr[VIEW],offsets)
    c.writes=[];c.trace=[]
    ret=c.call(h,ITEM,edx=(j*7777)&MASK,args=(OUT,),fp=[fbits(.25+j%57)]*8,limit=95000,clobber=j)
    result=c.read(OUT,12)
    check(ret==OUT and c.read(ITEM,len(objects))==objects,'result or owner changed')
    check(c.read(c.addr[MAG],4)==mag and c.read(c.addr[VIEW],16)==offsets,'global changed')
    check(c.read(OUT-16,16)==c.read(OUT+12,16)==bytes(16),'result guard')
    return result.hex(),c.writes,c.trace
def offsets(c,h,length):
    a=c.addr[h]
    executed=sorted({i for p,n in c.blocks if a<=p<a+length for i in range(p-a,p-a+n)})
    check(all(0<=i<length for i in executed),'block outside query')
    return dict(body=length,executed=len(executed),missing=sorted(set(range(length))-set(executed)))
def compare(seed,n):
    plan,cpus=start();counts=Counter();first={};digest={m:hashlib.sha256()for m in cpus};rolls=0
    for c in cpus.values():prepare(c)
    for a in ROOTS:
        for j in range(n):
            t=scenario(seed,a,j);seen={}
            for m,c in cpus.items():
                result=seen[m]=invoke(c,a,t,j)
                digest[m].update(repr(result).encode())
                if m=='R':
                    active=Counter(x[0]for x in result[2])
                    counts['depth_%d'%max(r[1] for r in result[2] if len(r)==4)]+=1
                    counts['rotation_calls']+=active[SIN]
                    check(active[SIN]==active[COS],'unpaired rotation')
                elif result!=seen['R']:
                    for idx,what in enumerate(('result','writes','calls')):
                        if result[idx]!=seen['R'][idx]:
                            counts[what+'_delta']+=1
                            first.setdefault(m+'-'+what,dict(entry=hex(a),case=j,expected=seen['R'][idx],actual=result[idx]))
            if j%8==1:
                rolls+=1
                for m,c in cpus.items():
                    repeated=invoke(c,a,t,j+12345)
                    check(repeated==seen[m],'rollback or state dependence')
    coverage={m:{hex(a):offsets(c,a,plan['procedures'][hex(a)]['length'] if m=='R'else c.img.procs[c.addr[a]][0][1])for a in ROOTS}for m,c in cpus.items()}
    return dict(summary=dict(cases=len(ROOTS)*n,rollbacks=rolls,invocations=sum(c.calls for c in cpus.values()),failures=len(first)),counts=counts,coverage=coverage,hashes={m:d.hexdigest()for m,d in digest.items()},differences=first,credit=0)
if __name__=='__main__':print(json.dumps(compare(sys.argv[1],int(sys.argv[2]))))
