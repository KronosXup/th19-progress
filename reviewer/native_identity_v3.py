"""Strict native nonvirtual entry identity, extending only explicit real PDB/type/call-chain evidence.
The immutable byte-window, relocation, helper and behavioral comparators remain separate.
"""
import sys,re
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
from gate133 import Image,check,sha,ORIGINAL
from native_identity import identify as virtual_identity,rtti
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
from capstone.x86 import X86_INS_CALL,X86_INS_MOV,X86_INS_PUSH,X86_OP_IMM,X86_OP_MEM,X86_OP_REG,X86_REG_ECX
def instructions(im,a,n):
    d=Cs(CS_ARCH_X86,CS_MODE_32);d.detail=True
    check(im.code(a) and im.code(a+n-1) and 0<n<=100000,'real procedure code extent')
    return list(d.disasm(im.read(a,n),a))
def named(im,record,entry=True):
    n=record['symbol'];a=im.symbols.get(n)
    check(isinstance(n,str)and n.startswith('?')and (not entry or not re.match(r'^\?f_[0-9a-f]{6}@',n)),'explicit typed decorated name; native root cannot be address label')
    check(a is not None and im.code(a)and a in im.starts and im.units[n]=='battle.obj','real native MAP identity')
    check(im.procs.get(a)==[(record['pdb_name'],record['pdb_length'])],'exact full native PDB procedure')
    return a
def call_site(im,a,n,k,target):
    check(type(k)is int and 0<=k<=n-5,'direct call offset in actual procedure')
    ins=[x for x in instructions(im,a,n)if x.address==a+k]
    check(len(ins)==1 and ins[0].id==X86_INS_CALL and ins[0].size==5 and len(ins[0].operands)==1 and ins[0].operands[0].type==X86_OP_IMM and ins[0].operands[0].imm==target,'actual direct instruction-bound call')
def chain(ref,img,s,a,p):
    rr=s['retail_chain'];ll=s['linked_chain']
    check(isinstance(rr,list)and isinstance(ll,list)and 1<=len(rr)<=8 and 1<=len(ll)<=8,'explicit real caller chains')
    ra=[];la=[]
    for x in rr:
        check(set(x)=={'address','length','offset'}and type(x['length'])is int,'retail chain schema');ra.append(int(x['address'],16))
    for x in ll:
        check(set(x)=={'symbol','pdb_name','pdb_length','offset'},'linked chain schema');la.append(named(img,x,entry=False))
    check(len(set(ra+[a]))==len(ra)+1 and len(set(la+[p]))==len(la)+1,'no repeated call identity')
    for i,x in enumerate(rr):call_site(ref,ra[i],x['length'],x['offset'],(ra+[a])[i+1])
    for i,x in enumerate(ll):call_site(img,la[i],x['pdb_length'],x['offset'],(la+[p])[i+1])
def store_vptr(im,a,body,off,table):
    check(a+off in im.reloc and im.ptr(a+off)==table,'actual relocated constructor vptr store')
    code=instructions(im,a,body)
    hit=[x for x in code if x.address-a+x.imm_offset==off and x.imm_size==4]
    check(len(hit)==1,'actual vptr instruction boundary');x=hit[0]
    check(x.id==X86_INS_MOV and len(x.operands)==2 and x.operands[0].type==X86_OP_MEM and x.operands[0].mem.disp==0 and not x.operands[0].mem.index and x.operands[1].type==X86_OP_IMM and x.operands[1].imm==table,'actual this-vptr initialization')
    base=x.operands[0].mem.base
    check(any(z.address<x.address and z.id==X86_INS_MOV and len(z.operands)==2 and z.operands[0].type==X86_OP_REG and z.operands[0].reg==base and z.operands[1].type==X86_OP_REG and z.operands[1].reg==X86_REG_ECX for z in code)or base==X86_REG_ECX,'actual constructor receiver')
def template_witness(ref,s):
    token=s['template_type'];w=s['retail_type_witness']
    check(isinstance(token,str)and token and token in s['symbol']and token in s['pdb_name']and s['symbol'].startswith('??$'),'actual native specialized template type')
    check(set(w)=={'instruction','address','length','sha256'}and type(w['length'])is int and 0<w['length']<=512,'explicit original type descriptor witness')
    at=int(w['instruction'],16);ptr=int(w['address'],16);raw=ref.read(ptr,w['length'])
    check(not ref.code(ptr)and raw.endswith(b"\0")and sha(raw)==w['sha256']and token.encode('ascii')in raw,'actual original typed description')
    check(at+1 in ref.reloc and ref.ptr(at+1)==ptr,'actual original type descriptor reference')
    ins=instructions(ref,at,10)
    check(len(ins)==2 and ins[0].id==X86_INS_PUSH and ins[0].size==5 and ins[0].operands[0].type==X86_OP_IMM and ins[0].operands[0].imm==ptr,'real typed allocation argument')
    q=ins[1];check(q.address==at+5 and q.id==X86_INS_CALL and q.size==5 and q.operands[0].type==X86_OP_IMM and q.operands[0].imm==int(s['retail_chain'][0]['address'],16),'actual original typed upstream direct call')
def nonvirtual(img,plan,ref,h,s):
    keys={'kind','symbol','pdb_name','retail_chain','linked_chain'}
    if s['kind']=='constructor':
        keys|={'retail_vtable','retail_type','linked_vtable','linked_type','vptr_field'}
    elif s['kind']=='template':
        keys|={'template_type','retail_type_witness'}
    else:check(s['kind']=='direct','explicit supported native entry identity')
    check(set(s)==keys,'nonvirtual native proof schema')
    row=plan['procedures'][h]
    p=named(img,dict(symbol=s['symbol'],pdb_name=s['pdb_name'],pdb_length=row['pdb']));a=int(h,16)
    chain(ref,img,s,a,p)
    if s['kind']=='constructor':
        check(s['symbol'].startswith('??0')and s['linked_vtable'].startswith('??_7'),'actual native constructor and class table')
        t=int(s['retail_vtable'],16);q=img.symbols.get(s['linked_vtable']);off=s['vptr_field']
        check(q is not None and rtti(ref,t)==s['retail_type']and rtti(img,q)==s['linked_type'],'actual constructor RTTI owners')
        check([off,'abs32',s['retail_vtable']]in row['fields'],'constructor vptr is a registered true operand')
        store_vptr(ref,a,row['length'],off,t);store_vptr(img,p,row['length'],off,q)
    elif s['kind']=='template':template_witness(ref,s)
    return p
def identify(img,plan,ref=None):
    spec=plan.get('native_entries',{});extra={h:s for h,s in spec.items()if s['kind']!='virtual'}
    if not extra:return virtual_identity(img,plan,ref)
    check(extra.keys()<=plan['procedures'].keys(),'explicit nonvirtual roots only')
    if ref is None:
        f=Path('/reference/original.exe');check(sha(f.read_bytes())==ORIGINAL==plan['reference'],'original identity pin');ref=Image(f)
    base=dict(plan,procedures={h:r for h,r in plan['procedures'].items()if h not in extra},native_entries={h:s for h,s in spec.items()if h not in extra})
    names,local=virtual_identity(img,base,ref)
    for h,s in extra.items():
        p=nonvirtual(img,plan,ref,h,s);a=int(h,16)
        check(a not in local and p not in local.values()and s['symbol']not in names.values(),'unique nonvirtual identity')
        names[h]=s['symbol'];local[a]=p
    check(set(names)==set(plan['procedures'])and len(set(local.values()))==len(local),'complete unique native set')
    return names,local
def mapped(img,plan):return identify(img,plan)
