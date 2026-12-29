"""Check range/color operations and the script-to-view forwarding entry without any model service.
Inputs are finite and conversions to int are representable. Integer color bytes wrap modulo 256.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
SOURCE=DATA+0x300
SIZE=1536
OBJ=128
SECOND=1120
OUTPUT=1248
GLOBAL=0x5d1a3c
SCALE,ADD,SUB,START,SET,FORWARD=EXTRA=(0x40cb10,0x40cb90,0x40cc20,0x40cc90,0x40cd50,0x40f470)
def to32(v):return single(fbits(v))
def clamp_angle(x):
    pi=single(0x40490fdb)
    for _ in range(34):
        if -pi<=x<=pi:break
        x=to32(x+(2*pi if x<0 else -2*pi))
    return x
def floats(r,j):
    edge=[0.,-0.,1.,-1.,255.,256.,-256.,.99,-.99,255.75,128.5,1024.25,-10.5]
    return [to32(r.choice(edge))if j%3==0 else to32(r.uniform(-2048,2048))for _ in range(6)]
def value(vals):
    return b''.join(word(fbits(f))for f in vals)+bytes(int(f)&255 for f in vals[2:])
def setup(c):
    g=c.addr[GLOBAL];check(g>=c.img.code_end,'global pointer placement')
    c.v.mem_write(g,word(SOURCE+OBJ-16));c.bad=[]
    def watch(v,k,p,n,val,t):
        if STACK-65536<=p and p+n<=STACK:return
        if not (c.lo<=p and p+n<=c.hi):c.bad.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
def data(r,j,entry):
    d=bytearray(r.randbytes(SIZE));params=dict(ecx=SOURCE+OBJ);ret=None
    if entry==SUB:
        close=[0.,-0.,single(0x40490fdc),single(0x40490fda),single(0x40490fdb),-single(0x40490fdb),-single(0x40490fdc),-single(0x40490fda),1000.,-1000.,300.,-300.]
        if j%2==0:left=close[(j//2)%len(close)];right=0.
        else:left=to32(r.uniform(-260,260));right=to32(r.uniform(-30,30))
        put(d,OBJ,fbits(left));sub=to32(left-right);post=bytearray(d);res=clamp_angle(sub)
        put(post,OBJ,fbits(res));kind='limited'if abs(res)>single(0x40490fdb)else 'direct'if sub==res else 'positive'if sub>0 else'negative'
        params.update(fp=(r.getrandbits(32),fbits(right)));low,high=OBJ,OBJ+4;ret=SOURCE+OBJ
    elif entry in (START,FORWARD):
        second=(SECOND,OBJ+0x394,OBJ+0x168,OBJ+0x14c)[j%4]
        duration=r.getrandbits(32);mode=r.getrandbits(32);timer=OBJ+0x1d8
        flags=get(d,timer+16)&~1 | (j//4)%2;put(d,timer+16,flags)
        post=bytearray(d);put(post,OBJ+0x1ec,duration);put(post,OBJ+0x1f0,mode)
        post[OBJ+0x14c:OBJ+0x168]=post[OBJ+0x394:OBJ+0x3b0]
        post[OBJ+0x168:OBJ+0x184]=post[second:second+28]
        if not flags&1:put(post,timer+12,0);put(post,timer+16,flags|1)
        put(post,timer,-1);put(post,timer+4,0);put(post,timer+8,0)
        params.update(args=(duration,mode,SOURCE+second))
        if entry==FORWARD:params.update(ecx=SOURCE+0x444)
        kind=('direct','actual','last','first_after_copy')[j%4]+'_'+str(flags&1)
        low,high=OBJ+0x14c,OBJ+0x1f4
    else:
        l=floats(r,j);other=floats(r,j+1)
        d[OBJ:OBJ+24]=value(l)[:24];d[SECOND:SECOND+24]=value(other)[:24]
        dest=OUTPUT;kind='distinct'
        if entry==SET:
            dest=OBJ;bits=[fbits(x)for x in l];v=l
            params.update(fp=(r.getrandbits(32),*bits[:3]),args=tuple(bits[3:]))
        elif entry==SCALE:
            # The returned object is a distinct destination. Input and output can alias at the ABI boundary.
            dest=OUTPUT if j%4 else OBJ
            factor=r.choice([0.,-0.,1.,-1.,2.,.5])if j%2 else to32(r.uniform(-5,5))
            v=[to32(x*factor)for x in l];kind='in_place'if dest==OBJ else kind
            params.update(args=(SOURCE+dest,),fp=(r.getrandbits(32),r.getrandbits(32),fbits(factor)))
        else:
            check(entry==ADD,'unknown input')
            right=SECOND if j%4 else OBJ
            dest=[OUTPUT,OBJ,SECOND][(j//4)%3]
            rhs=other if right==SECOND else l
            v=[to32(x+y)for x,y in zip(l,rhs)]
            kind='equal_inputs'if right==OBJ else 'lhs'if dest==OBJ else 'rhs'if dest==SECOND else kind
            params.update(args=(SOURCE+dest,SOURCE+right))
        ret=SOURCE+dest
        post=bytearray(d);post[dest:dest+28]=value(v);low,high=dest,dest+28
    return bytes(d),bytes(post),params,ret,low,high,kind
def direct(seed,n):
    plan,cpus=start()
    for c in cpus.values():setup(c)
    obs={};errors={}
    for a in EXTRA:
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h]
        refs=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus};paths=Counter();fails=0
        for j in range(n):
            before,expected,kwargs,ret,low,high,kind=data(r,j,a)
            paths[kind]+=1;refs.update(expected+(b''if ret is None else word(ret)))
            for m,c in cpus.items():
                c.lo=SOURCE+low;c.hi=SOURCE+high;c.write(SOURCE,before)
                result=c.call(a,**kwargs,clobber=j)
                actual=c.read(SOURCE,SIZE);tracks[m].update(actual+(b''if ret is None else word(result)))
                check(c.read(c.addr[GLOBAL],4)==word(SOURCE+OBJ-16),'global changed')
                if actual!=expected or (ret is not None and result!=ret)or c.bad:
                    fails+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,branch=kind,first=mismatch(expected,actual),returns=[ret,result],outside=c.bad[:4]));c.bad.clear()
        paths_seen={}
        for m,c in cpus.items():
            def length(k):return plan['procedures'][hex(k)]['length']if m=='R'else c.img.procs[c.addr[k]][0][1]
            paths_seen[m]=c.seen(a,length(a),[(START,length(START))]if a==FORWARD else [])
        obs[h]=dict(cases=n,models=[],failures=fails,paths=paths,expected=refs.hexdigest(),hashes={m:t.hexdigest()for m,t in tracks.items()},blocks=paths_seen,same_observed_blocks=paths_seen['R']==paths_seen['A']==paths_seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(x['failures']for x in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
