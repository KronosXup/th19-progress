"""Native bounded text line, actual two production caller sites and complete file parser."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4e40a0;PARENT=0x4e3e60;SKIP=0x4e4110;COPY=0x46d433;LOAD=0x4d6760;FREE=0x47a4db;ENTER=0x46230c;LEAVE=0x46231d;COOKIE=0x462f2d;GUARD=0x62ad48
CUR=DATA+0x1000;OUT=DATA+0x8000;STATE=DATA+0x10000;CNT=STATE+0x6000;N=0x5a28
def wr(c,p,z):c.v.mem_write(p,word(z))
def rd(c,p):return get(c.read(p,4))
def init(c):
    c.events=[];c.cover=set();c.root=c.addr[ROOT];c.parent_cover=set();c.counter=Counter();c.writes=[];c.length=0;c.has=True
    p=c.addr[GUARD]&~4095;check(not c.img.code(p) and not c.img.code(p+4095),'actual guard data');c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK)
    def ret(v,n):sp=v.reg_read(SP);v.reg_write(AX,n&MASK);v.reg_write(SP,sp+4);v.reg_write(IP,rd(c,sp))
    def svc(v,a,n,key):
        sp=v.reg_read(SP);arg=lambda j:rd(c,sp+4+4*j);c.counter[key]+=1
        if key=='load':
            if c.mode=='R':f=v.reg_read(CX);cnt=v.reg_read(DX);flag=arg(0)
            else:f,cnt,flag=arg(0),arg(1),arg(2)
            check(c.read(f,12)==b'ability.txt\0'and flag==0,'actual file load name and mode')
            wr(c,cnt,c.length);c.events.append(('load',c.length,c.has));ret(v,CUR if c.has else 0)
        elif key=='free':
            check(arg(0)==CUR and rd(c,c.addr[GUARD]+44)==1,'actual guarded exact file release')
            c.events.append(('free',CUR));ret(v,0)
        else:
            check(arg(0)==c.addr[GUARD],'actual heap synchronization');d=rd(c,c.addr[GUARD]+44);check(d==(0 if key=='enter'else 1),'actual heap lock pair')
            wr(c,c.addr[GUARD]+44,d+(1 if key=='enter'else -1));c.events.append((key,));ret(v,0)
    for a,key in ((LOAD,'load'),(FREE,'free'),(ENTER,'enter'),(LEAVE,'leave')):c.v.hook_add(UC_HOOK_CODE,svc,key,begin=c.addr[a],end=c.addr[a])
    def copy(v,a,n,_):
        sp=v.reg_read(SP);dest,size,src=(rd(c,sp+4+4*k)for k in range(3));data=c.read(src,size).split(b'\0')[0]
        check(len(data)<size,'actual valid secure string copy');c.events.append(('copy','temp'if STACK-65536<=dest<STACK else dest,size,data.hex()));c.counter['copy']+=1
    c.v.hook_add(UC_HOOK_CODE,copy,begin=c.addr[COPY],end=c.addr[COPY])
    def seen(v,a,n,_):c.cover.update(range(a-c.root,a-c.root+n))
    c.v.hook_add(UC_HOOK_CODE,seen,begin=c.root,end=c.root+(102 if c.mode=='R' else c.img.procs[c.root][0][1])-1)
    def parent(v,a,n,_):p=c.addr[PARENT];c.parent_cover.update(range(a-p,a-p+n))
    p=c.addr[PARENT];c.v.hook_add(UC_HOOK_CODE,parent,begin=p,end=p+(568 if c.mode=='R'else c.img.procs[p][0][1])-1)
    def entry(v,a,n,k):c.counter[k]+=1
    for k in (ROOT,PARENT,SKIP,COOKIE):c.v.hook_add(UC_HOOK_CODE,entry,hex(k),begin=c.addr[k],end=c.addr[k])
    def wrote(v,kind,p,n,val,_):
        if CUR<=p<CUR+0x6000 or OUT<=p<OUT+272 or CNT<=p<CNT+4:
            if c.root<=v.reg_read(IP)<c.root+102:c.writes.append((p,n,val&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,wrote)
def prepare(c,text,length,seed,j,has=True):
    rng=keyed(seed,'ability-lines/'+str(j));c.length=length;c.has=has;c.events.clear();c.writes.clear();c.blocks.clear()
    c.write(CUR,text+b'\0'+rng.randbytes(256)+bytes(256));c.write(OUT,rng.randbytes(256)+b'\xa5'*16);c.write(STATE,rng.randbytes(N));c.write(CNT,word(length));wr(c,c.addr[GUARD]+44,0)
    return c.read(OUT,272),c.read(CUR,len(text)+1+512)
def make(seed,j):
    rng=keyed(seed,'ability-leaf/'+str(j));kind=j%10;sep=(b'\n',b'\r',b'\f')[j//10%3]
    # Valid bounded output even at 255 copied input bytes; allow embedded NUL and raw code units.
    data=bytes(rng.choice((0,32,65,120,0x81,0xfc,0x40,0x9f,ord('@'),ord('#')))for _ in range((j*37)%256))
    if kind==0:text=b'';count=0
    elif kind==1:text=sep+sep+b'\f\n'+data;count=len(text)
    elif kind==2:text=data+sep+b'\f\n\r\f'+b'Z';count=len(text)
    elif kind==3:text=data+sep;count=len(data)
    elif kind==4:text=data;count=len(data)
    elif kind==5:text=data+sep+b'Z';count=len(text)
    elif kind==6:text=b'K'*255+sep+b'\f'+b'x';count=len(text)
    elif kind==7:text=sep+b'\f\r\n';count=0
    elif kind==8:text=data+sep+b'\f\r\n'+b'Z';count=len(data)+2
    else:text=b'HELLO'+sep;count=rng.randrange(7)
    return text,count,kind
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};bad={};paths=Counter()
    for j in range(n):
        text,count,kind=make(seed,j);ref=None;paths[kind]+=1
        for m,c in cs.items():
            prev,raw=prepare(c,text,count,seed,j)
            v=c.call(ROOT,ecx=OUT,edx=CUR,args=(CNT,),pop=0,clobber=j,limit=20000)
            got=(v,rd(c,CNT),c.read(CUR,len(raw)),c.read(OUT,272),tuple(c.events),tuple(c.writes))
            rem=rd(c,CNT);check(v==CUR+count-rem and 0<=rem<=count and c.read(OUT+256,16)==b'\xa5'*16,'true caller-managed stack, cursor and canary')
            if m=='R':
                if not c.events:check(c.read(OUT,1)==b'\0'and c.read(OUT+1,271)==prev[1:]and c.read(CUR,len(raw))==raw,'actual no delimiter behavior')
                ref=got
            elif got!=ref:
                z=bad.setdefault(m,dict(n=0,first=j));z['n']+=1
            dig[m].update(repr(got).encode())
    hs={m:v.hexdigest()for m,v in dig.items()};ev={m:dict(c.counter)for m,c in cs.items()};bs={m:dict(body=102 if m=='R'else c.img.procs[c.root][0][1],covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()}
    if not control:check(not bad and len(set(hs.values()))==1 and ev['R']==ev['A']==ev['B'] and all(v['body']==v['covered']==102 for v in bs.values()),('full line behavior',bad,bs))
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(v['n']for v in bad.values())),observations={hex(ROOT):dict(cases=n,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=bs['R']==bs['A']==bs['B'],actual_events=ev,paths=dict(paths),failures=sum(v['n']for v in bad.values()),models=['Actual bounded line scan and secure string copy, initialized nonnegative remaining, legal 255-byte terminated outputs; original and compiled copy bodies actually executed.'])},differences={hex(ROOT):bad}if bad else {})
KEYS=['POWERUP']+[k+str(i)for k in ('REIMU','MARISA','SANAE','RAN','AUN','NAZRIN','SEIRAN','ORIN','TSUKASA','MAMIZOU','YACHIE','SAKI','TOUTETSU','SUIKA','BITEN','ENOKO','CHIYARI','HISAMI','ZANMU')for i in (1,2)]+['NONEXISTENT','BACK']
def filecase(seed,j):
    rng=keyed(seed,'ability-database/'+str(j));sep=(b'\r\n',b'\n',b'\f',b'\r')[j%4];lines=[]
    if j%3==0:lines.append(b'# initial comment')
    for i in range(1+j%6):
        key=KEYS[(j+i*7)%len(KEYS)];lines.append(b'@'+key.encode())
        for k in range((i+j)%11):
            if k%2==0 and j%3==2:lines.append(b'# ignored '+str(k).encode())
            lines.append(('ability-%d-%d-%d'%(j,i,k)).encode()+bytes(rng.choice((0x81,0x40,65,90))for _ in range(j%17)))
    if j%7==0:lines.append(b'\\')
    text=sep.join(lines)+sep;remain=len(text) if j%3 else max(0,len(text)-j%7)
    if j%23==0:text=b'';remain=0
    return text,remain,j%23!=0
def replay(seed,n):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};phases=Counter()
    for j in range(n):
        text,remain,has=filecase(seed,j);ref=None;phases['present'if has else'missing']+=1
        for m,c in cs.items():
            _,raw=prepare(c,text,remain,seed,j,has)
            v=c.call(PARENT,ecx=STATE,clobber=j,limit=300000)
            check(v==0 and rd(c,c.addr[GUARD]+44)==0,'actual loader return and guard balance')
            # Root implementation is actual; ungraded parent compiler stack addresses differ,
            # so copy-event temporary locations are recorded as stack rather than absolute addresses.
            actual=(v,c.read(STATE,N),c.read(CUR,len(raw)),tuple(c.events))
            if m=='R':ref=actual
            else:check(actual==ref,('actual full ability file parser',m,j))
            dig[m].update(repr(actual).encode())
    hs={m:v.hexdigest()for m,v in dig.items()};ev={m:dict(c.counter)for m,c in cs.items()}
    check(len(set(hs.values()))==1 and ev['R']==ev['A']==ev['B'],'actual full file parse and copied data')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),observations={},differences={},details=dict(hashes=hs,events=ev,phases=dict(phases),parent_coverage={m:len(c.parent_cover)for m,c in cs.items()},leaf_coverage={m:len(c.cover)for m,c in cs.items()},scope='Actual 39-key database and fallback, native parser and text copy, comments and terminators; terminal file acquisition and externally synchronized release recorded. Parent and skip function are ungraded.'))
