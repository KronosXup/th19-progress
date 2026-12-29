"""Real message queue and slot callbacks. Only the terminal CRT formatter and external child are supplied."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
DISPLAY,NUMBER=0x54ff60,0x5505b0
FORMAT,PT,EMIT,COPY=0x4e7610,0x5a0534,0x4e6c30,0x46d433
QUEUE,PAUSE,FACTOR=0x5d1a34,0x5d1a54,0x62eeb0
CRT=0x472bf7
ROOT=DATA+0x200;PAUSED=DATA+0x1000
BOX=DATA+0x3800;LENGTH=0x197b8
INDEX,INK,TYPE=0x19778,0x1977c,0x19798
HEADER,SIZE=0xc78,0x13c
POINT=struct.pack('<3f',383,450,0)
DRAW,TICK=0x4eda90,0x4edab0
ANIMATION,STEPS,SPEED,CLOCK=0x5d19bc,0x596da0,0x5c6418,0x4026c0
VT=DATA+0x1000;MEM=DATA+0x1800
CHILD=DATA+0x800;OTHER=DATA+0xa00
STUB=0x3500000;EXTENT=0x2200
def f(x0):return single(fbits(x0))
def init(c,addresses):
    for addr in addresses:
        p=c.addr[addr];check(p>=c.img.code_end,'data overlap')
        c.v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
def covered(cpus,plan,h):
    blocks={}
    for m,c in cpus.items():
        p=c.addr[h];n=plan['procedures'][hex(h)]['length'] if m=='R' else c.img.procs[p][0][1]
        c.blocks={(q,l)for q,l in c.blocks if p<=q<p+n}
        blocks[m]=c.seen(h,n)
    return blocks
def report(cpus,plan,h,stats,count,errors,truth,sums,service):
    blocks=covered(cpus,plan,h)
    return dict(cases=count,failures=sum(v['n']for v in errors.get(hex(h),{}).values()),paths=stats,
          expected=truth.hexdigest(),hashes={m:dig.hexdigest()for m,dig in sums.items()},models=service,
          same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks)
def note(bad,h,m,j,detail):
    check(m!='R','reference mismatch '+str((hex(h),j,detail)))
    error=bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=dict(case=j,details=detail)));error['n']+=1
def bind_text(c):
    init(c,(QUEUE,PAUSE,FACTOR))
    check(c.read(c.addr[PT],4)==b'%3d\0','format bytes')
    def writes(v,k,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK:return
        if BOX+HEADER<=p and p+n<=BOX+INDEX:return
        if p in (BOX+INK,BOX+TYPE,BOX+INDEX) and n==4:
            c.log.append(('store',p-BOX,x&MASK));return
        raise ValueError('unexpected queue write '+hex(p))
    def route(v,p,n,address):
        sp=v.reg_read(SP)
        def read(n):return struct.unpack('<'+'I'*n,c.read(sp+4,4*n))
        def q(pos):return get(c.read(BOX+pos,4))
        if address==FORMAT:
            owner,point,fmt,value=read(4)
            check(owner==BOX and c.addr[PT]==fmt and value==c.rate,'label arguments')
            check(sp<point<=STACK-12 and c.read(point,12)==POINT,'position argument')
            c.pointer=point;c.events.append(('format',value,q(INK)))
        elif address==CRT:
            a,b,dst,size,fmt,locale,ap=read(7)
            check(word(a)+word(b)==c.read(0x5d1990,8)and size==256 and fmt==c.addr[PT]and locale==0,'format declaration')
            check(sp<dst<=STACK-256 and sp<ap<=STACK-4 and get(c.read(ap,4))==c.rate,'varargs')
            c.terminal+=1
            v.mem_write(dst,('%3d'%get(c.read(ap,4))).encode()+bytes(1))
            v.reg_write(AX,3);v.reg_write(CX,0x4bb454ab);v.reg_write(DX,0x5eaf1111)
            v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
        elif address==EMIT:
            pos,text=read(2)
            check(pos==c.pointer and c.read(pos,12)==POINT and v.reg_read(CX)==BOX,'queue receiver')
            c.events.append(('message',q(INDEX),q(INK),q(TYPE),c.read(text,4).hex()))
        elif address==COPY:
            dst,cap,src=read(3)
            check(cap==256 and BOX+HEADER<=dst<=BOX+INDEX-256,'storage for digits')
            c.events.append(('copy',dst-BOX,c.read(src,4).hex()))
    for key in ((FORMAT,CRT,EMIT,COPY)if c.mode=='R'else (FORMAT,EMIT,COPY)):
        p=key if key==CRT else c.addr[key]
        c.v.hook_add(UC_HOOK_CODE,route,key,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)

def prediction(h,q,flags,state,rate,zoom,stats):
    out=bytearray(q);events=[]
    if flags is None or state!=1 or (h==DISPLAY and flags&4):
        stats['missing'if flags is None else 'disabled'if state!=1 else 'paused']+=1
        return q,events
    ink=0xff5050ff if rate<30 else 0xffa0a0ff if rate<50 else MASK
    stats['red'if rate<30 else 'pink'if rate<50 else 'white']+=1
    kind=get(out,TYPE)
    digits=str(rate).rjust(3).encode()+bytes(1)
    events.append(('format',rate,ink))
    shade={6:8,7:9,10:11,12:13}.get(kind)
    jobs=[(kind,ink)]
    if shade is not None:
        stats['shadow'+str(kind)]+=1;jobs.insert(0,(shade,get(out,INK+4)))
    for layer,color in jobs:
        i=get(out,INDEX)
        events.append(('message',i,color,layer,digits.hex()))
        if i>=320:stats['full']+=1;continue
        loc=HEADER+SIZE*i
        events.append(('copy',loc,digits.hex()));out[loc:loc+4]=digits
        for z,v in enumerate((383.,450.,0.)):put(out,loc+256+4*z,fbits(v*zoom))
        for a,b in [(272,12),(276,16),(280,52),(288,20),(296,28),(300,36),(304,40),(308,44),(312,48)]:
            put(out,loc+a,get(q,INDEX+b))
        put(out,loc+268,color);put(out,loc+292,layer);put(out,INDEX,i+1);stats['appended']+=1
    put(out,INK,MASK)
    return bytes(out),events

def labels(seed,n):
    plan,cpus=start();obs={};bad={}
    if hex(DISPLAY)not in plan['procedures']:return obs,bad
    for c in cpus.values():bind_text(c)
    for h in (DISPLAY,NUMBER):
        stats=Counter();r=keyed(seed,'ui/'+hex(h));truth=hashlib.sha256();sums={m:hashlib.sha256()for m in cpus}
        seen=set()
        for j in range(n):
            if j<256:
                flags=0;state=1;rate=j;style=j%16;count=(0,3,318,319,320)[j%5]
            elif j<512:
                x=j-256;rate=(0,29,30,31,49,50,51,255)[x%8]
                flags=4*int(x>=128);state=1;style=6+(x//8)%8;count=319+(x//64)%2
            else:
                rate=r.randrange(256);state=(0,1,1,2,-1)[j%5]
                flags=(None,0,4,r.getrandbits(32))[j%4];style=r.randrange(16);count=r.choice([0,1,318,319,320,321])
            zoom=r.choice((.5,1.,1.25,1.5,2.));env=bytearray(r.randbytes(0x1800))
            put(env,ROOT-DATA+16,state);env[ROOT-DATA+0x1d0]=rate;put(env,PAUSED-DATA+0x140,flags or 0)
            q=bytearray(r.randbytes(LENGTH));put(q,INDEX,count);put(q,TYPE,style)
            guard=r.randbytes(16)
            want,events=prediction(h,bytes(q),flags,state,rate,zoom,stats)
            if events:seen.add(rate)
            truth.update(want+word(1)+repr(events).encode())
            for m,c in cpus.items():
                c.write(DATA,env);c.write(BOX-16,guard+q+guard)
                regs=[(QUEUE,BOX),(PAUSE,PAUSED if flags is not None else 0),(FACTOR,fbits(zoom))]
                for g,val in regs:c.v.mem_write(c.addr[g],word(val))
                c.events=[];c.log=[];c.rate=rate;c.terminal=0;c.pointer=0
                got=c.call(h,ecx=ROOT if h==NUMBER else 0,args=()if h==NUMBER else(ROOT,),pop=0,clobber=j,limit=40000)
                dst=c.read(BOX,LENGTH)
                sums[m].update(dst+word(got)+repr(c.events).encode())
                check(c.read(BOX-16,16)==guard==c.read(BOX+LENGTH,16)and c.read(DATA,len(env))==env and
                      all(c.read(c.addr[g],4)==word(val) for g,val in regs),'frame label guards')
                if m=='R':stamps=c.log
                if got!=1 or dst!=want or c.events!=events or c.log!=stamps or c.terminal!=int(m=='R'and bool(events)):
                    note(bad,h,m,j,dict(offset=mismatch(want,dst),events=c.events,expected=events,writes=c.log,ref=stamps))
        stats['rates']=len(seen)
        for m,c in cpus.items():
            hits={a for a,l in c.blocks}
            check(all(c.addr[v]in hits for v in (FORMAT,EMIT,COPY))and (m!='R'or all(a in hits for a in (0x401a80,0x401f50,CRT,0x462f2d))),'missing formatter path')
        obs[hex(h)]=report(cpus,plan,h,stats,n,bad,truth,sums,['reference terminal CRT formatting, scoped candidate formatter'])
    return obs,bad
if __name__=='__main__':
    obs,bad=labels(sys.argv[1],int(sys.argv[2]))
    print(json.dumps(dict(summary=dict(roots=len(obs),cases=sum(z['cases']for z in obs.values()),failures=len(bad)),observations=obs,differences=bad)))
