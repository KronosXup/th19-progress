import sys
sys.path[:0]=['/judge','/libpy']
"""Independent surface-clear CPU observer. The device owns the modeled COM replies; the byte fill executes in each image."""
from bare import *
from unicorn import UC_HOOK_CODE,UC_PROT_ALL
ROOT=0x4cb160
def install(c):
    v=c.v
    owner,tex,level,tv,lv=[DATA+i for i in (0x200,0x340,0x4a0,0x640,0x800)]
    stub_base=STOP+0x3000
    v.mem_map(stub_base,4096,UC_PROT_ALL); v.mem_write(stub_base,b'\xc3'*4096)
    ctx={}
    for obj,value in ((owner,tex),(tex,tv),(level,lv)): c.write(obj,word(value))
    for slot,arity in ((18,3),(12,2),(13,4),(14,1),(2,1)):
        stub=stub_base+16*(slot+1);c.write((tv if slot==18 else lv)+4*slot,word(stub))
        def handle(v,_,n,info):
            slot,arity=info;sp=v.reg_read(SP);argv=struct.unpack('<'+'I'*(arity+1),v.mem_read(sp,4*(arity+1)))
            check(argv[1]==(tex if slot==18 else level),'receiver')
            trace=ctx['trace'];trace.append(slot)
            if slot==18:
                check(argv[2]==0,'texture mip');v.mem_write(argv[3],word(level if ctx['present'] else 0))
            elif slot==12:v.mem_write(argv[2],struct.pack('<8I',21,1,0,0,0,0,ctx['width'],ctx['height']))
            elif slot==13:
                check(argv[3:]==(0,0),'lock permit');v.mem_write(argv[2],word(ctx['pitch'])+word(ctx['out']))
            v.reg_write(AX,0 if slot==2 else ctx['hr'][slot]);v.reg_write(CX,0xefefefef);v.reg_write(DX,0xfdefabcd);v.reg_write(SP,sp+4*len(argv));v.reg_write(IP,argv[0])
        v.hook_add(UC_HOOK_CODE,handle,user_data=(slot,arity),begin=stub,end=stub)
    return owner,ctx
def direct(seed,n):
    plan,world=start();key=hex(ROOT);length=plan['procedures'][key]['length']
    settings={m:install(c) for m,c in world.items()};begin={m:c.calls for m,c in world.items()};rng=keyed(seed,key+'/surface')
    hashes={m:hashlib.sha256() for m in world};issues={};counters=dict(null_surface=0,zero_fill=0,positive_fill=0);body={}
    for j in range(n):
        width=rng.randrange(1,21);pitch=0 if j%11==0 else (4*width+rng.randrange(5));height=(0,1,2,5,12)[j%5]
        present=j%7!=0;off=16+rng.randrange(16);base=DATA+0x1600;size=pitch*height if present else 0
        counters['null_surface' if not present else ('positive_fill' if size else 'zero_fill')]+=1
        initial=bytes(rng.randrange(1,256) for _ in range(1152));expect=initial[:off]+bytes(size)+initial[off+size:]
        sequence=[18,12,13,14,2] if present else [18]; hr={k:rng.choice((0,0x80004005)) for k in (18,12,13,14)}
        edx=rng.getrandbits(32); cookie=rng.getrandbits(32) or 1
        for m,c in world.items():
            own,z=settings[m];z.update(width=width,pitch=pitch,height=height,present=present,out=base+off,trace=[],hr=hr)
            c.v.mem_write(c.addr[0x5c3d80],word(cookie))
            if m=='R':
                c.v.mem_write(0x5d0d5c,word(2 if j%3==2 else 0));c.v.mem_write(0x5c3dd0,word(2 if j%3==1 else 0))
            c.write(base,initial);c.call(ROOT,ecx=own,edx=edx,args=(),pop=0,clobber=j);actual=c.read(base,len(initial))
            if m=='R':check(actual==expect and z['trace']==sequence,'retail surface/trace vs independent expectation')
            if actual!=expect or z['trace']!=sequence:
                bad=issues.setdefault(key,{}).setdefault(m,dict(first=j,failures=0));bad['failures']+=1
            hashes[m].update(actual+bytes(z['trace']))
    for m,c in world.items():
        start_=c.addr[ROOT];local=sorted((p-start_,s) for p,s in c.blocks if start_<=p<start_+length)
        body[m]=dict(blocks=local,body=length,covered=len(set(i for o,s in local for i in range(o,min(length,o+s)))))
    sums={m:h.hexdigest() for m,h in hashes.items()};counts={m:c.calls-begin[m] for m,c in world.items()}
    check(set(counts.values())=={n},'measured direct calls')
    x=dict(cases=n,hashes=sums,expected=sums['R'],paths=counters,measured_calls=counts,blocks=body,same_observed_blocks=body['R']==body['A']==body['B'],failures=len(issues),models=['D3D9 COM invocation, bounded valid buffers and separately compiled byte fill; reference CRT executed'])
    return dict(observations={key:x},summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(issues)),differences=issues)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
