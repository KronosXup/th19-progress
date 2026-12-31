"""Actual native non-consuming position and integer readers; true retail receiver vs modeled candidate virtual boundary."""
import sys,json,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_INVALID
HF=0x50d140;HI=0x50d230;GI=0x4fd720;GF=0x4fc530
E=DATA+0x1000;C=DATA+0x8000;F=DATA+0x15000;ARC=DATA+0x19000;ENT=DATA+0x1a000;SECT=DATA+0x1c000;V=DATA+0x1e000;OUT=DATA+0x1e100;PARAM=DATA+0x1e300;LEN=0x1f000;TI=0x3500000;TF=TI+0x100
WIDTH={HF:236,HI:172}
def putx(v,f):
    sign=1 if math.copysign(1.,f)<0 else 0;frac,ex=math.frexp(abs(f));mant=int(frac*2**64) if frac else 0
    v.reg_write(x.UC_X86_REG_FPSW,7<<11);v.reg_write(x.UC_X86_REG_FPTAG,0x3fff);v.reg_write(x.UC_X86_REG_FP7,(mant,(ex+16382 if frac else 0)|(sign<<15)))
def setup(c):
    c.events=[];c.entries=[];c.cover={a:set()for a in WIDTH}
    if c.mode!='R':
        c.v.mem_map(TI,4096,UC_PROT_READ|UC_PROT_EXEC);c.packet=c.img.symbols['_decode_spawn_parameters'];c.addr[c.packet]=c.packet
    def cb(v,pc,n,h):
        sp=v.reg_read(SP);cid=signed(get(c.read(sp+4,4)));check(v.reg_read(CX)==C,'actual owner dispatch');c.events.append((h,cid))
        if c.mode=='R':return
        if h==GI:v.reg_write(AX,get(c.read(C+0x14cc,4))if cid==-9985 else 0)
        else:putx(v,single(get(c.read(C+0x14ec,4)))if cid==-9935 else 0.)
        v.reg_write(IP,get(c.read(sp,4)));v.reg_write(SP,sp+8)
    def entry(v,pc,n,h):
        sp=v.reg_read(SP);check(v.reg_read(CX)==E,'true native receiver')
        arg=v.reg_read(X0+2)&MASK if h==HF else get(c.read(sp+8,4))
        c.entries.append((h,get(c.read(sp+4,4)),arg))
    for h,where in ((GI,GI if c.mode=='R'else TI),(GF,GF if c.mode=='R'else TF)):c.v.hook_add(UC_HOOK_CODE,cb,h,begin=where,end=where)
    for h in WIDTH:c.v.hook_add(UC_HOOK_CODE,entry,h,begin=c.addr[h],end=c.addr[h])
def fixture(seed,j,slots,kinds):
    rng=keyed(seed,'operand-'+str(j));raw=bytearray(rng.randbytes(LEN));top=0xf00;base=0x84;section=j%3;pos=(j*13%59)*4;mask=0
    def wr(a,u):put(raw,a-DATA,u)
    for a,b in ((E+0x55c8,C),(C+12,F),(F+0x1018,C),(C+0x1218,ARC),(ARC+0x20c,ENT),(ENT+8*section+4,SECT),(F+4,section),(F+8,pos),(F+0x100c,top),(F+0x1010,base)):wr(a,b)
    ins=SECT+16+pos;values=[];methods=[];wants=[];events=[]
    for slot,kind in zip(slots,kinds):
        floating=slot<3
        if kind:
            mask|=1<<slot
        if kind==0:
            choices=[fbits(-0.),fbits(0.),fbits(-15.25),0x7fc20088,fbits(1e8),0x7f800000,0xff800000,1,0x80000001]
            op=choices[j//3%len(choices)]if floating else rng.getrandbits(32);method='literal';out=op
        elif kind==1:
            ix=slot*4;op=fbits(ix+(.875 if j&1 else 0.))if floating else ix;out=rng.getrandbits(32);wr(F+12+base+ix,out);method='local'
        elif kind in (2,3,4,5,6):
            off=-100 if kind==2 else (-1 if kind==3 else -(9+slot*4));op=fbits(off)if floating else off
            typ=ord('i')if kind in (2,4)else ord('f')if kind in (3,5)else ord('?')
            rval=keyed(seed+'-'+str(j),str(off));bits=fbits(rval.randrange(-1024,1024)+.625)if typ==ord('f')else (rval.randrange(-20000000,20000000)&MASK)
            if kind==2 and bits==0:bits=123
            a=F+12+top+off*8;wr(a,typ);wr(a+4,bits);method='tag'+chr(typ)
            out=fbits(float(signed(bits)))if floating and typ==ord('i') else int(single(bits))&MASK if not floating and typ==ord('f')else bits
        else:
            cid=(-9935 if floating else -9985)if kind==7 else (-123 if (j&1 or not floating)else 0)
            op=fbits(-.5 if floating and cid==0 else float(cid))if floating else cid
            val=keyed(seed+'-'+str(j),str(cid)).randrange(-4383,4383);a=C+0x14ec if floating else C+0x14cc
            if kind==7:wr(a,fbits(val+.25)if floating else val)
            out=get(raw,a-DATA)if kind==7 else fbits(0.)if floating else 0
            method='system-native'if kind==7 else 'system-default';events.append((GF if floating else GI,cid))
        values.append(op&MASK);wants.append(out&MASK);methods.append(method)
    wr(ins+8,mask)
    for j,v in enumerate(values):wr(PARAM+4*j,v)
    return bytes(raw),values,wants,methods,events
def prepare(c,data):
    c.write(DATA,data);c.v.mem_write(C,word(0x5a852c if c.mode=='R'else V))
    if c.mode!='R':c.v.mem_write(V+8,word(TI));c.v.mem_write(V+16,word(TF))
    c.events=[];c.entries=[]
    return c.read(DATA,LEN)
def one(c,h,slot,k,j):
    c.blocks.clear()
    if h==HF:c.call(h,ecx=E,args=(slot,),fp=(0,0,k),clobber=j,limit=30000);v=c.v.reg_read(X0)&MASK
    else:v=c.call(h,ecx=E,args=(slot,k),clobber=j,limit=30000)
    a=c.addr[h];width=WIDTH[h] if c.mode=='R'else c.img.procs[a][0][1]
    c.cover[h].update((p-a,n)for p,n in c.blocks if a<=p<a+width)
    return v
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():setup(c)
    obs={};diff={}
    for h in WIDTH:
        ds={m:hashlib.sha256()for m in cs};hist=Counter();counts={m:Counter()for m in cs};bad={}
        for j in range(n):
            slot=1+j%2 if h==HF else 3+j%3
            data,vals,wants,methods,events=fixture(seed+hex(h),j,(slot,),(j%9,))
            k=vals[0];hist.update(methods)
            for m,c in cs.items():
                pre=prepare(c,data);v=one(c,h,slot,k,j);got=(v,c.events,c.entries)
                exp=(wants[0],events,[(h,slot,k)])
                check(c.read(DATA,LEN)==pre,'no operand stack consumption or other data changes')
                if m=='R':check(got==exp,'actual original typed prediction')
                elif got!=exp:
                    b=bad.setdefault(m,dict(first=j,n=0));b['n']+=1
                ds[m].update(repr(got).encode());counts[m]['virtual_calls']+=len(c.events);counts[m]['entries']+=len(c.entries)
        blocks={m:dict(body=WIDTH[h] if m=='R'else c.img.procs[c.addr[h]][0][1],blocks=sorted(c.cover[h]),covered=len({i for a,n in c.cover[h]for i in range(a,a+n)}))for m,c in cs.items()}
        dig={m:v.hexdigest()for m,v in ds.items()};key=hex(h)
        if bad:diff[key]=bad
        if not control:
            check(not bad and len(set(dig.values()))==1,'actual native and typed outputs')
            check(blocks['R']['covered']==WIDTH[h]-5,'actual live reference domain covers all but invalid-instruction jump')
            if h==HF:check(blocks['R']==blocks['A']==blocks['B'],'true identical floating instruction paths')
        obs[key]=dict(cases=n,failures=sum(v['n']for v in bad.values()),expected=dig['R'],hashes=dig,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_events={m:dict(c)for m,c in counts.items()},paths=dict(hist),models=['Actual native frame and stack addressing with real retail virtual slot and candidate explicitly bounded virtual result for two known/default IDs. Live instruction required; missing instruction faults separately.'])
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())),observations=obs,differences=diff)
def packet(seed,n):
    _,cs=start()
    for c in cs.values():setup(c)
    ds={m:hashlib.sha256()for m in cs};count={m:Counter()for m in cs}
    for j in range(n):
        slots=tuple(range(1,6));ks=tuple((j+3*slot)%9 for slot in slots);data,vals,wants,methods,events=fixture(seed+'-packets',j,slots,ks)
        expected_entries=[(HF if s<3 else HI,s,v)for s,v in zip(slots,vals)]
        for m,c in cs.items():
            pre=prepare(c,data);want=bytearray(pre[OUT-DATA:OUT-DATA+84])
            for off,v in zip((0,4,20,12,16),wants):put(want,off,v)
            if m=='R':
                actual=[one(c,HF if s<3 else HI,s,k,j)for s,k in zip(slots,vals)]
                check(actual==wants and c.read(DATA,LEN)==pre,'actual retail five direct operand calls')
                final=bytes(want)
            else:
                c.call(c.packet,args=(E,OUT,PARAM),pop=0,limit=25000,clobber=j)
                final=c.read(OUT,84);exp=bytearray(pre);exp[OUT-DATA:OUT-DATA+84]=want
                check(c.read(DATA,LEN)==exp and final==want,'actual whole native packet writer')
            check(c.entries==expected_entries and c.events==events,'actual five call identities and true virtual order')
            count[m]['float']+=2;count[m]['int']+=3;count[m]['virtual']+=len(c.events)
            ds[m].update(final);ds[m].update(repr(c.entries).encode());ds[m].update(repr(c.events).encode())
    hashes={m:d.hexdigest()for m,d in ds.items()};check(len(set(hashes.values()))==1,'actual full packet')
    return dict(summary=dict(roots=2,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(hashes=hashes,actual={m:dict(v)for m,v in count.items()}))
def invalid(seed,n):
    _,cs=start();events={m:Counter()for m in cs};details={m:[]for m in cs}
    for c in cs.values():
        setup(c);c.invalid=[]
        def fail(v,typ,addr,size,value,c):
            c.invalid.append((addr,size,v.reg_read(IP)));return False
        c.v.hook_add(UC_HOOK_MEM_INVALID,fail,c)
    for j in range(n):
        h=HF if j%2==0 else HI;slot=1 if h==HF else 3
        data,vals,_,_,_=fixture(seed+'-invalid',j,(slot,),(0,));b=bytearray(data);put(b,F-DATA+(8 if j%4<2 else 4),MASK)
        for m,c in cs.items():
            pre=prepare(c,bytes(b));c.invalid.clear()
            try:one(c,h,slot,vals[0],j)
            except ValueError as e:check('UNMAPPED' in str(e),'unrelated error '+str(e))
            else:raise ValueError('missing instruction unexpectedly returned')
            check(len(c.invalid)==1 and c.invalid[0][:2]==(8,2)and c.read(DATA,LEN)==pre and not c.events,'actual null instruction dereference')
            p=c.addr[h];off=c.invalid[0][2]-p
            events[m][hex(h)]+=1;details[m].append([hex(h),j%4,8,2,off])
    check(details['R']==details['A'],'float/int fault identity A')
    # The integer's real body is not matched; if its null-path EIP differs retain raw detail while requiring same memory fault.
    for z in zip(details['R'],details['B']):
        check(z[0][:4]==z[1][:4],'same invalid read')
    return dict(summary=dict(roots=2,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(invalid_reads={m:dict(v)for m,v in events.items()},actual_faults=details,scope='Real invalid absent-instruction access is expected fault, no low page mapped or synthetic success.'))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
