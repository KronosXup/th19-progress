"""Native 41-record ability database name and numeric lookup, no external functions."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOTS={0x4de7c0:97,0x4de830:40};TABLE=0x5c5640;ARG=DATA+0x2000;ALT=DATA+0x3000
def init(c):
    c.table=c.addr[TABLE];c.initial=c.read(c.table,41*32);c.keys=[]
    for j in range(41):
        p=c.table+j*32;n=get(c.read(p,4));check((p in c.img.reloc)==bool(n),'actual true table name relocation')
        c.keys.append((c.read(n,64).split(b'\0')[0]if n else None,c.read(p+4,28)))
    check(c.keys[-1]==(None,bytes(28))and c.addr[0x5c5b64]==c.table+41*32+4,'true zero sentinel and one-past comparison address')
    for a in range(c.table&~4095,(c.table+41*32+4095)&~4095,4096):check(not c.img.code(a)and not c.img.code(a+4095),'actual table data only');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.cover={h:set()for h in ROOTS};c.writes=[]
    def seen(v,a,n,h):c.cover[h].update(range(a-c.addr[h],a-c.addr[h]+n))
    for h,n in ROOTS.items():c.v.hook_add(UC_HOOK_CODE,seen,h,begin=c.addr[h],end=c.addr[h]+(n if c.mode=='R'else c.img.procs[c.addr[h]][0][1])-1)
    def wrote(v,_,a,n,val,d):
        if c.table<=a<c.table+41*32 or DATA<=a<DATA+LIMIT:c.writes.append((a,n,val))
    c.v.hook_add(UC_HOOK_MEM_WRITE,wrote)
def events(seed,n,key,root,mutated):
    rng=keyed(seed,'ability-lookup/'+str(root)+('/mutable'if mutated else'/fixed'))
    for j in range(n):
        state=0
        if root==0x4de7c0:
            ix=j%40;k=key[ix][0];kind=(j//40)%7
            arg=(k,k[:-1],k+b'!',k.lower(),k+b'\x81\x40',bytes(rng.randrange(1,256)for _ in range(rng.randrange(0,32))),b'')[kind]
            if mutated:
                state=1;idx=(j%39);arg=b'ROLE-CHANGED-'+str(j).encode()if j%2==0 else key[idx][0]
        else:
            kind=j%8;arg=(j%41,-j,100+j,0,40,0x7fffffff,-0x80000000,rng.randrange(-200,300))[kind]
            if mutated:
                state=2;idx=j%40;arg=j+1000 if j%3==0 else 0 if j%3==1 else idx+100
        yield state,arg
def run(seed,n,mutated=False,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    ref=cs['R'].keys;check(all(c.keys==ref for c in cs.values()),'all actual 41 normalized table records')
    out={};differences={}
    for h,n0 in ROOTS.items():
        dig={m:hashlib.sha256()for m in cs};bad={};paths=Counter()
        for j,(state,arg)in enumerate(events(seed,n,ref,h,mutated)):
            paths[str(state)]+=1
            wantrow=None
            for m,c in cs.items():
                c.v.mem_write(c.table,c.initial);names=[t[0]for t in ref];ids=[get(t[1])for t in ref]
                if state==1:
                    idx=j%39;name=b'ROLE-CHANGED-'+str(j).encode();c.write(ALT,name+b'\0'+bytes(64));c.v.mem_write(c.table+idx*32,word(ALT));names[idx]=name
                if state==2:
                    idx=j%40
                    for k in range(40):c.v.mem_write(c.table+32*k+4,word(k+100));ids[k]=k+100
                    if j%3==0:c.v.mem_write(c.table+32*idx+4,word(j+1000));ids[idx]=j+1000
                if h==0x4de7c0:
                    c.write(ARG,arg+b'\0'+bytes(256-len(arg)));value=ARG
                    want=next((i for i in range(39)if names[i]==arg),39)
                else:value=arg;want=next((i for i,x in enumerate(ids)if x==(arg&MASK)),39)
                before=c.read(c.table,41*32);span=c.read(ARG,257);alt=c.read(ALT,96);c.writes.clear();c.blocks.clear()
                rv=c.call(h,ecx=value,args=(),clobber=j,pop=0,limit=15000);ix=(rv-c.table)//32;check(rv==c.table+32*ix and 0<=ix<41,'actual record pointer')
                got=(ix,c.read(c.table,41*32)==before,c.read(ARG,257)==span,c.read(ALT,96)==alt,not c.writes)
                if m=='R':check(got==(want,True,True,True,True),'actual independent oracle');wantrow=got
                elif got!=wantrow:
                    z=bad.setdefault(m,dict(n=0,first=j,expected=wantrow,actual=got));z['n']+=1
                dig[m].update(repr(got).encode())
        hs={m:d.hexdigest()for m,d in dig.items()};bs={m:dict(body=n0 if m=='R'else c.img.procs[c.addr[h]][0][1],covered=len(c.cover[h]),coverage=sorted(c.cover[h]))for m,c in cs.items()}
        if not control:check(not bad and len(set(hs.values()))==1 and bs['R']==bs['A']==bs['B'],'table behavior and native instruction coverage')
        if not mutated and not control:check(all(t['body']==t['covered']==n0 for t in bs.values()),'complete native body coverage')
        if bad:differences[hex(h)]=bad
        out[hex(h)]=dict(cases=n,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=bs['R']==bs['A']==bs['B'],paths=dict(paths),failures=sum(t['n']for t in bad.values()),models=[])
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in out.values())),observations=out,differences=differences,table_records=len(ref),table_hash=hashlib.sha256(repr(ref).encode()).hexdigest(),mutated=mutated)
def direct(seed,n):return run(seed,n)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
