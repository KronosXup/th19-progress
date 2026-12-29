"""Full-object tests for timer restart, copied state and side ownership.
Pointer equality is checked in each image before writing canonical addresses to an observation copy."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
SIDES=0x5d1a60
def reset(b,off,n=0):
    f=get(b,off+16)
    if f&1==0:
        put(b,off+12,0)
        put(b,off+16,f|1)
    put(b,off,n-1)
    put(b,off+4,n)
    put(b,off+8,fbits(n))
def setup(kind,h,d,r,rounds):
    n=d['extent'];sentinel=r.randbytes(n) if n>8192 else None
    edges=[0,1,-1,2,-2,1234,-128,16777215,16777216,16777217,2147483647,-2147483648]
    for i in range(rounds):
        p=DATA+128+r.randrange(2048)*4
        if i%64==42:p=DATA+16
        if i%64==43:p=DATA+0x30000-n-16
        src=DATA+0x38000+r.randrange(256)*4
        side=(i//2)%2
        arg=edges[i] if i<len(edges) else signed(r.getrandbits(32))
        before=bytearray(sentinel if sentinel else r.randbytes(n))
        v=bytearray(r.randbytes(84))
        put(v,60,side)
        if sentinel:before[-20:]=r.randbytes(20)
        if i in (0,1):before=bytearray([i*255])*n
        out=bytearray(before)
        argv=(arg,);expected=None
        if kind=='state':
            put(out,d['slot'],arg);reset(out,d['timer'])
        elif kind=='transition':
            put(out,44,get(out,48));put(out,48,arg);put(out,52,0);reset(out,d['timer'])
        elif kind=='double_transition':
            put(out,0x1f8,get(out,0x1f4));put(out,0x1f4,arg);put(out,0x1fc,0)
            reset(out,0x10);reset(out,0x24);put(out,0x10c,0)
        elif kind=='time_value':
            reset(out,d['timer'],arg)
        elif kind=='restart':
            argv=();reset(out,d['timer'])
        elif kind=='clear_object':
            argv=();out[:]=bytes(n);expected=p
        elif kind=='vector':
            argv=(src,);expected=0;reset(out,d['timer']);out[0x9c:0xa8]=v[:12]
            if h=='0x420300':put(out,0x10c,10)
        else:
            argv=(side,);pointer=d['side_pointer']
            put(out,pointer,SIDES+60*side)
            put(out,pointer-(8 if kind=='player_ref' else 4),side)
            if kind in ('bind_timer','bind_pair'):
                reset(out,4)
                if kind=='bind_timer':put(out,0x60,0)
                else:reset(out,0x88,-1);put(out,0xc0,-1)
                expected=0
            elif kind=='three_timers':
                for k in (0,20,40):reset(out,k)
                put(out,60,0);put(out,68,0)
            elif kind=='player_ref':put(out,0x120,DATA+0x40000+0x10000*side+0x22f8)
            elif kind in ('copy_bind','link'):
                expected=0
                if kind=='copy_bind':
                    argv=(src,);out[4:88]=v;reset(out,0x58);off=0x128
                else:off=d['link']
                put(out,off,p);out[off+4:off+16]=bytes(12)
            else:check(kind=='bind',kind)
        red=r.randbytes(32)
        yield p,red[:16]+before+red[16:],red[:16]+out+red[16:],argv,expected,src,v,side
def main(seed,count):
    plan,cpus=start();results={};problems={};cases=0;by=collections.Counter()
    players=bytearray(120)
    for i in (0,1):
        put(players,60*i,i)
        put(players,60*i+4,DATA+0x40000+i*0x10000)
    for cpu in cpus.values():
        base=cpu.addr[SIDES]
        check(not cpu.img.code(base) and cpu.read(base,120)==bytes(120),'unexpected side state')
        check(any(s.Characteristics&0x80000000 and cpu.img.base+s.VirtualAddress<=base<=cpu.img.base+s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData)-120 for s in cpu.img.pe.sections),'invalid side table')
        cpu.v.mem_write(base,bytes(players))
    for h,row in plan['procedures'].items():
        if h in NEW_ROOTS or int(h,16) in (*perks_probe.KEYS,perks_probe.FALSE,*forms.ALL):continue
        d=row['details'];k=d['kind'];a=int(h,16);rng=keyed(seed,h)
        expected_hash=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
        for j,(p,initial,expected,args,ret,src,source,which) in enumerate(setup(k,h,d,rng,count)):
            expected_hash.update(expected+(word(ret) if ret is not None else b''))
            for m,cpu in cpus.items():
                cpu.write(p-16,initial);cpu.write(src,source)
                eax=cpu.call(a,p,args=args,edx=which+103,clobber=j)
                actual=bytearray(cpu.read(p-16,len(initial)))
                if 'side_pointer' in d:
                    at=d['side_pointer']+16
                    ptr=get(actual,at)
                    check(ptr==cpu.addr[SIDES]+60*which,'incorrect live side')
                    put(actual,at,SIDES+ptr-cpu.addr[SIDES])
                check(cpu.read(src,len(source))==source and cpu.read(cpu.addr[SIDES],len(players))==players,'unexpected input mutation')
                hashes[m].update(actual+(word(eax) if ret is not None else b''))
                if actual!=expected or ret is not None and eax!=ret:
                    fails+=1;problems.setdefault(h,dict(mode=m,index=j,first=mismatch(expected,actual),observed=eax,target=ret))
            cases+=1;by[k]+=1
        coverage={m:c.seen(a,row['length'])for m,c in cpus.items()}
        if coverage['R']!=coverage['A'] or coverage['R']!=coverage['B']:problems.setdefault(h,dict(cause='different control flow'))
        hashes={m:v.hexdigest() for m,v in hashes.items()}
        check(fails or all(v==expected_hash.hexdigest() for v in hashes.values()),'unsupported divergence')
        results[h]=dict(kind=k,cases=count,digest=hashes,expected=expected_hash.hexdigest(),executed=coverage['R'],same_observed_blocks=coverage['R']==coverage['A']==coverage['B'],image_blocks=coverage,failures=fails)
    return dict(summary=dict(roots=len(results),cases=cases,invocations=sum(c.calls for c in cpus.values()),services=[],by_kind=by,failures=len(problems),executed_body_bytes=sum(v['executed']['covered']for v in results.values())),observations=results,differences=problems)

import perks_probe

import formations_probe as forms
def joined(seed,n,additional):
    parts=main(seed,n),perks_probe.run(seed,n),forms.run(seed,additional)
    obs={h:v for part in parts for h,v in part['observations'].items()}
    check([len(t['observations'])for t in parts]==[26,10,21]and set(obs)==set(load('plan')['procedures'])-NEW_ROOTS and len(obs)==57,'missing registered root')
    return dict(observations=obs,differences={h:v for t in parts for h,v in t['differences'].items()},
        summary={k:sum(t['summary'][k] for t in parts)for k in ('cases','roots','invocations','failures')},
        system=parts[-1]['system'],families=[t['summary']for t in parts])

import wk_slots_probe as fresh
NEW_ROOTS=set(['0x4128a0', '0x41e550', '0x42e630', '0x513e10'])
def together(seed,*params):
    old=joined(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
