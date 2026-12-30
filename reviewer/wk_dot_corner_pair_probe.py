"""Independent affine point checks through the reference and both full linked images."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
import math,hashlib,json
ROOTS=(0x4c8c30,0x4c8c70)
def real(z):return single(fbits(z))
def direct(seed,n):
    plan,cpus=start()
    dst=DATA+0x380;owner=DATA+0x480
    for c in cpus.values():
        c.changed=[]
        def mark(v,op,p,size,value,c):
            c.changed.append((p-dst,size,value&0xffffffff))
        c.v.hook_add(UC_HOOK_MEM_WRITE,mark,c,begin=DATA,end=DATA+LIMIT-1)
    obs={};issues={};calls=0
    for h in ROOTS:
        key=hex(h);r=keyed(seed,'xy/'+key);hashes={m:hashlib.sha256()for m in cpus}
        per={m:c.calls for m,c in cpus.items()};edge=0
        samples=0
        for j in range(n):
            v=[fbits(r.uniform(-4096,4096)),fbits(r.uniform(-4096,4096)),fbits(r.uniform(-1,1)),fbits(r.uniform(-1,1)),fbits(r.uniform(-1200,1200)),fbits(r.uniform(-1200,1200))]
            if j<54:
                v[j%6]=(0,0x80000000,1,0x80000001,0x7f800000,0xff800000,0x7fc12345,0x7fa12345,0x7f7fffff)[j//6]
                edge+=1
            u,t,s,c0,x0,y0=v
            guard=r.randbytes(64);object_data=r.randbytes(32); regs=[r.getrandbits(32) for _ in range(4)];results={}
            for m,c in cpus.items():
                c.write(dst-16,guard);c.write(owner,object_data);c.changed.clear();last=c.calls
                if h==ROOTS[0]:
                    c.call(h,ecx=dst,edx=regs[3],args=(c0,x0,y0),fp=(regs[0],u,t,s),pop=0,limit=128,clobber=j)
                    ret=None
                else:
                    ret=c.call(h,ecx=owner,edx=regs[3],args=(dst,s,c0,x0,y0),fp=(regs[0],regs[1],u,t),pop=5,limit=128,clobber=j)
                check(c.calls==last+1,'extra calls')
                buf=c.read(dst-16,64);writes=list(c.changed);val=(buf,ret,writes)
                if m=='R':
                    check(ret in ((None,)if h==ROOTS[0] else (dst,)) and sorted((a,width)for a,width,b in writes)==[(0,4),(4,4)],'retail write set or return')
                    check(buf[:16]==guard[:16] and buf[24:]==guard[24:] and c.read(owner,32)==object_data,'retail guard')
                    if j>=54:
                        a,b,sn,cs,x,y=map(single,v)
                        expected=word(fbits(real(real(a*cs)-real(b*sn))+x))+word(fbits(real(real(a*sn)+real(b*cs))+y))
                        check(expected==buf[16:24],'finite oracle')
                results[m]=val
                hashes[m].update(buf+(word(ret) if ret is not None else b'')+repr(writes).encode())
            for m in 'AB':
                if results[m]!=results['R']:
                    d=issues.setdefault(key,{}).setdefault(m,dict(first=j,failures=0));d['failures']+=1
            samples+=1
        actual={m:c.calls-per[m] for m,c in cpus.items()}
        check(samples==n and set(actual.values())=={samples},'counts')
        blocks={m:c.seen(h,plan['procedures'][key]['length']) for m,c in cpus.items()}; dig={m:d.hexdigest()for m,d in hashes.items()}
        obs[key]=dict(cases=samples,blocks=blocks,models=['independent finite arithmetic oracle; no substituted game or device operations'],failures=len(issues.get(key,{})),hashes=dig,expected=dig['R'],paths=dict(finite_formula=samples-edge,edges=edge),measured_calls=actual,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
        calls+=sum(actual.values())
    return dict(observations=obs,summary=dict(roots=len(obs),cases=sum(x['cases']for x in obs.values()),invocations=calls,failures=len(issues)),differences=issues)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))

