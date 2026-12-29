"""Independent comparisons of complete numeric VM states, scripts, timers, call order and lock traces.
The three CPUs share inputs, never intermediate results. Watchpoint callbacks do not change game execution.
The operating-system boundary of the R image is supplied by credit_probe.cpu_setup, unchanged."""
import sys
sys.path[:0]=['/judge','/libpy']
from credit_probe import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import defaultdict
VM=0x4bd660
SPEED=0x5c6418
SLOTS=0x596da0
PAUSE=0x5d1a54
PAUSE_CONTEXT=DATA+0x9300
PROGRAM=DATA+0x11000
LISTING=DATA+0x10000
RNG3=RNG1 # historical name from the recovered animation source, identified by address
WIDTH=0x634
NO_TWEEN=(0xe0,0x138,0x168,0x234,0x278,0x2bc,0x1c0,0x1f0,0x314,0x344,0x374,0x3a4)
CLOCKS=(0x402650,0x4047c0,0x404810,0x4d5d30,0x4d5d50,0x4d6970)
OPS=tuple(range(100,111))+tuple(range(112,121))+(122,123)
BRANCHES=tuple(range(202,214))
ALL_SUPPORTED=tuple(range(-1,8))+OPS+(200,201)+BRANCHES

class Script:
    def __init__(self):
        self.data=bytearray();self.labels={};self.fixups=[];self.commands={}
    def label(self,name):
        check(name not in self.labels,'duplicate label');self.labels[name]=len(self.data)
    def emit(self,op,when=0,mask=0,*args):
        self.commands[len(self.data)]=op
        self.data+=struct.pack('<hHhH',op,8+4*len(args),when,mask)
        for arg in args:
            if type(arg)is str:
                self.fixups.append((len(self.data),arg));arg=0
            self.data+=word(fbits(arg) if type(arg)is float else arg)
    def finish(self):
        self.emit(-1)
        for off,label in self.fixups:put(self.data,off,self.labels[label])
        return bytes(self.data)

def clause(s,r,op,t):
    f=op&1
    dst=float(10004+r.randrange(4))if f else 10000+r.randrange(3)
    # Immediate denominators and finite arguments keep executed C++ divisions defined.
    mask=1
    values=[]
    for i in range(1,3 if 112<=op<=120 else 2):
        denominator=op in (108,109,110,118,119,120)and (i==2 or op<112)
        if denominator:v=r.choice([2.,-5.,.25,3.])if f else r.choice([2,-5,3])
        elif r.randrange(4):
            mask|=1<<i
            v=r.choice([10011.,10012.,10010.,10030.,10031.,10032.,10026.,10022.,10020.,10014.,10027.,10029.,10005.,10034.,10002.])if f else r.choice([10000,10001,10008,10009,10022,10029])
        else:v=r.uniform(-4,4)if f else r.randint(-150,150)
        values.append(v)
    s.emit(op,t,mask,dst,*values)

def program(seed,j):
    r=keyed(seed,'code/'+str(j));s=Script();kind=j%12
    if kind==0:
        # Numeric path with every declared arithmetic opcode and mixed stream calls.
        for k,op in enumerate(OPS):
            clause(s,r,op,k//3)
        s.emit(3,8)
    elif kind==1:
        # Counter-controlled loop, including a time-relative wait.
        s.emit(100,0,1,10003,3+r.randrange(4));s.label('again')
        s.emit(123,0,3,10004.,10031.)
        s.emit(122,0,3,10000,10022)
        s.emit(6,0,0,1)
        s.emit(201,0,1,10003,'again',0)
        s.emit(2)
    elif kind==2:
        for k,op in enumerate(BRANCHES):
            v=r.choice([-1,0,1])
            a,b,mask=((float(v),0.,0) if op&1 else (v,0,0))
            if j//12%3==1:
                a,b,mask=(10031.,10011.,3)if op&1 else(10022,10022,3)
            s.emit(op,0,mask,a,b,'taken'+str(k),0)
            s.emit(102,0,1,10000,1<<k)
            s.label('taken'+str(k))
        s.emit(1)
    elif kind in (3,4,5,6):
        s.emit(122,0,1,10000,257)
        s.emit(101,0,3,10004.,10030.)
        s.emit(4 if kind==5 else 3,0)
        if kind!=6:
            s.emit(5,12,0,7)
            s.emit(123,12,3,10005.,10031.)
            s.emit(102,12,1,10001,9)
            s.emit(7,13)
        if kind==4:
            for t in (18,24):
                s.emit(5,t,0,-1)
                s.emit(123,t,3,10007.,10012.)
                s.emit(100,t,1,10008,t)
                s.emit(7,t+1)
    elif kind==7:
        s.emit(0);s.emit(100,0,1,10008,2)
        s.emit(6,0,1,10008)
        s.emit(200,0,0,'after',7)
        s.emit(1);s.label('after')
        s.emit(5,7,0,2)
        s.emit(122,7,1,10009,0);s.emit(101,8,3,10004.,10026.)
    elif kind==8:
        # Unmasked numeric destinations point at the instruction buffer itself.
        s.emit(100,0,0,15,10)
        s.emit(103,0,2,1.25,10031.)
        s.emit(201,0,0,2,'fall',0)
        s.emit(1);s.label('fall')
        s.emit(4)
    elif kind==9:
        for t in range(15):
            s.emit(101,t,3,10006.,10011.)
            s.emit(101,t,3,10007.,10031.)
            s.emit(122,t,3,10002,10022)
        s.emit(1,15)
    elif kind==10:
        s.emit(100,0,3,10001,10022)
        s.emit(101,0,3,10006.,10026.)
        s.emit(3,3)
    else:
        for k in range(r.randint(12,45)):
            clause(s,r,r.choice(OPS),k//4)
        s.emit(r.choice([-1,1,2,3,4]),12)
    return s,s.finish()
def initialize(seed,j,cpus):
    r=keyed(seed,'init/'+str(j));s,code=program(seed,j)
    data=bytearray(r.randbytes(3*WIDTH));v=j%12
    for i in range(3):
        p=i*WIDTH
        put(data,p+0x564,BASE+p+WIDTH if i<2 and (i==0 or j%5) else 0)
        put(data,p+0x4bc,r.choice([0,0,0,0x100,16]))
        put(data,p+0x56c,fbits(r.choice([-.25,0,0,.25,.5,.75,1.,1.25]) if j%3 else 0.))
        for k in VALS.values():put(data,p+k,fbits(r.uniform(-5.,5.)))
        for k in INTS.values():put(data,p+k,r.randrange(1,4095))
        put(data,p+0x49c,r.choice([0,3,255,65535]))
    for a in NO_TWEEN+(0x454,0x5f4,0x5f8):put(data,a,0)
    data[0x4c4]=data[0x4c5]=data[0x4b7]=0;data[0x4b4]=1;data[0x4c0]=int(v==10)
    for p in (0,0x4e0,0x4f4):
        put(data,p,-1);put(data,p+4,0);put(data,p+8,0)
        put(data,p+12,r.choice([0,1,7,0xffffffff]))
    bank_index=r.randrange(16);script_index=r.randrange(16)
    put(data,0x1c,bank_index);put(data,0x28,script_index);put(data,0x2c,0)
    if v==10:
        if j//12%4==1:put(data,0x2c,-1)
        if j//12%4==2:put(data,0x4bc,get(data,0x4bc)|0x200000)
    view=struct.pack('<18f',*[r.uniform(-12.,12.)for _ in range(18)])
    rng=[struct.pack('<6I',r.getrandbits(32),r.randrange(1,2147483647),0,0,0xffff00,0) for _ in range(2)]
    bank=bytearray(r.randbytes(0x228));put(bank,0x224,LISTING)
    pointers=word(0)*script_index+word(PROGRAM)+word(0)*(15-script_index)
    for c in cpus.values():
        c.write(BASE,data);c.write(PROGRAM,code);c.write(BANK,bank);c.write(LISTING,pointers)
        c.v.mem_write(TABLE,bytes(1024));c.v.mem_write(TABLE+4*bank_index,word(BANK))
        for a,b in zip((RNG3,RNG4,VIEW,PAUSE),[*rng,view,word(PAUSE_CONTEXT)]):c.v.mem_write(c.addr[a],b)
        c.parts=[(BASE,len(data)),(PROGRAM,len(code)),(c.addr[RNG3],24),(c.addr[RNG4],24),(c.addr[LOCK],48),(c.addr[SPEED],4),(PAUSE_CONTEXT+0x140,4)]
        c.active=s;c.markers=[];c.allowed=c.parts[:-1];c.traps=[]
        check(c.read(c.addr[LOCK],48)==LOCK_INIT and not c.held,'unclean start')
    return s,code
def initialize_engines(use_hooks=True):
    plan,cpus=start()
    def on_write(v,access,addr,size,value,c):
        if STACK-65536<=addr and addr+size<=STACK:return
        if not any(p<=addr and addr+size<=p+s for p,s in c.allowed):c.traps.append((hex(addr),size))
    def on_command(v,pc,size,c):
        offset=v.reg_read(x.UC_X86_REG_EDI)-PROGRAM
        check(offset in c.active.commands,'invalid instruction boundary '+hex(offset))
        c.markers.append((offset,c.active.commands[offset]))
    def on_tick(v,pc,size,info):
        c,addr=info
        c.clocks.append((hex(addr),v.reg_read(CX)-BASE,get(c.read(c.addr[SPEED],4))))
    for m,c in cpus.items():
        cpu_setup(c,plan)
        check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'incorrect speed slot')
        for a in (SPEED,PAUSE):
            c.v.mem_protect(c.addr[a]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.clocks=[]
        if use_hooks:
            c.v.hook_add(UC_HOOK_MEM_WRITE,on_write,c)
            for a in CLOCKS:
                p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,on_tick,(c,a),begin=p,end=p)
            if m=='R':c.v.hook_add(UC_HOOK_CODE,on_command,c,begin=0x4bd7f7,end=0x4bd7f7)
        c.v.hook_del(c.hook)
    return plan,cpus
def snapshot(c):
    return tuple(c.read(a,n)for a,n in c.parts)
def restore(c,s,skip=None):
    check(len(c.parts)==len(s),'wrong snapshot')
    for i,((p,n),buf)in enumerate(zip(c.parts,s)):
        check(n==len(buf),'incomplete input')
        if i!=skip:c.v.mem_write(p,buf)
def input_frame(seed,j,t):
    r=keyed(seed,'frame/'+str(j)+'/'+str(t))
    kind=j%12
    speed=r.choice([0.,.25,.75,.99,1.,1.01,1.5,1.75,2.])
    pause=2 if (kind==10 and t%4==1) else 0
    event=0
    if (kind in (3,4,5) and t==2) or (kind==6 and t in (2,7,12)):
        event=[7,10,7,1][kind-3]
    return fbits(speed),pause,event
def call_frame(c,inp,t):
    speed,pause,event=inp
    c.ops.clear();c.markers.clear();c.clocks.clear()
    c.v.mem_write(c.addr[SPEED],word(speed));c.write(PAUSE_CONTEXT+0x140,word(pause))
    if event:c.write(BASE+0x454,word(event))
    result=c.call(VM,BASE,limit=120000,clobber=t)
    state=snapshot(c)
    check(not c.traps,'escaped writes '+str(c.traps[:4]))
    check(state[4]==LOCK_INIT and not c.held,'unreleased mutex')
    check(state[5]==word(speed) and state[6]==word(pause),'persistent global mutation')
    # Independently reconstruct both streams from their *observed* call sequence.
    # The reference and compiled images must agree separately on that sequence.
    return result,tuple(c.ops),tuple(c.clocks),state
def count_draws(trace,before,after):
    indices=[get(x,4)for x in before[2:4]];hits=[0,0]
    check(len(trace)%3==0,'short random call')
    for i in range(0,len(trace),3):
        op=trace[i]
        check(op[0]=='next'and trace[i+1:i+3]==(('enter',),('leave',)),'wrong locking sequence')
        ix={1:0,4:1}[op[1]]
        check(indices[ix]==op[2],'incorrect RNG seed in call')
        indices[ix]=indices[ix]*48271%2147483647;hits[ix]+=1
    for i in (0,1):
        record=bytearray(before[i+2])
        if hits[i]:
            put(record,4,indices[i]);put(record,20,indices[i])
        check(record==after[i+2],'stream step or overwritten field')
    return hits
def why(reference,other):
    a,b=reference,other
    for k in range(3):
        if a[k]!=b[k]:return dict(component=('return','stream trace','clock trace')[k],expected=repr(a[k])[:420],actual=repr(b[k])[:420])
    for i,(x,y)in enumerate(zip(a[3],b[3])):
        if x!=y:
            pos=mismatch(x,y);return dict(component=('objects','program','RNG3','RNG4','lock','speed','pause')[i],offset=hex(pos),reference=x[pos:pos+16].hex(),candidate=y[pos:pos+16].hex())
def digest(case):
    return hashlib.sha256(repr(case[:3]).encode()+b''.join(case[3])).digest()
def test(seed,count,frames,first=0):
    plan,cpus=initialize_engines()
    stats=Counter();modes=Counter();ops=Counter();time_calls=Counter();fail=Counter()
    cases={};details={};hashes={m:hashlib.sha256()for m in cpus}
    for j in range(first,first+count):
        s,code=initialize(seed,j,cpus)
        last={m:snapshot(c) for m,c in cpus.items()}
        check(len(set(last.values()))==1,'unshared start')
        for t in range(frames):
            f=input_frame(seed,j,t);all_now={}
            for m,c in cpus.items():
                try:x=call_frame(c,f,t)
                except Exception as e:raise ValueError(f'program {j} frame {t} {m} pc={get(last[m][0],44):x} recent={cpus["R"].markers[-4:]} '+str(e))from e
                all_now[m]=x;hashes[m].update(digest(x))
                d3,d4=count_draws(x[1],last[m],x[3])
                if m=='R':
                    stats['rng3']+=d3;stats['rng4']+=d4
                    ops.update(str(op)for offset,op in c.markers)
                    time_calls.update(k for k,_,_ in c.clocks)
                    stats['events']+=bool(f[2]);stats['finished']+=x[0]!=0
                    stats['waiting']+=not c.markers and bool(c.clocks)
                    stats['script_writes']+=x[3][1]!=last[m][1]
                    stats['numeric_frames']+=any(op in OPS for _,op in c.markers)
                last[m]=x[3]
            modes[str(j%12)]+=1
            for m in 'AB':
                if all_now[m]!=all_now['R']:
                    fail[m]+=1
                    if str(j%12)not in details:details[str(j%12)]=dict(case=j,frame=t,input=f,mode=m,error=why(all_now['R'],all_now[m]),markers=cpus['R'].markers[-12:],program=code.hex())
        if j-first<12:cases[str(j%12)]=dict(index=j,code=code.hex(),sha=sha(code))
    return dict(summary=dict(programs=count,frames=frames*count,invocations=sum(c.calls for c in cpus.values()),failures=sum(fail.values()),by_mode=fail,opcodes=len(ops),**stats),
        scope='Initialized numeric/control scripts. Cannot count the parent interpreter. No active rendering callbacks or interpolators. The original uses three OS services, the other sides use a single-thread lock.',
        hashes={m:h.hexdigest()for m,h in hashes.items()},seen=ops,not_exercised=sorted(set(ALL_SUPPORTED)-set(map(int,ops))),timers=time_calls,per_category=modes,samples=cases,differences=details,original_os=cpus['R'].os)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*map(int,sys.argv[2:]))))
