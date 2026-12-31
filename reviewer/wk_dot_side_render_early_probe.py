"""Actual 50B0B0 callback executes its native camera, fog and batch child paths."""
import sys,json,struct,random,collections,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_dot_side_camera_probe import *
from unicorn import UC_HOOK_CODE,UC_HOOK_BLOCK
H0=0x50b0b0;ACTOR=0x370000;ACTOR_LEN=0x4d00
class Drawing(CPU):
    def __init__(self,img):
        super().__init__(img);self.cb=H0 if self.orig else mapped(img,P)[1][H0];self.n=102 if self.orig else img.procs[self.cb][0][1]
        self.u.mem_map(ACTOR,0x5000);self.cover=set();self.cbblocks=set();self.actual=0
        self.u.hook_add(UC_HOOK_CODE,lambda u,a,n,k:self.cover.update(range(a-self.cb,a-self.cb+n)),None,begin=self.cb,end=self.cb+self.n-1)
        self.u.hook_add(UC_HOOK_BLOCK,lambda u,a,n,k:self.cbblocks.add((a-self.cb,n)),None,begin=self.cb,end=self.cb+self.n-1)
        def camera(u,a,n,k):
            sp=u.reg_read(UC_X86_REG_ESP);self.camera_calls.append((self.rd(sp)-self.cb,self.rd(sp+4),self.rd(sp+8)))
        self.u.hook_add(UC_HOOK_CODE,camera,None,begin=self.en[CAM],end=self.en[CAM])
        flush=0x4ca360 if self.orig else img.symbols['?flush@Manager@@QAEXXZ']
        def flush_seen(u,a,n,k):
            sp=u.reg_read(UC_X86_REG_ESP);ret=self.rd(sp);kind='callback' if self.cb<=ret<self.cb+self.n else 'camera'
            self.flushes.append((kind,u.reg_read(UC_X86_REG_ECX)))
        self.u.hook_add(UC_HOOK_CODE,flush_seen,None,begin=flush,end=flush)
    def drawing(self,j,side,cache,fog,seed,reset=True):
        if reset:
            self.initialize(j,cache,seed);self.put(self.g+0xbcc,fog)
        else:
            self.events=[];self.j=j;self.mutate=j%3==2
        self.camera_calls=[];self.flushes=[];self.active=H0;self.actual+=1
        u=self.u;w=self.put;r=self.rd;g=self.g;owner=r(self.an);before_cache=r(owner+0x70c);before_fog=r(g+0xbcc)
        rng=random.Random(seed+'/actor/'+str(j));buf=bytearray(rng.randbytes(ACTOR_LEN));buf[0x4c80:0x4c84]=word(side);u.mem_write(ACTOR,bytes(buf))
        w(SP,STOP);w(SP+4,ACTOR);w(SP+8,0x2468ace0)
        regs=[UC_X86_REG_EBP,UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI]
        vals=[0x35680000^((j+1)*i+0x41) for i in range(4)]
        for k,v in zip(regs,vals):u.reg_write(k,v)
        u.reg_write(UC_X86_REG_ECX,0x09223743);u.reg_write(UC_X86_REG_ESP,SP);u.emu_start(self.cb,STOP,count=300000)
        check(u.reg_read(UC_X86_REG_ESP)==SP+4 and u.reg_read(UC_X86_REG_EIP)==STOP and [u.reg_read(k)for k in regs]==vals and r(SP+8)==0x2468ace0 and r(0)==0xffffffff,'actual cdecl ABI')
        check(bytes(u.mem_read(ACTOR,ACTOR_LEN))==bytes(buf),'drawing actor untouched')
        end=[self.nm(r(g+0x904)),r(self.an),r(g+8),r(g+0x908),r(g+0xbcc),r(g+0xbd0),bytes(u.mem_read(g+0x2d4,4*0x18c))]
        for a in (M,N):end.extend([bytes(u.mem_read(a+0xc0,20)),r(a+0x64c0f64),r(a+0x80c0f6c),r(a+0x70c)])
        return dict(owner=owner,before_cache=before_cache,before_fog=before_fog,owner_cache=r(owner+0x70c),return_value=u.reg_read(UC_X86_REG_EAX),events=tuple(self.events),camera=tuple(self.camera_calls),flush=tuple(self.flushes),end=end)
def world2():return {m:Drawing(i) for m,i in [('R',Image(Path('/reference/original.exe'))),*((s,Image(Path('/artifacts/trial'+s),'battle',s))for s in 'AB')]}
def fixture(j):
    side=(-1,0,1)[(j//3)%3];cache=(side+3,70,1,3)[(j//9)%4];fog=(0,1,0,3)[(j//36)%4]
    return side,cache,fog
def verify_oracle(c,side,v):
    hit=v['before_cache']==side+3
    check(v['return_value']==1 and v['owner_cache']==side+3,'return and captured manager cache')
    if hit:
        check(not v['camera']and not v['flush']and not v['events']and v['end'][1]==v['owner'] and v['end'][4]==v['before_fog'],'actual cached path')
    else:
        check(v['camera']==((39,0,side&0xffffffff),),'actual camera call arguments')
        check(v['end'][4]==0 and v['end'][3]==side&0xffffffff,'actual fog and side publication')
        seq=[x for x in v['flush']if x[0]=='callback']
        check(len(seq)==int(bool(v['before_fog'])) and (not seq or seq[0][1]==v['end'][1]),'actual current owner for direct flush')
        # Camera itself can issue independent render states; fog-off is final on the callback path.
        if v['before_fog']:check(v['events'][-1][0]=='state'and v['events'][-1][1]==(v['end'][2],28,0),'actual final fog disable')
    return hit
def direct2(seed,n,control=False):
    w=world2();hashes={m:hashlib.sha256()for m in w};bad={};hist=collections.Counter();counts={m:collections.Counter()for m in w}
    for j in range(n):
        side,cache,fog=fixture(j);ref=None
        for m,c in w.items():
            val=c.drawing(j,side,cache,fog,seed);hashes[m].update(digest(val));d=counts[m];d['camera']+=len(val['camera']);d['direct_flush']+=sum(x[0]=='callback'for x in val['flush'])
            d['owner_changes']+=int(val['end'][1]!=val['owner']);d['com_d3dx']+=len(val['events'])
            if m=='R':
                hit=verify_oracle(c,side,val);ref=val;hist['cache_hit' if hit else'cache_miss']+=1;hist['side'+str(side)]+=1
                hist.update(x[0]for x in val['events'])
            elif val!=ref:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    b={m:dict(body=c.n,covered=len({i for a,n in c.cbblocks for i in range(a,a+n)}),blocks=sorted(c.cbblocks))for m,c in w.items()}
    d={m:x.hexdigest()for m,x in hashes.items()}
    obs=dict(cases=n,hashes=d,expected=d['R'],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],actual_coverage={m:len(c.cover)for m,c in w.items()},paths=dict(hist),actual_calls={m:c.actual for m,c in w.items()},actual_events={m:dict(v)for m,v in counts.items()},failures=len(bad),models=['Native callback with actual scored camera, current manager flush and device-state chain. Terminal D3DX/COM only; original receiver cache written even after service changes published manager.'])
    return dict(observations={hex(H0):obs},summary=dict(roots=1,cases=n,invocations=sum(c.actual for c in w.values()),failures=len(bad)),differences={hex(H0):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct2(sys.argv[1],int(sys.argv[2]))))
