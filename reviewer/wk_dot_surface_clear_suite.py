"""Check actual device command calls and state before, during and after each callback.
Only the five declared virtual methods are simulated. No graphics API is loaded."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
A=DATA+256
SIZE=0x4200
SYS=0x400
SURF=0x1200
MATRIX=0x1400
OBJECT=0x1600
VTABLE=0x1700
DESC=0x1a00
TEX=0x2300
DIM=0x2c00
COUNT=A+0x64c0f64
RES=A+0x64c0780
RING=A+0x80c0f68
PORTS=0x3500000
DEVICE=0x62bb48
FORMAT=0x62bc2c
ANIM=0x5d19bc
ARGS={23:9,44:3,57:3,83:5,89:2}
STATES={'state14_on':(14,1),'state14_off':(14,0),'state28_on':(28,1),'state28_off':(28,0)}
def context(buf,remote,at=-1):
    return tuple([get(buf,x)for x in (0xc0,0xc4,0xc8,SYS+0xbcc,SYS+0xbd0)]+[get(remote[COUNT]),get(remote[RING],4),0 if at<0 else get(buf,at+0x14)])
def initial(r,j,k):
    buf=bytearray(r.randbytes(SIZE));addr=A+OBJECT
    put(buf,OBJECT,A+VTABLE);put(buf,SYS+8,addr)
    for i in range(90):put(buf,VTABLE+4*i,PORTS+i*8 if i in ARGS else 0)
    put(buf,0xc0,r.choice([0,1,MASK,35,r.getrandbits(32)]))
    for p in [0xbcc,0xbd0]:put(buf,SYS+p,r.choice([0,1,-1,22]))
    pending=r.choice([0,0,1,7,4095,0x80000000,MASK])
    fr=r.choice([21,21,0,19,23]);begin=A+0x3800;current=A+0x39a0
    remote={COUNT:word(pending),RES:bytes(4*256),RING:word(current)+word(begin)}
    manager=0 if k=='set_transforms' and j%3==0 else A
    outcomes=[r.choice([0,0,0x80004005,1,r.getrandbits(32)])for _ in range(40)]
    if k=='refresh_targets':
        slots=r.sample(range(64),j%5)
        for ix,number in enumerate(slots):
            head=DESC+ix*0x240;texture=TEX+ix*0x120
            remote[RES]=paint(remote[RES],number*4,A+head)
            count=r.choice([-1,0,1,2,5,8])
            put(buf,head+0x214,count);put(buf,head+0x228,A+texture)
            for i in range(count):
                t=texture+24*i;pt=DIM+ix*0x100+20*i
                put(buf,t+0x10,A+pt)
                struct.pack_into('<HH',buf,pt+10,r.randrange(65536),r.randrange(65536))
        # Nonempty out-of-range sentinel just after the 64th resource.
        remote[RES]=paint(remote[RES],64*4,0xdeada000)
    out=buf.copy();post=remote.copy()
    expect=[]
    def invoke(slot,*args):
        tex=args[-2]-A if slot==23 else -1
        expect.append((slot,(addr,*args),context(out,post,tex)))
        ret=outcomes[len(expect)-1]
        if slot==23 and ret<0x80000000:put(out,tex,A+0x3f00+4*len(expect))
        return ret
    def flush():
        if not pending:return
        invoke(89,0x144);invoke(83,4,pending*2&MASK,begin,28)
        put(out,0xc0,get(out,0xc0)+1);post[RING]=word(current)*2;post[COUNT]=word(0)
    def create(at,w,h):
        put(out,at+0x14,get(out,at+0x14)|1)
        invoke(23,w,h,1,1,21,0,A+at,0);put(out,at+12,4 if fr==21 else 2)
    args=();cx=A+SYS;ret=None
    if k=='flush':cx=A;flush()
    elif k=='set_transforms':
        args=(A+MATRIX,)
        if manager:flush()
        invoke(44,2,A+MATRIX+0x60);invoke(44,3,A+MATRIX+0xa0)
        if manager:out[0xc4:0xcc]=buf[MATRIX+0x14c:MATRIX+0x154]
    elif k=='create_target':
        args=(A+SURF,r.randrange(65536),r.randrange(65536))
        create(SURF,*args[1:]);ret=0
    elif k=='refresh_targets':
        for index in range(64):
            head=get(remote[RES],4*index)
            if not head:continue
            total=signed(get(buf,head-A+0x214))
            for i in range(total):
                t=get(buf,head-A+0x228)-A+i*24
                if get(buf,t+0x14)&1:
                    pt=get(buf,t+0x10)-A
                    create(t,*struct.unpack_from('<HH',buf,pt+10))
    elif k=='set_state':
        args=(r.getrandbits(32),r.getrandbits(32))
        flush();ret=invoke(57,*args)
    elif k in STATES:
        state,value=STATES[k];field=SYS+(0xbd0 if state==14 else 0xbcc)
        if get(buf,field)==value:ret=0
        else:
            flush();put(out,field,value);ret=invoke(57,state,value)
    else:raise ValueError(k)
    return buf,remote,out,post,dict(ecx=cx,args=args),expect,ret,manager,fr,outcomes
def setup(c):
    for offset in {k&~4095 for k in [COUNT,RES,RING]}:c.v.mem_map(offset,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(PORTS,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.v.mem_write(PORTS,b'\xcc'*4096)
    c.v.mem_write(c.addr[DEVICE],word(A+OBJECT))
    c.bad=[];c.signals=[]
    def guard(v,k,p,n,val,raw):
        if STACK-65536<=p and p+n<=STACK:return
        if not any(t<=p and p+n<=t+length for t,length in [(A,SIZE),(COUNT,4),(RING,8)]):c.bad.append([hex(p),n])
    def method(v,p,n,i):
        sp=v.reg_read(SP)
        args=struct.unpack('<'+'I'*ARGS[i],c.read(sp+4,4*ARGS[i]))
        check(args[0]==A+OBJECT,'different device')
        at=args[-2]-A if i==23 else -1
        check(at==-1 or 0<=at<=SIZE-24,'unexpected output address')
        before=context(c.read(A,SIZE),{COUNT:c.read(COUNT,4),RING:c.read(RING,8)},at)
        c.signals.append((i,args,before))
        value=c.responses[len(c.signals)-1]
        if i==23 and value<0x80000000:c.write(args[-2],word(A+0x3f00+4*len(c.signals)))
        v.reg_write(CX,0x33330000|i);v.reg_write(DX,0xbbbb0000|i)
        v.reg_write(AX,value);v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,get(c.read(sp,4)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for i in ARGS:
        p=PORTS+i*8;c.v.hook_add(UC_HOOK_CODE,method,i,begin=p,end=p)
        c.addr[p]=p
def bundle(d,extra,ret,call):
    return bytes(d)+b''.join(extra.values())+(b''if ret is None else word(ret))+repr(call).encode()
def test(seed,count):
    plan,cpus=start();errors={};obs={};total=0
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        if h in NEW_ROOTS or h in TRAIL_ROOTS or h in STRIP_ROOTS or h in ROTATIONS or h in CORNER_PAIR or h in SURFACE or int(h,16) in more.ROOTS or int(h,16) in dispatch.ALL or int(h,16) in disposal.ROOTS or int(h,16) in events.FRESH or int(h,16) in material.ROOTS or int(h,16) in tinted.EVERY:continue
        a=int(h,16);r=keyed(seed,h);k=row['details']['kind']
        stats=Counter();hashes={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();fails=0
        for j in range(count):
            src,remote,out,post,params,want,ret,manager,fmt,seq=initial(r,j,k)
            expected=bundle(out,post,ret,want);ref.update(expected);total+=1
            stats.update(str(t[0])for t in want);stats['noop']+=not want
            stats['with_failed_method']+=any(x>=0x80000000 for x in seq[:len(want)])
            for m,c in cpus.items():
                c.v.mem_write(c.addr[ANIM],word(manager));c.v.mem_write(c.addr[FORMAT],word(fmt))
                c.responses=seq;c.signals.clear()
                c.write(A,src)
                for p,d in remote.items():c.v.mem_write(p,d)
                result=c.call(a,**params,clobber=j)
                data=bundle(c.read(A,SIZE),{p:c.read(p,len(d))for p,d in remote.items()},None if ret is None else result,c.signals)
                hashes[m].update(data)
                if data!=expected or c.bad:
                    fails+=1
                    errors.setdefault(h,{}).setdefault(m,dict(frame=j,offset=mismatch(data,expected),expected=want[:4],observed=c.signals[:4],ret=[ret,result],outside=c.bad[:3]))
                    c.bad.clear()
        seen={}
        for m,c in cpus.items():
            allow=[(PORTS+8*i,1)for i in ARGS]
            if a!=0x4ca360:allow.append((0x4ca360,plan['procedures']['0x4ca360']['length']if m=='R' else c.img.procs[c.addr[0x4ca360]][0][1]))
            seen[m]=c.seen(a,row['length']if m=='R'else c.img.procs[c.addr[a]][0][1],allow)
        obs[h]=dict(cases=count,failures=fails,models=row['details']['models'],paths=stats,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},blocks=seen,
                    same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(cases=total,invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(q['failures']for q in obs.values()),modeled=sorted(ARGS)),observations=obs,differences=errors)

import dispatch_queue_probe as more

import shifts_ieee as dispatch
import teardown_probe as disposal
import screen_tasks_probe as events
import materials_probe as material
import tinted_probe as tinted
def joined(seed,count,n,big,more_count,releases,tasks,submissions,colors):
    old=test(seed,count)
    messages=more.run(seed,n,big)
    screen=dispatch.run(seed,more_count)
    parts=[old,messages,screen,disposal.run(seed,releases),events.root_test(seed,tasks),material.exercise(seed,submissions),tinted.run(seed,colors)]
    check([len(q['observations'])for q in parts]==[9,12,13,25,5,6,7],'prior root sets')
    all_obs={h:v for q in parts for h,v in q['observations'].items()}
    check(len(all_obs)==77 and all_obs.keys()==load('plan')['procedures'].keys()-NEW_ROOTS-TRAIL_ROOTS-STRIP_ROOTS-ROTATIONS-CORNER_PAIR-SURFACE,'incomplete module')
    return dict(observations=all_obs,differences={h:v for q in parts for h,v in q['differences'].items()},
        summary={k:sum(q['summary'][k] for q in parts)for k in ('cases','roots','invocations','failures')},
        parts=[q['summary']for q in parts])

import wk_quads_probe as fresh
NEW_ROOTS=set(['0x4c7410', '0x4c81e0', '0x4c8700', '0x4c8740', '0x4c8cb0', '0x4c8cf0', '0x4c8d30', '0x4c92d0'])
def together(seed,*params):
    old=joined(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-TRAIL_ROOTS-STRIP_ROOTS-ROTATIONS-CORNER_PAIR-SURFACE,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_trail_views_probe as views
TRAIL_ROOTS={'0x4daf00','0x4dc440','0x404230','0x404050'}
def aggregate(seed,*params):
    base=together(seed,*params[:-2]);v=views.direct(seed,*params[-2:])
    obs=base['observations']|v['observations'];s={k:base['summary'][k]+v['summary'][k]for k in ('cases','roots','invocations','failures')}
    check(set(v['observations'])==TRAIL_ROOTS and obs.keys()==load('plan')['procedures'].keys()-STRIP_ROOTS-ROTATIONS-CORNER_PAIR-SURFACE and len(obs)==s['roots'],'missing cases')
    return dict(observations=obs,summary=s,prior=base,added=v['summary'],differences=base['differences']|v['differences'])

import wk_ribbon_views_probe as strip
STRIP_ROOTS={'0x4db170','0x4db450'}
def render_all(seed,*params):
    old=aggregate(seed,*params[:-1]);z=strip.direct(seed,params[-1])
    obs=old['observations']|z['observations']
    counts={k:old['summary'][k]+z['summary'][k]for k in ('cases','invocations','roots','failures')}
    check(z['observations'].keys()==STRIP_ROOTS and len(obs)==counts['roots']and obs.keys()==load('plan')['procedures'].keys()-ROTATIONS-CORNER_PAIR-SURFACE,'lost entry')
    return dict(summary=counts,prior=old,observations=obs,added=z['summary'],differences=old['differences']|z['differences'])

import wk_rotation_direct_count as live
ROTATIONS={'0x404ae0','0x4c8780','0x4ca2e0','0x50fe60'}
def joined_rotations(seed,*params):
    prev=render_all(seed,*params[:-1]);new=live.direct(seed,params[-1])
    obs=prev['observations']|new['observations']
    check(not prev['observations'].keys()&ROTATIONS and new['observations'].keys()==ROTATIONS and obs.keys()==load('plan')['procedures'].keys()-CORNER_PAIR-SURFACE,'unexpected procedures')
    summary={k:prev['summary'][k]+new['summary'][k]for k in ('roots','invocations','cases','failures')}
    return dict(summary=summary,prior=prev,observations=obs,added=new['summary'],measured_calls=new['measured_calls'],differences=prev['differences']|new['differences'])

import wk_dot_corner_pair_probe as points
CORNER_PAIR={'0x4c8c30','0x4c8c70'}
SURFACE={'0x4cb160'}
def joined_points(seed,*params):
    old=joined_rotations(seed,*params[:-1]); new=points.direct(seed,params[-1])
    a=old['observations'];b=new['observations']
    check(set(b)==CORNER_PAIR and not (set(a)&set(b)) and set(a)|set(b)==set(load('plan')['procedures'])-SURFACE,'all registered roots')
    return dict(prior=old,added=new['summary'],observations=a|b,differences=old['differences']|new['differences'],summary={k:old['summary'][k]+new['summary'][k] for k in ('roots','invocations','cases','failures')})

import wk_dot_surface_clear_probe as wipe
def joined_surface(seed,*params):
    old=joined_points(seed,*params[:-1]); new=wipe.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==SURFACE and not (set(a)&set(b)) and set(a)|set(b)==set(load('plan')['procedures']),'all registered roots')
    return dict(prior=old,added=new['summary'],summary={k:old['summary'][k]+new['summary'][k] for k in ('roots','invocations','cases','failures')},observations=a|b,differences=old['differences']|new['differences'])
if __name__=='__main__':print(json.dumps(joined_surface(sys.argv[1],*map(int,sys.argv[2:]))))
