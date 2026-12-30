"""A packed hit-test, two real draws and the following hit-test reuse
the same animation item. Save local snapshots before and after the first
draw. The alternative histories change actual material/shape inputs."""
import sys
sys.path[:0]=['/judge','/libpy']
from spin_probe import *
def window(seed,j):
    state,q=fixture(seed,j,LEFT);s=list(map(bytearray,state))
    b=s[0];i=ITEM-DATA
    for a,off,p in ((b,i,PARENT),(s[14],0,RELATED),(s[13],0,0)):
        for f in (0x30,0x34,0x4a0,0x4a4,0x614,0x618):put(a,off+f,0)
        for f in (0x54,0x58,0x5c,0x60):put(a,off+f,fbits(1.))
        put(a,off+0x564,p);put(a,off+0x568,0)
        put(a,off+0x4bc,get(a,off+0x4bc)&~0x102)
        a[off+0x4cd]=a[off+0x4ce]=0
    put(b,i+0x30,fbits(245.25));put(b,i+0x34,fbits(172.375))
    put(b,i+0x44,fbits(7.25));put(s[14],0x44,fbits(-8.625));put(s[13],0x44,fbits(.5))
    put(b,i+0x74,fbits(28+j%31));put(b,i+0x78,fbits(26+j%47));b[i+0x4b7]=1
    for k in range(4):put(b,A-DATA+0xc4+k*4,0)
    mat=M.META-DATA+88*get(b,i+0x24)
    for k in (0x24,0x28):put(b,mat+k,0)
    for k in (0x2c,0x30):put(b,mat+k,fbits(1.))
    put(b,mat+0x34,fbits((j%19-9)/13))
    put(s[2],0,MASK);put(s[3],0,0);put(s[4],0,BUF);put(s[4],4,BUF)
    return tuple(map(bytes,s)),q,mat
def run_history(seed,n):
    plan,cpus=start();issues={};stats=Counter();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():init(c,plan)
    for j in range(n):
        initial,q,mat=window(seed,j);i=ITEM-DATA
        for m,c in cpus.items():
            def play(h,k):return single_step(c,h,j+k)
            reload(c,initial,q);check(current(c)==initial,'initial snapshot')
            first=play(SELECT,0);second=play(LEFT,1);mid=current(c)
            third=play(RIGHT,2);fourth=play(SELECT,3)
            good=[first,second,third,fourth]
            check(first[0][7]==initial[7]and first[0][-1]!=initial[-1]and fourth[0][7]==third[0][7],'distinct vertex destinations')
            check(get(mid[4])==BUF+168 and get(fourth[0][4])==BUF+336,'two real queue submissions')
            check(get(initial[14],0x44)!=get(mid[14],0x44),'missing parent normalization')
            check(all(sum(p[0]==PREA for p in record[2])==1 for record in good),'rotation bypassed')
            check(all(sum(p[0]==QUEUE for p in record[2])==1 for record in (second,third)),'no queue push')
            hist=[quads.digest(z)for z in good]
            # A wrong prediction changes the shape and the material. Correct it from
            # the input snapshot, then repeat from the independent midpoint.
            other=list(initial);o=bytearray(other[0]);o[i+0x4b7]=2;put(o,mat+0x34,fbits(1.45))
            other[0]=bytes(o);reload(c,other,q)
            wrong=[play(h,k)for k,h in enumerate((SELECT,LEFT,RIGHT,SELECT))]
            check(wrong[0][0][-1]!=first[0][-1]and wrong[2][0][15]!=third[0][15],'ineffective prediction')
            hist.extend(quads.digest(z)for z in wrong)
            reload(c,initial,q)
            check([play(h,k)for k,h in enumerate((SELECT,LEFT,RIGHT,SELECT))]==good,'full rewind')
            reload(c,mid,q)
            check([play(RIGHT,2),play(SELECT,3)]==good[2:],'midpoint rewind')
            for label,k in (('cursor',4),('cache',2),('parent',14)):
                omitted=list(initial);omitted[k]=mid[k];reload(c,tuple(omitted),q)
                x=play(SELECT,0);y=play(LEFT,1)
                check((x[2:],y[2:])!=(first[2:],second[2:]),'omitted '+label+' not detected by event stream')
                hist.extend((quads.digest(x),quads.digest(y)));stats['omitted_'+label]+=1
            hashes[m].update(b''.join(hist))
            if m=='R':base=hist
            elif hist!=base:issues.setdefault(m,dict(case=j,first=mismatch(base,hist)))
            stats['corrected']+=1;stats['midpoint']+=1;stats['wrong_prediction']+=1
    return dict(summary=dict(roots=3,cases=n,windows=n,failures=len(issues),invocations=sum(c.calls for c in cpus.values())),history=stats,
        hashes={m:h.hexdigest()for m,h in hashes.items()},differences=issues,models=['portable trig and material device endpoints'],credit=0)

if __name__=='__main__':
    measured=run_history(sys.argv[1],int(sys.argv[2]))
    print(json.dumps(dict(measured,expected=measured['hashes']['R'])))
