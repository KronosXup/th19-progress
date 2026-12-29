"""Two signed heading thresholds on the same charge pool as the previous reviewed module."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *

LEFT,RIGHT=0x41f470,0x429950
def sample(seed,j,root):
    st,gl,info=preset(seed,j,CLUSTER)
    b=list(st);owner=bytearray(b[13]);player=bytearray(b[15])
    # This type has a heading at +A4. Its two additional handles begin at +A8.
    for i,h in enumerate(info['handles'][1:]):put(owner,SELF-LOCAL+0xa8+i*4,h)
    put(owner,SELF-LOCAL+0xa4,0x7fc00000)
    r=keyed(seed,'x/'+hex(root)+'/'+str(j))
    pos=fbits(.1);neg=fbits(-.1)
    bits=(neg+1,neg,neg-1,0x80000000,0,pos-1,pos,pos+1,fbits(r.uniform(-1.,1.)),1,0x80000001,0x7f7fffff,0xff7fffff)[j%13]
    put(player,0x20f4,bits)
    b[13]=bytes(owner);b[15]=bytes(player)
    return tuple(b),gl,dict(info,role=root,dx=single(bits))
def predict(s,desc,actual,counts):
    data,events,ret=actual;own=bytearray(s[13]);base=SELF-LOCAL
    root=desc['role'];script,mult=(10,28)if root==LEFT else(11,48)
    bank=desc['chosen']
    check(ret==0 and data[14:]==s[14:]and data[6:9]==s[6:9] and data[10:13]==s[10:13],'extra state change')
    check([v for v in events if v[0]=='create']==[('create',bank,script,0,0,MASK,0)]*3,'wrong animation constructor')
    check([v[1]for v in events if v[0]=='drop']==[SELF+o for o in (0x60,0xa8,0xac)],'wrong disposal order')
    check([v[2]for v in events if v[0]=='lookup']==desc['handles'],'lookup identity')
    check([v[1]for v in events if v[0]=='child']==([ptr(3)]if desc['child']else []),'child trace')
    if desc['child']:check(get(data[0],mark(3)+0x578)==1,'missed child marking')
    sequence=get(s[2])
    for i,(entry,old,off)in enumerate(zip((4,6,7),(5,1,2),(0x60,0xa8,0xac))):
        sequence=(sequence+1)&65535 or 1;handle=(sequence<<16)|entry
        check(get(data[0],mark(entry)+0x4d8)==handle and data[0][mark(entry)+0x644],'allocation')
        put(own,base+off,handle)
        location=mark(old)+0x578;state=desc['kinds'][i]
        check(get(data[0],location)==(1 if state==2 else get(s[0],location)),'stale handle access')
        counts[f'handle{i}_{state}']+=1
    check(get(data[2])==sequence and get(data[1],4)==0,'generation or free-list count')
    for idx,ptr0 in [(3,ORIGIN),(9,BANK2)]:check(get(data[idx],0x238)==(get(s[idx],0x238)+3*(bank==ptr0))&MASK,'unexpected issue count')
    for stream,index in ((3,4),(4,5)):
        state=bytearray(s[index])
        for _ in range(events.count(('next',stream))):
            value=get(state,4)*48271%2147483647
            put(state,4,value);put(state,20,value)
        check(data[index]==state,'wrong random count')
    power=max(0,min(200,desc['power']));put(own,LEVELS-LOCAL+0x8c,power)
    dx=desc['dx'];edge=f(.1);scale=f(f(single(0x40490fdb)/180)*7)
    theta=scale if dx>edge else -scale if dx< -edge else 0.
    counts['left' if theta<0 else 'right'if theta>0 else 'straight']+=1
    counts['threshold']+=abs(dx)==edge
    counts['child']+=int(desc['child'])
    counts['below' if desc['power']<0 else 'above' if desc['power']>200 else 'in_range']+=1
    for k,x0 in [(0x30,0),(0x34,fbits(theta)),(0xa4,fbits(theta)),(0x6c,fbits(1)),(0x7c,fbits(1)),(0x70,fbits(f(power*mult)/100)),(0x94,10),(0x98,4)]:put(own,base+k,x0)
    for offset in (4,0x80):
        i=base+offset;bits=get(own,i+16)
        if not bits&1:put(own,i+12,0);put(own,i+16,bits|1)
        put(own,i,-1);put(own,i+4,0);put(own,i+8,0)
    own[base+24:base+36]=s[15][0x68c:0x698]
    check(own==data[13],'owner differing at '+str(mismatch(own,data[13])))
def direct(seed,n):
    plan,cpus=start();errors={};obs={}
    for c in cpus.values():connect(c)
    for a in (LEFT,RIGHT):
        h=hex(a);hashes={m:hashlib.sha256()for m in cpus};counts=Counter();failed=0
        lens={m:load('retail' if m=='R'else m)['observed'][hex(c.addr[a])]['n']for m,c in cpus.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[a],end=c.addr[a]+lens[m]-1)for m,c in cpus.items()}
        for j in range(n):
            s,g,info=sample(seed,j,a)
            results={m:invoke(c,a,seed,s,g,info,j) for m,c in cpus.items()}
            predict(s,info,results['R'],counts)
            for m,t in results.items():
                hashes[m].update(trace_hash(t))
                if t!=results['R']:
                    failed+=1;error=errors.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(j=j,dx=info['dx'],reason=reason(results['R'],t))))
                    error['n']+=1
        blocks={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,failures=failed,paths=counts,expected=hashes['R'].hexdigest(),hashes={m:z.hexdigest()for m,z in hashes.items()},
          models=['OS thread ID and SRW primitives at the original service boundary'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=2*n,roots=2,invocations=6*n,failures=sum(t['failures']for t in obs.values())),observations=obs,differences=errors)
def history(seed,n):
    plan,cpus=start();hashes={m:hashlib.sha256()for m in cpus};counts=Counter()
    for c in cpus.values():connect(c)
    for j in range(n):
        a=(LEFT,RIGHT)[j%2]
        state,g,info=sample(seed,j,a)
        traces=[]
        for m,c in cpus.items():
            start_frame(c,state,g)
            snap=tuple(c.read(p,size)for p,size in c.regions)
            baseline=invoke(c,a,seed,snap,g,info,j)
            alternate=list(snap);x0=1. if info['dx']<=0 else -1.
            alternate[15]=paint(snap[15],0x20f4,fbits(x0))
            predicted=invoke(c,a,seed,alternate,g,info,j)
            check(predicted[0][13]!=baseline[0][13],'wrong heading not observed')
            fixed=invoke(c,a,seed,snap,g,info,j)
            check(fixed==baseline,'replay changed')
            counts['corrected']+=1
            stale=list(snap);stale[2]=predicted[0][2]
            check(invoke(c,a,seed,stale,g,info,j)[0][13]!=baseline[0][13],'stale generation')
            counts['omitted_generation']+=1
            stale=list(snap);idx=3 if info['chosen']==ORIGIN else 9
            stale[idx]=predicted[0][idx]
            check(invoke(c,a,seed,stale,g,info,j)!=baseline,'stale issuance')
            counts['omitted_issued']+=1
            traces.append(trace_hash(fixed));hashes[m].update(traces[-1])
        check(len(set(traces))==1,'between images')
    result={m:d.hexdigest()for m,d in hashes.items()}
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
          expected=result['R'],hashes=result,differences={},history=counts,additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[-1]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
