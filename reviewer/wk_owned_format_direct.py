"""Directly execute both original formatting functions, native wrappers and their actual CRT backend."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_owned_format_context import *
PLAIN=0x401ac0
ARGS=0x401a80
OPTIONS=0x401f50
LIBRARY=0x472bf7
PTR=0x5d1990
SIZES={PLAIN:30,ARGS:51,OPTIONS:6}
class Formatter(Run):
    def __init__(self,mode):
        super().__init__(mode)
        self.disable_instruction_hooks()
        plan=load('plan')
        if mode=='R':
            self.at={h:h for h in (PLAIN,ARGS,OPTIONS,LIBRARY,PTR)}
        else:
            self.at=identify(self.image,plan,O)[1]
        self.bytes_seen={h:set()for h in SIZES}
        self.watching=False
        for h,n in SIZES.items():
            start=self.at[h]
            def block(vm,pc,size,h):
                a=pc-self.at[h]
                check(0<=a and a+size<=SIZES[h],'instruction outside declared source extent')
                self.bytes_seen[h].update(range(a,a+size))
            self.m.hook_add(UC_HOOK_CODE,block,h,begin=start,end=start+n-1)
        def note(vm,pc,size,h):
            if not self.watching:return
            frame=vm.reg_read(UC_X86_REG_ESP)
            args=lambda n:tuple(unpack('<'+'I'*n,vm.mem_read(frame+4,4*n)))
            if h==PLAIN:check(args(3)==self.common and self.entry==PLAIN,'variadic arguments')
            if h==ARGS:check(args(5)==self.common+(0,self.va),'wrapper arguments')
            if h==OPTIONS:
                check(self.d(frame)==self.at[ARGS]+26,'unexpected options consumer')
            if h==LIBRARY:
                check(self.d(frame)==self.at[ARGS]+36 and args(7)==(self.d(self.at[PTR]),self.d(self.at[PTR]+4))+self.common+(0,self.va),'CRT ABI')
                check(bytes(vm.mem_read(self.va,len(self.values)))==self.values,'bad va_list backing')
            self.trace.append(hex(h))
        for h in (*SIZES,LIBRARY):
            at=self.at[h]
            self.m.hook_add(UC_HOOK_CODE,note,h,begin=at,end=at)
        def writer(vm,kind,at,n,v,_):
            if self.watching and D<=at<D+0x10000:
                check(self.output<=at and at+n<=self.output+self.capacity,'outside declared buffer')
                self.stores.append((at-self.output,n,v&((1<<(n*8))-1)))
        self.m.hook_add(UC_HOOK_MEM_WRITE,writer,begin=D,end=D+0xffff)
    def configure(self,variant):
        retail=self.mode=='R'
        def loc(s,address):return address if retail else self.image.symbols[s]
        pointers=loc('___acrt_initial_locale_pointers',0x5c3f90)
        data=self.d(pointers);multibyte=self.d(pointers+4)
        check(data==loc('___acrt_initial_locale_data',0x5c3ed8),'wrong initial locale pointer')
        self.w(loc('___acrt_current_locale_data',0x5d1050),data)
        self.w(loc('___acrt_current_multibyte_data',0x5d14b4),multibyte)
        self.w(PT+0x4c,data);self.w(PT+0x48,multibyte)
        self.w(loc('___acrt_locale_changed_data',0x5d0f68),int(variant=='changed'))
    def case(self,h,trial):
        data,output,capacity,fmt,values,expected=trial
        self.reset();self.events.clear();self.visits.clear()
        self.trace=[];self.stores=[];self.entry=h
        self.output,self.capacity=output,capacity
        self.common=(output,capacity,fmt)
        self.values=b''.join(pk(k)for k in values)
        self.va=SP+16 if h==PLAIN else D+0x8100
        args=self.common+tuple(values) if h==PLAIN else self.common+(0,self.va)
        buf=bytearray(data)
        if h==ARGS:buf[0x8100:0x8100+len(self.values)]=self.values
        self.m.mem_write(D,bytes(buf));self.watching=True
        n=self.invoke(self.at[h],0x73ac7533,0xf52c2418,args)
        self.watching=False
        seen=bytes(self.m.mem_read(D,len(buf)));at=output-D
        check(n==len(expected)and seen[at:at+n+1]==expected+b'\0','formatted output mismatch')
        check(seen[:at]==buf[:at]and seen[at+capacity:]==buf[at+capacity:],'guard data modified')
        order=([PLAIN]if h==PLAIN else[])+[ARGS,OPTIONS,LIBRARY]
        check(self.trace==list(map(hex,order))and not self.events and not self.live,'missing or repeated real call')
        return n,sha(seen),self.trace,self.stores,self.services.copy(),self.error,dict(self.visits)
def make(rr,i):
    data=bytearray(rr.randbytes(65536));out=D+0x2107+(i%13);fmt=D+0x4e8;p=D+0x4109
    k=i%12;v=rr.randrange(-2**31,2**31);h=rr.getrandbits(32)
    raw=[b'',b'ASCII',b'\x83\x5c\x82\xa0',b'\xc3\xa9',b'\xe7\x8d\xa3',b'\x82'][i//12%6]
    if k==0:
        raw=b'Q'*(255 if i%24==0 else 1)
        f=b'%s';args=(p,);expected=raw
    elif k==1:
        f=b'%s:%+06d/%08X';args=(p,v,h);expected=raw+(':%+06d/%08X'%(v,h)).encode()
    elif k==2:
        f=b'%02u/%02u/%02u %02u:%02u';args=(i%100,i%12+1,i%28+1,i%24,i%60);expected=f%args
    elif k==3:
        f=b'%*.*s';args=(12,3,p);expected=raw[:3].rjust(12)
    elif k==4:
        f=b'%d %u %x';args=(v,h,h);expected=f%args
    elif k==5:
        f=b'%c:%%:%c';args=(65,113);expected=b'A:%:q'
    elif k==6:
        f=b'';args=();expected=b''
    elif k==7:
        f=b'%.8u';args=(h,);expected=f%args
    elif k==8:
        f=b'%-9.4s';args=(p,);expected=raw[:4].ljust(9)
    elif k==9:
        f=b'%s/screen_%04u.bmp';args=(p,i);expected=raw+(b'/screen_%04u.bmp'%i)
    elif k==10:
        f=b'%I64u';args=(h,v);expected=str(h+((v&0xffffffff)<<32)).encode()
    else:
        f=b'%8s-%s-%%';args=(p,p);expected=raw.rjust(8)+b'-'+raw+b'-%'
    cap=len(expected)+1+(0 if i%3==0 else rr.randrange(128))
    data[fmt-D:fmt-D+len(f)+1]=f+b'\0';data[p-D:p-D+len(raw)+1]=raw+b'\0'
    return bytes(data),out,cap,fmt,args,expected
def run(seed,n):
    es=[Formatter(m)for m in 'RAB']
    outputs={};goals=[];service_counts=collections.Counter()
    for h in (ARGS,PLAIN):
        hashes={m:hashlib.sha256()for m in 'RAB'}
        kinds=collections.Counter()
        for state in ('default','initial','changed'):
            # Use the same valid inputs under each environment in each independent machine.
            rr=random_for(seed,hex(h))
            for e in es:
                if state!='default':e.configure(state)
            for i in range(n):
                t=make(rr,i);x=[e.case(h,t) for e in es]
                if not x[0]==x[1]==x[2]:
                    delta=[k for k in range(len(x[0])) if len({repr(z[k])for z in x})!=1]
                    raise ValueError('state, call or ordered-write divergence '+str((h,state,i,delta)))
                for m,r in zip('RAB',x):hashes[m].update(repr(r).encode())
                key=state+'/'+str(x[0][-1].get('TlsGetValue',0))
                service_counts[key]+=1;kinds[str(i%12)]+=1
                goals.append((hex(h),state,i,len(t[-1]),t[2],len(x[0][3])))
        dig={m:y.hexdigest()for m,y in hashes.items()}
        cov={e.mode:dict(body=SIZES[h],covered=len(e.bytes_seen[h]),byte_offsets=sorted(e.bytes_seen[h]))for e in es}
        check(len(set(dig.values()))==1 and cov['R']==cov['A']==cov['B'] and cov['R']['covered']==SIZES[h],'coverage')
        outputs[hex(h)]=dict(cases=n*3,blocks=cov,same_observed_blocks=True,hashes=dig,expected=dig['R'],models=['Windows thread state. Original and linked CRT and format wrappers execute directly.'],paths=dict(kinds),failures=0)
        check(all(len(e.bytes_seen[OPTIONS])==6 for e in es),'option helper coverage')
        if h==ARGS:es=[Formatter(m)for m in 'RAB']
    check(service_counts=={'default/0':2*n,'initial/0':2*n,'changed/0':n,'changed/1':n},'real locale-dependent service path')
    return dict(summary=dict(roots=2,cases=6*n,invocations=18*n,failures=0),observations=outputs,differences={},samples=goals,option_bytes=6,service_counts=dict(service_counts))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
