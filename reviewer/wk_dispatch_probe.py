"""Check the callback ABI and memory traffic up to the external event service.
Each image starts with a fresh object graph. No service state is supplied by another image.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_READ
from collections import Counter

ROOTS=(0x408330,0x408460,0x408640,0x408720,0x408830,0x408930,0x408a50,
       0x408b70,0x408c70,0x408d80,0x408e80,0x408f80,0x409100,0x409220,
       0x409330,0x409440,0x409560,0x409670)
SERVICE=0x4de910
SPECIAL=0x408720
SIZE=0x640
SERVICE_MODEL='4DE910 thiscall, observe ECX and four arguments, discard volatile registers and pop 16 argument bytes. Callee implementation outside test.'


def setup(c):
    records=load('retail' if c.mode=='R' else c.mode)['observed']
    c.sizes={a:records[hex(c.addr[a])]['n'] for a in ROOTS}

    def memory(vm,kind,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK: return
        check(DATA<=p and p+n<=DATA+SIZE,'object bounds')
        c.log.append(('read',p,n) if kind==UC_MEM_READ else ('write',p,n,value&MASK))

    def instruction(vm,p,n,_):
        if p==c.addr[SERVICE]:
            sp=vm.reg_read(SP)
            ret,*args=struct.unpack('<5I',c.read(sp,20))
            check(sp==c.entry_sp-24 and c.begin<=ret<c.end,'service stack')
            c.log.append(('service',vm.reg_read(CX),*args,get(c.read(c.state+0x4c,4))))
            vm.reg_write(AX,c.reply)
            vm.reg_write(CX,c.reply^0x405a97ef)
            vm.reg_write(DX,c.reply^0xb3a5921c)
            vm.reg_write(SP,sp+20)
            vm.reg_write(IP,ret)
            return
        check(c.begin<=p and p+n<=c.end,'instruction outside callback')
        if p==c.begin: c.entry_sp=vm.reg_read(SP)
        c.trace.append((p-c.begin,n))

    c.v.hook_add(UC_HOOK_CODE,instruction)
    c.v.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,memory)


def scenario(r,j,a,route):
    obj=DATA+0x40+4*r.randrange(48)
    owner=DATA+0x200+4*r.randrange(48)
    state=DATA+0x320+4*r.randrange(48)
    event=0 if j%4==0 else DATA+0x490+4*r.randrange(48)
    b=bytearray(r.randbytes(SIZE))
    put(b,obj+0x5c-DATA,owner)
    put(b,obj+0x60-DATA,event)
    put(b,owner+4-DATA,state)
    edge=(0,MASK,0x80000000,0x7fffffff)
    first,second=(edge[j//4],edge[j%4]) if j<16 else (r.getrandbits(32),r.getrandbits(32))
    current=get(b,state+0x44-DATA) if j>=4 else edge[j]
    put(b,state+0x44-DATA,current)
    pending=current if j%8==7 else current^(1<<r.randrange(32))
    put(b,state+0x4c-DATA,pending)
    expected=b.copy()
    log=[]
    if a==SPECIAL:
        log.extend([('read',obj+0x5c,4),('read',owner+4,4),('read',state+0x44,4),('write',state+0x4c,4,current)])
        put(expected,state+0x4c-DATA,current)
    log.extend([('read',obj+0x60,4),('service',obj,event,first,second,route,get(expected,state+0x4c-DATA))])
    return b,obj,state,(first,second),r.getrandbits(32)|1,log,bytes(expected)


def encode(buf,log,value):
    return buf+repr((log,value)).encode()


def test(seed,n):
    plan,cpus=start()
    check({int(h,16)for h,t in plan['procedures'].items()if t['details']['kind']=='shared_event_dispatch'}==set(ROOTS),'missing callback')
    for c in cpus.values():setup(c)
    obs={};errors={}
    for route,a in enumerate(ROOTS,20):
        h=hex(a);row=plan['procedures'][h]
        check(row['details']['route']==route and row['details']['pre_call_state_copy']==(a==SPECIAL),'route registration')
        r=keyed(seed,'dispatch/'+h)
        hashes={m:hashlib.sha256()for m in cpus}
        expected=hashlib.sha256()
        paths=Counter();bad=0;traces={}
        for j in range(n):
            b,obj,state,args,reply,log,after=scenario(r,j,a,route)
            want=encode(after,log,0);expected.update(want)
            paths['null_event' if j%4==0 else 'event']+=1
            if a==SPECIAL:paths['same_value' if j%8==7 else 'changed_value']+=1
            for m,c in cpus.items():
                c.begin=c.addr[a];c.end=c.begin+c.sizes[a];c.state=state;c.reply=reply
                c.log=[];c.trace=[];c.write(DATA,b)
                ret=c.call(a,obj,edx=reply^MASK,args=args,limit=64,clobber=j)
                actual=c.read(DATA,SIZE)
                seen=encode(actual,c.log,ret);hashes[m].update(seen)
                if seen!=want:
                    bad+=1
                    d=errors.setdefault(h,{}).setdefault(m,dict(count=0,first=dict(case=j,expected=log,
                        actual=c.log,returned=ret,byte_offset=mismatch(after,actual))))
                    d['count']+=1
                check(c.trace==traces.setdefault(m,c.trace),'unexpected data-dependent branch')
        blocks={}
        for m,c in cpus.items():
            pc=c.addr[a];size=c.sizes[a]
            body=sorted((p-pc,w) for p,w in c.blocks if pc<=p<pc+size)
            check(all(0<=p and p+w<=size for p,w in body),'block outside measured body')
            covered=len({i for p,w in traces[m] for i in range(p,p+w)})
            check(covered==size and len({i for p,w in body for i in range(p,p+w)})==size,'missing instructions')
            blocks[m]=dict(body=size,covered=covered,blocks=body,instructions=traces[m])
            c.blocks.clear()
        obs[h]=dict(cases=n,failures=bad,blocks=blocks,paths=paths,models=[SERVICE_MODEL],
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],expected=expected.hexdigest(),
            hashes={m:v.hexdigest() for m,v in hashes.items()})
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),
                failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)


if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
