"""Actual native pixel accumulators and glyph descriptor lookups."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
PIXELS={0x4b3cc0:(50,2,4),0x4b3d00:(35,4,8)}
LOOK=0x4b3d30;TABLE=0x5c4d50;ARENA=DATA+0x2000;PIXEL=ARENA+64;RGB=ARENA+128;COUNT=ARENA+212
def blocks(c,h,n):
    a=c.addr[h]
    return {(p-a,min(k,a+n-p))for p,k in c.blocks if a<=p<a+n}
def obs(seed,h,n,plan,cs,control=False):
    r=keyed(seed,hex(h));counts=Counter();dig={m:hashlib.sha256()for m in cs};cov={m:set()for m in cs};measured=Counter();bad={}
    if h==LOOK:
        table=cs['R'].read(TABLE,168);check(sha(table)==plan['anchors'][hex(TABLE)]['value_sha256'],'retail exact table')
        keys=[struct.unpack_from('<i',table,24*i)[0]for i in range(7)]
        check(keys==[22,21,24,23,25,26,-1],'known descriptors and sentinel')
        codes=keys+list(range(-65,129))+[-2**31,2**31-1]
        length=63
        for c in cs.values():check(c.read(c.addr[TABLE],168)==table,'all 168 physical bytes')
    else:length,sz,bits=PIXELS[h]
    for j in range(n):
        initial=bytearray(r.randbytes(256))
        if h==LOOK:
            code=codes[j]if j<len(codes)else signed(r.getrandbits(32))
            idx=keys.index(code)if code in keys else 6
            expected=(None if code==-1 else idx,bytes(initial),table)
            counts['null'if code==-1 else'known'if idx<6 else'sentinel']+=1
        else:
            v=r.getrandbits(sz*8)
            if j%5==0:v&=(1<<(3*bits))-1
            if j%17==1:v|=(1<<(sz*8))-1
            val=[(0xffffffff-(j%16))&MASK,r.getrandbits(32),0x10101010+(j%256)]
            ct=0xffffffff if j%7==0 else r.getrandbits(32)
            initial[PIXEL-ARENA:PIXEL-ARENA+sz]=v.to_bytes(sz,'little')
            initial[RGB-ARENA:RGB-ARENA+12]=b''.join(word(z)for z in val);initial[COUNT-ARENA:COUNT-ARENA+4]=word(ct)
            expected=bytearray(initial);rgba=[(v>>(s*bits))&((1<<bits)-1)for s in range(4)]
            if rgba[3]:
                expected[RGB-ARENA:RGB-ARENA+12]=b''.join(word(a+b)for a,b in zip(val,rgba[2::-1]))
                expected[COUNT-ARENA:COUNT-ARENA+4]=word(ct+1)
            counts['visible'if rgba[3]else'transparent']+=1
            expected=bytes(expected)
        for m,c in cs.items():
            c.write(ARENA,initial);before=c.calls;c.blocks.clear()
            if h==LOOK:
                ret=c.call(h,ecx=RGB,edx=0x13572,args=(code,),pop=1,clobber=j)
                if ret:
                    check(c.addr[TABLE]<=ret<c.addr[TABLE]+168 and (ret-c.addr[TABLE])%24==0,'row identity')
                got=(None if not ret else (ret-c.addr[TABLE])//24,c.read(ARENA,256),c.read(c.addr[TABLE],168))
            else:
                c.call(h,ecx=RGB,edx=PIXEL,args=(COUNT,),pop=0,clobber=j)
                got=c.read(ARENA,256)
            measured[m]+=c.calls-before;cov[m].update(blocks(c,h,length));dig[m].update(repr(got).encode())
            if m=='R':check(got==expected,'independent original oracle')
            elif got!=expected:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    b={m:dict(body=length,blocks=sorted(z),covered=len({i for a,w in z for i in range(a,a+w)}))for m,z in cov.items()}
    hashes={m:z.hexdigest()for m,z in dig.items()}
    check(set(measured.values())=={n},'actual direct count')
    return dict(cases=n,hashes=hashes,expected=hashes['R'],measured_calls=dict(measured),blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],paths=dict(counts),failures=len(bad),models=['Exact nonaliased pixel/color/count arena, modulo 32-bit sum and count; six native format descriptors, complete sentinel and null semantics, actual callee state/stack; no system service.']),bad
def direct(seed,n,control=False):
    plan,cs=start();observations={};diff={}
    for h in (*PIXELS,LOOK):
        r,b=obs(seed,h,n,plan,cs,control);observations[hex(h)]=r
        if b:diff[hex(h)]=b
    return dict(summary=dict(roots=3,cases=sum(z['cases']for z in observations.values()),invocations=sum(sum(z['measured_calls'].values())for z in observations.values()),failures=len(diff)),observations=observations,differences=diff)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
