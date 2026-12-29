"""Read all eleven physical table slots after the nondeleting exit.
Call each observed pointer, including the attached-sprite release. No ordinal grants credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from perks_probe import *
ANM=0x5d19bc;SIDES=0x5d1a60
OWN=DATA+0x400
POOL=DATA+0x2800
LINK=POOL+0x1500
OBJ=POOL+0x754
CHILD=OBJ+0x64c
GROUP=POOL-OWN+0x1600
def set_up(c,plan):
    bindings(c,plan);c.strays=[]
    c.v.mem_write(c.addr[ANM],word(POOL))
    def write(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if OWN<=p and p+n<=OWN+GROUP:return
        c.strays.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def verify(seed,n):
    plan,cpus=start();r=keyed(seed,'all-clock-slots');ref=hashlib.sha256()
    hs={m:hashlib.sha256()for m in cpus};counts=Counter()
    for c in cpus.values():set_up(c,plan)
    for j in range(n):
        b=bytearray(r.randbytes(GROUP));side=j&1
        for off in [0x714,0x71c,0x734,0x73c]:put(b,POOL-OWN+off,0)
        handle=0x76540000;given=[0,handle,handle^65536,handle,0x69ffff][j%5]
        put(b,0x60,given);put(b,OBJ-OWN+0x4d8,handle);b[OBJ-OWN+0x644]=1
        put(b,OBJ-OWN+0x540,LINK);put(b,LINK-OWN,CHILD);put(b,LINK-OWN+4,0);put(b,CHILD-OWN+0x540,0)
        for c in cpus.values():c.write(OWN,b)
        for i in (0,10,1,2,3,4,5,6,7,8,9):
            args=(0,)if i==0 else (side,)if i==1 else (1,2)if i==7 else(1,2,3,4)if i==8 else ()
            if i==0:put(b,0,TABLE)
            if i==10:
                put(b,0x60,0)
                if given==handle:
                    for p in [OBJ,CHILD]:put(b,p-OWN+0x578,1)
                    counts['descendant']+=1
                else:counts['missing']+=1
            if i==1:
                if not get(b,20)&1:put(b,16,0);put(b,20,get(b,20)|1)
                put(b,4,-1);put(b,8,0);put(b,12,0)
                put(b,0x60,0);put(b,0x64,side);put(b,0x68,SIDES+60*side)
            expected=OWN if i==0 else 0
            ref.update(b+word(expected))
            for m,c in cpus.items():
                if i:
                    table=get(c.read(OWN,4));check(table==c.addr[TABLE],'wrong table')
                    p=get(c.read(table+4*i,4));key=SLOTS[i]
                    check(p==c.addr[key],'unexpected live dispatch')
                else:key=KEYS[0]
                value=c.call(key,OWN,args=args,clobber=j)
                if i==9:value&=255
                out=bytearray(c.read(OWN,GROUP))
                check(get(out)==c.addr[TABLE],'owner dispatch corrupt');put(out,0,TABLE)
                if i not in (0,10):
                    check(get(out,0x68)==c.addr[SIDES]+60*side,'different side');put(out,0x68,SIDES+60*side)
                check(out==b and value==expected and not c.strays,'slot '+str((j,i,m,mismatch(out,b),value,c.strays[:2])))
                hs[m].update(out+word(value));c.blocks.clear()
            counts['slot_'+str(i)]+=1
    result={k:v.hexdigest()for k,v in hs.items()}
    check(set(result.values())=={ref.hexdigest()},'ordered method behavior changed')
    return dict(summary=dict(roots=len(set(SLOTS)),cases=n,slots=len(SLOTS),invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
        calls=counts,hashes=result,expected=ref.hexdigest(),differences={})
if __name__=='__main__':print(json.dumps(verify(sys.argv[1],int(sys.argv[2]))))
