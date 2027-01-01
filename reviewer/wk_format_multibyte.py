"""Original 384 legal format fixtures and new tests using both real images."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_owned_format_context import *

def replay(seed,additional):
    runs=[Run(m)for m in 'RAB']
    plan=load('plan')
    for e in runs:
        e.disable_instruction_hooks()
        e.entry=0x401ac0 if e.mode=='R'else identify(e.image,plan,O)[1][0x401ac0]
    rr=random.Random(0x401ac0)
    rows=[]
    for i in range(384+additional):
     if i==384:rr=random_for(seed,'legacy-multibyte')
     data=bytearray(rr.randbytes(0x10000));kind=i%8;p=D+0x1000;fmt=D+0x200;out=D+0x600
     text=('x','é','漢','ソ')[i%4]*(i*7%60)
     try:raw=text.encode(('utf-8','cp932','cp437')[i%3])
     except UnicodeEncodeError:raw=b'Q'*(i*7%60)
     if kind==0:raw=b'A'*(255 if i==0 else i%250);f=b'%s';args=[p];want=raw
     elif kind==1:z=i*71-12480;h=(i*131453)&0xffffffff;f=b'%s:%04d:%08X';args=[p,z,h];want=raw+b':'+('%04d:%08X'%(z,h)).encode()
     elif kind==2:f=b'%.10s';args=[p];want=raw[:10]
     elif kind==3:f=b'%*.*s';args=[15,6,p];want=raw[:6].rjust(15)
     elif kind==4:f=b'%% %c | %u';args=[65,i*91];want=b'% A | '+str(i*91).encode()
     elif kind==5:f=b'%ssnapshot\\th19_%.3d.bmp';args=[p,i];want=raw+b'snapshot\\th19_%03d.bmp'%i
     elif kind==6:f=b'';args=[];want=b''
     else:f=b'%s';raw=b'';args=[p];want=b''
     cap=max(len(want)+1,256 if i%3==0 else len(want)+1+i%64)
     data[fmt-D:fmt-D+len(f)+1]=f+b'\0';data[p-D:p-D+len(raw)+1]=raw+b'\0'
     results=[]
     for e in runs:
        e.reset();e.m.mem_write(D,bytes(data))
        got=e.invoke(e.entry,0,0x314159,(out,cap,fmt,*args))
        mem=bytes(e.m.mem_read(D,0x10000))
        check(got==len(want) and mem[out-D:out-D+len(want)+1]==want+b'\0','multibyte output')
        check(mem[:out-D]==data[:out-D]and mem[out-D+cap:]==data[out-D+cap:],'multibyte guard')
        results.append((got,sha(mem),e.services.copy(),e.error))
     check(results[0]==results[1]==results[2],'full buffer or Windows service mismatch')
     rows.append(dict(i=i,kind=kind,capacity=cap,output=results[0][:2]))
    return dict(summary=dict(roots=1,cases=len(rows),invocations=len(rows)*3,failures=0),rows=rows,differences={})

if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
