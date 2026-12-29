"""Compare the animation object trees and queue state. No renderer, device, game startup or audio data."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
POOL=DATA+0x4000
OBJECTS=POOL+0x754
LINKS=POOL+0x5000
PANEL=POOL+0x6000
SCENE=POOL+0x6800
HANDLE=POOL+0x7000
DEVICE=DATA+0x20000
VTABLE=DEVICE+0x3000
GATE=DATA+LIMIT-4096
REQUEST=DATA+0x30000
def data(c,a,v):
    check(not c.img.code(a) and any(s.Characteristics&0x80000000 and c.img.base+s.VirtualAddress<=a<=c.img.base+s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData)-len(v) for s in c.img.pe.sections),'unexpected global')
    c.v.mem_write(a,bytes(v))
def setup(c,plan):
    records={}
    for h,d in plan['anchors'].items():
        a=c.addr[int(h,16)]
        if 'required_digest'in d:
            check(sha(c.read(a,d['width']))==d['required_digest'],'lookup byte drift')
            if c.mode!='R':check([n for _,n in c.img.procs[a]]==[170] and min(p-a for p in c.img.starts if p>a)==176,'lookup boundaries')
            records[h]=d['required_digest']
        if 'field_width' in d:
            vals=b''.join(c.read(a+i*d['stride'],d['field_width']) for i in range(d['count']))
            check(sha(vals)==d['field_sha256'],'bad metadata')
            records[h]=sha(vals)
            c.lifetimes=list(struct.unpack('<90h',vals))
    data(c,c.addr[0x5d19bc],word(POOL));data(c,c.addr[0x5d1a50],word(SCENE))
    q=c.addr[0x62545c]-28
    check(q+0x1a84==c.addr[0x626ec4] and q+0x22f4==c.addr[0x627734] and c.read(q,0x22f4)==bytes(0x22f4),'wrong queue storage')
    c.queue=q
    # This group contains a real writable global. Restrict CPU writes to its own data pages.
    lo=q&~4095
    hi=(q+0x22f4+4095)&~4095
    check(any(section.Characteristics&0x80000000 and not section.Characteristics&0x20000000 and c.img.base+section.VirtualAddress<=lo and c.img.base+section.VirtualAddress+((max(section.Misc_VirtualSize,section.SizeOfRawData)+4095)&~4095)>=hi for section in c.img.pe.sections),'queue not writable data')
    c.v.mem_protect(lo,hi-lo,UC_PROT_READ|UC_PROT_WRITE)
    c.bounds=(lo,c.read(lo,q-lo),q+0x22f4,c.read(q+0x22f4,hi-q-0x22f4))
    c.v.mem_protect(GATE,4096,UC_PROT_READ|UC_PROT_EXEC)
    def svc(vm,p,n,user):
        check(c.authorized and p in (GATE,GATE+64),'unauthorized callback')
        sp=vm.reg_read(SP);obj=get(c.read(sp+4,4));slot=(obj-DEVICE)//16
        check(slot in c.live and obj==DEVICE+slot*16,'wrong device')
        status=p==GATE
        if status:
            result=get(c.read(sp+8,4))
            check(STACK-4096<result<STACK,'status not on caller stack')
            vm.mem_write(result,word(c.live[slot]))
        c.events.append([slot,'status' if status else 'stop'])
        vm.reg_write(AX,0);vm.reg_write(SP,sp+(12 if status else 8));vm.reg_write(IP,get(c.read(sp,4)))
    c.v.hook_add(UC_HOOK_CODE,svc,begin=GATE,end=GATE+4095)
    c.write(VTABLE+0x24,word(GATE));c.write(VTABLE+0x48,word(GATE+64));c.authorized=False
    return records
def make_tree(r,case,kind):
    item=bytearray(r.randbytes(0x7200))
    def change(p,v):put(item,p-POOL,v)
    for k in range(2):
        change(POOL+0x714+32*k,0);change(POOL+0x71c+32*k,0)
    nr=9
    ids=[(k+1)<<16|k for k in range(nr)]
    slots=[OBJECTS+0x64c*k for k in range(nr)]
    active=[k not in (6,7) for k in range(nr)]
    for k,obj in enumerate(slots):
        change(obj+0x4d8,ids[k]);item[obj-POOL+0x644]=int(active[k])
        change(obj+0x540,0);item[obj-POOL+0x4b5]=r.randrange(2)
    ids[7]=0x42ffff;ids[8]=0x91ffff
    for k in (7,8):change(slots[k]+0x4d8,ids[k])
    change(POOL+0x714+(case%2)*32+8*(case//2%2),LINKS+256)
    change(LINKS+256,slots[7]);change(LINKS+260,LINKS+264);change(LINKS+264,slots[8]);change(LINKS+268,0)
    children={i:[]for i in range(nr)}
    for i in range(1,nr):
        if case%8==0:continue
        p=0 if case%8==1 else i-1 if case%8==2 else r.randrange(i)
        children[p].append(i)
        obj=slots[p];link=LINKS+i*8
        change(link,slots[i]);change(link+4,get(item,obj+0x540-POOL));change(obj+0x540,link)
    valid={ids[k]:k for k in range(nr) if active[k] or k==7}
    choices=[0,ids[0],ids[3],ids[6],ids[7],ids[8],0x1234ffff,0x780002]
    argv=();ptr=slots[0];to_change=set()
    def follow(i):
        if i in to_change:return
        to_change.add(i)
        for t in children[i]:follow(t)
    if kind=='mark':
        ptr=POOL;argv=(0 if case%4==3 else slots[0],)
        if argv[0]:follow(0)
    elif kind=='release':
        ptr=HANDLE;key=choices[case%len(choices)];change(HANDLE,key)
        if key in valid:follow(valid[key])
    elif kind in ('hide_panel','hide_pair'):
        ptr=PANEL if kind=='hide_panel' else 0
        locs=[PANEL+0x40+4*k for k in range(20)] if kind=='hide_panel' else [SCENE+0x5c,SCENE+0xc8]
        for a in locs:
            key=r.choice(choices) if case%7 else 0
            change(a,key)
            if key in valid:follow(valid[key])
    else:follow(0)
    wanted=item.copy()
    if kind=='release':put(wanted,HANDLE-POOL,0)
    for i in to_change:
        p=slots[i]-POOL
        if kind in ('mark','release'):put(wanted,p+0x578,1)
        else:wanted[p+0x4b5]=int(kind=='show')
    return item,wanted,ptr,argv
def request(r,j,limits):
    buf=bytearray(r.randbytes(0x22f4));pos=j%13;num=(j//13)%90;value=r.getrandbits(32)
    for slot in range(12):put(buf,28+520*slot,(num+slot+1)%90)
    if pos<12:
        p=28+520*pos
        put(buf,p,num if (j//1170)%6 else -1)
        put(buf,p+4,[0,1,59,60,61,MASK][(j//1170)%6])
    out=buf.copy()
    if pos<12:
        if get(buf,p)==MASK:
            put(out,p,num);put(out,p+4,1);put(out,p+8,value);put(out,0x1a88+num*24,limits[num])
        elif (n:=get(buf,p+4))<60:
            put(out,p+8+4*n,value);put(out,p+4,n+1)
    return buf,out,(num,value)
def silence(r,j):
    raw=bytearray(r.randbytes(0x22f4));live={}
    for i in range(90):
        enabled=j%4==1 or (j%4>1 and r.getrandbits(2)==0)
        put(raw,0x1a84+24*i,DEVICE+16*i if enabled else 0)
        if enabled:live[i]=r.getrandbits(32)
    out=raw.copy();put(out,28,MASK)
    for i in range(90):put(out,0x1a84+24*i+20,live.get(i,0)&1)
    return raw,out,live
def exercise(seed,count):
    plan,cpus=start()
    anchors={k:setup(c,plan)for k,c in cpus.items()};check(anchors['R']==anchors['A']==anchors['B'],'anchor checks')
    totals=collections.Counter();results={};differences={}
    for h,row in plan['procedures'].items():
        if h not in ('0x413680', '0x416c20', '0x4bb8d0', '0x4cb3d0', '0x4cb420', '0x4cb450', '0x4cb710', '0x50fc90'):continue
        a=int(h,16);kind=row['details']['kind'];r=keyed(seed,h)
        traces={m:hashlib.sha256()for m in cpus}
        def hook(c,mode):
            p=c.addr[a];size=row['length'] if mode=='R' else c.img.procs[p][0][1]
            def inspect(v,q,n,user):traces[mode].update(struct.pack('<HB',q-p,n))
            return c.v.hook_add(UC_HOOK_CODE,inspect,begin=p,end=p+size-1)
        hooks={m:hook(c,m)for m,c in cpus.items()}
        rounds=7020 if kind=='request' else min(count,256) if kind=='silence' else count
        digest={k:hashlib.sha256() for k in cpus};expected=hashlib.sha256()
        services=0;entire=0
        for j in range(rounds):
            red=r.randbytes(32)
            if kind=='request':
                buf,out,argv=request(r,j,cpus['R'].lifetimes);ptr=REQUEST
            elif kind=='silence':
                buf,out,active=silence(r,j);ptr=0;argv=()
            else:buf,out,ptr,argv=make_tree(r,j,kind)
            expected.update(out)
            for k,c in cpus.items():
                start_at=REQUEST if kind=='request' else POOL
                if kind=='silence':
                    c.authorized=True;c.events=[];c.live=active
                    for p in active:c.write(DEVICE+p*16,word(VTABLE))
                    start_at=c.queue
                    data(c,c.queue,buf)
                else:c.write(start_at-16,red[:16]+buf+red[16:])
                c.call(a,ptr,args=argv,clobber=j,limit=50000)
                actual=c.read(start_at,len(buf));digest[k].update(actual)
                if kind=='silence':
                    check(c.events==[[p,call] for p in active for call in ('status','stop')],'unexpected virtual call')
                    c.authorized=False;services+=len(c.events)
                    if not active:entire+=1
                    c.blocks={(q,n) for q,n in c.blocks if q not in (GATE,GATE+64)}
                else:
                    check(c.read(start_at-16,16)==red[:16] and c.read(start_at+len(buf),16)==red[16:],'guard changed')
                if actual!=out:differences.setdefault(h,dict(mode=k,index=j,first=mismatch(out,actual)))
            totals[kind]+=1
        ordered={m:v.hexdigest()for m,v in traces.items()}
        for k,c in cpus.items():c.v.hook_del(hooks[k])
        visits={}
        for k,c in cpus.items():
            # Measure execution against the independently observed body in every image.
            # PDB length is checked separately and can include a trailing INT3 after a non-returning call.
            n=load('retail' if k=='R' else k)['observed'][hex(c.addr[a])]['n']
            allow=[(0x4cb8b0,170),(0x4cb420,34),(0x4cb710,56)]
            visits[k]=c.seen(a,n,allow)
            q0,b0,q1,b1=c.bounds
            check(c.read(q0,len(b0))==b0 and c.read(q1,len(b1))==b1,'neighboring data overwritten')
        hashes={m:v.hexdigest()for m,v in digest.items()}
        if any(u!=expected.hexdigest()for u in hashes.values()):differences.setdefault(h,dict(mismatch='digest'))
        results[h]=dict(cases=rounds,hashes=hashes,expected=expected.hexdigest(),models=['status','stop'] if services else [],service_calls=services,unmodeled_invocations=entire if services else rounds*3,executed=visits['R'],image_blocks=visits,instruction_paths=ordered,same_observed_blocks=visits['R']==visits['A']==visits['B'])
    return dict(summary=dict(roots=len(results),cases=sum(totals.values()),invocations=3*sum(totals.values()),service_dependent=[h for h,v in results.items()if v['models']],failures=len(differences),cases_by_type=totals),observations=results,differences=differences,anchors=anchors)
import panels_probe
def both(seed,count):
    prior=exercise(seed,count)
    added=panels_probe.run(seed,count)
    all_cases=prior['observations']|added['observations']
    check(len(prior['observations'])==8 and len(added['observations'])==7 and len(all_cases)==15 and all_cases.keys()==load('plan')['procedures'].keys(),'scene or selector missing')
    total={field:prior['summary'][field]+added['summary'][field] for field in ('cases','invocations','roots','failures')}
    check(total['invocations']==3*total['cases'],'incomplete selector')
    return dict(summary=total,observations=all_cases,differences=prior['differences']|added['differences'],
                parents=prior['summary'],new=added['summary'],anchors=prior['anchors'])
if __name__=='__main__':print(json.dumps(both(sys.argv[1],int(sys.argv[2]))))
