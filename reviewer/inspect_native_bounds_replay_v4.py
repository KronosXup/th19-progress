"""Versioned explicit virtual and real nonvirtual call-chain identity, immutable interval gate."""
import sys,json,copy
sys.path[:0]=['/judge','/libpy']
import inspect_bounds as frozen
import inspect_module
from native_identity_replay_v4 import mapped,identify,rtti
from gate133 import Image,check
from pathlib import Path
def inspect():
    plan=frozen.load('plan');spec=plan.get('native_entries',{})
    check(spec and any(s['kind']!='virtual'for s in spec.values()),'explicit nonvirtual cohort only')
    frozen.mapped=mapped;inspect_module.mapped=mapped
    result=frozen.inspect();ref=Image(Path('/reference/original.exe'));controls=0;identities={}
    for m in 'AB':
        img=Image(Path('/artifacts/trial'+m),'battle',m);labels,local=identify(img,plan,ref);identities[m]={}
        for h,s in spec.items():
            a=int(h,16);p=local[a]
            check(labels[h]==s['symbol'],'actual exact native identity')
            def altered(path,value):
                q=copy.deepcopy(plan);t=q['native_entries'][h]
                for k in path[:-1]:t=t[k]
                t[path[-1]]=value
                return q
            if s['kind']=='virtual':
                q=img.symbols[s['linked_vtable']];t=int(s['retail_vtable'],16)
                check(img.ptr(q+s['slot']*4)==p,'actual exact virtual slot')
                identities[m][h]=dict(symbol=labels[h],pdb=img.procs[p],rva=hex(p-img.base),retail_vtable=s['retail_vtable'],linked_vtable=hex(q),slot=s['slot'],retail_type=rtti(ref,t),linked_type=rtti(img,q))
                tests=[([k],v)for k,v in [('slot',(s['slot']+1)%6),('retail_type',s['retail_type']+'wrong'),('linked_type',s['linked_type']+'wrong'),('pdb_name',s['pdb_name']+'wrong'),('symbol','?missingNativeIdentity@@YAXXZ')]]
            elif s['kind']=='array_callback':
                identities[m][h]=dict(kind='array_callback',symbol=labels[h],pdb=img.procs[p],rva=hex(p-img.base),actual_ctor=hex(img.symbols[s['linked_create']['symbol']]),actual_destructor=hex(img.symbols[s['linked_destroy']['symbol']]),actual_ctor_iterator=hex(img.symbols[s['constructor_iterator']]),actual_destructor_iterator=hex(img.symbols[s['destructor_iterator']]),actual_unwind=hex(img.symbols[s['unwind_iterator']]),actual_owner_type=rtti(img,img.symbols[s['linked_owner_vtable']]))
                tests=[(['symbol'],'??1Other@@QAE@XZ'),(['pdb_name'],'wrong'),(['retail_create','callback_offset'],s['retail_create']['callback_offset']+1),(['linked_destroy','callback_offset'],s['linked_destroy']['callback_offset']+1),(['constructor_iterator'],'wrong'),(['destructor_iterator'],'wrong'),(['unwind_iterator'],'wrong'),(['element_size'],44),(['element_count'],6),(['retail_owner_vtable'],'0x5a99a8')]
            else:
                r=s['retail_chain'];l=s['linked_chain']
                q=dict(kind=s['kind'],symbol=labels[h],pdb=img.procs[p],rva=hex(p-img.base),retail_chain=r,linked_chain=l,linked_caller_addresses=[hex(img.symbols[x['symbol']])for x in l])
                tests=[(['symbol'],'?missingNativeIdentity@@YAXXZ'),(['pdb_name'],s['pdb_name']+'wrong'),(['retail_chain',0,'offset'],r[0]['offset']+1),(['linked_chain',0,'offset'],l[0]['offset']+1),(['linked_chain',len(l)-1,'pdb_name'],l[-1]['pdb_name']+'wrong')]
                if s['kind']=='constructor':
                    q.update(retail_vtable=s['retail_vtable'],retail_type=rtti(ref,int(s['retail_vtable'],16)),linked_vtable=hex(img.symbols[s['linked_vtable']]),linked_type=rtti(img,img.symbols[s['linked_vtable']]),vptr_field=s['vptr_field'])
                    tests.extend([(['retail_type'],s['retail_type']+'wrong'),(['linked_type'],s['linked_type']+'wrong'),(['vptr_field'],s['vptr_field']+4)])
                elif s['kind']=='template':
                    q.update(template_type=s['template_type'],retail_type_witness=s['retail_type_witness'])
                    tests.extend([(['template_type'],s['template_type']+'wrong'),(['retail_type_witness','sha256'],'0'*64),(['retail_type_witness','instruction'],hex(int(s['retail_type_witness']['instruction'],16)+1))])
                identities[m][h]=q
            for path,value in tests:
                try:identify(img,altered(path,value),ref)
                except ValueError:controls+=1
                else:raise ValueError('wrong native identity accepted '+h+' '+str(path))
    result['native_identity']=dict(roots=identities,rejected_controls=controls)
    return result
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
