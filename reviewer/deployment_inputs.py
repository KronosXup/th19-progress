"""Read-only observation of the two sides, order of ownership changes, allocation, and signals."""
import sys
sys.path[:0]=['/judge','/libpy']
from bloom_probe import *
import bloom_probe as old
from unicorn import UC_HOOK_MEM_READ,UC_MEM_READ
# Independent reference table. Slot base, emitting and following numeric programs,
# minimum, multiplier, width change/baseline, optional height change/baseline, owner bytes.
STARTS={
 0x417f10:(0x5a8ca0,20,17,120,320,224,128,32,16,300),
 0x418e60:(0x5a8d5c,16,13,120,300,64,32,0,0,252),
 0x41bf70:(0x5a904c,17,14,220,320,64,64,0,0,252),
 0x41d650:(0x5a9108,13,9,200,370,40,64,0,0,252),
 0x41ed00:(0x5a91e8,14,11,180,400,32,48,0,0,296),
 0x420c80:(0x5a9264,17,14,140,280,16,160,0,0,256),
 0x4228b0:(0x5a9320,18,15,160,280,48,144,16,48,312),
 0x4244f0:(0x5a9428,19,16,90,220,48,400,0,0,256),
 0x427020:(0x5a9554,14,11,180,330,48,320,0,0,260),
 0x428d60:(0x5a9610,15,12,120,340,48,128,0,0,292),
 0x42a910:(0x5a96d8,14,11,180,320,48,144,0,0,260),
 0x42bd50:(0x5a9794,16,13,260,400,256,192,0,0,260),
 0x42cf70:(0x5a9874,15,12,120,180,256,192,128,96,312)}
DELETES={0x40d000:200,0x417060:300,0x417e70:252,0x41aa60:308,0x420be0:296,
         0x422880:256,0x4244c0:312,0x426fc0:288,0x428d30:260,0x42a8e0:292}
ENDING={0x40d030:200,0x41f3e0:296,0x4298c0:292}
SHARED=(0x417520,0x4ed580,0x4ed640,0x515200)
ALL_NEW=(*STARTS,*DELETES,*SHARED,*ENDING)
CONTROL=DATA+0x2b000
STATUS=DATA+0x28000
ENEMIES=DATA+0x2c000
SCENE=0x5d1a50
BOARD=DATA+0x20000
TABLE=0x5a83e0
NOTICE=0x625440
DESCRIPTOR=0x5c4e0a
GUARD=0x62ad48
OWNER=9
STATS=10
CONTROLS=11
CONDITIONS=12
COUNTERS=13
QUEUED=14
ROWS=15
LIVE=0x87650005
ORDER=[4,6,7,8]
DIRECTIONS=[0x3dcccccd,0xbdcccccd,0x3dccccce,0xbdccccce,0x3dcccccc,0xbdcccccc,0,0x80000000,0x3f800000,0xbf800000]
def f32(x):return single(fbits(x))
def bound(value,maximum):return min(max(value,0),maximum)
def desc(a):return next(d for d,n in DELETES.items()if n==a)
def extra_keys(a):
    return {0x41ed00:(0xfc,0x100),0x428d60:(0x104,0x108)}.get(a,())
def inspect_tables(c,plan):
    active={TABLE:{0:0x40d000,1:0x4ed4a0,5:0x40d030}}
    for a,v in STARTS.items():
        drop=desc(v[-1]);details=plan['procedures'][hex(a)]['details']
        check((int(details['table'],16),int(details['delete'],16),details['size'],details['creates'])==(v[0],drop,v[-1],len(extra_keys(a))+2),'unexpected adjacent slots')
        active[v[0]]={0:drop,1:a,4:0x41f3e0 if a==0x41ed00 else 0x4298c0 if a==0x428d60 else 0x418420,5:0x418490}
    for tab,chosen in active.items():
        recorded=plan['anchors'][hex(tab)]
        check(recorded['slots']=={str(i):hex(v)for i,v in chosen.items()} and recorded['omitted_slots']==[j for j in range(7)if j not in chosen],'slot list')
        for j in range(7):
            p=c.addr[tab]+4*j;v=get(c.read(p,4))
            if j in chosen:check(v==c.addr[chosen[j]]and p in c.img.reloc and c.img.code(v),'wrong slot '+repr((hex(tab),j)))
            elif c.mode!='R':check(not v and p not in c.img.reloc,'undeclared method')
            else:check(p in c.img.reloc and c.img.code(v),'missing reference member')
    check(c.addr[SIDES]+28==c.addr[SIDES+28],'side-control displacement')
def prepare(c,plan):
    old.initialize(c,plan);inspect_tables(c,plan)
    c.guard=c.addr[GUARD];c.mutex[c.guard]=2
    for p,n in [(c.guard,48),(c.addr[NOTICE],0x22f4),(c.addr[SCENE],4),(c.addr[SIDES],120)]:side_ops.write_pages(c,p,n)
    c.regions[OWNER]=(BASE,312+32)
    c.regions.extend([(CONTROL,0x200),(STATUS,0x400),(ENEMIES,0x200),(c.addr[NOTICE],0x22f4),(BOARD,0x100),(c.guard,48)])
    c.ticket=c.img.symbols['_release_ticket']if c.mode!='R'else None
    if c.ticket:side_ops.write_pages(c,c.ticket,12)
    c.releases=[];c.touch=[];c.load_order=[]
    def memory(v,k,p,n,val,_):
        offset=p-CLOCK_OWNER
        if k==UC_MEM_READ:
            if n==4 and offset in (4,0xc4):c.load_order.append(('r',offset))
            return
        if not 0<=offset<=c.width-n:c.bad.append(('owner',offset,n))
        c.touch.append((offset,n))
        if offset in (0,4,0xc8,0xf0,0xfc,0x120,0x12c):c.load_order.append(('w',offset))
    c.v.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,memory,begin=BASE,end=BASE+343)
    def watch(vm,p,n,k):
        sp=vm.reg_read(SP);owner=vm.reg_read(CX)
        if k in (0x46338c,0x4633ed):
            ret,handle,size=struct.unpack('<III',c.read(sp,12))
            check(handle==CLOCK_OWNER and c.img.code(ret)and not c.releases,'unknown deletion')
            if k==0x46338c:check(size==c.width,'wrong allocation width')
            else:check(c.read(c.guard+40,8)==word(41)+word(1),'storage not guarded')
            check(get(c.read(handle,4))==c.addr[TABLE],'table still live during release')
            c.releases.append('sized'if k==0x46338c else 'unsized')
            c.callsites.append(('release',k,handle,size if k==0x46338c else 0))
            if c.mode=='R':
                vm.reg_write(AX,0x5537a9cf);vm.reg_write(DX,0x20d00d00);vm.reg_write(CX,0x948f3022)
                vm.reg_write(SP,sp+4);vm.reg_write(IP,ret)
        elif k in (0x4cb830,0x4cb7a0,0x4bb8d0):
            if k==0x4bb8d0:check(owner==c.addr[NOTICE],'request receiver')
            c.callsites.append(('notification'if k==0x4bb8d0 else 'immediate'if k==0x4cb7a0 else'delayed',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==0x4ed4a0:c.callsites.append(('bind',owner,get(c.read(sp+4,4))))
        elif k==0x4ed3d0:c.callsites.append(('amount',owner,*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==0x515200:c.callsites.append(('panel',owner))
        elif k==0x4ed640:c.callsites.append(('destroy',owner))
        elif k in DELETES:c.callsites.append(('drop',owner,k,get(c.read(sp+4,4))))
        elif k in (0x40d030,0x418420,0x41f3e0,0x4298c0,0x418490):c.callsites.append(('retire',owner,k))
    for k in (0x46338c,0x4633ed,0x4cb830,0x4cb7a0,0x4bb8d0,0x4ed4a0,0x4ed3d0,0x515200,0x4ed640,*DELETES,0x40d030,0x41f3e0,0x4298c0,0x418420,0x418490):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,watch,k,begin=p,end=p)
    return c
def shape(key,j):
    if key in STARTS:return key,STARTS[key][-1]
    size=DELETES.get(key,ENDING.get(key,200))
    a=next((a for a,v in STARTS.items()if v[-1]==size),0)
    return a,size
def initialize_case(seed,j,key):
    a,z=shape(key,j)
    r=keyed(seed,'deployment/'+hex(key)+'/'+str(j))
    side=j%2;tab=STARTS[a][0]if a else TABLE
    base,glob,_,_,meta=seed_state(seed+'/'+hex(key),j,CREATE)
    rows=list(base);ob=bytearray(rows[0]);bank=bytearray(rows[3]);freelist=bytearray(rows[1])
    first,sub=STARTS[a][1:3]if a else(16,13)
    templates={}
    for script in (first,sub):
        off=ORIGINALS-ORIGIN+meta['chosen']*WIDTH
        item=bytearray(bank[off:off+WIDTH])
        put(item,0x28,script);put(bank,SCRIPTS-ORIGIN+script*4,CODE)
        templates[PATTERNS+WIDTH*script]=bytes(item)
    put(bank,0x210,PATTERNS)
    put(freelist,4,ptr(4)+0x634);put(freelist,16,ptr(8)+0x634)
    for ix,k in enumerate(ORDER):
        q=mark(k);ob[q+0x644]=0;put(ob,q+0x648,k)
        before=FREES if not ix else ptr(ORDER[ix-1])+0x634
        after=0 if ix==len(ORDER)-1 else ptr(ORDER[ix+1])+0x634
        ob[q+0x634:q+0x644]=word(ptr(k))+word(after)+word(before)+word(FREES)
    pos=mark(5);put(ob,pos+0x4d8,LIVE);ob[pos+0x644]=1
    for off,value in ((0x540,0),(0x564,0),(0x578,0),(0x604,0),(0x2c,-1),(0x454,0)):put(ob,pos+off,value)
    rows[0]=bytes(ob);rows[1]=bytes(freelist);rows[3]=bytes(bank)
    data=bytearray(r.randbytes(344));sides=bytearray(120)
    stats=bytearray(r.randbytes(0x240));control=bytearray(r.randbytes(0x200))
    status=bytearray(r.randbytes(0x400));enemy=bytearray(r.randbytes(0x200))
    notify=bytearray(r.randbytes(0x22f4));hud=bytearray(r.randbytes(256))
    handles=[0,LIVE,LIVE^0x10000]
    for ix,off in enumerate((0x78,0x7c,*extra_keys(a))):put(data,16+off,handles[(ix+j)%3])
    for off in (4,0x80,0x84,0x88,0xb0,0xb4):put(data,16+off,r.randint(1,540))
    put(data,16,tab);put(data,16+0xc0,side);put(data,16+0xc4,SIDES+side*60)
    strength=[-2147483648,-1,0,1,10,100,1250,2499,2500,2501,2147483647,r.randint(-10,3000)][(j+j//12)%12]
    multiplier=[-1,0,1,30,99,100,150,199,200,201,r.randint(0,255)][(j//2+j%3)%11]
    put(stats,side*0x120+0x24,strength);put(stats,side*0x120+0x90,multiplier)
    put(stats,side*0x120+0x68,[-3,0,1,2,5,6,7,8,10,19][(j+j//10)%10])
    put(stats,side*0x120+0x6c,[-1,0,1,7,10,20][(j//2+j//60)%6])
    spots=[]
    for i in range(2):
        p=i*60;player=PLAYER_A+i*0x10000
        for k,v in [(4,player),(8,ENEMIES+256*i),(0x10,STATUS+512*i),(0x1c,CONTROL+256*i),(0x2c,STAT_A+i*0x120)]:put(sides,p+k,v)
        put(control,256*i+0x14,CLOCK_OWNER);put(control,256*i+0x18,[0,1,2][(j//2+i)%3])
        put(enemy,256*i+0x4c,r.randrange(1,10000))
        q=512*i
        for off,val in ((0x28,[0,59,60,61][j//4%4]),(0x7c,r.getrandbits(10)&~1 | (j//2%2)),(0xc0,STATUS+q+0x100),
                        (0x100+0x1c,STATUS+q+0x180),(0x180+0x18,(j//16)%3)):put(status,q+off,val)
        spots.append(struct.pack('<3f',r.uniform(-180,180),r.uniform(-30,460),r.uniform(-1,1)))
        row=16+i*0x6c;put(hud,row+0x64,i);put(hud,row+0x68,SIDES+60*i)
        for k in range(10):put(hud,row+0x1c+4*k,handles[(j+k+i)%3])
    kind=j%6
    for k in range(12):
        ident=k+11 if kind==5 or k<2 else -1
        if k==2 and kind in (1,2,3):ident=49
        if kind==4 and k==1:ident=-1
        put(notify,28+k*520,ident);put(notify,28+k*520+4,(0,1,59,60,0,3)[kind])
    rows.extend(map(bytes,(data,stats,control,status,enemy,notify,hud)));rows.append(LOCK_INIT)
    return dict(side=side,key=key,attack=a,width=z,table=tab,rows=rows,glob=glob,meta=meta,actors=bytes(sides),
       spots=spots,velocity=DIRECTIONS[(j+j//10)%10],templates=templates,active=bool(j%3),flag=(j//2)%4,j=j)
def clear(c):
    check(not c.held,'lock leaked from prior case');c.callsites.clear()
    c.releases.clear();c.touch.clear();c.load_order.clear();c.bad.clear();c.draws.clear()
def arrange(c,q):
    side=q['side'];c.width=q['width']
    rows=q['rows'].copy()
    rows[OWNER]=paint(paint(rows[OWNER],16,c.addr[q['table']]),16+0xc4,c.addr[SIDES]+60*side)
    for i in range(2):rows[ROWS]=paint(rows[ROWS],16+0x6c*i+0x68,c.addr[SIDES]+60*i)
    start_frame(c,rows,q['glob'])
    c.v.mem_write(c.addr[SCENE],word(BOARD if q['active']else 0));c.v.mem_write(c.addr[SIDES],q['actors'])
    if c.ticket:c.v.mem_write(c.ticket,word(CLOCK_OWNER)+word(c.width)+word(0))
    for i in range(2):
        p=PLAYER_A+0x10000*i
        c.write(p+0x44,word(ORIGIN if i==side else 0))
        c.write(p+0x68c,q['spots'][i])
        c.write(p+0x20f4,word(q['velocity'] if side==i else fbits(10)))
    for p,b in q['templates'].items():c.write(p,b)
    clear(c)
    return rows
