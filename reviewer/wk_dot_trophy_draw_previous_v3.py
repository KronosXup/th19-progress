"""Original real compiled Trophy initialization, name decoder and native deque range."""
import sys,json,hashlib,random,struct
sys.path[:0]=['/judge','/libpy']
from gate133 import check,sha
from collections import Counter
from wk_dot_trophy_erase_scored import run as erase_run
import wk_dot_trophy_draw_runtime_v3 as native
import wk_dot_trophy_init_miss as missing
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.x86_const import UC_X86_REG_ECX
from pathlib import Path
def seeded(seed,k):
    return random.Random(sha((seed+'|'+k).encode()))
class Decoder(native.Trial):
    def __init__(self,mode):
        super().__init__('',mode);R=mode=='R';i=native.reference() if R else native.ActualPE(None,mode)
        self.name=0x638f10 if R else i.symbols['_trophy_name'];self.decode=0x55be50 if R else i.symbols['?decodeName@TrophyRecord@@QBEPBDXZ']
        self.dec_cov=set();self.dec_writes=[];self.running=False
        self.m.hook_add(UC_HOOK_CODE,lambda m,a,z,_:self.dec_cov.update(range(a-self.decode,a-self.decode+z)),begin=self.decode,end=self.decode+43)
        def wr(m,k,a,n,v,_):
            if self.running and self.name-16<=a<self.name+272:self.dec_writes.append((a-self.name,n,v&((1<<(8*n))-1)))
        self.m.hook_add(UC_HOOK_MEM_WRITE,wr)
    def test(self,plain,dirty,back,c):
        m=self.m;source=native.P+c*0x704;key=0x77;delta=7;data=bytearray()
        for v in plain+b'\0':
            data.append(v^key);key=(key+delta)&255;delta=(delta+0x10)&255
        encoded=bytes(data)+back[len(data):]
        m.mem_write(source,encoded);m.mem_write(self.name,dirty);self.dec_writes.clear()
        guards=(bytes(m.mem_read(self.name-16,16)),bytes(m.mem_read(self.name+256,16)))
        self.running=True;out=self.call(self.decode,source);self.running=False
        check(out==self.name and bytes(m.mem_read(source,0x704))==encoded,'actual decode untouched input and return')
        check(bytes(m.mem_read(self.name,256))==plain+b'\0'+dirty[len(plain)+1:],'independent expected rolling byte decode')
        check(guards==(bytes(m.mem_read(self.name-16,16)),bytes(m.mem_read(self.name+256,16))),'actual output guard')
        check(self.dec_writes==[(i,1,v)for i,v in enumerate(plain+b'\0')],'actual complete byte-ordered write')
        return tuple(self.dec_writes),bytes(m.mem_read(self.name,256))
class Init(native.TrophyMachine):
    def __init__(self,mode):
        super().__init__('',mode);self.flag_fixture=0
        def seed_age(vm,pc,n,_):
            if not self.flag_fixture:return
            owner=vm.reg_read(UC_X86_REG_ECX)
            check(owner==self.d(self.own) and self.d(owner)==self.vt,'actual initialized clock owner')
            self.m.mem_write(owner+0x38,struct.pack('<iifII',71,19,19.25,0,1))
        self.m.hook_add(UC_HOOK_CODE,seed_age,begin=self.init,end=self.init)
    def test(self,j,seed):
        self.flag_fixture=j&1
        return self.case(j,seed)
def digest(states):
    return {m:x.hexdigest()for m,x in states.items()}
def trace(states,results):
    check(results['R']==results['A']==results['B'],'exact three native complete state and ordered event comparison')
    for m,x in results.items():states[m].update(repr(x).encode())
def covered(values,n):
    return {'body':n,'covered':len(values),'executed_offsets':sorted(values)}
def run(seed,erase_count,decode_count,success_count,miss_count):
    result=erase_run(seed,erase_count);obs=result['observations']
    rr=seeded(seed,'native-trophy-record-decode');eng={m:Decoder(m)for m in 'RAB'};h={m:hashlib.sha256()for m in eng}
    paths=Counter();ranges=(0,1,2,3,4,7,8,15,16,17,31,32,33,63,64,65,95,127,128,129,191,254,255)
    for j in range(decode_count):
        n=ranges[j%len(ranges)]if j<2*len(ranges)else rr.randrange(256)
        plain=bytes(rr.randrange(1,256)for _ in range(n));dirty=rr.randbytes(256);back=rr.randbytes(0x704)
        trace(h,{m:e.test(plain,dirty,back,j%4)for m,e in eng.items()})
        paths['empty']+=int(n==0);paths['max']+=int(n==255);paths['lengths']+=n
    blocks={m:covered(e.dec_cov,44)for m,e in eng.items()};dig=digest(h)
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==44 and len(set(dig.values()))==1,'full actual decode')
    obs['0x55be50']=dict(cases=decode_count,models=[],paths=dict(paths),failures=0,hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=True)
    del eng
    rng=seeded(seed,'native-trophy-real-init');good={m:Init(m)for m in 'RAB'};h={m:hashlib.sha256()for m in good};paths=Counter()
    for j in range(success_count):
        k=rng.getrandbits(32)
        trace(h,{m:e.test(j,k)for m,e in good.items()})
        paths['initialized_clock' if j&1 else 'new_clock']+=1
    yes={m:e.cover['init'].copy()for m,e in good.items()}
    del good
    fail={m:missing.Engine(missing.reference()if m=='R'else missing.ActualPE(None,m),m)for m in 'RAB'}
    for j in range(miss_count):
        state=rng.randbytes(0x1c0+80);prefix=b'old '+bytes([65+j%26]) if j%2 else b''
        trace(h,{m:e.run(j,'miss-full',state,0,prefix,j%2)for m,e in fail.items()})
        paths['real_missing_archive']+=1
    no={m:e.cov.copy()for m,e in fail.items()}
    blocks={m:covered(yes[m]|no[m],354)for m in 'RAB'};dig=digest(h)
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==354 and len(set(dig.values()))==1,'actual full root combined code coverage')
    obs['0x55c2b0']=dict(cases=success_count+miss_count,models=['host heap primitives','host locks and thread ID','synthetic OS/GDI/COM endpoints'],paths=dict(paths),failures=0,
        hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=True,
        success_coverage={m:covered(v,354)for m,v in yes.items()},missing_coverage={m:covered(v,354)for m,v in no.items()},
        restrictions='Actual initialized and missing archive root, original real factory, native queue, tasks, allocator, original raster arithmetic and native CRT; synthetic low-level OS and GDI/COM; no OS exception dispatch.')
    c=erase_count+decode_count+success_count+miss_count
    return dict(summary=dict(roots=3,cases=c,invocations=3*c,failures=0),observations=obs,differences={},actual_scored_erase_sha=result['actual_scored_erase_sha'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
