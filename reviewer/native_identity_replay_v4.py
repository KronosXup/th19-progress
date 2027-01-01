"""Explicit original ReplayChannel array callback identity only. All ordinary original/native gates remain unchanged."""
import sys
sys.path[:0]=['/judge','/libpy']
from gate133 import check,Image,ORIGINAL,sha
from native_identity_v3 import identify as existing,named,instructions,call_site,rtti
from pathlib import Path
from capstone.x86 import X86_INS_PUSH,X86_INS_CALL,X86_OP_IMM,X86_OP_MEM,X86_INS_LEA,X86_REG_EAX,X86_REG_EBP
SYMBOL='??1ReplayChannel@@QAE@XZ'
CTOR='?create_replay@@YGPAVReplayInf@@PBD@Z'
DTOR='??1ReplayInf@@UAE@XZ'
CHANNEL_CTOR='??0ReplayChannel@@QAE@XZ'
CI='??_L@YGXPAXIIP6EX0@Z1@Z'
DI='??_M@YGXPAXIIP6EX0@Z@Z'
UI='?__ArrayUnwind@@YGXPAXIIP6EX0@Z@Z'
SPEC=dict(kind='array_callback',symbol=SYMBOL,pdb_name='ReplayChannel::~ReplayChannel',retail_owner_vtable='0x5a99a4',linked_owner_vtable='??_7ReplayInf@@6B@',owner_type='.?AVReplayInf@@',
    retail_create=dict(address='0x4300b0',length=332,callback_offset=195,call_offset=228,owner_vptr_field=109),
    retail_destroy=dict(address='0x550a60',length=869,callback_offset=783,call_offset=799),
    linked_create=dict(symbol=CTOR,pdb_name='create_replay',pdb_length=332,callback_offset=195,call_offset=228,owner_vptr_field=102),
    linked_destroy=dict(symbol=DTOR,pdb_name='ReplayInf::~ReplayInf',pdb_length=866,callback_offset=774,call_offset=790),
    constructor_iterator=CI,destructor_iterator=DI,unwind_iterator=UI,element_count=7,element_size=40,array_offset=180)
def array_identity(img,plan,ref,h,s):
    check(h=='0x430280' and s==SPEC,'exact explicit original independently verified array-callback schema')
    row=plan['procedures'][h];check(row['length']==row['pdb']==80 and row['span']==80,'unchanged full measured original array member destructor')
    a=int(h,16);p=named(img,dict(symbol=SYMBOL,pdb_name=s['pdb_name'],pdb_length=row['pdb']))
    lc=named(img,{k:s['linked_create'][k]for k in ('symbol','pdb_name','pdb_length')});ld=named(img,{k:s['linked_destroy'][k]for k in ('symbol','pdb_name','pdb_length')})
    def official(n,owner,pdb,size):
        pc=img.symbols.get(n);check(pc is not None and img.code(pc) and img.units[n]==owner and pc in img.starts and img.procs.get(pc)==[(pdb,size)],'actual stock named vector iterator identity');return pc
    ci=official(CI,'libcmt:ehvecctr.obj',"eh vector constructor iterator'",116);di=official(DI,'libcmt:ehvecdtr.obj',"eh vector destructor iterator'",133);ui=official(UI,'libcmt:ehvecdtr.obj','__ArrayUnwind',144)
    ctor_ch=named(img,dict(symbol=CHANNEL_CTOR,pdb_name='ReplayChannel::ReplayChannel',pdb_length=42))
    def code(im,base,extent):return {x.address-base:x for x in instructions(im,base,extent)}
    def at(z,off,b):check(z[off].bytes.hex()==b,'actual independently decoded original/linked iterator instruction')
    def imm_push(im,z,base,off,target):
        i=z[off];check(i.id==X86_INS_PUSH and i.size==5 and i.imm_offset==1 and i.imm_size==4 and len(i.operands)==1 and i.operands[0].type==X86_OP_IMM and i.operands[0].imm==target and base+off+1 in im.reloc and im.ptr(base+off+1)==target,'actual PE relocated callback argument push')
    def owner_line(im,vt):
        c=im.ptr(vt-4);ch=im.ptr(c+16);arr=im.ptr(ch+12);return [im.read(im.ptr(im.ptr(arr+4*k))+8,128).split(b'\0')[0].decode()for k in range(im.ptr(ch+8))]
    for im,ctors,dtors,cbase,dbase,callback,channel,ci0,di0,ui0,vt in (
      (ref,s['retail_create'],s['retail_destroy'],0x4300b0,0x550a60,a,0x430200,0x463400,0x463474,0x4634f9,int(s['retail_owner_vtable'],16)),
      (img,s['linked_create'],s['linked_destroy'],lc,ld,p,ctor_ch,ci,di,ui,img.symbols[s['linked_owner_vtable']])):
        old=im is ref;cbody=ctors['length']if old else ctors['pdb_length'];dbody=dtors['length']if old else dtors['pdb_length']
        c=code(im,cbase,cbody);d=code(im,dbase,dbody)
        check(rtti(im,vt)==s['owner_type'] and owner_line(im,vt)==['.?AVReplayInf@@','.?AVTaskInf@@'],'actual matching original/native ReplayInf ownership RTTI hierarchy')
        vo=ctors['owner_vptr_field'];hits=[i for i in c.values()if i.address-cbase+i.imm_offset==vo and i.imm_size==4]
        check(len(hits)==1 and hits[0].mnemonic=='mov'and hits[0].operands[0].type==X86_OP_MEM and hits[0].operands[0].mem.disp==0 and im.ptr(cbase+vo)==vt and cbase+vo in im.reloc,'actual containing ReplayInf construction owner table')
        j=ctors['callback_offset'];imm_push(im,c,cbase,j,callback);imm_push(im,c,cbase,j+5,channel);at(c,j+10,'6a07');at(c,j+12,'6a28');at(c,j+14,'8d86b4000000');at(c,j+20,'898eac000000');at(c,j+26,'50');at(c,j+27,'898eb0000000');call_site(im,cbase,cbody,ctors['call_offset'],ci0)
        j=dtors['callback_offset'];imm_push(im,d,dbase,j,callback);at(d,j+5,'6a07');at(d,j+7,'6a28');at(d,j+9,'8d83b4000000'if old else'8d87b4000000');at(d,j+15,'50');call_site(im,dbase,dbody,dtors['call_offset'],di0)
        # Actual complete official routine layout includes the independently called cleanup helper; verify callback argument forwarding, not function byte credit.
        x=code(im,ci0,116);y=code(im,di0,133);u=code(im,ui0,144)
        at(x,0x25,'8b4d08');at(x,0x28,'ff5514');at(x,0x2b,'8b450c');at(x,0x2e,'014508');at(x,0x57,'c21400')
        call_site(im,ci0,116,0x43,ci0+0x60);at(x,0x64,'ff7518');at(x,0x67,'53');at(x,0x68,'ff750c');at(x,0x6b,'ff7508');call_site(im,ci0,116,0x6e,ui0)
        at(y,0x31,'2bf3');at(y,0x3f,'8bce');at(y,0x41,'ff5514');at(y,0x66,'c21000');at(u,0x2d,'ff5514')
    return p
def identify(img,plan,ref=None):
    specs=plan.get('native_entries',{});extra={h:s for h,s in specs.items()if s['kind']=='array_callback'}
    if not extra:return existing(img,plan,ref)
    check(set(extra)=={'0x430280'}and set(extra)<=set(plan['procedures']),'explicit exact original native array callback only')
    if ref is None:
        p=Path('/reference/original.exe');check(sha(p.read_bytes())==ORIGINAL==plan['reference'],'original pin');ref=Image(p)
    base=dict(plan,procedures={h:x for h,x in plan['procedures'].items()if h not in extra},native_entries={h:s for h,s in specs.items()if h not in extra})
    labels,loc=existing(img,base,ref)
    for h,s in extra.items():
        p=array_identity(img,plan,ref,h,s);a=int(h,16);check(a not in loc and p not in loc.values()and s['symbol']not in labels.values(),'unique nonvirtual array callback identity');loc[a]=p;labels[h]=s['symbol']
    check(set(labels)==set(plan['procedures'])and len(set(loc.values()))==len(loc),'actual complete unique native entry set')
    return labels,loc
def mapped(img,plan):return identify(img,plan)
