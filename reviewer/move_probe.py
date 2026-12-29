"""Motion and adjacent field operations on independent caller buffers. No hooks, service calls or MSVC assistance."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
BOUND=single(0x40490fdb)
def turn(v):
    delta=single(fbits(2*BOUND))
    for i in range(34):
        if v>BOUND:v=single(fbits(v-delta))
        elif v< -BOUND:v=single(fbits(v+delta))
        else:break
    return v
def exercise(seed,count):
    plan,cpus=start()
    main=DATA+0x6000
    check(all(c.read(c.addr[0x5d1a50],4)==bytes(4)for c in cpus.values()),'initial global')
    for c in cpus.values():c.v.mem_write(c.addr[0x5d1a50],word(main))
    out={};diff={};total=0;stats=Counter()
    for h,rec in plan['procedures'].items():
        a=int(h,16);kind=rec['details']['kind'];item=rec['details']['field_or_code'];r=keyed(seed,h)
        digest=hashlib.sha256();bad=0;extra=Counter()
        angles=[0,0x80000000,0x40490fdb,0x40490fda,0x40490fdc,0xc0490fda,0xc0490fdb,0xc0490fdc,
                0x3f800000,0x7f7fffff,0xff7fffff,0x00800000,0x80000001,0x7f800000,0xff800000]
        for n in (1,2,31,32,33,34,35,64,66,67,68,69,70):
            angles.extend(fbits(t*n*BOUND*2)+delta for t in (1,-1)for delta in (-1,0,1))
        for j in range(count):
            p=DATA+0x100+4*(j%31)
            if kind=='scene_pair':p=main
            region=p-16
            width={'scene_pair':0x400,'is_flipped':0x51a0,'record':0x51a0}.get(kind,0xd0)
            x=bytearray(r.randbytes(width));t=16
            value=r.getrandbits(32)
            if kind=='mode' or kind=='is_circle':put(x,t+68,(value&~15)|(j&15))
            if kind=='wrap_twice':value=angles[j] if j<len(angles)else fbits(r.uniform(-550,550))
            if kind=='write' and j<len(angles):value=angles[j]
            y=x.copy();args=();fp=(r.getrandbits(32),value);eax=xmm=None;mask=MASK
            if kind=='record':eax=p+item
            elif kind=='reference':eax=p+item
            elif kind=='word':eax=get(y,t+item)
            elif kind=='read':xmm=get(y,t+item)
            elif kind=='scene_pair':
                group=(j//10)%2;slot=j%10;code=r.getrandbits(32)
                args=(group,slot,code);fp+=(r.getrandbits(32),r.getrandbits(32))
                w=t+item+84*group+8*slot;put(y,w,fp[3]);put(y,w+4,code)
            elif kind=='mode':put(y,t+68,get(y,t+68)&~15|item)
            elif kind=='write':put(y,t+item,value)
            elif kind=='is_circle':eax=int((get(y,t+item)&15)==2)
            elif kind=='is_flipped':eax=(get(y,t+item)>>3)&1;mask=255
            elif kind=='wrap_twice':
                v=single(value);one=turn(v);two=turn(one)
                put(y,t+item,fbits(two))
                if fbits(one)!=fbits(two):extra['second_pass_changed']+=1
                if abs(two)>BOUND:extra['still_outside_pi']+=1
            elif kind=='delta':
                offset=[0x70,0,12,56][j%4];args=(p+offset,)
                y[t+item:t+item+12]=x[t+offset:t+offset+12]
            else:raise ValueError(kind)
            digest.update(y);digest.update(repr((eax,xmm)).encode())
            for mode,c in cpus.items():
                c.write(region,x)
                got=c.call(a,p,edx=value^MASK,args=args,fp=fp,clobber=j)
                actual=c.read(region,len(y));vec=c.v.reg_read(X0)&MASK
                if y!=actual or (eax is not None and got&mask!=eax) or (xmm is not None and vec!=xmm):
                    bad+=1;diff.setdefault(h,dict(mode=mode,case=j,value=hex(value),byte=mismatch(y,actual),eax=[eax,got&mask],float_bits=[xmm,vec]))
            total+=1;stats[kind]+=1
        markers={m:c.seen(a,rec['length']if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        out[h]=dict(cases=count,failures=bad,digest=digest.hexdigest(),extra=extra,models=[],image_blocks=markers,same_observed_blocks=all(markers['R']['blocks']==markers[m]['blocks']for m in 'AB'))
    return dict(summary=dict(cases=total,roots=len(out),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in out.values()),models=[],operations=stats),observations=out,differences=diff)
if __name__=='__main__':print(json.dumps(exercise(sys.argv[1],int(sys.argv[2]))))
