"""Call the verified EX slot from 50DF40 and replay each CPU's own state across three frames.
Keep a wrong preview, a stale EX stream a stale region serial and stale projectile states separately."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_yachie_wave_probe import *
PARENT=0x50df40
BACK=PARENT+0x22
SELECT=POOL+0x710
class Live(Raw):
    def bind(self,plan,retail):
        attach(self,retail,plan);self.entries=Counter()
        def stop(v,p,n,_):
            if self.boundary==p:v.emu_stop()
        for pc in (TARGET,BACK):self.v.hook_add(UC_HOOK_CODE,stop,None,begin=pc,end=pc)
        def count(v,p,n,target):self.entries[hex(target)]+=1
        for target in (TARGET,ERASE,HIT,SHOT_END,CONTACT,CONTACT_FN,MAKE,FIND,CHILD,GENERATE,TWEEN):
            pc=target if target in (GENERATE,ERASE,HIT,SHOT_END,CONTACT_FN)else self.addr[target]
            self.v.hook_add(UC_HOOK_CODE,count,target,begin=pc,end=pc)
    def call(self,a,ecx=0,clobber=0,limit=800000):
        who=children.meter(self.side);v=self.v
        check(a==TARGET and ecx==OBJ and rd(self,who+24)==OBJ and rd(self,OBJ)==TABLE,'role binding')
        self.calls+=1
        sp=STACK-256-4*(self.calls%27)
        v.mem_write(sp-512,bytes([0x31+self.calls%119])*512+word(STOP)+word(0x44556677))
        for i,q in enumerate(SAVED):v.reg_write(q,0x84ce155b^(self.calls*7919+i)&MASK)
        for q,val in ((AX,0xeebb0000|(clobber&65535)),(CX,who),(DX,0),(SP,sp),(x.UC_X86_REG_EFLAGS,2),
                      (x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_FPCW,0x037f),(x.UC_X86_REG_FPSW,0),
                      (x.UC_X86_REG_FPTAG,0xffff)):
            v.reg_write(q,val)
        self.boundary=TARGET
        v.emu_start(PARENT,STOP,count=20)
        check(v.reg_read(IP)==TARGET and v.reg_read(SP)==sp-20 and rd(self,sp-20)==BACK,'wrong virtual transfer')
        check(v.reg_read(CX)==OBJ and v.reg_read(AX)==TABLE and rd(self,SELECT)==self.side,'receiver')
        check(self.writes==[(SELECT,4,self.side)],'parent writes')
        saved=[v.reg_read(q)for q in SAVED]
        self.boundary=BACK
        v.emu_start(self.addr[TARGET],STOP,count=limit)
        check(v.reg_read(IP)==BACK and v.reg_read(SP)==sp-16 and rd(self,sp)==STOP and
              rd(self,sp+4)==0x44556677 and saved==[v.reg_read(q)for q in SAVED],'caller stack or nonvolatile register changed')
        return v.reg_read(AX)
def frame(c,state,gl,d,credit):
    b=list(state);slot=children.meter(d['side'])-STAGE+28
    b[26]=paint(b[26],slot,get(b[26],slot)+credit)
    out,w=step(c,tuple(b),gl,d)
    b[0]=paint(b[0],0x710,d['side'])
    validate(tuple(b),d,out,Counter())
    if c.mode=='R':stored=service_writes(w,c.os)[0]
    else:check(not c.os,'trial OS service');stored=w
    digest=trace_hash(out)+hashlib.sha256(repr(stored).encode()).digest()
    return out,digest
def run_window(c,b,g,d):
    one,s1=frame(c,b,g,d,120)
    two,s2=frame(c,one[0],g,d,230)
    three,s3=frame(c,two[0],g,d,130)
    repeated,t2=frame(c,one[0],g,d,230)
    check(repeated==two and s2==t2 and frame(c,repeated[0],g,d,130)==(three,s3),'middle restoration')
    wrong,prediction=frame(c,b,g,d,0)
    requests=lambda v:[e for e in v[1]if e[0]=='submit']
    lookups=lambda v:[e for e in v[1]if e[0]=='find']
    check(not requests(wrong) and requests(one) and prediction!=s1,'charge prediction undetected')
    stale=list(b);stale[4]=three[0][4]
    bad,miss_rng=frame(c,tuple(stale),g,d,120)
    check(requests(bad)!=requests(one) and miss_rng!=s1,'stale random stream undetected')
    stale=list(b);slot=20+d['side']
    stale[slot]=paint(stale[slot],0,get(three[0][slot]))
    bad,miss_serial=frame(c,tuple(stale),g,d,120)
    check(lookups(one) and lookups(bad)!=lookups(one)and miss_serial!=s1,'incorrect serial did not reach lookup')
    # Keep a projectile from a later frame in an otherwise fresh world.
    stale=list(b);stale[24]=three[0][24]
    bad,miss_field=frame(c,tuple(stale),g,d,120)
    cancels=lambda v:[e for e in v[1]if e[0]=='cancel']
    check(cancels(one) and cancels(one)!=cancels(bad) and miss_field!=s1,'undetected shot state')
    out,restored=frame(c,b,g,d,120);check(restored==s1 and out==one,'first restoration')
    out,restored=frame(c,out[0],g,d,230);check(restored==s2 and out==two,'second restoration')
    check(frame(c,out[0],g,d,130)==(three,s3),'final restoration')
    return b''.join((s1,s2,s3,prediction,miss_rng,miss_serial,miss_field))
def history(seed,n):
    plan=load('plan')
    check(ORIGINAL==sha(Path('/reference/original.exe').read_bytes())==plan['reference'],'retail pin')
    cs={m:Live(m,plan)for m in 'RAB'}
    for c in cs.values():c.bind(plan,cs['R'].img)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        b,g,d=setup_case(seed,j,True)
        v=list(b);v[26]=paint(v[26],children.meter(d['side'])-STAGE+0x1f4,d['side']);b=tuple(v)
        for m,c in cs.items():
            try:record=run_window(c,b,g,d)
            except Exception as e:raise ValueError(f'{m}/{j} {e}')from e
            if m=='R':retail=record
            check(retail==record,'replay mismatch');hashes[m].update(record)
    counts={m:dict(c.entries)for m,c in cs.items()}
    check(counts['R']==counts['A']==counts['B'] and counts['R'][hex(TARGET)]==12*n,'dispatch count')
    check(all(counts['R'][hex(h)]==12*n for h in (ERASE,CONTACT,MAKE,FIND,CHILD,TWEEN)),'real downstream calls')
    return dict(summary=dict(cases=n,windows=n,roots=1,invocations=sum(c.calls for c in cs.values()),failures=0),
        hashes={m:t.hexdigest()for m,t in hashes.items()},visits=counts,outer=hex(PARENT),return_pc=hex(BACK),
        controls=dict(stale_stream=n,stale_serial=n,wrong_prediction=n,stale_projectiles=n),differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
