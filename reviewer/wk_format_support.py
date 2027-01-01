"""Old score-byte totals and both genuine PMR dispatches with different alignments."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_owned_format_context import *

class Support(Run):
    def __init__(self, mode):
        super().__init__(mode)
        self.disable_instruction_hooks()
        self.sum=0x430620 if mode=='R' else self.image.symbols['?sum@ScoreChunkHeader@@QBEIH@Z']
        self.vt=0x5a7220 if mode=='R' else self.image.symbols['??_7debug_memory_resource@@6B@']
        self.targets={0x430620:self.sum,0x4d6b50:self.d(self.vt+4),0x4d6af0:self.d(self.vt+8)}
        self.cover={k:set()for k in self.targets}
        plan=load('plan')
        actual=identify(self.image,plan,O)[1] if mode!='R' else None
        for k,a in self.targets.items():
            check((actual[k]if actual is not None else k)==a,'unexpected dispatch target')
            n=plan['anchors'][hex(k)]['body']
            def record(m,p,z,k):
                off=p-self.targets[k]
                self.cover[k].update(range(off,off+z))
            self.m.hook_add(UC_HOOK_CODE,record,k,begin=a,end=a+n-1)
        self.activity=False
        def rd(m,op,p,n,v,_):
            if self.activity and not S<=p<S+0x10000:self.reads.append((p,n))
        def wr(m,op,p,n,v,_):
            if self.activity and not S<=p<S+0x10000:self.writes.append((p,n,v))
        self.m.hook_add(UC_HOOK_MEM_READ,rd);self.m.hook_add(UC_HOOK_MEM_WRITE,wr)
    def total(self,i,n,data):
        self.reset();p=D+0x100+(i%16);self.m.mem_write(p-16,data)
        self.reads=[];self.writes=[];self.activity=True
        value=self.invoke(self.sum,p,0x77378120,(n,),1)
        self.activity=False
        count=max(0,n-8);got={a+j for a,w in self.reads for j in range(w)}
        check(got==set(range(p+8,p+8+count)) and not self.writes and not self.services,'score read/write extent')
        check(bytes(self.m.mem_read(p-16,len(data)))==data and value==sum(data[24:24+count])&0xffffffff,'score total')
        return value,self.reads,self.writes
    def allocate_release(self,n,al):
        self.reset();owner=D+0xb000;self.w(owner,self.vt)
        block=bytes(self.m.mem_read(owner-16,64))
        ptr=self.invoke(self.d(self.vt+4),owner,0xeba1aa43,(n,al),2)
        check(ptr==ALLOC and self.live=={ptr:max(1,n)},'PMR allocation')
        self.invoke(self.d(self.vt+8),owner,0x00112233,(ptr,n,al),3)
        check(not self.live and bytes(self.m.mem_read(owner-16,64))==block,'PMR lifetime')
        return self.events.copy(),self.services.copy(),self.error

def run(seed,n,m):
    es=[Support(k)for k in 'RAB'];rr=random_for(seed,'format-support')
    sizes=[-17,-1,0,1,7,8,9,15,16,31,33,0x2538,0x318]
    rows=[];hashes={k:hashlib.sha256()for k in 'RAB'}
    def observe(vals):
        check(vals[0]==vals[1]==vals[2],'service sequence, lock activity, read order or return differs')
        for tag,x in zip('RAB',vals):hashes[tag].update(repr(x).encode())
    for i in range(n):
        size=sizes[i%13] if i<26 else rr.randrange(8,0x2539)
        data=rr.randbytes(max(64,size+64))
        observe([e.total(i,size,data)for e in es])
    for i in range(m):
        size=(i*409+1)%10000 if i<64 else (0 if i==64 else rr.randrange(32000))
        align=1<<(i%6)
        vals=[e.allocate_release(size,align)for e in es]
        observe(vals);rows.append([size,align,vals[0][0],vals[0][1]])
    cov={e.mode:{hex(k):len(v)for k,v in e.cover.items()}for e in es}
    check(cov['R']==cov['A']==cov['B']and min(cov['R'].values())>0,'actual support instruction coverage')
    return dict(summary=dict(roots=3,cases=n+m,invocations=3*(n+2*m),failures=0),score=n,
                pmr=m,coverage=cov,hashes={k:r.hexdigest()for k,r in hashes.items()},differences={},events=rows)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
