"""Original actual relocated signal and release callback tables."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
SIGNALS={3:0x4dafc0,4:0x4dc500,5:0x4db530}
RELEASES={3:0x4dafb0,4:0x4dc4f0,6:0x4db520}
PARENT=0x403fa0
def tables(c,plan):
    found={}
    for t,slots in ((0x596420,SIGNALS),(0x596498,RELEASES)):
        table=c.addr[t]
        for k,h in slots.items():
            cell=table+4*k;root=c.addr[h]
            check(cell in c.img.reloc and get(c.read(cell,4))==root and c.img.code(root),'actual separate original/linked native table entry '+hex(h))
            if c.mode!='R':
                names=[n for n,v in c.img.symbols.items()if v==root and n.startswith('?f_'+hex(h)[2:]+'@')]
                check(len(names)==1 and c.img.units[names[0]]=='battle.obj'and [n for _,n in c.img.procs[root]]==[3]and
                    min(s-root for s in c.img.starts if s>root)==16,'actual distinct function identity and complete PDB window')
            check(sha(c.read(root,16))==plan['procedures'][hex(h)]['reference'],'actual full native raw table entry')
            found[h]=root
    check(len(set(found.values()))==6,'actual distinct six real callbacks, not a merged generic function')
    return found
