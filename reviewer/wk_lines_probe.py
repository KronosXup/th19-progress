"""Exercise CR/LF and CR/LF/FF scanners with bounded lookahead and live remaining-length stores."""
import sys
sys.path[:0]=['/judge','/libpy']
from collections import Counter
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from bare import *

WITH_FF=0x4e4110
BASIC=0x5551b0
ROOTS={WITH_FF:(10,13,12),BASIC:(10,13)}
SIZE=512
LEFT=384


def attach(c):
    c.writes=[];c.reads=[]
    def read(vm,kind,p,n,value,unused):
        if STACK-65536<=p and p+n<=STACK:return
        if p==c.counter and n==4:
            c.reads.append(-1);return
        check(n==1 and c.begin<=p<=c.end,'text read past one-byte lookahead')
        c.reads.append(p-c.begin)
    def write(vm,kind,p,n,value,unused):
        if STACK-65536<=p and p+n<=STACK:return
        check(p==c.counter and n==4,'unexpected scanner store')
        c.writes.append(value&MASK)
    c.v.hook_add(UC_HOOK_MEM_READ,read)
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)


def expected(buf,start,at,a):
    available=get(buf,at)
    stop=start+available
    check(0<=start<=stop<at,'service domain')
    p=start
    while p<stop and buf[p] not in ROOTS[a]:p+=1
    while p<stop and buf[p] in ROOTS[a]:p+=1
    out=paint(buf,at,stop-p)
    return out,DATA+p,list(range(available-1,stop-p-1,-1))


def invoke(c,start,at,a,nbytes,j):
    c.begin=DATA+start;c.counter=DATA+at
    c.end=c.begin+get(c.read(c.counter,4))
    check(c.begin<=c.end<c.counter,'input outside allowed text')
    c.reads.clear();c.writes.clear()
    ret=c.call(a,ecx=c.begin,edx=c.counter,clobber=j)
    check(c.begin<=ret<=c.end,'scanner returned outside buffer')
    seen={k for k in c.reads if k!=-1}
    check(seen==set(range(ret-c.begin+1)),'incorrect lookahead/read range')
    return c.read(DATA,nbytes),ret,c.writes[:]


def encode(record):
    data,ret,stores=record
    return word(ret)+data+repr(stores).encode()


def sample(r,j,legacy):
    if legacy:
        text=bytes(r.choice((0,10,13,12,65,66,255,128))for _ in range(100))
        left=r.randrange(65)
        if j<6:
            text=(b'AB\x0cCD\n\rZ'+b'X'*100)[:100]
            left=(0,1,2,3,4,12)[j]
        base=0;at=128
        buf=bytearray(text+r.randbytes(160))
    else:
        buf=bytearray(r.randbytes(SIZE))
        base=16+r.randrange(16)
        at=LEFT+4*r.randrange(24)
        left=r.randrange(193)
        typ=j%16
        if typ==0:left=0
        elif typ<9:
            text=(b'\x0c',b'\r',b'\n',b'\r\n\n\r',b'\x0c\r\n\x0c',b'\x00\xffA\rZ',b'A\x0cB\nC',b'\x80\xc0\xfe\xff\x00')[typ-1]
            left=len(text);buf[base:base+left]=text
        elif typ==9:
            left=192;buf[base:base+left]=b'Z'*left
        elif typ==10:
            left=192;buf[base:base+left]=b'\r\n'*96
        elif typ==11:
            left=192;buf[base:base+left]=b'\x0c'*192
        elif typ==12:
            left=1;buf[base]=j//16%256
        elif typ==13:
            buf[base:base+left]=bytes(r.choice([10,12,13,0,255,97])for _ in range(left))
        buf[base+left]=(0,10,12,13,255)[j%5]
    put(buf,at,left)
    return bytes(buf),base,at,left


def test(seed,count,legacy=False):
    plan,cpus=start()
    r=keyed(seed,'line-inputs' if legacy else 'leaf/line')
    for c in cpus.values():attach(c)
    observations={};bad={};joint=hashlib.sha256()
    for a in ROOTS:
        h=hex(a);truth=hashlib.sha256();actual={k:hashlib.sha256()for k in cpus}
        reads={k:hashlib.sha256()for k in cpus}
        failed=0;stats=Counter()
        for j in range(count):
            buf,text_pos,at,left=sample(r,j,legacy)
            want=expected(buf,text_pos,at,a)
            truth.update(encode(want))
            text=buf[text_pos:text_pos+left]
            stats['empty']+=int(left==0)
            stats['exhausted']+=int(left>0 and get(want[0],at)==0)
            stats['partial']+=int(get(want[0],at)>0)
            stats['zero_byte']+=int(0 in text)
            stats['high_byte']+=int(any(b>127 for b in text))
            for k,b in (('CR',13),('LF',10),('FF',12)):stats[k]+=int(b in text)
            for m,c in cpus.items():
                c.write(DATA,buf)
                got=invoke(c,text_pos,at,a,len(buf),j)
                reads[m].update(repr(c.reads).encode())
                actual[m].update(encode(got))
                joint.update(word(got[1])+got[0])
                if got!=want:
                    failed+=1
                    row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,expected=want[1]-DATA,
                        actual=got[1]-DATA,remaining=get(got[0],at),wanted=get(want[0],at),first_byte=mismatch(want[0],got[0]))))
                    row['n']+=1
        blocks={}
        for m,c in cpus.items():
            n=load('retail' if m=='R' else m)['observed'][hex(c.addr[a])]['n']
            blocks[m]=c.seen(a,n)
        hashes={m:v.hexdigest()for m,v in actual.items()}
        telemetry={m:v.hexdigest()for m,v in reads.items()}
        check(failed or set(hashes.values())=={truth.hexdigest()},'silent scanner drift')
        if not failed and a==BASIC:
            check(len(set(telemetry.values()))==1,'unexpected read sequence')
        if not legacy:check(all(stats.values()),'unexercised delimiter')
        observations[h]=dict(cases=count,failures=failed,models=[],paths=stats,expected=truth.hexdigest(),
            hashes=hashes,read_sequences=telemetry,same_reads=len(set(telemetry.values()))==1,
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    calls=sum(c.calls for c in cpus.values())
    check(calls==count*len(ROOTS)*3,'missing scanner invocation')
    return dict(summary=dict(roots=2,cases=2*count,invocations=calls,failures=sum(q['failures']for q in observations.values())),
                observations=observations,differences=bad,observations_hash=joint.hexdigest())


def rewind(seed,count):
    plan,cpus=start()
    for c in cpus.values():attach(c)
    r=keyed(seed,'line/restore')
    truth=hashlib.sha256();actual={m:hashlib.sha256()for m in cpus};stats=Counter()
    for j in range(count):
        pos=16+r.randrange(24)
        initial=bytearray(r.randbytes(SIZE))
        sample_text=b'AA\x0cB\r\nC\rD\x0cE\n\r\rF\0G\xff\n'
        initial[pos:pos+len(sample_text)]=sample_text
        put(initial,LEFT,len(sample_text))
        initial=bytes(initial)
        first,other=(BASIC,WITH_FF)if j%2 else(WITH_FF,BASIC)
        ops=[first,other,first]
        wanted=[];model=initial;cur=pos
        for a in ops:
            result=expected(model,cur,LEFT,a)
            model,cur=result[0],result[1]-DATA
            wanted.append(encode(result))
        truth.update(b''.join(wanted))
        for m,c in cpus.items():
            def run(sequence,cursor):
                path=[]
                for a in sequence:
                    state=invoke(c,cursor,LEFT,a,SIZE,j)
                    cursor=state[1]-DATA
                    path.append(encode(state))
                return cursor,path
            c.write(DATA,initial)
            prior=(c.read(DATA,SIZE),pos)
            next_pos,direct=run([first],prior[1])
            mid=(c.read(DATA,SIZE),next_pos)
            direct+=run(ops[1:],next_pos)[1]
            check(direct==wanted,'stream replay')
            c.write(DATA,mid[0])
            check(run(ops[1:],mid[1])[1]==wanted[1:],'midpoint restore')
            stats['midpoint']+=1
            c.write(DATA,prior[0])
            wrong_pos,predicted=run([other],prior[1])
            wrong_data=c.read(DATA,SIZE)
            check(wrong_pos!=next_pos and predicted!=wanted[:1],'prediction must diverge')
            c.write(DATA,prior[0])
            corrected=run(ops,prior[1])[1]
            check(corrected==wanted,'cursor correction')
            actual[m].update(b''.join(corrected))
            stats['corrected']+=1
            c.write(DATA,paint(prior[0],LEFT,get(wrong_data,LEFT)))
            check(run([first],prior[1])[1]!=wanted[:1],'missing remaining count not detected')
            stats['omitted_remaining']+=1
            c.write(DATA,prior[0])
            check(run([first],wrong_pos)[1]!=wanted[:1],'missing pointer not detected')
            stats['omitted_cursor']+=1
    calls=sum(c.calls for c in cpus.values())
    check(calls==count*3*11 and all(t==3*count for t in stats.values()),'history count')
    hashes={m:v.hexdigest()for m,v in actual.items()}
    check(set(hashes.values())=={truth.hexdigest()},'rollback hash')
    return dict(summary=dict(roots=2,cases=count,invocations=calls,windows=count,failures=0),
                history=stats,differences={},hashes=hashes,expected=truth.hexdigest(),additional_credit=0)


if __name__=='__main__':
    seed,count,mode=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    check(mode in ('direct','legacy','history'),'unknown mode')
    print(json.dumps(rewind(seed,count)if mode=='history'else test(seed,count,mode=='legacy')))
