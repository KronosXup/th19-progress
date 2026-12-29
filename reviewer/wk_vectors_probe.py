"""Direct vector constructor calls, followed by independent restoration of an object arena."""
import sys
sys.path[:0]=['/judge','/libpy']
from collections import Counter
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from bare import *

PAIR, QUAD=0x406a20,0x407650
ROOTS={PAIR:2,QUAD:4}
SIZE=352


def attach(cpu):
    cpu.writes=[]
    def read(vm,kind,p,n,value,unused):
        check(STACK-65536<=p and p+n<=STACK,'constructor read outside the stack')
    def write(vm,kind,p,n,value,unused):
        if STACK-65536<=p and p+n<=STACK:return
        check(cpu.object<=p and p+n<=cpu.object+cpu.width,'unexpected store outside the vector')
        cpu.writes.append((p-cpu.object,n,value&MASK))
    cpu.v.hook_add(UC_HOOK_MEM_READ,read)
    cpu.v.hook_add(UC_HOOK_MEM_WRITE,write)


def reference(buf,a,off):
    n=ROOTS[a]
    target=bytearray(buf)
    target[off:off+4*n]=bytes(n*4)
    return bytes(target),DATA+off,[(i*4,4,0)for i in range(n)]


def invoke(c,a,off,j):
    c.object=DATA+off
    c.width=4*ROOTS[a]
    c.writes.clear()
    ret=c.call(a,c.object,edx=(j*314159+1)&MASK,clobber=j,limit=32)
    return c.read(DATA,SIZE),ret,c.writes[:]


def encode(record):
    buf,ptr,stores=record
    return buf+word(ptr)+repr(stores).encode()


def test(seed,count,legacy=False):
    plan,cpus=start()
    for c in cpus.values():attach(c)
    rand=keyed(seed,'vector-init' if legacy else 'constructor/arena')
    out={};bad={};joint=hashlib.sha256()
    for a,n in ROOTS.items():
        h=hex(a); expected=hashlib.sha256(); actual={m:hashlib.sha256() for m in cpus}
        stats=Counter();failures=0
        for j in range(count):
            src=rand.randbytes(SIZE)
            off=16+4*rand.randrange(64)
            if not legacy:
                if j%16==0:off=4
                if j%16==1:off=SIZE-4-4*n
                bits=(0,0x80000000,0xffffffff,0x7f800000,0xff800000,0x7fc01234,1,0x3f800000)
                if j%3==0:
                    src=src[:off]+b''.join(word(bits[(j+i)%len(bits)]) for i in range(n))+src[off+4*n:]
            stats['align_'+str(off%16)]+=1
            want=reference(src,a,off); expected.update(encode(want))
            for m,c in cpus.items():
                c.write(DATA,src)
                seen=invoke(c,a,off,j)
                joint.update(seen[0]+word(seen[1]))
                actual[m].update(encode(seen))
                if seen!=want:
                    failures+=1
                    row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(
                        case=j,offset=off,return_pointer=seen[1],expected=want[1],
                        first_byte=mismatch(want[0],seen[0]),stores=seen[2])))
                    row['n']+=1
        blocks={}
        for m,c in cpus.items():
            nbytes=load('retail' if m=='R' else m)['observed'][hex(c.addr[a])]['n']
            blocks[m]=c.seen(a,nbytes)
        hashes={k:t.hexdigest()for k,t in actual.items()}
        check(failures or set(hashes.values())=={expected.hexdigest()},'silent vector divergence')
        out[h]=dict(cases=count,failures=failures,paths=stats,models=[],expected=expected.hexdigest(),
            hashes=hashes,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    check(sum(c.calls for c in cpus.values())==count*len(ROOTS)*3,'invocation count')
    return dict(observations=out,differences=bad,observations_hash=joint.hexdigest(),
        summary=dict(roots=len(ROOTS),cases=count*len(ROOTS),invocations=count*len(ROOTS)*3,
                     failures=sum(t['failures']for t in out.values())))


def rewind(seed,count):
    plan,cpus=start()
    for c in cpus.values():attach(c)
    r=keyed(seed,'vector-restore')
    expected=hashlib.sha256(); actual={m:hashlib.sha256() for m in cpus};stats=Counter()
    for j in range(count):
        prefix=4*r.randrange(1,7)
        # Each window has independent overlapping two- and four-component writes.
        ops=[(QUAD,32+prefix),(PAIR,72+prefix),(PAIR,40+prefix),(QUAD,112+prefix)]
        speculative=[(PAIR,208+prefix),(QUAD,272+prefix)]
        src=bytearray(r.randbytes(SIZE))
        # An omitted speculative coordinate cannot accidentally compare equal to zero.
        put(src,272+prefix+12,0x3f000000+j)
        data=bytes(src);truth=[]
        for a,k in ops:
            result=reference(data,a,k);truth.append(encode(result));data=result[0]
        expected.update(b''.join(truth))
        for m,c in cpus.items():
            c.write(DATA,bytes(src));initial=c.read(DATA,SIZE)
            direct=[]
            for i,(a,k) in enumerate(ops):
                direct.append(encode(invoke(c,a,k,j+i)))
                if i==1:mid=c.read(DATA,SIZE)
            check(direct==truth,'direct vector chain')
            c.write(DATA,mid)
            check([encode(invoke(c,a,k,j+i+20))for i,(a,k)in enumerate(ops[2:])]==truth[2:],'midpoint vector replay')
            stats['midpoint']+=1
            c.write(DATA,initial)
            for i,(a,k) in enumerate(speculative):invoke(c,a,k,j+i+40)
            wrong=c.read(DATA,SIZE)
            check(wrong!=initial,'unchanged prediction')
            c.write(DATA,initial)
            corrected=[encode(invoke(c,a,k,j+i+60))for i,(a,k)in enumerate(ops)]
            check(corrected==direct,'prediction correction')
            actual[m].update(b''.join(corrected));stats['corrected']+=1
            off=272+prefix+12
            c.write(DATA,initial[:off]+wrong[off:off+4]+initial[off+4:])
            control=[encode(invoke(c,a,k,j+i+80))for i,(a,k)in enumerate(ops)]
            check(control!=truth and mismatch(control[0][:SIZE],truth[0][:SIZE])==off+next(
                k for k in range(4)if initial[off+k]),'missed coordinate not detected')
            stats['omitted_coordinate']+=1
    n=sum(c.calls for c in cpus.values())
    check(n==count*3*16 and all(v==count*3 for v in stats.values()),'window count')
    hashes={k:v.hexdigest()for k,v in actual.items()}
    check(set(hashes.values())=={expected.hexdigest()},'history drift')
    return dict(summary=dict(roots=2,cases=count,windows=count,invocations=n,failures=0),hashes=hashes,
                expected=expected.hexdigest(),history=stats,differences={},additional_credit=0)


if __name__=='__main__':
    seed,count,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    check(mode in ('direct','history','legacy'),'unknown probe')
    print(json.dumps(rewind(seed,count)if mode=='history'else test(seed,count,mode=='legacy')))
