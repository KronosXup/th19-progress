"""Successive re-identification of one live object with both an indexed slot and a list sentinel.
The epoch is initialized once per series and never repaired between invocations."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
POOL=DATA+0x4000
EPOCH=POOL+0x8200f7c
OUTPUT=POOL+0x7000
INDEX=9
LIVE=POOL+0x754+INDEX*0x64c
SELECT=0x4cb8b0
def series(c,plan,low,periods):
    check(low in (INDEX,65535),'unregistered input')
    word0=c.addr[0x5d19bc]
    check(not c.img.code(word0),'bad global')
    c.v.mem_write(word0,word(POOL))
    ref=plan['anchors'][hex(SELECT)]
    check(sha(c.read(c.addr[SELECT],ref['width']))==ref['required_digest'],'lookup differs')
    c.write(POOL,bytes(0x7800))
    c.v.mem_write(EPOCH,bytes(4))
    c.write(LIVE+0x4dc,struct.pack('<H',low));c.write(LIVE+0x644,b'\1')
    gr=POOL+0x714
    entry=0x4cbea0 if low==INDEX else 0x4cbd70
    # First insert is part of the stream. All further calls re-identify the object in the same slot.
    count=periods*65535+2
    first=None;prev=None;repeat=[];turns=[];digest=hashlib.sha256();failures=[];lookups=0
    for i in range(count):
        if i==0:
            ret=c.call(entry,gr,args=(OUTPUT,LIVE))
            where=gr+(0 if low==INDEX else 8)
            check(c.read(where,8)==word(LIVE+0x50c)*2 and get(c.read(LIVE+0x50c,4))==LIVE,'insert failed')
        else:ret=c.call(0x4cbfd0,POOL,args=(OUTPUT,LIVE))
        issued=get(c.read(OUTPUT,4));sequence=get(c.read(EPOCH,4))
        generation=i%65535+1
        model=(generation<<16)|low
        if ret!=OUTPUT or issued!=model or get(c.read(LIVE+0x4d8,4))!=issued or sequence!=generation:
            failures.append(dict(index=i,expected=model,observed=issued,sequence=sequence))
            break
        if first is None:first=issued
        elif issued==first:repeat.append(i)
        if sequence in (1,65535):turns.append(dict(index=i,issued=hex(issued),epoch=sequence))
        found=c.call(SELECT,POOL,args=(issued,));old=c.call(SELECT,POOL,args=(first,));lookups+=2
        if found!=LIVE or old!=(LIVE if issued==first else 0):
            failures.append(dict(index=i,found=found,first=old))
            break
        if prev is not None and (i%257==0 or sequence in (1,2,65535)):
            check(c.call(SELECT,POOL,args=(prev,))==0,'prior id not retired');lookups+=1
        digest.update(word(issued)+word(found)+word(old))
        prev=issued
    check(failures or repeat==[65535*(k+1) for k in range(periods)],'epoch length')
    if not failures:
        if low==INDEX:c.write(LIVE+0x644,b'\0')
        else:c.write(where,bytes(8))
        check(c.call(SELECT,POOL,args=(prev,))==0,'inactive object still visible')
        lookups+=1
    return dict(issues=count,lookups=lookups,first=hex(first),repeats=repeat,boundaries=turns,errors=failures,trace=digest.hexdigest())
def run(n):
    plan,cpus=start();rows={};differences={}
    for k,c in cpus.items():
        c.v.mem_map(EPOCH&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        for name,low in [('indexed',INDEX),('list',65535)]:
            record=series(c,plan,low,n)
            group=rows.setdefault(name,{})
            group[k]=record
            if record['errors']or group[k]!=group['R']:differences.setdefault(name+'-'+k,record['errors'])
    return dict(summary=dict(periods=n,traces=6,issues_per_series=65535*n+2,invocations=sum(c.calls for c in cpus.values()),service_models=[],failures=len(differences)),results=rows,differences=differences)
print(json.dumps(run(int(sys.argv[2]))))
