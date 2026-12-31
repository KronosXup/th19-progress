"""Native camera and full layer/render caller fixtures at typed D3DX/COM boundaries."""
import sys,struct,json,random,collections,hashlib,itertools
sys.path[:0]=['/judge','/libpy']
from inspect_module import Image,load,mapped,check
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_BLOCK,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import *
P=load('plan');H=0x320000;M=H+0x3000;N=H+0x7000;D0=H+0x100;D1=D0+48;VT=D0+256;SP=0x231000;STOP=0x111000;SLOTS=H+0x11000
CAM=0x405690;PREP=0x4cc030;ROUTE=0x4cc5a0
def word(v):return struct.pack('<I',v&0xffffffff)
def fl(*v):return struct.pack('<'+'f'*len(v),*v)
def digest(rec):return repr(rec).encode()
class CPU:
 def __init__(self,img):
    self.mode=img.mode;self.orig=img.mode=='R';u=self.u=Uc(UC_ARCH_X86,UC_MODE_32);orig=self.orig;sy=img.symbols
    for sec in img.pe.sections:
        raw=sec.SizeOfRawData;a=img.base+sec.VirtualAddress;n=max(sec.Misc_VirtualSize,raw)
        if n:u.mem_map(a,(n+4095)&~4095)
        if raw:u.mem_write(a,img.read(a,raw))
    for a,n in ((H,0xa000),(SP-0x2000,0x5000),(STOP,0x1000),(0,4096),(SLOTS,0x9000)):u.mem_map(a,n)
    self.g=g=0x62bb40 if orig else sy['_graphics'];self.an=0x5d19bc if orig else sy['_animation'];self.scale=0x62eeb0 if orig else sy['_game_scale']
    for a in (M,N):
        for off in (0x64c0f64,0x80c0f68):u.mem_map((a+off)&~4095,4096)
    self.put=lambda a,v:u.mem_write(a,word(v));self.rd=lambda a:int.from_bytes(u.mem_read(a,4),'little')
    self.en={k:k if orig else mapped(img,P)[1][k]for k in (CAM,PREP,ROUTE)}
    self.length={k:P['procedures'][hex(k)]['length']if orig else img.procs[self.en[k]][0][1]for k in (CAM,PREP)}
    self.blocks={k:set()for k in (CAM,PREP)};self.calls=collections.Counter()
    def block(_u,a,n,k):
        if self.active==k:self.blocks[k].add((a-self.en[k],n))
    for k,l in self.length.items():u.hook_add(UC_HOOK_BLOCK,block,k,begin=self.en[k],end=self.en[k]+l-1)
    if orig:
        check(img.imports[0x57b3a8]==('d3dx9_43.dll','D3DXMatrixLookAtLH')and img.imports[0x57b3c8]==('d3dx9_43.dll','D3DXMatrixPerspectiveFovLH'),'original imports')
        lk,ps=0x57b3a8,0x57b3c8
    else:
        lk,ps=sy['_matrix_look'],sy['_matrix_persp'];check(lk not in img.imports and ps not in img.imports,'explicit projection fixture pointer boundaries')
    self.put(lk,STOP+0x40);self.put(ps,STOP+0x60)
    hooks=[('look',4,0x40),('persp',5,0x60)]
    for name,i,n in [('transform',44,3),('viewport',47,2),('state',57,3),('draw',83,5),('format',89,2)]:
        off=0x80+i*4;self.put(VT+i*4,STOP+off);hooks.append((name,n,off))
    self.put(D0,VT);self.put(D1,VT)
    for name,n,o in hooks:u.hook_add(UC_HOOK_CODE,self.intercept,(name,n),begin=STOP+o,end=STOP+o)
    self.guard=0x62aec8 if orig else sy['_creation_guard']
    if not orig:self.put(sy['_submit_selected'],STOP+0x300)
    for name,at in [('enter',0x46230c if orig else sy['_enter']),('leave',0x46231d if orig else sy['_leave']),('submit'if orig else 'csubmit',0x4c50f0 if orig else STOP+0x300)]:
        u.hook_add(UC_HOOK_CODE,self.route_api,name,begin=at,end=at)
    u.mem_protect(img.code_start,(img.code_end-img.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
 def nm(self,a):return ('graphics',a-self.g)if self.g<=a<self.g+0xbd4 else a
 def intercept(self,u,_a,_s,key):
    n,c=key;sp=u.reg_read(UC_X86_REG_ESP);args=[self.rd(sp+4+4*j)for j in range(c)];r=self.rd;w=self.put;g=self.g
    if n in ('look','persp'):
        check(g<=args[0]<g+0xbd4-64,'matrix output bounds')
        rec=(self.nm(args[0]),tuple(bytes(u.mem_read(x,12))for x in args[1:]))if n=='look'else(self.nm(args[0]),tuple(args[1:]))
        u.mem_write(args[0],bytes([(self.j*3+len(self.events))%227+1])*64);result=args[0]
    elif n=='viewport':
        rec=(args[0],self.nm(args[1]),bytes(u.mem_read(args[1],24)));result=0
    elif n=='transform':
        rec=(args[0],args[1],self.nm(args[2]),bytes(u.mem_read(args[2],64)));result=0
    else:rec=tuple(args);result=0
    if n not in ('look','persp'):check(args[0] in(D0,D1),'actual device receiver')
    self.events.append((n,rec))
    if self.mutate:
        if n=='format':w(g+8,D1 if r(g+8)==D0 else D0)
        if n=='transform'and args[1]==2:w(self.an,N if r(self.an)==M else M)
        if n=='viewport'and self.j%2:w(g+0x904,g+0x2d4+3*0x18c)
    u.reg_write(UC_X86_REG_EAX,result);u.reg_write(UC_X86_REG_ECX,0x11335577);u.reg_write(UC_X86_REG_EDX,0x44668899)
    u.reg_write(UC_X86_REG_ESP,sp+4*(c+1));u.reg_write(UC_X86_REG_EIP,r(sp))
 def route_api(self,u,_pc,_n,k):
    sp=u.reg_read(UC_X86_REG_ESP);r=self.rd;w=self.put;pop=0
    if k.endswith('submit'):
        cx=u.reg_read(UC_X86_REG_ECX)if k=='submit'else r(sp+4);obj=r(sp+4)if k=='submit'else r(sp+8);pop=4 if k=='submit'else 8
        check(cx in(M,N)and SLOTS<=obj<SLOTS+0x6800,'draw-list receiver')
        self.events.append(('submit',(cx,obj,r(cx+0xd4))))
        if self.j%3==0:w(self.an,N if r(self.an)==M else M);w(obj+0x520,0)
    else:
        check(r(sp+4)==self.guard and r(self.guard+44)==(0 if k=='enter'else 1),'lock ownership')
        self.events.append((k,()));w(self.guard+44,1 if k=='enter'else 0)
    u.reg_write(UC_X86_REG_EAX,0);u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EIP,r(sp))
 def initialize(self,j,cache,seed):
    self.events=[];self.j=j;self.mutate=j%3==2;u=self.u;g=self.g;w=self.put;c0=g+0x2d4
    u.mem_write(g,bytes(0xbd4));rng=random.Random(seed+'/camera/'+str(j))
    for z in range(4):
        a=c0+z*0x18c;u.mem_write(a,bytes(0x18c));u.mem_write(a+0x54,fl(.6+(z+j%3)*.19))
        for h,o in enumerate([0xe0,0x104,0x11c,0x134]):
            u.mem_write(a+o,struct.pack('<4I2f',z+h+rng.randrange(4),2*z+3*h+rng.randrange(3),511+h,233+h+z,0.,1.))
        u.mem_write(a+0xfc,struct.pack('<ii',-13-z+rng.randrange(-4,5),17+z));u.mem_write(a+0x14c,struct.pack('<6i',31-z,57+z,-3+z,65-z,44-z,88+z))
    for h,a in enumerate((M,N)):
        u.mem_write(a,bytes(0x760));w(a+0xc0,0x21+h);w(a+0x70c,cache);w(a+0x64c0f64,(j+h)%4);w(a+0x80c0f68,H+0x1000+h*0x100);w(a+0x80c0f6c,H+0x1400+h*0x100)
    w(g+8,D0);w(self.an,N if j%2 else M);w(g+0x904,c0);w(g+0x908,91);w(g+0xbcc,j%2);w(g+0xbd0,(j//2)%2)
    u.mem_write(self.scale,fl((.75,1.,1.5)[j%3]));w(0,0xffffffff)
 def execute(self,k,arguments):
    self.active=k;self.calls[k]+=1;u=self.u;w=self.put;r=self.rd
    w(SP,STOP)
    for i,v in enumerate(arguments):w(SP+4+4*i,v)
    abi={UC_X86_REG_EBP:0x77882244,UC_X86_REG_EBX:0x1234567a,UC_X86_REG_ESI:0x99776654,UC_X86_REG_EDI:0x1211aaba}
    for reg,val in abi.items():u.reg_write(reg,val)
    u.reg_write(UC_X86_REG_ECX,M);u.reg_write(UC_X86_REG_ESP,SP);u.emu_start(self.en[k],STOP,count=300000)
    check(u.reg_read(UC_X86_REG_EIP)==STOP and u.reg_read(UC_X86_REG_ESP)==SP+4+4*len(arguments)and all(u.reg_read(reg)==val for reg,val in abi.items())and r(0)==0xffffffff,'callee ABI')
    if k==ROUTE:check(u.reg_read(UC_X86_REG_EAX)==1 and r(self.guard+44)==0,'route return/lock')
    g=self.g
    end=[self.nm(r(g+0x904)),r(self.an),r(g+8),r(g+0x908),r(g+0xbcc),r(g+0xbd0),bytes(u.mem_read(g+0x2d4,4*0x18c))]
    for a in (M,N):end.extend([bytes(u.mem_read(a+0xc0,20)),r(a+0x64c0f64),r(a+0x80c0f6c),r(a+0x70c)])
    if k==ROUTE:end.extend([bytes(u.mem_read(M+0x714,64)),bytes(u.mem_read(SLOTS,0x6800)),r(M+0xd4),r(N+0xd4)])
    return self.events,end
 def root(self,k,j,lv,side,cache,seed):
    self.initialize(j,cache,seed);return self.execute(k,(lv,side))
 def route(self,j,lv,arr,cache,seed):
    self.initialize(j,cache,seed);w=self.put;u=self.u
    u.mem_write(self.guard,bytes(48));w(self.guard,0x101);u.mem_write(SLOTS,bytes(0x6800))
    for h,row in enumerate(arr):
        g0=M+0x714+(h//2)*32;first=SLOTS+0x6200+h*0x60;w(g0+8*(h%2),first if row else 0)
        for k,(layer,flag)in enumerate(row):
            a=first+16*k;obj=SLOTS+(h*3+k)*0x600;w(a,obj);w(a+4,a+16 if k+1<len(row)else 0);w(obj+0x18,layer);w(obj+0x578,flag)
    return self.execute(ROUTE,(lv,))
 def seen(self,k):
    l=self.length[k];b=self.blocks[k]
    return dict(body=l,covered=len({i for a,n in b for i in range(a,min(l,a+n))}),blocks=sorted(b))
def world():
    return {m:CPU(i) for m,i in [('R',Image(Path('/reference/original.exe'))),*((s,Image(Path('/artifacts/trial'+s),'battle',s))for s in 'AB')]}
def oracle(c,lv,side,events):
    # Expected receiver is deliberately sampled after the viewport callback.
    g=c.g;active=c.rd(g+0x904);m=c.rd(c.an);i=0 if side<0 else side
    check(active==g+0x2d4+(3 if c.mutate and c.j%2 else lv)*0x18c,'active camera')
    flush=(c.j+(c.j%2))%4!=0
    expected=['look','persp']+(['format','draw']if flush else [])+['transform','transform','viewport']
    check([x[0]for x in events]==expected,'typed camera sequence '+str([x[0]for x in events]))
    check(c.rd(g+0x908)==side&0xffffffff,'side publication')
    o=struct.unpack('<ii',c.u.mem_read(active+0xfc,8));xy=struct.unpack('<ii',c.u.mem_read(active+0x14c+i*8,8))
    adjust=0 if side<0 else -156 if side==0 else 156
    check(bytes(c.u.mem_read(m+0xcc,8))==fl(float(o[0]+adjust),float(o[1]))and bytes(c.u.mem_read(m+0xc4,8))==struct.pack('<ii',*xy),'camera offset and clip')
def direct(seed,n):
    w=world();obs={};err={}
    for k in (CAM,PREP):
        key=hex(k);hashes={m:hashlib.sha256()for m in w};hist=collections.Counter()
        args=list(itertools.product(range(4),(-1,0,1),(1,7,72)))if k==CAM else list(itertools.product(range(-1,54),(-1,0,1),(2,9,72)))
        # All selectors and layers, phase-spread seed schedule. CAM uses
        # 144 actual cases; unmatched PREP covers 495 independent cases.
        count=n if k==CAM else len(args)
        for j in range(count):
            mode,side,cache=args[j%len(args)];ref=None
            for m,c in w.items():
                val=c.root(k,j,mode,side,cache,seed);hashes[m].update(digest(val))
                if m=='R':
                    if k==CAM:oracle(c,mode,side,val[0])
                    ref=val;hist.update(y[0]for y in val[0]);hist['side'+str(side)]+=1
                elif val!=ref:
                    z=err.setdefault(key,{}).setdefault(m,dict(first=j,failures=0));z['failures']+=1
        b={m:c.seen(k)for m,c in w.items()};d={m:v.hexdigest()for m,v in hashes.items()};counts={m:c.calls[k]for m,c in w.items()}
        obs[key]=dict(cases=count,hashes=d,expected=d['R'],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],paths=dict(hist),actual_calls=counts,failures=len(err.get(key,{})),models=['actual camera, view, renderer state and batch logic; typed D3DX/COM terminal boundaries'])
    return dict(observations=obs,summary=dict(roots=2,cases=sum(v['cases']for v in obs.values()),invocations=sum(sum(v['actual_calls'].values())for v in obs.values()),failures=len(err)),differences=err)
def route(seed,n):
    w=world();history=collections.Counter();hh={m:hashlib.sha256()for m in w}
    for j in range(n):
        lv=j%60-4;arr=[]
        for h in range(4):
            row=[]
            for k in range((j//(h+1)+h)%4):
                if h%2==0:layer=[lv if lv not in(26,*range(29,37))else(43 if lv==26 else lv+15),lv,6][k]
                else:layer=[26 if lv==43 else lv-15 if 44<=lv<=51 else lv,lv,77][k]
                row.append((layer,int((j+h+k)%8==0)))
            arr.append(row)
        ref=None
        for m,c in w.items():
            val=c.route(j,lv,arr,j%14,seed);hh[m].update(digest(val))
            if m=='R':ref=val;history.update(v[0]for v in val[0])
            else:check(val==ref,'native layer to camera/submit chain '+str((j,m)))
    hashes={m:v.hexdigest()for m,v in hh.items()};check(set(hashes.values())=={hashes['R']}and history['submit']>0 and history['viewport']>0 and history['enter']==history['leave']==n,'actual chain')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls[ROUTE]for c in w.values()),failures=0),differences={},details=dict(hashes=hashes,events=dict(history),scope='full two-group selection to real preparation and projection to typed terminal D3DX/COM, lock and draw submission'))
