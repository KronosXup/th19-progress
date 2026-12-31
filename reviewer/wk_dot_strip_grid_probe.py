"""Actual callback and actual grid worker, one native root per counted case."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
CALL,GRID=0x506920,0x505940
ITEM=DATA+0x100;GR=DATA+0x1000;TABLE=DATA+0x2000;SRC=DATA+0x3000;OB=DATA+0x5000;DEST=DATA+0x9000
SIZE=0x10000
ROWS=(-5,-1,0,1,2,3,4,6,7);COLS=(-4,-1,0,1,2,4,9,14)
SIZES={CALL:21,GRID:149}
def fixture(seed,j,live=False):
    r=keyed(seed,'grid/'+str(j));nr=(2,3,4,6,7)[j%5]if live else ROWS[j%len(ROWS)];nc=(1,2,4,9,14)[(j//5)%5]if live else COLS[(j//len(ROWS))%len(COLS)]
    buf=bytearray(r.randbytes(SIZE));src=SRC+(j%4)*3
    source=src if nr>1 and nc>0 or j%2==0 else 0x26000000
    for a,v in ((ITEM+0x620,GR),(GR,nr),(GR+4,nc),(GR+16,TABLE),(GR+20,source)):put(buf,a-DATA,v)
    ids=list(range(7));r.shuffle(ids);targets=[]
    for i in range(max(nr-1,0)):
        obj=OB+i*0x800;dst=DEST+ids[i]*0x800+0x20+j%4
        put(buf,TABLE-DATA+4*i,obj);put(buf,obj-DATA+0x570,dst);targets.append(dst)
    want=bytearray(buf);allowed=[]
    if nr>1 and nc>0:
        for i,dst in enumerate(targets):
            for j0 in range(nc):
                for lower in (0,1):
                    read=src-DATA+(j0+(i+lower)*nc)*28;off=dst-DATA+(j0*2+lower)*28
                    want[off:off+28]=buf[read:read+28]
            allowed.append((dst,dst+56*nc))
    return bytes(buf),bytes(want),allowed,src,nr,nc
def set_up(c):
    c.writes=[];c.allowed=[];c.callsites=Counter();v=c.v
    def on_write(v,typ,addr,n,value,user):
        if STACK-65536<=addr and addr+n<=STACK:return
        c.writes.append((addr,n,any(a<=addr and addr+n<=b for a,b in c.allowed)))
    v.hook_add(UC_HOOK_MEM_WRITE,on_write)
    for h in SIZES:
        a=c.addr[h]
        def entry(v,pc,n,unused,h=h):c.callsites[h]+=1
        v.hook_add(UC_HOOK_CODE,entry,begin=a,end=a)
    if c.mode=='R':check(get(c.read(0x596480,4))==CALL,'original draw table slot4')
def call(c,a,buf,allowed,j,control=False):
    c.write(DATA,buf);c.allowed=allowed;c.writes.clear();c.callsites.clear();c.blocks.clear()
    ret=c.call(a,ecx=GR if a==GRID else 0,args=(ITEM,)if a==CALL else (),pop=0,clobber=j,limit=40000)
    check(c.callsites[GRID]==1 and c.callsites[CALL]==int(a==CALL),'actual child invocation')
    check(all(good for _,_,good in c.writes),'escaped write')
    data=c.read(DATA,SIZE)
    blocks={} if control else c.seen(a,SIZES[a],allow=((GRID,149),)if a==CALL else ())
    return data,(ret if a==CALL else 0),blocks
def direct(seed,n,control=False):
    plan,cs=start();obs={};bad={}
    for c in cs.values():set_up(c)
    for h in (GRID,CALL):
        path=Counter();cov={m:set()for m in cs};hashes={m:hashlib.sha256()for m in cs};calls={m:c.calls for m,c in cs.items()};nested=Counter()
        for j in range(n):
            buf,want,allowed,src,nr,nc=fixture(seed,j);path['live'if allowed else 'empty']+=1;path['written']+=sum(b-a for a,b in allowed)
            row={}
            for m,c in cs.items():
                data,ret,blocks=call(c,h,buf,allowed,j,control)
                row[m]=(data,ret);hashes[m].update(data+word(ret));nested[m]+=c.callsites[GRID]
                if not control:cov[m].update(tuple(x)for x in blocks['blocks'])
                if data!=want or ret!=0:
                    z=bad.setdefault(hex(h),{}).setdefault(m,dict(first=j,failures=0));z['failures']+=1
                if m=='R':check(data==want and ret==0,'golden original')
            for m in 'AB':
                if row[m]!=row['R']:check(m in bad.get(hex(h),{}),'reference mismatch outside oracle')
        measures={m:v.hexdigest()for m,v in hashes.items()};ncall={m:c.calls-calls[m]for m,c in cs.items()}
        check(set(ncall.values())=={n}and set(nested.values())=={n},'native observation count')
        blocks={m:dict(body=SIZES[h],covered=len({i for a,b in v for i in range(a,a+b)}),blocks=sorted(v))for m,v in cov.items()}
        obs[hex(h)]=dict(cases=n,measured_calls=ncall,actual_grid_calls=dict(nested),hashes=measures,expected=measures['R'],paths=dict(path),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=len(bad.get(hex(h),{})),models=['Actual 28-byte native grid, pointer table and independently shuffled output row strips; arbitrary raw vertex bytes; no GPU output'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(sum(z['measured_calls'].values())for z in obs.values()),failures=len(bad)),observations=obs,differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
