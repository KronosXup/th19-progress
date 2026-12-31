"""Real ungraded native raster paths, bounded original heap/copy boundary, independent whole-bitmap oracle."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE
ROOT=(0x4b3690,0x4b3760,0x4b3930)
BITMAP=DATA+0x3000;SCR=DATA+0x6000
GLOBALS=(0x5c6520,0x5c6524,0x5c6528,0x5c6530,0x5c6540)
GUARD=0x62ad48;SYMS=('_scratch_source','_scratch_live','_scratch_limit','_scratch_size','_lock_count','_unlock_count')
def set32(c,p,v):c.v.mem_write(p,word(v))
def get32(c,p):return get(c.read(p,4))
def configure(c):
    c.events=[];c.cover={a:set()for a in ROOT};c.tally=Counter()
    for a,n in zip(ROOT,(196,451,909)):
        at=c.addr[a];sz=n if c.mode=='R'else c.img.procs[at][0][1]
        def seen(v,pc,w,marker,a=a,at=at):c.cover[a].update(range(pc-at,pc-at+w))
        c.v.hook_add(UC_HOOK_CODE,seen,begin=at,end=at+sz-1)
    if c.mode!='R':c.scratch={k:c.img.symbols[k]for k in SYMS}
    for p in [c.addr[v]for v in (*GLOBALS,GUARD)]+list(getattr(c,'scratch',{}).values()):
        page=p&~4095
        check(not c.img.code(page)and not c.img.code(page+4095),'real data page')
        c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    if c.mode!='R':return
    def system(vm,pc,w,kind):
        sp=vm.reg_read(SP);a=get32(c,sp+4);ret=0
        if kind in ('lock','unlock'):
            check(a==c.addr[GUARD]and get32(c,a+44)==int(kind=='unlock'),'actual lock frame')
            set32(c,a+44,int(kind=='lock'))
        elif kind=='alloc':
            check(a==c.need and get32(c,c.addr[GUARD]+44)==1,'actual allocation size/lock')
            ret=SCR
        elif kind=='free':
            check(a==SCR and get32(c,c.addr[GUARD]+44)==1,'actual allocation identity')
        elif kind=='copy':
            source=get32(c,sp+8);n=get32(c,sp+12)
            check((a,source,n)==(SCR,BITMAP,c.need-1),'actual copy bounds')
            if n:c.v.mem_write(SCR,c.read(BITMAP,n))
            ret=a
        else:raise RuntimeError('unknown boundary')
        c.events.append(kind);vm.reg_write(AX,ret);vm.reg_write(IP,get32(c,sp));vm.reg_write(SP,sp+4)
    for p,k in [(0x46230c,'lock'),(0x46231d,'unlock'),(0x47a4d0,'alloc'),(0x47a4db,'free'),(0x464df0,'copy')]:
        c.v.hook_add(UC_HOOK_CODE,system,k,begin=p,end=p)
def oracle(fmt,w,h,rows,size,raw,op):
    px=[int.from_bytes(raw[k:k+size],'little')for k in range(0,len(raw),size)]
    old=px.copy()
    if op==0:
        for i,v in enumerate(old[:w*rows]):
            if fmt==21:px[i]=v^0xff000000
            elif fmt==25:px[i]=0 if v&0x8000 else v|0x8000
            elif fmt==26:px[i]=(v&4095)|(0xf000 if v<0xf000 else 0)
        ret=int(fmt in (21,25,26))
    elif op==1:
        if fmt==26:
            for y in range(1,rows-1):
                for x in range(1,w):
                    idx=x+y*w
                    if old[idx]>>12:continue
                    ns=[idx+w,idx-w,idx-1,idx+1,idx+w-1,idx+w+1,idx-w-1,idx-w+1]
                    check(all(0<=k<w*rows for k in ns),'valid outlined bitmap')
                    total=sum((old[v]>>12)*(2 if j<4 else 1)for j,v in enumerate(ns))
                    px[idx]=(px[idx]&4095)|(total//14<<12)
        ret=1
    else:
        if fmt in (21,26):
            b=8 if fmt==21 else 4;mask=(1<<b)-1
            for y in range(rows):
                for x in range(w):
                    idx=x+y*w
                    if old[idx]>>(3*b):continue
                    neighbors=[old[v*w+u]for u,v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))if 0<=u<w and 0<=v<h and old[v*w+u]>>(3*b)]
                    px[idx]=sum(((sum((z>>(b*i))&mask for z in neighbors)//max(1,len(neighbors)))>>(fmt==26))<<(b*i)for i in range(3))
        ret=1
    return ret,b''.join(v.to_bytes(size,'little')for v in px)
def run_one(c,fmt,w,h,rows,size,raw,ops):
    c.events.clear();c.need=2*w*rows+1;c.write(BITMAP-64,b'Q'*64+raw+b'V'*64)
    c.write(SCR-32,b'C'*(c.need+65));c.v.mem_write(c.addr[GUARD],bytes(48))
    for x,v in zip(GLOBALS,[fmt,w,h,size*w,BITMAP]):set32(c,c.addr[x],v)
    if c.mode!='R':
        for k,v in zip(SYMS,(SCR,0,c.need,0,0,0)):set32(c,c.scratch[k],v)
    results=[];before_smoothing=None
    for op in ops:
        if op==1:before_smoothing=c.read(BITMAP,len(raw))
        before=c.calls
        args=(rows,0x55443322)if op==0 else (rows,)
        ret=c.call(ROOT[op],args=args,pop=len(args),clobber=op,limit=150000)&255
        c.tally[str(op)]+=c.calls-before
        check(c.read(BITMAP-64,64)==b'Q'*64and c.read(BITMAP+len(raw),64)==b'V'*64,'whole bitmap bounds')
        check([get32(c,c.addr[x])for x in GLOBALS]==[fmt,w,h,size*w,BITMAP],'actual unchanged globals')
        results.append((ret,c.read(BITMAP,len(raw))))
    used=fmt==26 and 1 in ops
    if c.mode=='R':
        check(c.events==(['lock','alloc','unlock','copy','lock','free','unlock'] if used else []),'original explicit scratch events')
        events=dict(allocations=int(used),bytes=c.need if used else 0,locks=2 if used else 0,unlocks=2 if used else 0)
    else:
        events=dict(allocations=int(get32(c,c.scratch['_scratch_size'])>0),bytes=get32(c,c.scratch['_scratch_size']),locks=get32(c,c.scratch['_lock_count']),unlocks=get32(c,c.scratch['_unlock_count']))
        check(events==dict(allocations=int(used),bytes=c.need if used else 0,locks=2 if used else 0,unlocks=2 if used else 0)and get32(c,c.scratch['_scratch_live'])==0,'native bounded scratch lifecycle')
    check(get32(c,c.addr[GUARD]+44)==0 and c.read(SCR-32,32)==b'C'*32 and c.read(SCR+c.need-1,33)==b'C'*33,'scratch guards and balance')
    if used:check(c.read(SCR,c.need-1)==before_smoothing[:c.need-1],'actual copied original bitmap')
    return results,events
def run(seed,n):
    _,cs=start()
    for c in cs.values():configure(c)
    r=keyed(seed,'full glyph raster');diff={};dig={m:hashlib.sha256()for m in cs};counts=Counter();events={m:Counter()for m in cs}
    for j in range(n):
        fmt=(21,25,26,22)[j%4];w,h=[(2,2),(3,4),(5,5),(8,12),(17,9)][(j//4)%5]
        rows=[0,1,2,h//2,h][(j//20)%5]
        rows=min(rows,h);ops=[(0,),(2,),(0,2),(1,2),(0,1,2)][(j//100)%5]
        size=2 if fmt in (25,26)else 4;sh={21:24,25:15,26:12,22:24}[fmt];maxa=(1<<(size*8-sh))-1
        vals=[]
        for idx in range(w*h):
            x,y=idx%w,idx//w;alpha=r.choice([0,0,1,maxa,r.randrange(maxa+1)])
            if 1 in ops and (x in (0,w-1)or y in (0,h-1,rows-1)):
                alpha=0 if ops[0]==0 else maxa
            vals.append(r.randrange(1<<sh)|(alpha<<sh))
        raw=b''.join(v.to_bytes(size,'little')for v in vals)
        expected=[];current=raw
        for op in ops:
            ret,after=oracle(fmt,w,h,rows,size,current,op)
            if op==1:counts['changed_alpha']+=sum(after[i:i+size]!=current[i:i+size]for i in range(0,len(raw),size))
            expected.append((ret,after));current=after
        counts['pixels']+=len(ops)*w*h;counts['format_'+str(fmt)]+=1
        for m,c in cs.items():
            got,ev=run_one(c,fmt,w,h,rows,size,raw,ops)
            check(m!='R'or got==expected,'independent native oracle')
            if got!=expected:diff.setdefault('raster',{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
            events[m].update(ev);dig[m].update(repr((got,ev)).encode())
    actual={m:c.calls for m,c in cs.items()}
    check(all(actual[m]==sum(c.tally.values())for m,c in cs.items()),'actual native counts')
    return dict(summary=dict(roots=3,cases=n,invocations=sum(actual.values()),failures=len(diff)),differences=diff,details=dict(calls=actual,operations={m:dict(c.tally)for m,c in cs.items()},events={m:dict(v)for m,v in events.items()},counts=dict(counts),coverage={m:{hex(a):len(v)for a,v in c.cover.items()}for m,c in cs.items()},digests={m:v.hexdigest()for m,v in dig.items()},scope='Real ungraded peer raster operations; original heap and copy boundaries are explicit, candidate bounded allocation/lock functions execute. Normal valid outlined bitmaps, no GDI import equivalence.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
