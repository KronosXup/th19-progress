"""New scored entries; count only actual direct calls; typed reset identity retained."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_dot_shared_route_fixture as rt
import wk_dot_shared_transfer_fixture as tr
import wk_dot_shared_typed_fixture as typed
from collections import Counter
MEM=0x4100000;P=DATA+0x1600;SH=DATA+0x12000;OWN=DATA+0x2400;S=DATA+0x2600
def packobs(entry,world,hashes,blocks,paths,bad,count,models,extra=None):
    h=hex(entry);calls={m:c.calls-count[m]for m,c in world.items()};dig={m:z.hexdigest()for m,z in hashes.items()}
    out=dict(cases=next(iter(calls.values())),hashes=dig,expected=dig['R'],blocks=blocks,paths=dict(paths),measured_calls=calls,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=len(bad.get(h,{})),models=models)
    if extra:out.update(extra)
    return out
def route(seed,n):
    plan,world=start();h=hex(rt.REQ);path=Counter();diff={};hashes={m:hashlib.sha256()for m in world};writes={m:hashlib.sha256()for m in world};count={m:c.calls for m,c in world.items()}
    for c in world.values():rt.setup(c,plan)
    for i in range(n):
        q=rt.case(seed,i);z={m:rt.run(c,q)for m,c in world.items()};r=z['R'];rt.validate(world['R'],q,r,path);projection=rt.projection(r)
        for m,v in z.items():
            state=b''.join(v[0])+repr((v[1:3],v[5:])).encode();hashes[m].update(state);writes[m].update(repr(v[3]).encode())
            if m=='R':continue
            for key,j in [('state',0),('flow',1),('return',2),('writes',3),('rng',5),('calls',6),('extra',7)]:
                if v[j]!=(projection if j==3 else r[j]):
                    b=diff.setdefault(h,{}).setdefault(m,dict(first=i,failures=0,kinds={}))
                    b['failures']+=1;b['kinds'][key]=b['kinds'].get(key,0)+1
    blocks={m:c.seen(rt.REQ,409)for m,c in world.items()}
    obs=packobs(rt.REQ,world,hashes,blocks,path,diff,count,['real owner/route/gauge; process allocation and uncontended system lock imports'],dict(raw_write_digests={m:h.hexdigest()for m,h in writes.items()}))
    check(set(obs['measured_calls'].values())=={n},'route actual direct calls')
    return {h:obs},diff
def transfer(seed,n):
    plan,world=start();h=hex(tr.CREATE);path=Counter();bad={};split=Counter();bind={}
    hashset=lambda:{m:hashlib.sha256()for m in world}
    states,writes,calls,locations=hashset(),hashset(),hashset(),hashset()
    count={m:c.calls for m,c in world.items()}
    # Original 405100 is a previously sealed 156/160 raw entry. The typed
    # observer checks each vector and color copy against that exact whole interval.
    declaration={'procedures':{hex(tr.CLEAR):dict(length=156,span=160,reference='760ceb2570ad586ec417dae907c2c272f29256407e4d18172f6d1371f28797d6')}}
    for m,c in world.items():tr.init(c,plan);bind[m]=typed.identify(c,declaration)
    for j in range(n):
        b,g,d=tr.fixture(world['R'],seed,j);z={m:tr.run(c,b,g,d)for m,c in world.items()};r=z['R'];tr.validate(b,g,d,r,path);wantwrite=tr.projected(r)
        expected=[('?reset_channels@ColorLine@@QAEPAU1@XZ',e[1])if e[0]==hex(tr.CLEAR)and e[1]in (tr.LAYER+0xe8,tr.LAYER+0x2c4)else e for e in r[3]]
        check(len(expected)==len(r[3])and sum(a!=b for a,b in zip(r[3],expected))==2,'typed reset dispatch')
        for m,v in z.items():
            states[m].update(v[0]+b''.join(v[1].values())+v[6]+word(v[2])+repr(v[7]).encode())
            writes[m].update(repr(v[4]).encode());calls[m].update(repr(v[3]).encode())
            phys=[]
            for e in v[3]:
                if e[0]==hex(tr.CLEAR):phys.append((bind[m]['vector']['address'],e[1]-tr.HEAP))
                elif e[0]=='?reset_channels@ColorLine@@QAEPAU1@XZ':phys.append((bind[m]['color']['address'],e[1]-tr.HEAP))
            locations[m].update(repr(phys).encode())
            check([v[1]for v in phys]==[0x3c,0x140,0x198,0x220,0x374],'actual reset objects')
            if j==0:bind[m]['first_calls']=phys
            if m=='R':continue
            if v[3]!=r[3]:split[m]+=1
            for key,i in [('state',0),('globals',1),('return',2),('typed_calls',3),('order',4),('manager',6),('selected',7)]:
                want=wantwrite if i==4 else expected if i==3 else r[i]
                if v[i]!=want:
                    z0=bad.setdefault(h,{}).setdefault(m,dict(first=j,failures=0,kinds={}));z0['failures']+=1;z0['kinds'][key]=z0['kinds'].get(key,0)+1
    blocks={m:c.seen(tr.CREATE,416)for m,c in world.items()}
    obs=packobs(tr.CREATE,world,states,blocks,path,bad,count,['actual transfer factory and VM; typed reset-copy ownership; bounded allocation and OS locks'],dict(typed_bindings=bind,typed_dispatch_counts=dict(split),raw_call_hashes={m:v.hexdigest()for m,v in calls.items()},raw_write_hashes={m:v.hexdigest()for m,v in writes.items()},raw_location_hashes={m:v.hexdigest()for m,v in locations.items()}))
    # Under independent layouts actual native addresses vary. The formal
    # historical replay compares semantic observations, not raw addresses;
    # keep the latter in a separate independent receipt below.
    obs.pop('typed_bindings');obs.pop('raw_location_hashes')
    check(set(obs['measured_calls'].values())=={n},'transfer actual calls')
    return {h:obs},bad
def small(seed,n,parent=False):
    plan,world=start();roots=(0x4edf20,0x40e210,0x404000)
    hashes={h:{m:hashlib.sha256()for m in world}for h in roots};cov={h:{m:set()for m in world}for h in roots};counts={h:Counter()for h in roots};bad={}
    for c in world.values():c.v.mem_map(MEM,0x816000,UC_PROT_READ|UC_PROT_WRITE);c.write(OWN,word(MEM));c.write(SH+0x1084,word(OWN))
    hits=Counter();whole={m:hashlib.sha256()for m in world}
    for j in range(n):
        rng=keyed(seed,'bounds/'+str(j));hh=rng.choice([0.,.25,1.,16.,32.,64.,-4.]);vv=rng.choice([0.,1.,12.,32.,-1.]);e=rng.choice([-.0007,-.25,0.,.125,.0007]);points=[(-148.-hh+e,224.),(148.+hh+e,40.),(0.,-vv+e),(0.,448.+vv+e),(rng.uniform(-140.,140.),rng.uniform(0.,448.)),(-127.,200.)]
        x,y=map(fbits,points[j%6]);w,t=map(fbits,(hh,vv))
        if j%11==0:
            bits=[0x80000000,0xff800000,0x7f800000,1,0x807fffff,0x7f800051,0xffc01234,0x7f7fffff]
            x,y,w,t=[rng.choice(bits)if i==j%4 else a for i,a in enumerate((x,y,w,t))]
        mask=rng.getrandbits(32);rate=rng.choice([0,0x80000000,1,0x7f800000,0x7f800001,0x7fc30001,0xff800000,mask]);ptr=rng.getrandbits(32)if j%8 else 0;reward=[0,2,3,5,-1][j%5]
        raw=word(x)+word(y)+word(mask);init=rng.getrandbits(32);vals={}
        for m,c in world.items():
            c.write(P,raw);c.write(S,word(rate));c.v.mem_write(MEM+0x81570c,word(ptr))
            out={}
            for h,a,fp,expected in [(roots[0],P,(mask,w,t),None),(roots[1],MEM,(),ptr),(roots[2],S,(),rate)]:
                c.blocks.clear();k=c.calls
                val=c.call(h,ecx=a,fp=fp,clobber=j);counts[h][m]+=c.calls-k
                if h==roots[2]:val=c.v.reg_read(X0)&MASK
                if expected is not None:check(val==expected,'getter semantics')
                elif m=='R':check(val in(0,1),'original bounds')
                check(c.read(P,12)==raw and c.read(S,4)==word(rate)and get(c.v.mem_read(MEM+0x81570c,4))==ptr,'changed input')
                out[h]=val;hashes[h][m].update(word(val));b=c.seen(h,plan['procedures'][hex(h)]['length']);cov[h][m].update(tuple(i)for i in b['blocks'])
            if parent:
                c.v.mem_write(MEM+0x815700,word(init));c.blocks.clear();c.call(0x4ee9b0,ecx=SH,args=(P,reward),clobber=j)
                accepted=(get(c.v.mem_read(MEM+0x815700,4))-init)&MASK;check(accepted in(0,1)and c.read(P,12)==raw,'owner effect')
                if any(k==c.addr[roots[0]]for k,_ in c.blocks):hits[m]+=1
                out['reward']=accepted;whole[m].update(word(accepted))
            vals[m]=out
        for h in roots:
            for m in 'AB':
                if vals[m][h]!=vals['R'][h]:
                    b=bad.setdefault(hex(h),{}).setdefault(m,dict(first=j,failures=0));b['failures']+=1
        if parent:check(vals['A']['reward']==vals['B']['reward']==vals['R']['reward'],'actual reward caller')
    if parent:
        return dict(summary=dict(roots=3,cases=n,invocations=sum(c.calls for c in world.values()),failures=len(bad)),differences=bad,details=dict(parent_calls=dict(hits),states={m:v.hexdigest()for m,v in whole.items()}))
    obs={}
    for h in roots:
        k=hex(h);n0=plan['procedures'][k]['length'];blocks={m:dict(body=n0,blocks=sorted(x),covered=len({a for a,b in x for a in range(a,a+b)}))for m,x in cov[h].items()}
        dig={m:v.hexdigest()for m,v in hashes[h].items()}
        obs[k]=dict(cases=n,measured_calls=dict(counts[h]),hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'],paths={'cases':n},failures=len(bad.get(k,{})),models=[])
    return obs,bad
def direct(seed,n):
    obs={};bad={}
    for f in (route,transfer,small):
        a,b=f(seed,n);check(not obs.keys()&a.keys(),'duplicate direct');obs.update(a);bad.update(b)
    return dict(observations=obs,summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(sum(v['measured_calls'].values())for v in obs.values()),failures=len(bad)),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
