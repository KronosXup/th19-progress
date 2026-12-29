"""Check full actor state and auxiliary structures across three CPUs.
The only mapped result is the bound side pointer, validated at its actual address in each image."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE
A=DATA+128
ROOT=0
SIDE=0x7100
STATUS=0x7200
LINK=0x7400
CHAIN=0x7500
TRACK=0x7800
SCREEN=0x8100
PLAYER=0x8700
STATS=0x9400
NODES=0x6000
QUERY=0x6400
RESULT=0x6520
SCENE=0x5d1a50
SIDES=0x5d1a60
ROUND=0x62ba8c
VIEW=0x62ee90
VIEW_Y=0x62ee94
def read_i(buf,n):return signed(get(buf,n))
def clip(n,low,high):return min(max(n,low),high)
def fp(n):return single(fbits(n))
def div(n,d):return abs(n)//d *(-1 if n<0 else 1)
def restart(buf,n):
    put(buf,n,-1);put(buf,n+4,0);put(buf,n+8,0)
    if not get(buf,n+16)&1:put(buf,n+16,1|get(buf,n+16));put(buf,n+12,0)
def patterns(r,edge,lo,hi):return r.choice((lo,lo-1,hi,hi+1,0,1,r.randint(-edge,edge)))
def exercise_case(r,k,i):
    caller=dict(ecx=A)
    size=0x9600;ret=None;ret_mask=MASK;bound=None;meta=Counter();watch={}
    if k in ('nearest','nearest_class','find_id'):size=0x6800
    elif k=='ratios':size=0x80
    b=bytearray(r.randbytes(size))
    def p(offset):return A+offset
    def w(offset,n):put(b,offset,n)
    globals_={VIEW:r.choice([1,320,640,1280,1920,2560]),VIEW_Y:r.choice([1,240,480,720,1080,1440]),SCENE:p(SCREEN),ROUND:patterns(r,4000,0,999)}
    sides=bytearray(r.randbytes(120))
    after=globals_.copy()
    if k=='ratios':
        x=fp(r.choice([0.,-0.,r.uniform(-3000,3000)]));y=fp(r.uniform(-3000,3000))
        w(0,fbits(x));w(4,fbits(y))
        tx,ty=((32,36),(32,32),(0,4),(4,0))[i%4]
        caller.update(edx=p(tx),args=(p(ty),),pop=0)
        out=b.copy()
        put(out,tx,fbits(fp(x/globals_[VIEW])))
        put(out,ty,fbits(fp(single(get(out,4))/globals_[VIEW_Y])))
        for o in (tx,ty):
            if single(get(out,o))<0:put(out,o,0)
    elif k in ('nearest','nearest_class','find_id'):
        is_id=k=='find_id'
        start=0x10 if is_id else 0x4b4c
        n=i%13;depth=(i//13)%4;opened=(i//52)%2
        key=r.randrange(7)
        w(start+4,p(NODES) if n else 0);w(start+36,depth)
        w(start+20+depth*4,p(QUERY) if opened else 0)
        x=fp(r.uniform(-350.,350.));y=fp(r.uniform(-350.,350.));w(QUERY,fbits(x));w(QUERY+4,fbits(y))
        radius=fp(r.choice([0.,1.,-1.,10.,40.,512.,r.uniform(0,800)]))
        best=fp(radius*radius)
        found=None;record_id=0
        if is_id:caller.update(args=(key,r.getrandbits(32)))
        else:caller.update(args=(p(RESULT),p(QUERY)),fp=(0,0,0,fbits(radius)))
        for z in range(n):
            remote=p(0x10000+z*0x6900);node=NODES+16*z
            w(node,remote);w(node+4,p(node+16) if z+1<n else 0)
            if is_id:
                ident=r.randrange(6)
                watch[remote+0x94]=word(ident)
                if ident==key and found is None:found=remote
            else:
                mode=i%11
                if mode==0:cx,cy=fp(x+1),y
                elif mode==1:cx,cy=fp(x+radius),y
                elif mode==2:cx,cy=x,y
                else:cx,cy=fp(x+r.uniform(-60,60)),fp(y+r.uniform(-60,60))
                mask=r.choice([0,0,0,1,0x20,0x21,r.getrandbits(32)])
                flag=r.choice([0,0x100000,0x400000,0x700000,0x80000,0x400,0x800,0x800|0x400000,r.getrandbits(32)])
                if mode<3:mask=0;flag=0x100000
                ident=(i+1)*0x100+z
                watch[remote+0x1278]=struct.pack('<ff',cx,cy)
                watch[remote+0x639c]=word(mask)+word(flag)
                watch[remote+0x6858]=word(ident)
                valid=not (mask&0x21 or flag&0xc00)
                if k=='nearest_class':valid=valid and bool(flag&0x700000)and not flag&0x80000
                dx,dy=fp(x-cx),fp(y-cy);d=fp(fp(dx*dx)+fp(dy*dy))
                if valid and d<best:found=remote;record_id=ident;best=d
        out=b.copy();final_depth=min(depth+opened,3)
        put(out,start+20+final_depth*4,0)
        put(out,start+36,max(0,final_depth-1))
        if is_id:ret=found or 0
        else:ret=p(RESULT);put(out,RESULT,record_id)
        meta['hit' if found else 'miss']+=1
        if depth==3 and opened:meta['level_saturation']+=1
    else:
        side=i&1
        w(SIDE+4,p(PLAYER));w(SIDE+8,p(TRACK));w(SIDE+16,p(STATUS));w(SIDE+44,p(STATS))
        w(STATUS+0xc0,p(LINK));w(LINK+0x1c,p(CHAIN));w(CHAIN+0x18,(i//9)%3)
        w(STATUS+0x28,(i//4)%4+58);w(STATUS+0x7c,(i//2)%256)
        w(TRACK+0x4c,r.randint(-1000,1000));w(TRACK+0x50,r.getrandbits(32))
        w(STATS+0x24,patterns(r,3500,0,2500));w(STATS+0x90,patterns(r,410,0,200))
        w(STATS+0x68,patterns(r,23,0,10));w(STATS+0x7c,patterns(r,1500000,0,999999))
        w(0xc4,p(SIDE));w(0x3c,p(SIDE))
        w(0x68dc,side);w(0x68e0,p(SIDE))
        w(0x6860,clip(globals_[ROUND],0,999) if i%3 else r.randrange(2000));w(0x6864,r.choice([0,1,-100,999999,r.randrange(10000)]))
        w(0x6238,r.choice([0,99,100,101,r.randint(-120,3000)]))
        w(0x1500,r.choice([0,1,58,59,60,61,240,6001,r.randrange(20000)]))
        if k in ('health_limit','timeout'):
            action=(i//3)%10
            for z in range(8):
                hp=r.choice([99,100,101,0,r.randrange(2000)]) if z>=action else -1
                delay=r.choice([-1,0,1,60,6000,12000,read_i(b,0x1500),r.randrange(10000)])
                if k=='timeout' and i%6==1 and z<action:hp=99;delay=0
                w(0x63b8+136*z,hp);w(0x63bc+136*z,delay)
        if k=='can_start':
            # The pointer to the manager is outside this compact fixture for its high status word.
            w(0x18,1 if i%7==0 else 0)
            if i%5==0:globals_[SCENE]=0;after[SCENE]=0
            w(SCREEN+0x310,0 if i%9 else p(PLAYER))
            w(SIDE+8,0 if i%6==2 else p(TRACK))
            watch[p(TRACK+0x4b78)]=word(int(i%4!=0))
        if k=='bind_side':sides[side*60:side*60+60]=b[SIDE:SIDE+60]
        out=b.copy()
        def change(pos,v):put(out,pos,v)
        def expire():
            code=get(out,STATUS+0x7c)
            if not code&1:return
            if read_i(out,STATUS+0x28)>=60:
                change(STATUS+0x80,0);change(STATUS+0x7c,code&~0x22)
            elif read_i(out,CHAIN+0x18)==1:change(STATUS+0x7c,code|0x20)
        def award():
            change(STATS+0x7c,clip(signed(get(out,STATS+0x7c)+get(out,0x6864)),0,999999))
            change(0x6864,0)
        if k=='bind_side':
            caller['args']=(side,);ret=0;bound=side
            change(0xc0,side);change(0xc4,SIDES+60*side);restart(out,8);change(0xbc,0)
            expire();change(TRACK+0x4c,get(out,TRACK+0x4c)+1)
            out[0x30:0x3c]=out[PLAYER+0x68c:PLAYER+0x698]
        elif k in ('snapshot','scaled_value'):
            value=clip(read_i(out,STATS+0x24),0,2500);change(STATS+0x24,value)
            if k=='snapshot':
                change(0xb0,get(out,4));change(0xb4,0);change(0x88,value);change(0x8c,0)
                restart(out,0x9c);ret=0
            else:
                minimum=r.randint(-20000,20000);factor=r.randint(-1000000,1000000)
                caller['args']=(minimum,factor,r.getrandbits(32))
                scale=clip(read_i(out,STATS+0x90),0,200);change(STATS+0x90,scale)
                result=max(minimum,int(fp(fp(value/2500)*factor)))
                change(4,div(scale*result,100))
        elif k=='can_start':
            value=clip(read_i(out,STATS+0x68),0,10);change(STATS+0x68,value)
            ret=int(bool(value and get(b,0x18)!=1 and globals_[SCENE] and not get(b,SCREEN+0x310) and get(b,SIDE+8)and i%4!=0));ret_mask=0xff
            meta['allowed'if ret else 'blocked']+=1
        else:
            ret=0
            hp=read_i(out,0x6238);ticks=read_i(out,0x1500)
            if k=='health_limit':change(0x6240,hp);change(0x6248,0)
            for j in range(8):
                q=0x63b8+j*136;level=read_i(out,q);deadline=read_i(out,q+4)
                if level<0 or k=='timeout' and deadline<=0:continue
                if k=='health_limit':
                    change(0x6240,hp-level);change(0x6248,level)
                    if hp>level:break
                    if get(out,0x6864):
                        after[ROUND]=clip(globals_[ROUND],0,999)
                        if get(out,0x6860)==after[ROUND]:award()
                    change(0x63a0,get(out,0x63a0)&~0x100)
                    ret=p(q+8)
                elif k=='timeout':
                    if get(out,0x63a0)&0x80:
                        d=deadline-ticks;sec=div(d,60);frac=div((d-sec*60)*100,60)
                        if sec>99:sec=99;frac=99
                        face=SCREEN+0x68+side*0x6c
                        change(face,sec);change(face+4,frac);meta['clock']+=1
                    if ticks<deadline:break
                    change(0x63a0,get(out,0x63a0)|0x100)
                    bits=get(out,STATUS+0x7c)
                    if bits&8:
                        if bits&1:
                            change(0x63a0,get(out,0x63a0)&~0x100)
                            award()
                    else:
                        change(STATUS+0x7c,bits|0x80);expire();change(TRACK+0x50,0)
                    change(0x6864,0)
                    ret=p(q+72)
                else:raise ValueError(k)
                change(0x6238,level);change(q,-1);restart(out,0x14fc)
                meta['phase_'+str(j)]+=1
                break
            if not ret:meta['no_change']+=1
    return caller,b,out,ret,ret_mask,bound,globals_,after,sides,watch,meta
def start_images():
    plan,cpus=start()
    for m,c in cpus.items():
        page=c.addr[ROUND]&~4095
        c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.traps=[]
        def guard(vm,access,p,n,val,extra):
            if A<=p and p+n<=extra.end:return
            if STACK-65536<=p and p+n<=STACK:return
            if p==extra.addr[ROUND]and n==4:return
            extra.traps.append((p,n))
        c.v.hook_add(UC_HOOK_MEM_WRITE,guard,c)
    return plan,cpus
def test(seed,count,selection=None):
    plan,cpus=start_images()
    records={};errors={};total=0
    for h,entry in plan['procedures'].items():
        if selection and h not in selection:continue
        r=keyed(seed,h);key=entry['details']['kind'];a=int(h,16)
        stats=Counter();fails=0
        expected=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        for j in range(count):
            args,src,out,ret,mask,side,g,b,table,regions,meta=exercise_case(r,key,j)
            stats.update(meta)
            expected.update(out);expected.update(repr((ret,b)).encode())
            for mode,c in cpus.items():
                c.end=A+len(src)
                c.write(A,src)
                for p,content in regions.items():c.write(p,content)
                for v,val in g.items():c.v.mem_write(c.addr[v],word(val))
                c.v.mem_write(c.addr[SIDES],bytes(table))
                try:result=c.call(a,clobber=j,**args)
                except Exception as ex:raise ValueError(f'{h} {mode} case {j}: {str(ex)}')from ex
                actual=bytearray(c.read(A,len(src)))
                dest=out.copy()
                if side is not None:
                    location=c.addr[SIDES]+60*side;put(dest,0xc4,location)
                    check(get(actual,0xc4)==location,'wrong bound side')
                g2={v:signed(get(c.read(c.addr[v],4))) if val<0 else get(c.read(c.addr[v],4))for v,val in b.items()}
                if actual!=dest or (ret is not None and ret!=result&mask)or b!=g2 or c.traps or c.read(c.addr[SIDES],120)!=table:
                    off=mismatch(dest,actual);fails+=1
                    errors.setdefault(h,{}).setdefault(mode,dict(case=j,offset=off,expected=None if off is None else dest[off:off+8].hex(),actual=None if off is None else actual[off:off+8].hex(),ret=[ret,result&mask],watches=c.traps[:2],globals=b==g2))
                if side is not None:actual[0xc4:0xc8]=out[0xc4:0xc8]
                hashes[mode].update(actual);hashes[mode].update(repr((None if ret is None else result&mask,g2)).encode())
            total+=1
        mapped={m:c.seen(a,entry['length']if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        records[h]=dict(cases=count,failures=fails,models=[],expected=expected.hexdigest(),hashes={m:x.hexdigest()for m,x in hashes.items()},image_blocks=mapped,
            same_observed_blocks=all(mapped['R']['blocks']==mapped[m]['blocks'] for m in 'AB'),paths=stats,side_pointer_checked=key=='bind_side')
    return dict(summary=dict(cases=total,invocations=sum(c.calls for c in cpus.values()),roots=len(records),failures=sum(e['failures']for e in records.values()),models=[]),observations=records,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),sys.argv[3:])))
