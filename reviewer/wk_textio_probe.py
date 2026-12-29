"""Independent byte-string and binary-writer fixtures. The only provider boundary is take/give."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wide_root_checks as W
import wk_stream_probe as stream
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_HOOK_CODE
from collections import Counter
UNITS,CHARS,ASSIGN,PACK,TAG=0x441d10,0x441d70,0x441a70,0x4402a0,0x4409c0
NEW=(UNITS,CHARS,ASSIGN,PACK,TAG)
X=W.X;INPUT=W.MEM+0x860;DEST=W.MEM+0x1860
def length(text,units):
    # The reference classifies a lead byte only. An unexpected continuation
    # stops the scan, after counting that iteration in the character counter.
    n=0;i=0;read=[]
    while i<len(text):
        b=text[i];read.append(i)
        if 128<=b<192:
            n+=int(not units)
            break
        # The original reserves two units for a three-byte lead as well as a four-byte lead.
        n+=2 if units and b>=224 else 1
        i+=1 if b<128 else 2 if b<224 else 3 if b<240 else 4
    return n,read
def allocation(buf,size):
    slot=W.POOL[0];provider=W.choose(size+12)
    W.write(buf,slot,size+4,provider,size)
    return [('select',size+12,provider),('take',provider,size+12,slot),('select',size+12,provider)]
def packed(src):
    return bytes(sum(1<<i for i,b in enumerate(src[j:j+8])if b)for j in range(0,len(src),8))
def sample(r,h,j,paths):
    b=bytearray(r.randbytes(W.SIZE));W.write(b,W.P1,W.VT);W.write(b,W.P2,W.VT);W.write(b,W.VT,0,0,W.TAKE,W.GIVE)
    log=[];edges=[];ret=None;reads=None;pop=None;caller=X
    if h in (UNITS,CHARS,ASSIGN):
        if j<512:
            text=(b'Q'if j>=256 else b'')+bytes([j&255])+b'ABCD'
            paths['lead'if j<256 else 'second']+=1
        elif j<768:
            text=bytes((j&255,))
            paths['truncated']+=int(text[0]>=192)
        elif j<1024:
            text=b'a\0'+bytes([j&255])+b'\0Z'
            paths['nul']+=1
        else:
            text=r.randbytes(r.randrange(0,314))if j%13 else b''
            paths['empty']+=int(not text)
        src=INPUT+((j>>3)%8)
        if h!=ASSIGN:
            W.fill(b,src,text+b'\0');out=b.copy();args=(src,len(text));caller=0;pop=0
            ret,reads=length(text,h==UNITS)
            edges=[(h,src,len(text))]
        else:
            text=text.split(b'\0',1)[0]
            same=j%11==0;old=W.OLD+12 if same or j%4 else 0
            W.write(b,X+8,old,r.getrandbits(32),r.getrandbits(32))
            k=r.randrange(1,75);previous=r.randbytes(k).replace(b'\0',b'X')+b'\0'
            W.write(b,W.OLD,k+5,(W.P1,W.P2)[j&1],k+1);W.fill(b,W.OLD+12,previous)
            if same:src=old
            else:W.fill(b,src,text+b'\0')
            out=b.copy();args=(src,);ret=X
            if same:paths['alias']+=1
            else:
                if old:
                    p=W.at(b,W.OLD+4);log.append(('give',p,W.OLD,W.at(b,W.OLD)))
                    paths['release1'if p==W.P1 else'release2']+=1
                else:paths['no_old']+=1
                k=len(text);letters=length(text,False)[0]
                check(not k or letters,'unexpected replacement')
                edges.append((CHARS,src,k))
                log.extend(allocation(out,k+1));W.fill(out,W.POOL[0]+12,text+b'\0')
                W.write(out,X+8,W.POOL[0]+12,letters,k)
                paths['nonempty'if k else'empty']+=1
    else:
        cursor=r.randrange(0,128);W.write(b,X+12,cursor,DEST)
        if h==PACK:
            choices=(0,1,2,3,4,5,6,7,8,9,15,16,17,23,24,31,32,33,63,64,65,127,128,129,255,256,257,511,512,513,-1,-7)
            k=choices[j%len(choices)]
            src=bytes(r.choice((0,0,0,1,0x80,0xff,r.randrange(256)))for _ in range(max(k,0)))
            W.fill(b,INPUT,src);out=b.copy();args=(INPUT,k&MASK,r.getrandbits(32))
            emit=packed(src);size=len(emit)if k>=0 else 1
            log.extend(allocation(out,size));W.fill(out,W.POOL[0]+12,bytes(size));W.fill(out,W.POOL[0]+12,emit)
            log.append(('give',W.P1,W.POOL[0],size+4))
            paths['negative'if k<0 else 'zero'if k==0 else 'remainder'+str(k&7)]+=1
            reads=list(range(max(k,0)))
        else:
            b0=j&255
            marker=(0,1,2,255)[(j//256)%4]
            if j>=1024:b0=(0,1,3,0x22,128,255,r.randrange(256))[j%7];marker=(j//7)%4
            args=(b0|(r.getrandbits(24)<<8),marker|(r.getrandbits(24)<<8));ret=1;out=b.copy()
            emit=bytes([b0])if not marker else b'\x22'if not b0 else bytes([3,b0])
            edges.append((TAG,b0,marker))
            if marker and b0:edges.append((TAG,3,0))
            paths['plain'if not marker else'zero_tag'if not b0 else'recursive']+=1
            paths['nonboolean_marker']+=int(marker>1)
        W.fill(out,DEST+cursor,emit);W.write(out,X+12,cursor+len(emit))
    return bytes(b),dict(ecx=caller,args=args,pop=pop),bytes(out),ret,tuple(log),tuple(edges),reads
def setup(c,plan):
    c.v.hook_del(c.hook);W.setup(c)
    c.edges=[];c.stores=[];c.reads=[];c.size={};c.locations={}
    def enter(v,p,n,h):
        sp=v.reg_read(SP);x=get(c.read(sp+4,4));y=get(c.read(sp+8,4))
        if h==TAG:
            check(v.reg_read(CX)==X,'writer receiver')
            c.edges.append((h,x&255,y&255))
        else:c.edges.append((h,x,y))
    def store(v,k,p,n,val,extra):
        if X<=p<X+20 or DEST<=p<DEST+0x300 or W.POOL[0]<=p<W.POOL[0]+12:
            c.stores.append((p,n,val&((1<<(8*n))-1)))
    def read(v,k,p,n,val,extra):
        if c.entry not in (UNITS,CHARS,PACK):return
        if INPUT-8<=p<INPUT+0x370:c.reads.extend(range(p-c.input,p-c.input+n))
    def block(v,p,n,h):
        base=c.addr[h]
        check(base<=p and p+n<=base+c.size[h],'procedure boundary')
        c.locations[h].add((p-base,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,store)
    c.v.hook_add(UC_HOOK_MEM_READ,read,begin=INPUT-8,end=INPUT+0x36f)
    for h in NEW:
        p=c.addr[h];c.size[h]=plan['procedures'][hex(h)]['length']if c.mode=='R' else c.img.procs[p][0][1]
        c.locations[h]=set()
        c.v.hook_add(UC_HOOK_BLOCK,block,h,begin=p,end=p+c.size[h]-1)
        if h in (UNITS,CHARS,TAG):c.v.hook_add(UC_HOOK_CODE,enter,h,begin=p,end=p)
def begin(c,b,guards):
    c.write(W.MEM-16,guards+b+guards)
    c.available=iter(W.POOL)
    c.outer.clear();c.param=0;c.info=None
def invoke(c,h,params,j,guards):
    c.entry=h;c.log.clear();c.reads.clear();c.stores.clear();c.edges.clear()
    c.input=params['args'][0]if h!=TAG else INPUT
    ret=c.call(h,**params,limit=120000,clobber=j)
    if h in (PACK,stream.REV):ret=None
    if h==TAG:ret&=255
    check(not c.outer and c.read(W.MEM-16,16)==guards==c.read(W.MEM+W.SIZE,16),'write outside arena')
    return c.read(W.MEM,W.SIZE),ret,tuple(c.log),tuple(c.edges),list(c.reads)if h in (PACK,CHARS,UNITS)else None
def encode(x):
    return hashlib.sha256(x[0]+repr(x[1:]).encode()).digest()
def check_new(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():setup(c,plan)
    for h in NEW:
        key=hex(h);r=keyed(seed,'textio/'+key);paths=Counter()
        hashes,stores=({m:hashlib.sha256()for m in cs}for _ in range(2))
        reference=hashlib.sha256()
        for j in range(n):
            before,args,*wanted=sample(r,h,j,paths);wanted=tuple(wanted);edge=r.randbytes(16)
            reference.update(encode(wanted))
            for m,c in cs.items():
                begin(c,before,edge);z=invoke(c,h,args,j,edge)
                if m=='R':chronology=c.stores.copy()
                hashes[m].update(encode(z));stores[m].update(repr(c.stores).encode())
                if z!=wanted or c.stores!=chronology:
                    report=dict(j=j,fields=[k for k in range(5)if z[k]!=wanted[k]],first=mismatch(wanted[0],z[0]),
                        ret=[z[1],wanted[1]],events=[z[2],wanted[2]],calls=[z[3],wanted[3]],reads=(z[4]or[])[:12],
                        expected_reads=(wanted[4]or[])[:12],actual=c.stores[:7],order=chronology[:7])
                    check(m!='R','original '+hex(h)+' '+str(report))
                    d=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=report));d['n']+=1
        blocks={}
        for m,c in cs.items():
            loc=sorted(c.locations[h]);blocks[m]=dict(body=c.size[h],blocks=loc,covered=len({t for a,b in loc for t in range(a,a+b)}))
        obs[key]=dict(cases=n,failures=len(bad.get(key,{})),paths=paths,models=['allocation provider']if h in (ASSIGN,PACK)else[],
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],expected=reference.hexdigest(),
            hashes={m:v.hexdigest()for m,v in hashes.items()},writes={m:v.hexdigest()for m,v in stores.items()})
    return dict(summary=dict(roots=5,cases=5*n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations=obs,differences=bad)
def direct(seed,n):
    previous=stream.direct(seed,n)
    current=check_new(seed,n);check(not previous['observations'].keys()&current['observations'].keys(),'overlapping writer set')
    return dict(summary={k:previous['summary'][k]+current['summary'][k]for k in ['roots','cases','invocations','failures']},
      observations=previous['observations']|current['observations'],differences=previous['differences']|current['differences'])

def history(seed,n):
    plan,cs=start();counts=Counter();hs={m:hashlib.sha256()for m in cs}
    for c in cs.values():setup(c,plan)
    for j in range(n):
        r=keyed(seed,'encode.window'+str(j));guards=r.randbytes(16)
        b=bytearray(r.randbytes(W.SIZE));W.write(b,W.P1,W.VT);W.write(b,W.P2,W.VT);W.write(b,W.VT,0,0,W.TAKE,W.GIVE)
        k=r.randrange(0,56);W.write(b,X+12,k,DEST);W.fill(b,DEST,bytes(256))
        src=bytes(r.choice((0,0,1,128,255))for _ in range(17))
        W.fill(b,INPUT,src);W.fill(b,INPUT+64,b'abc')
        base=bytes(b);byte=r.randrange(1,256)
        def inputs(marker,width):
            return [(TAG,(byte,marker)),(PACK,(INPUT,width,0)),(stream.REV,(INPUT+64,3))]
        normal=inputs(0,7);forecast=inputs(1,17)
        def play(c,commands):
            traces=[]
            for h,args in commands:
                z=invoke(c,h,dict(ecx=X,args=args),j,guards)
                traces.append((z,tuple(c.stores)))
            return traces
        for m,c in cs.items():
            begin(c,base,guards);owned=c.read(W.MEM,W.SIZE);check(owned==base,'failed initial snapshot')
            actual=play(c,normal);mid=actual[0][0][0];end=actual[-1][0][0]
            check(W.at(end,X+12)==k+5 and W.region(end,DEST+k,5)==bytes([byte])+packed(src[:7])+b'cba','stream concatenation')
            begin(c,owned,guards);wrong=play(c,forecast)
            predicted=wrong[-1][0][0]
            check(W.at(predicted,X+12)==k+8 and W.region(predicted,DEST+k,8)==bytes([3,byte])+packed(src)+b'cba','forecast')
            begin(c,owned,guards);check(play(c,normal)==actual,'rewind');counts['corrected']+=1
            begin(c,mid,guards);check(play(c,normal[1:])==actual[1:],'midpoint');counts['midpoint']+=1
            samples=actual+wrong
            for name,p,width in [('omitted_cursor',X+12,4),('omitted_buffer',DEST,256)]:
                partial=bytearray(owned);W.fill(partial,p,W.region(predicted,p,width))
                begin(c,bytes(partial),guards);observed=play(c,normal)
                check(observed[-1][0][0]!=end,'missed '+name)
                counts[name]+=1;samples+=observed
            signature=b''.join(encode(t[0])+repr(t[1]).encode()for t in samples)
            if m=='R':truth=signature;witness=samples
            if signature!=truth:
                raise ValueError('writer state mismatch '+str([(i,a[0][1],b[0][1],a[0][0]==b[0][0],a[0][2:]==b[0][2:],a[1]==b[1])for i,(a,b)in enumerate(zip(samples,witness))if a!=b][:3]))
            hs[m].update(signature)
    out={m:q.hexdigest()for m,q in hs.items()}
    return dict(summary=dict(roots=3,windows=n,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),
              differences={},hashes=out,expected=out['R'],history=counts)
if __name__=='__main__':
    runner={'new':check_new,'direct':direct,'history':history}[sys.argv[3]]
    print(json.dumps(runner(sys.argv[1],int(sys.argv[2]))))
