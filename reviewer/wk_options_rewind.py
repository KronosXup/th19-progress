"""Exercise client rollback and message isolation on the retail image and both new images."""
import sys,copy
sys.path[:0]=['/judge','/libpy']
from wk_options_runtime import *

class Rewind(OptionClient):
 def prime(self,i,t):
    phase,age,choice,button,held,music,sfx,mode,pref,block,active,alternate,kind=t
    data=bytearray(256)
    data[202]=music;data[203]=sfx;data[206]=pref
    self.prepare(i,kind,bytes(data));m=self.m;w=self.w
    m.mem_write(MAN,bytes(0x100));m.mem_write(MENU,bytes(0x13c));m.mem_write(KEYS,bytes(32))
    w(self.manager,MAN);w(self.option,MENU);w(MENU,self.vt_option)
    w(MENU+0x14,choice);w(MENU+0x1c,6);w(MENU+0x14+0xd0,1)
    w(MENU+0x134,alternate);w(MENU+0x138,phase)
    w(self.block,block);w(self.flags,(mode<<2)|0x9aae1001)
    w(self.keys,KEYS if active else 0);w(KEYS+16,button);w(KEYS+8,held)
    w(self.slot,KEYS+24);w(KEYS+24,float_bits(1.0))
    for base,count in ((0xec,age),(0x10c,i%8),(0x120,i%5)):
        w(MENU+base,count-1);w(MENU+base+4,count);w(MENU+base+8,float_bits(count))
        w(MENU+base+16,1)
    m.mem_write(self.audio,bytes(0x22f4));m.mem_write(self.mix,bytes(12))
    for j in range(12):w(self.audio+28+j*0x208,-1)
    for j in (2,7,9,10):m.mem_write(self.sounds+j*20+10,pack('<h',j*3))
    self.live[MENU]=0x13c;self.write_trace=[];self.watching=True;self.counts.clear()

 fields=('i','kind','f','opens','p','fail_alloc','alloc_count','live','events','blobs','error','visits',
         'service_order','counts','dialogs','registrations','watching','write_trace','actual_writes','capturing')
 def snapshot(self):
    image=self.m
    state={n:copy.deepcopy(getattr(self,n))for n in self.fields}
    spans=[]
    for start,end,permissions in image.mem_regions():
        # The program text is never a restore target.
        if not self.image.code(start):
            spans.append((start,bytes(image.mem_read(start,end-start+1))))
    return (image.context_save(),state,spans)
 def rewind(self,point):
    context,fields,spans=point
    self.m.context_restore(context)
    for name,value in fields.items():setattr(self,name,copy.deepcopy(value))
    for at,values in spans:
        self.m.mem_write(at,values)
        check(bytes(self.m.mem_read(at,len(values)))==values,'self snapshot mismatch')
 def sequence(self,buttons):
    frames=[]
    for mask in buttons:
        check(self.d(self.option)==MENU,'update called after destruction')
        self.w(KEYS+16,mask)
        result=self.call(self.update,MENU)
        alive=self.d(self.option)==MENU
        obj=bytes(self.m.mem_read(MENU+4,0x138))
        frames.append([result,alive,sha(obj),self.d(MENU+0x138),self.d(MENU+0xf0),self.d(MENU+0x14),
            self.d(self.flags),sha(bytes(self.m.mem_read(self.audio,0x22f4))),sha(bytes(self.m.mem_read(self.mix,12))),
            sha(bytes(self.m.mem_read(self.cfg,256))),sha(repr(self.events).encode()),sha(repr(self.service_order).encode()),
            sha(repr(self.write_trace).encode()),self.error,self.d(self.handle),self.state(),[sha(v) for v in self.blobs],
            dict(self.counts),sorted(self.live.items())])
        if not alive:break
    return frames
 def replay(self,i,params,real,guess):
    self.prime(i,params)
    saved=self.snapshot()
    original=self.sequence(real)
    predicted=self.sequence_after(saved,guess)
    corrected=self.sequence_after(saved,real)
    check(original==corrected,'same image did not reproduce a confirmed sequence')
    check(original!=predicted,'negative input did not diverge')
    return original,predicted,corrected
 def sequence_after(self,point,buttons):
    self.rewind(point)
    return self.sequence(buttons)

def run(seed,n):
    es=[Rewind('rollback',m)for m in 'RAB']
    rr=random.Random(seed+'|options-rewind')
    calls=collections.Counter();paths=collections.Counter();total=0;events=[]
    for i in range(n):
        choice=(0,1,2,3,4,5,5,5)[i%8]
        pressed=1 if choice>=3 else 0x80
        kind=('ok','partial','open-fail','false-short','cwd-fail','false-full')[i//8%6]
        use_actual=(i%8)!=7
        real=[pressed if use_actual else 0]+[0]*11
        guess=[0 if use_actual else pressed]+[0]*11
        setup=(2,rr.randrange(90),choice,0,0,rr.randrange(5,95),rr.randrange(5,95),rr.randrange(10),rr.randrange(6),0,1,0,kind)
        runs=[e.replay(i,setup,real,guess)for e in es]
        check(runs[0]==runs[1]==runs[2],'menu state, service events or discarded save differs across images '+str(i))
        confirmed,predicted,corrected=runs[0]
        total+=sum(map(len,runs[0]))
        if choice==5:
            check((not confirmed[-1][1])==use_actual and predicted[-1][1]==use_actual,'owner lifetime')
            for series,expect in ((predicted,not use_actual),(corrected,use_actual)):
                status=series[-1]
                check(status[-2].get('path',0)==status[-2].get('save',0)==int(expect),'duplicate or missing write callback')
                check(len(status[-3])==(2 if expect and kind!='open-fail' else 0),'speculative output escaped')
            paths['confirmed_exit' if use_actual else 'discarded_exit']+=1
        else:paths['movement_and_settings']+=1
        calls.update(corrected[-1][-2])
        events.append([i,choice,kind,len(confirmed),len(predicted),sha(repr(confirmed).encode()),sha(repr(predicted).encode()),sha(repr(corrected).encode())])
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=0),differences={},frames_per_image=total,paths=paths,calls=calls,events=events,
        scope='Memory-only Windows services. Compare each image with its own restored state before cross-image comparison. No real disk, display or playback.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
