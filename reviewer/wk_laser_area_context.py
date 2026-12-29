"""Execute the real argument setup ending at each observed call and continue in
that image's callee through its own return. Full parent methods are not scored."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_laser_area_probe import *
BOMB=DATA+0x10100;SIDE=BOMB+0x800;SP0=STACK-2056;FRAME=SP0+256
SITES={
 0x41922e:(RECT,0x419242,'ran0'),0x4192c5:(RECT,0x4192e6,'ran1'),
 0x53dbd0:(RECT,0x53dbe7,'marisa'),0x421199:(C,0x4211b1,'yachie'),
 0x422520:(C,0x422537,'burst1'),0x42262d:(C,0x422644,'burst2'),0x427634:(C,0x427653,'pl14'),
 0x42314f:(A,0x423179,'saki'),0x53fd9a:(A,0x53fdc0,'aun')}
def stage(c,original):
    if c.mode!='R':
        for p in {k&~4095 for k in SITES}|{0x530000,0x5aa000}:
            c.v.mem_map(p,4096,UC_PROT_READ|(UC_PROT_EXEC if p!=0x5aa000 else 0))
            c.v.mem_write(p,original.read(p,4096))
    # Stop explicitly even if the guest has already translated this basic block
    # during an earlier call with a different end address.
    def boundary(v,p,n,_):
        if p==c.until:v.emu_stop()
    for k in {h for h,_,_ in SITES.values()}|{site+5 for _,site,_ in SITES.values()}:
        c.v.hook_add(UC_HOOK_CODE,boundary,begin=k,end=k)
    c.v.mem_write(SIDE+0x14,word(M))
    c.v.mem_write(BOMB+0xc4,word(SIDE));c.v.mem_write(BOMB+0xd0,word(SIDE))
def execute(c,start,raw,commands,xyz,j,edge,stats):
    h,site,kind=SITES[start]
    x0,y,z=xyz
    b=bytearray(raw);point=POS;size=DIMS;ebx=POS
    v=c.v
    v.mem_write(SP0-256,bytes([j&255])*256+word(0x785cdff3))
    if h==RECT:
        size=FRAME-0x1c
        v.mem_write(size,raw[DIMS-B:DIMS-B+12])
        y=fbits(1.5707963267948966)if kind=='ran1'else 0
        if kind=='marisa':
            point=FRAME-0x28;v.mem_write(point,raw[POS-B:POS-B+12])
    if kind=='saki':v.mem_write(BOMB+0x12c,word(z)+word(y)+word(x0))
    if kind=='aun':
        ebx=BOMB+0xc4;v.mem_write(BOMB+0x128,word(y)+word(x0)+word(z))
    if kind=='yachie':
        ebx=BOMB+0xc4;v.mem_write(BOMB+0xfc,word(y));v.mem_write(FRAME-16,word(x0));z=6
    if kind.startswith('burst'):
        v.mem_write(FRAME-4,word(x0));y=0;z=6
    if kind=='pl14':
        v.mem_write(BOMB+0xfc,word(y)+word(x0));z=8
    for key,val in [(SP,SP0),(x.UC_X86_REG_EBP,FRAME),(x.UC_X86_REG_EDI,BOMB),(x.UC_X86_REG_ESI,POS),
        (x.UC_X86_REG_EBX,ebx),(x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80),(CX,0x41111222),
        (X0+3,0x40800000),(X0+2,0x40800000)]:v.reg_write(key,val)
    begin(c,raw,edge);c.commands=commands;c.kind=h;c.events=[];c.stores=[]
    c.until=h;v.emu_start(start,STOP,count=30)
    check(v.reg_read(IP)==h and v.reg_read(CX)==M and not c.events,'caller setup '+str((kind,c.mode,j,hex(v.reg_read(IP)),hex(v.reg_read(CX)),len(c.events))))
    sp=v.reg_read(SP)
    check(sp==SP0-20 and c.read(sp,12)==word(site+5)+word(point)+word(size if h==RECT else z),'real stack binding')
    if h!=RECT:check(v.reg_read(X0+2)&MASK==x0,'first scalar')
    check(v.reg_read(X0+3)&MASK==y,'second scalar')
    saved=tuple(v.reg_read(k)for k in SAVED)
    args=expect(b,h,point,size,c.read(point,12),c.read(size,12),(x0,y,z),commands,stats)
    c.until=site+5;v.emu_start(c.addr[h],STOP,count=30000)
    check(v.reg_read(IP)==site+5 and v.reg_read(SP)==SP0 and get(c.read(SP0,4))==0x785cdff3 and
       saved==tuple(v.reg_read(k)for k in SAVED),'return and stack')
    value=(c.read(B,LEN),v.reg_read(AX),tuple(c.events))
    check(value==args and c.read(B-16,16)==edge==c.read(B+LEN,16),'unexpected result '+str((j,kind,c.mode)))
    return digest(value)+repr(c.stores).encode()
def run(seed,n):
    plan,cs=start();hs={m:hashlib.sha256()for m in cs};stats=Counter()
    for c in cs.values():setup(c,plan);stage(c,cs['R'].img)
    for setup_pc,(_,_,name) in SITES.items():
        r=keyed(seed,'area-caller/'+name)
        for j in range(n):
            b,commands=sample(r,j);xyz=shape(r,SITES[setup_pc][0],j);edge=r.randbytes(16)
            for m,c in cs.items():
                row=execute(c,setup_pc,b,commands,xyz,j,edge,stats if m=='R'else Counter());hs[m].update(row)
                if m=='R':ref=row
                check(row==ref,'caller order or result')
            stats[name]+=1
    digests={m:w.hexdigest()for m,w in hs.items()}
    return dict(summary=dict(roots=3,cases=n*len(SITES),invocations=n*len(SITES)*3,failures=0),
         expected=digests['R'],hashes=digests,sites=SITES,differences={},history=stats,additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
