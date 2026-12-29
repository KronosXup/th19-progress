"""Follow both raw input binding tables, including the values overwritten by the reset call."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
INIT,RESET,CLEAR,HANDLER,TABLE=0x413170,0x412fd0,0x465370,0x56c060,0x5c6548
RAW=((0,1,2,3,4,-1,-1,-1,-1),(0,1,2,5,10,-1,-1,-1,-1),(90,88,67,16,27,38,40,37,39),(90,88,67,16,27,71,66,86,78),(40,39,38,37,27,101,98,97,99))
DEFAULT=b''.join(struct.pack('<9h',*x0)for x0 in RAW)

def expected(t):
    b=bytearray(256)
    put(b,0,0x190006);b[4:94]=t;b[94:184]=t
    struct.pack_into('<HH',b,192,600,600)
    b[197:200]=bytes([1,1,8]);b[201:206]=bytes([2,100,80,0,2])
    for offset,num in ((208,256),(212,1<<31),(216,1<<31),(220,1),(240,84),(244,9),(248,9)):put(b,offset,num)
    return bytes(b)

def bind(c):
    c.src=c.addr[TABLE]
    check(c.read(c.src,90)==DEFAULT,'different default table')
    v=c.v;v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK))
    c.callsites=[];c.bad=[];c.reads=[];c.seh=[]
    def record(vm,p,n,h):
        before=sha(c.read(c.obj,256))
        if h==RESET:c.callsites.append((h,vm.reg_read(CX),before))
        elif h==CLEAR:c.callsites.append((h,*struct.unpack('<III',c.read(vm.reg_read(SP)+4,12)),before))
        else:raise ValueError('unexpected unwind')
    for h in (RESET,CLEAR,HANDLER):
        if h in c.addr:
            loc=c.addr[h];v.hook_add(UC_HOOK_CODE,record,h,begin=loc,end=loc)
    def read(vm,k,p,n,val,_):
        check(c.src<=p and p+n<=c.src+90,'table read overrun')
        c.reads.extend(range(p-c.src,p-c.src+n))
    v.hook_add(UC_HOOK_MEM_READ,read,begin=c.src,end=c.src+89)
    def write(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK or c.obj<=p and p+n<=c.obj+256:return
        if not p and n==4:
            c.seh.append('restore'if val&MASK==MASK else 'install'if STACK-65536<=val<STACK else 'bad')
        else:c.bad.append((p,n))
    v.hook_add(UC_HOOK_MEM_WRITE,write)

def call(c,fn,obj,table,j):
    c.obj=obj;c.callsites.clear();c.bad.clear();c.seh.clear();c.reads.clear()
    c.v.mem_write(c.src,table)
    ret=c.call(fn,ecx=obj,clobber=j,limit=10000)
    ok=c.read(c.src,90)==table and not c.bad and c.read(0,4)==word(MASK)
    return c.read(obj-32,320),ret if fn==INIT else None,c.callsites[:],c.seh[:],Counter(c.reads)==Counter({i:2 for i in range(90)}),ok

def want(fn,base,obj,table):
    stage=bytearray(base[32:-32])
    if fn==INIT:stage[4:184]=DEFAULT*2
    d=sha(stage)
    return (base[:32]+expected(table)+base[-32:],obj if fn==INIT else None,[(RESET,obj,d),(CLEAR,obj,0,256,d)],
            ['install','restore']if fn==INIT else [],True,True)
def pack(row):return row[0]+repr(row[1:]).encode()
def direct(seed,count):
    plan,cpus=start()
    for c in cpus.values():bind(c)
    obs={};bad={}
    for fn in (RESET,INIT):
        h=hex(fn)
        if h not in plan['procedures']:continue
        r=keyed(seed,'cfg/'+h);truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        fails=0;paths=Counter()
        for j in range(count):
            obj=DATA+0x300+4*(j%64)
            table=DEFAULT if j%3==0 else r.randbytes(90) if j%3==1 else bytes((i^255 if n==j%90 else i)for n,i in enumerate(DEFAULT))
            paths['original' if table==DEFAULT else 'modified']+=1
            base=r.randbytes(320)
            predicted=want(fn,base,obj,table)
            truth.update(pack(predicted))
            for m,c in cpus.items():
                c.write(obj-32,base);actual=call(c,fn,obj,table,j)
                hashes[m].update(pack(actual))
                if actual!=predicted:
                    fails+=1
                    row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,offset=mismatch(actual[0],predicted[0]),
                         fields=[i for i in range(1,len(actual))if actual[i]!=predicted[i]],events=actual[2],seh=actual[3],read_count=len(c.reads))))
                    row['n']+=1
        blocks={}
        for m,c in cpus.items():
            n=load('retail'if m=='R'else m)['observed'][hex(c.addr[fn])]['n']
            sub=[(CLEAR,346 if m=='R'else c.img.procs[c.addr[CLEAR]][0][1])]
            if fn==INIT:sub.append((RESET,plan['procedures'][hex(RESET)]['length']if m=='R'else c.img.procs[c.addr[RESET]][0][1]))
            blocks[m]=c.seen(fn,n,sub)
        obs[h]=dict(cases=count,failures=fails,paths=paths,models=[],hashes={m:d.hexdigest()for m,d in hashes.items()},
                    expected=truth.hexdigest(),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=bad,summary=dict(roots=len(obs),cases=count*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values())))
def history(seed,count):
    plan,cpus=start();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};hist=Counter()
    for c in cpus.values():bind(c)
    r=keyed(seed,'repeat/inputs')
    for j in range(count):
        obj=DATA+0x400+4*(j%8)
        base=r.randbytes(320);t1=r.randbytes(90);t2=r.randbytes(90)
        one=want(INIT,base,obj,t1);two=want(RESET,one[0],obj,t2)
        truth.update(pack(one)+pack(two))
        for m,c in cpus.items():
            c.write(obj-32,base)
            got=call(c,INIT,obj,t1,j)
            snap=c.read(obj-32,320)
            check(got==one and snap==one[0],'bad initialization')
            correct=call(c,RESET,obj,t2,j)
            check(correct==two,'bad subsequent reset')
            c.write(obj-32,snap);predicted=call(c,RESET,obj,DEFAULT,j)
            check(predicted[0]!=correct[0],'inert negative')
            stale=call(c,RESET,obj,t2,j)
            check(stale[0]==correct[0] and stale[2]!=correct[2],'missed different input before reset')
            hist['omitted_config']+=1
            c.write(obj-32,snap)
            fixed=call(c,RESET,obj,t2,j)
            check(fixed==correct,'reset replay drift')
            hist['corrected']+=1
            hashes[m].update(pack(got)+pack(fixed))
    return dict(summary=dict(roots=2,cases=count,windows=count,invocations=sum(c.calls for c in cpus.values()),failures=0),
          differences={},history=hist,expected=truth.hexdigest(),hashes={m:h.hexdigest()for m,h in hashes.items()},additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[-1]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
