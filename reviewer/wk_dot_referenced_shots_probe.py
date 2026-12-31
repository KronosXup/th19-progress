"""Independent direct execution of actual shot initialization, update, and contact slots."""
import sys,struct,hashlib,math
sys.path[:0]=['/libpy','/judge']
from bare import *
from unicorn import UC_HOOK_CODE
import wk_marker_probe as marker
from collections import Counter
ANGLE={0x54b270:(16,249),0x54afc0:(17,243),0x54acb0:(20,223)}
SPEED={0x54b780:(6,30),0x54b750:(7,38),0x54b380:(8,84),0x54ada0:(12,30),0x54c7a0:(3,30),0x54c540:(5,161)}
CONTACT=0x54b370
def check_table(c,h,t,sy,slot):
    v=t if c.mode=='R'else c.img.symbols[sy]
    check(c.img.ptr(v+4*slot)==c.addr[h] and v+4*slot in c.img.reloc,'actual dispatch table identity '+hex(h))
def block(c,h,n):
    p=c.addr[h];return {(a-p,z)for a,z in c.blocks if p<=a<p+n and a+z<=p+n}
def profile(n,cov):
    return {m:dict(body=n,covered=len({i for a,z in v for i in range(a,a+z)}),blocks=sorted(v))for m,v in cov.items()}
def roots(seed,na,ns,nc):
    p,cs=start()
    observations={};diff={}
    def result(h,n,N,hashes,cov,bad,models,path,write=None):
        g={m:v.hexdigest()for m,v in hashes.items()};b=profile(n,cov)
        row=dict(cases=N,failures=len(bad),same_observed_blocks=all(v==b['R']for v in b.values()),expected=g['R'],hashes=g,blocks=b,models=models,paths=path)
        if write is not None:row['writes']={m:w.hexdigest()for m,w in write.items()}
        if bad:diff[hex(h)]=bad[0]
        if not all(v==b['R'] for v in b.values()):raise ValueError('different real coverage '+hex(h)+str(b))
        row['uncovered']=sorted(set(range(n))-{i for a,z in cov['R']for i in range(a,a+z)})
        observations[hex(h)]=row
    SH=DATA+0x1000;TEAM=DATA+0x3000;PLAYER=DATA+0x5000;CFG=DATA+0x9000;RULES=DATA+0xa000;POOL=DATA+0x15000;SRC=DATA+0x35000
    for m,c in cs.items():
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41))
        for a in (c.addr[0x5c6620],c.addr[0x62aef8]):c.v.mem_protect(a&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        if m=='R':
            port=0x3500000;c.v.mem_map(port,4096,UC_PROT_READ|UC_PROT_EXEC)
            for k,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
                adr=next(i for i,x0 in c.img.imports.items()if x0==('kernel32.dll',name));pad=port+16*k;c.v.mem_write(adr,word(pad))
                def syscall(v,pc,n,num):
                    sp=v.reg_read(SP);v.reg_write(AX,0 if num else 41);v.reg_write(SP,sp+(8 if num else 4));v.reg_write(IP,get(bytes(v.mem_read(sp,4))))
                c.v.hook_add(UC_HOOK_CODE,syscall,k,begin=pad,end=pad)
    for h,(slot,N)in ANGLE.items():
        hashes={m:hashlib.sha256()for m in cs};cov={m:set()for m in cs};bad=[];cnt={m:Counter()for m in cs}
        for c in cs.values():check_table(c,h,0x5a0440,'_shot_initializers',slot)
        for j in range(na):
            gen=keyed(seed,'angle/'+hex(h)+'/'+str(j));group=j%4;idx=(j//4)%8;row=RULES+group*0x800+idx*0x78
            vx,vy=[(-2147483648,2147483647),(-1,1),(128,-129),(0,0),(-2172211,2198835),(gen.randrange(-2**31,2**31),gen.randrange(-2**31,2**31))][j%6]
            head=[0x7fc91234,0x7f800000,0xff800000][(j//17)%3]if j%17==0 else fbits([0.,-0.,1.25,-2.75,math.pi,-math.pi,170.,-170.,9999.,-9999.][j%10])
            horizontal=[fbits(-1.),0xbdccccce,0xbdcccccd,0xbdcccccc,0x80000000,0,0x3dcccccc,0x3dcccccd,0x3dccccce,fbits(1.),0x7fc12345,0x7f800000,0xff800000][j%13]
            b=bytearray(gen.randbytes(0x128));put(b,0xd8,group*256+idx);put(b,0x110,SRC);put(b,0x120,POOL);put(b,0x124,TEAM);put(b,0x54,fbits(-9.+7.75*j));put(b,0x70,head)
            rng=[0,1,0x7ffffffe,0x7fffffff,0xffffffff,gen.randrange(1<<32)][j%6];maxi=[1,2,3,100,65536,0x00ffff00,0x80000000,0xffffffff][(j//2)%8]
            for m,c in cs.items():
                rd=c.addr[0x5c6620];guard=c.addr[0x62aef8]
                for a,u in [(TEAM+4,PLAYER),(PLAYER+0x2238,CFG),(CFG+0xf0+group*4,RULES+group*0x800),(SRC+0x78,vx),(SRC+0x7c,vy),(POOL+0x12914,head),(POOL+0x12918,fbits([0.,1.,-1.,.75][(j//2)%4])),(row+0x14,fbits([-.75,0.,1.5][j%3])),(row+0x68,fbits([0.,4.,-1.,21.][(j//3)%4])),(PLAYER+0x20f4,horizontal)]:c.write(a,word(u))
                c.v.mem_write(guard,word(0x101)+bytes(36)+word(-1)+word(0));c.v.mem_write(rd,word(0)+word(rng)+bytes(8)+word(maxi)+word(0x1234))
                c.write(SH,b);c.blocks.clear();ans=c.call(h,ecx=SH,args=(j,),clobber=j);state=c.read(SH,0x128);rg=c.read(rd,24);lk=c.read(guard,48)
                draw=any(a<=c.addr[0x402540]<a+z for a,z in c.blocks);cnt[m]['rng'if draw else 'no_rng']+=1
                obs=word(ans)+state+rg+lk;hashes[m].update(obs);cov[m].update(block(c,h,N))
                check(ans==0 and draw==(h!=0x54afc0),'angle actual RNG branch')
                if h==0x54b270:check(state[0x114]==1 and state[0xb8:0xc0]==bytes(8),'random heading latch')
                if h==0x54afc0:check(state[0x114]==1 and get(state,0x40)==(get(b,0x40)&~1),'horizontal spread latch')
                if h!=0x54afc0:check(get(rg,4)==(rng*48271)%0x7fffffff,'actual RNG next value')
                if m=='R':ref=obs
                elif ref!=obs:bad.append([m,j,mismatch(ref,obs)])
        check(all(t==cnt['R']for t in cnt.values()),'RNG invocation count')
        result(h,N,na,hashes,cov,bad,[] if h==0x54afc0 else ['system thread and exclusive-lock boundary; actual RNG code executed'],dict(cnt['R']))
    seeds=[0x80000000,0,1,0x80000001,fbits(.2),fbits(.95),fbits(1.15)-1,fbits(1.15),fbits(1.15)+1,fbits(-2.25),0x7fc12345,0xff800000,0x7f800000,fbits(71.5)]
    times=[-(1<<31),-1,0,18,19,20,21,118,119,120,121,129,130,(1<<31)-1];obj=DATA+0x2500
    for h,(slot,N)in SPEED.items():
        hashes={m:hashlib.sha256()for m in cs};cov={m:set()for m in cs};bad=[];cnt=Counter()
        for c in cs.values():check_table(c,h,0x5a0400,'_shot_updates',slot)
        for j in range(ns):
            rng=keyed(seed,'direct-speed/'+hex(h)+'/'+str(j));raw=bytearray(rng.randbytes(0x128));put(raw,0x1c,times[(j//len(seeds))%len(times)]);put(raw,0x9c,[1,0,2,0xffffffff][j//(len(seeds)*len(times))%4]);put(raw,0x6c,seeds[j%len(seeds)]);put(raw,0x70,seeds[(j//7)%len(seeds)]);put(raw,0x54,[fbits(-193.),fbits(193.),fbits(-192.),fbits(192.),fbits(192.)-1,fbits(-192.)+1,0x7fc12345][j%7]);put(raw,0x70,[fbits(-8.),fbits(8.),fbits(-9999.),fbits(9999.),fbits(-1.),fbits(1.),0x7fc12345,0x7f800000,0xff800000][(j//3)%9])
            for m,c in cs.items():
                c.write(obj,raw);c.blocks.clear();ans=c.call(h,ecx=obj,clobber=j);st=c.read(obj,0x128);obs=word(ans)+st;hashes[m].update(obs);cov[m].update(block(c,h,N))
                check(st[:0x6c]==raw[:0x6c]and st[(0x74 if h in (0x54c540,0x54c7a0)else 0x70):]==raw[(0x74 if h in (0x54c540,0x54c7a0)else 0x70):],'unexpected modified shot field')
                check(ans==(MASK if h==0x54b750 and signed(get(raw,0x1c))>=20 else 0),'actual return gate')
                if m=='R':ref=obs;cnt['return_stop'if ans==MASK else 'return_continue']+=1
                elif obs!=ref:bad.append([m,j,mismatch(ref,obs)])
        result(h,N,ns,hashes,cov,bad,[],dict(cnt))
    # Real contact callback tail transfers into full original/compiled retirement.
    h=CONTACT;N=8;_,cc=marker.start();hashes={m:hashlib.sha256()for m in cc};wr={m:hashlib.sha256()for m in cc};cov={m:set()for m in cc};cnt=Counter();bad=[]
    for m,c in cc.items():
        check_table(c,h,0x5a03d0,'_shot_contacts',7);marker.effects.connect(c);marker.include(c);a=c.addr[h];root=c.addr[0x54fba0];c.retire_count=0
        def watch(v,q,n,_):c.retire_count+=1
        c.v.hook_add(UC_HOOK_CODE,watch,begin=root,end=root)
        def actual_root(v,q,n,ctx):
            mode,entry=ctx;check(entry<=q<q+n<=entry+N,'actual contact block extent');cov[mode].add((q-entry,n))
        c.v.hook_add(UC_HOOK_BLOCK,actual_root,(m,a),begin=a,end=a+N-1)
    for j in range(nc):
        b,g,d=marker.fixture(seed,12*(j//4)+4+j%4,marker.CHANGE);d['h']=h;d['j']=j;check(d['hit'],'actual contact fixture')
        b=list(map(bytearray,b));z=marker.SELF-marker.LOCAL;raw=get(b[0],marker.mark(5)+0x4d8);check(raw,'valid graphic handle')
        put(b[13],z+0x14,raw);put(b[13],z+0x114,int(j%5==0));put(b[13],z+0x6c,fbits((-4.,0.,2.5,16.)[j%4]));b=tuple(map(bytes,b))
        for m,c in cc.items():
            old=c.retire_count;c.blocks.clear();sample,writes=marker.call(c,b,g,d);check(c.retire_count==old+1,'real retirement call')
            out,ev,rv=sample;hv=marker.trace_hash(sample);hashes[m].update(hv);wr[m].update(repr(writes).encode());cov[m].update(block(c,h,N));check(rv==get(b[13],z+0xac),'actual unchanged result')
            guard=bool(j%5==0)
            if not guard:check(get(out[13],z+0xdc)==0 and get(out[13],z+0x9c)==2 and get(out[13],z+0x5c)==fbits(.1),'actual retirement state')
            if m=='R':ref=(sample,writes);cnt['visible_guard'if guard else 'real_retirement']+=1
            elif ref!=(sample,writes):bad.append([m,j,marker.reason(ref[0],sample)])
    result(h,N,nc,hashes,cov,bad,['system thread/lock and explicit animation/game allocation boundary; actual whole retirement called'],dict(cnt),wr)
    total=sum(x['cases']for x in observations.values())
    return dict(summary=dict(roots=len(observations),cases=total,invocations=3*total,failures=sum(x['failures']for x in observations.values())),observations=observations,differences=diff,retirement_calls={m:c.retire_count for m,c in cc.items()})
if __name__=='__main__':print(json.dumps(roots(sys.argv[1],*(int(x)for x in sys.argv[2:]))))
