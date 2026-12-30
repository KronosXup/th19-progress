"""Role counters, selected-attack forwarding and reproducible local rollback.
The three method addresses are read from the reference tables. A callback
records the receiver and observed counters, and returns a distinct test value."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
EXTRA,BOSS,SELECT=ROOTS=(0x50e820,0x50e7d0,0x50e6e0)
METHODS={EXTRA:(0x4c,5,0x50d8a0),BOSS:(0x50,6,0x50d800),SELECT:(0x50,7,0x50d740)}
TABLES=(0x5a938c,0x5a9504,0x5a9800)
P=DATA+0x800
SIZE=0x1100
METER=P+0x80
ROLES=P+0x320
SIDES=P+0x650
PROFILES=P+0x810
def rd(c,p):return get(c.read(p,4))
def setup(c,source):
    if c.mode!='R':
        for p,flag in ((0x5a9000,UC_PROT_READ),(0x50d000,UC_PROT_READ|UC_PROT_EXEC)):
            c.v.mem_map(p,4096,flag);c.v.mem_write(p,source.read(p,4096))
    for table in TABLES:
        for field,slot,entry in METHODS.values():
            check(table+slot*4 in source.reloc and rd(c,table+slot*4)==entry,'wrong live table')
    def record(v,k,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(P<=p and p+n<=P+SIZE,'unexpected write '+hex(p))
        c.log.append(('write',p,n,x&((1<<(n*8))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,record)
    def reached(v,p,n,slot):
        sp=v.reg_read(SP);receiver=v.reg_read(CX)
        back=rd(c,sp);base=c.addr[c.entry]
        check(base<=back<base+128 and rd(c,rd(c,receiver)+slot*4)==p,'callback transfer')
        side=rd(c,METER+0x1f8);info=rd(c,side+0x2c)
        values=tuple(rd(c,info+d)for d in (0x4c,0x50))
        args=(rd(c,sp+4),)if slot==7 else ()
        c.log.append(('call',slot,receiver,args,values))
        v.reg_write(AX,c.answer);v.reg_write(CX,0x12340001);v.reg_write(DX,0x23450002)
        v.reg_write(SP,sp+4+len(args)*4);v.reg_write(IP,back)
    for _,slot,entry in METHODS.values():
        c.v.hook_add(UC_HOOK_CODE,reached,slot,begin=entry,end=entry);c.addr[entry]=entry
def make(seed,j,a,stable=False):
    r=keyed(seed,'posts|'+hex(a)+'|'+str(j));raw=bytearray(r.randbytes(SIZE))
    side=j&1;actor=ROLES+side*0x120;owner=SIDES+side*60;profile=PROFILES+side*0x150
    table=TABLES[(j//2)%3]
    boundary=(-2147483648,-2147483647,-2,-1,0,1,997,998,999,1000,2147483646,2147483647)
    current=r.randrange(3,900) if stable else boundary[j%len(boundary)] if j%16<12 else signed(r.getrandbits(32))
    for p,x in ((METER+24,actor),(METER+0x1f4,side),(METER+0x1f8,owner),(actor,table),(actor+0xcc,side),
                (owner+0x2c,profile),(profile+METHODS[a][0],current)):
        put(raw,p-P,x)
    return bytes(raw),r.getrandbits(32),r.getrandbits(32)
def expected(buf,a,arg,response):
    b=bytearray(buf);field,slot,_=METHODS[a]
    role=get(b,METER+24-P);side=get(b,METER+0x1f8-P);profile=get(b,side+0x2c-P);p=profile+field
    before=get(b,p-P);advanced=(before+1)&MASK;after=max(0,min(999,signed(advanced)))
    put(b,p-P,after)
    values=tuple(get(b,profile+k-P)for k in (0x4c,0x50))
    return bytes(b),[('write',p,4,advanced),('write',p,4,after),('call',slot,role,(arg,)if a==SELECT else (),values)],response
def invoke(c,a,arg,response):
    c.entry=a;c.log=[];c.answer=response
    value=c.call(a,ecx=METER,args=(arg,)if a==SELECT else (),clobber=arg)
    return c.read(P,SIZE),c.log,value
def packed(item):return item[0]+repr(item[1:]).encode()
def direct(seed,n):
    p,cs=start();obs={};errors={}
    for c in cs.values():setup(c,cs['R'].img)
    for a in ROOTS:
        h=hex(a);row=p['procedures'][h];ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
        paths=Counter();failures=0
        for j in range(n):
            buf,arg,response=make(seed,j,a)
            want=expected(buf,a,arg,response);ref.update(packed(want))
            inc=signed(want[1][0][-1]);paths['low'if inc<0 else 'high'if inc>999 else'interior']+=1
            paths['side_'+str(j&1)]+=1
            if inc==-2147483648:paths['wrap']+=1
            for m,c in cs.items():
                c.write(P,buf);got=invoke(c,a,arg,response);hashes[m].update(packed(got))
                if got!=want:
                    failures+=1
                    e=errors.setdefault(h,{}).setdefault(m,dict(first=j,count=0,offset=mismatch(got[0],want[0]),expected=want[1:],got=got[1:]))
                    e['count']+=1
        blocks={}
        for m,c in cs.items():
            length=row['length'] if m=='R'else c.img.procs[c.addr[a]][0][1]
            blocks[m]=c.seen(a,length,[(0x50d8a0,155),(0x50d800,155),(0x50d740,191)])
        obs[h]=dict(cases=n,failures=failures,paths=paths,expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
                    models=row['details']['models'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=3,cases=3*n,invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())),observations=obs,differences=errors)
def history(seed,n):
    _,cs=start();digests={m:hashlib.sha256()for m in cs};checks=Counter()
    for c in cs.values():setup(c,cs['R'].img)
    for a in ROOTS:
        for j in range(n):
            buf,arg,response=make(seed,j,a,True)
            first=expected(buf,a,arg,response);second=expected(first[0],a,arg+1 & MASK,response^MASK)
            for m,c in cs.items():
                c.write(P,buf);pre=c.read(P,SIZE)
                check(invoke(c,a,arg,response)==first,'first step')
                mid=c.read(P,SIZE);tail=invoke(c,a,(arg+1)&MASK,response^MASK)
                check(tail==second,'direct tail')
                c.write(P,mid);check(invoke(c,a,(arg+1)&MASK,response^MASK)==tail,'midpoint');checks['midpoint']+=1
                c.write(P,pre);wrong=invoke(c,BOSS if a==EXTRA else EXTRA,arg,response)
                check(wrong!=first,'forecast did not diverge')
                without=invoke(c,a,arg,response)
                check(without[0]!=first[0],'omitted state not detected');checks['omitted_counter']+=1
                c.write(P,pre);check(invoke(c,a,arg,response)==first and invoke(c,a,(arg+1)&MASK,response^MASK)==tail,'correction')
                checks['corrected']+=1;digests[m].update(packed(tail))
    hashes={m:v.hexdigest()for m,v in digests.items()}
    check(len(set(hashes.values()))==1,'rollback mismatch')
    return dict(summary=dict(roots=3,cases=3*n,windows=3*n,invocations=sum(c.calls for c in cs.values()),failures=0),
                hashes=hashes,expected=hashes['R'],history=checks,differences={})
if __name__=='__main__':
    mode=sys.argv[3] if len(sys.argv)>3 else 'direct'
    print(json.dumps((direct if mode=='direct'else history)(sys.argv[1],int(sys.argv[2]))))
