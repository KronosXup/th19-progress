"""Observe callback entry, receiver, exact target, stack traffic and caller-visible state.
Only the member service return is supplied. The callback body runs in each image.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from collections import Counter


def roots(plan):
    return {int(h,16):int(row['details']['target'],16)
            for h,row in plan['procedures'].items() if row['details']['kind']=='scheduled_callback'}


def install_members(c,callbacks):
    c.services=[]
    c.in_callback=False
    c.written=[]
    def service(v,p,n,target):
        sp=v.reg_read(SP)
        ret=get(c.read(sp,4))
        c.services.append((target,v.reg_read(CX),sp-c.in_sp,ret))
        v.reg_write(AX,c.reply)
        v.reg_write(CX,0xbb450e26)
        v.reg_write(DX,0x721b359a)
        v.reg_write(SP,sp+4)
        v.reg_write(IP,ret)
    def write(v,kind,pos,n,val,_):
        if c.in_callback:c.written.append((pos-c.in_sp,n))
    for t in callbacks.values():
        q=c.addr[t]
        c.v.hook_add(UC_HOOK_CODE,service,t,begin=q,end=q)
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)


def invoke(c,a,receiver,reply,j):
    c.written.clear()
    c.services.clear()
    c.reply=reply
    c.in_sp=STACK-256-4*((c.calls+1)%27)
    c.in_callback=True
    ret=c.call(a,args=(receiver,),pop=0,ecx=0x91e04c6b,edx=0xf098a45d,clobber=j)
    c.in_callback=False
    check(c.read(c.in_sp,8)==word(STOP)+word(receiver),'caller frame changed')
    check(len(c.services)==1,'missing or repeated service')
    t,obj,offset,continuation=c.services[0]
    check(offset in (0,-12),'unexpected member entry stack')
    if offset==0:
        check(continuation==STOP and c.written==[(-4,4)],'invalid tail transfer')
    else:
        check(continuation==c.addr[a]+12 and c.written==[(-4,4),(-8,4),(-12,4)],'invalid nested call')
    return ret,t,obj,offset


def test(seed,count):
    plan,images=start()
    callbacks=roots(plan)
    check(len(callbacks)==len(set(callbacks.values()))==19,'callback scope')
    for c in images.values():install_members(c,callbacks)
    obs={};differences={}
    for a,t in callbacks.items():
        h=hex(a);r=keyed(seed,'member '+h)
        hashes={k:hashlib.sha256() for k in images}
        frames={k:Counter() for k in images}
        expected=hashlib.sha256()
        failures=0
        for j in range(count):
            region=r.randbytes(768)
            receiver=DATA+4*(0 if j==0 else 127 if j==1 else r.randrange(128))
            reply=(0,1,MASK,0x80000000,0x7fffffff,2,3,4)[j] if j<8 else r.getrandbits(32)
            wanted=region+word(reply)+word(t)+word(receiver)
            expected.update(wanted)
            for mode,c in images.items():
                c.write(DATA,region)
                result,target,obj,depth=invoke(c,a,receiver,reply,j)
                actual=c.read(DATA,len(region))+word(result)+word(target)+word(obj)
                hashes[mode].update(actual)
                frames[mode]['tail' if depth==0 else 'nested']+=1
                if actual!=wanted:
                    failures+=1
                    err=differences.setdefault(h,{}).setdefault(mode,dict(
                        cases=0,first=dict(index=j,expected=[reply,hex(t),receiver],
                            actual=[result,hex(target),obj],offset=mismatch(wanted,actual))))
                    err['cases']+=1
        blocks={}
        for mode,c in images.items():
            # Unicorn reports the block at a hooked service before the hook redirects EIP.
            # Only the service's entry block is permitted outside the tested function.
            endpoint={c.addr[v] for v in callbacks.values()}
            c.blocks={b for b in c.blocks if b[0] not in endpoint}
            length=plan['procedures'][h]['length'] if mode=='R' else c.img.procs[c.addr[a]][0][1]
            blocks[mode]=c.seen(a,length)
            check(blocks[mode]['covered']==length,'partial callback')
        obs[h]=dict(cases=count,failures=failures,models=['member '+hex(t)],expected=expected.hexdigest(),
            hashes={k:q.hexdigest() for k,q in hashes.items()},blocks=blocks,frames=frames,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'] and frames['R']==frames['A']==frames['B'])
    return dict(observations=obs,differences=differences,summary=dict(roots=len(callbacks),
        cases=count*len(callbacks),invocations=sum(c.calls for c in images.values()),
        failures=sum(item['failures'] for item in obs.values())))


if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
