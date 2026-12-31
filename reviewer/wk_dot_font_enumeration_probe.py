"""Bounded independent UTF-16 callback observations. No native GDI host or fonts."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE
H=0x4b3630;FLAG=0x62cdec;NAME=0x5939cc;K=DATA+0x2000;F=K+180;START=F-K+92
WANT=tuple(struct.unpack('<4H','メイリオ'.encode('utf-16le')))
def setup(c,plan):
    check(c.read(c.addr[NAME],10)=='メイリオ'.encode('utf-16le')+bytes(2) and sha(c.read(c.addr[NAME],10))==plan['anchors'][hex(NAME)]['value_sha256'],'actual literal identity')
    f=c.addr[FLAG];page=f&~4095;check(not c.img.code(page) and not c.img.code(page+4095) and f-page<=4092,'flag data')
    c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.writes=[]
    def write(vm,access,p,n,value,_):
        check(p==f and n==4,'unrelated image write')
        c.writes.append((p-f,n,value&MASK))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write,begin=page,end=page+4095)
def fixture(r,name):
    check(len(name)<=63,'valid extended full name')
    blob=bytearray(r.randbytes(640));payload=struct.pack('<'+'H'*(len(name)+1),*name,0)
    blob[START:START+128]=(payload+r.randbytes(128-len(payload)))
    optional=tuple(r.getrandbits(32)for _ in range(3))
    return bytes(blob),optional
def hit(name):
    return tuple(name[:name.index(0)]if 0 in name else name)==WANT
def name_for(r,j):
    examples=[[],list(WANT),list(WANT)+[65],list(WANT)+[0,65],list(WANT[:1]),list(WANT[:2]),list(WANT[:3]),list(WANT[:-1])+[0],list(WANT)+[0]+[r.randrange(65536)for _ in range(58)],list(WANT)+[65]*59,[0xd800]*63,[0xDC00,0xFFFF]]
    if j<len(examples):return examples[j]
    arr=list(WANT);i=j%5
    if j%11==0:return arr+[0,r.getrandbits(16),0xffff]
    if j%7==0:return arr
    if j%7==1:return arr[:i]
    if i==4:arr.append(r.choice([0,1,32,0xD800,0xDC00,0xFFFF]))
    else:arr[i]=r.choice([0,1,32,0xD800,0xDC00,0xFFFF,arr[i]-1,arr[i]+1])
    return arr
def run_case(c,blob,opt,prior,hit0,j):
    c.write(K,blob);c.v.mem_write(c.addr[FLAG],word(prior));c.writes.clear();c.blocks.clear();before=c.calls
    got=c.call(H,args=(F,*opt),pop=4,clobber=j)
    actual=(got,get(c.read(c.addr[FLAG],4)),tuple(c.writes),c.read(K,len(blob)),c.read(c.addr[NAME],10))
    expected=(0 if hit0 else 1,1 if hit0 else prior,((0,4,1),)if hit0 else (),blob,'メイリオ'.encode('utf-16le')+bytes(2))
    a=c.addr[H];blocks={(st-a,min(n,a+86-st))for st,n in c.blocks if a<=st<a+86}
    check(c.calls-before==1 and blocks,'actual callback')
    return actual,expected,blocks
def direct(seed,n,control=False):
    plan,cs=start();r=keyed(seed,'actual font enumeration');paths=Counter();stats={m:Counter()for m in cs};seen={m:set()for m in cs};hashes={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c,plan)
    for j in range(n):
        name=name_for(r,j);yes=hit(name);blob,opt=fixture(r,name);prior=[0,1,0xffffffff,0xacc1418][j%4]
        paths['equal' if yes else'continue']+=1;paths['already_set']+=int(prior!=0);paths['embedded_nul']+=int(0 in name);paths['long']+=int(len(name)>32)
        for m,c in cs.items():
            got,wanted,blocks=run_case(c,blob,opt,prior,yes,j);seen[m].update(blocks);hashes[m].update(repr(got).encode())
            stats[m]['stopped' if got[0]==0 else'continued']+=1;stats[m]['writes']+=len(got[2])
            if m=='R':check(got==wanted,'independent actual callback')
            elif got!=wanted:bad.setdefault(m,dict(first=j,failures=0))['failures']+=1
    b={m:dict(body=86,blocks=sorted(z),covered=len({i for a,n0 in z for i in range(a,a+n0)}))for m,z in seen.items()}
    dig={m:x.hexdigest()for m,x in hashes.items()};calls={m:c.calls for m,c in cs.items()};check(set(calls.values())=={n},'count actual callbacks')
    obs=dict(cases=n,measured_calls=calls,hashes=dig,expected=dig['R'],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],paths=dict(paths),actual_events={m:dict(v)for m,v in stats.items()},failures=len(bad),models=['Actual stdcall callback, independent UTF-16 code unit equality through first NUL, all input and literal bytes, actual only-found global writes, exact caller stack. Host enumeration out of scope.'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(calls.values()),failures=len(bad)),observations={hex(H):obs},differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
