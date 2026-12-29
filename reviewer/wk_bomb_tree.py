# Reuse only the original scene fixture without the top-level driver. SHA-256 of scene_probe.py
# 9c052ff9a2aa1a45cc3c6f2c409f74014807be159808387374aa6a629085e7cf
"""Compare the animation object trees and queue state. No renderer, device, game startup or audio data."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
POOL=DATA+0x4000
OBJECTS=POOL+0x754
LINKS=POOL+0x5000
PANEL=POOL+0x6000
SCENE=POOL+0x6800
HANDLE=POOL+0x7000
DEVICE=DATA+0x20000
VTABLE=DEVICE+0x3000
GATE=DATA+LIMIT-4096
REQUEST=DATA+0x30000
def make_tree(r,case,kind):
    item=bytearray(r.randbytes(0x7200))
    def change(p,v):put(item,p-POOL,v)
    for k in range(2):
        change(POOL+0x714+32*k,0);change(POOL+0x71c+32*k,0)
    nr=9
    ids=[(k+1)<<16|k for k in range(nr)]
    slots=[OBJECTS+0x64c*k for k in range(nr)]
    active=[k not in (6,7) for k in range(nr)]
    for k,obj in enumerate(slots):
        change(obj+0x4d8,ids[k]);item[obj-POOL+0x644]=int(active[k])
        change(obj+0x540,0);item[obj-POOL+0x4b5]=r.randrange(2)
    ids[7]=0x42ffff;ids[8]=0x91ffff
    for k in (7,8):change(slots[k]+0x4d8,ids[k])
    change(POOL+0x714+(case%2)*32+8*(case//2%2),LINKS+256)
    change(LINKS+256,slots[7]);change(LINKS+260,LINKS+264);change(LINKS+264,slots[8]);change(LINKS+268,0)
    children={i:[]for i in range(nr)}
    for i in range(1,nr):
        if case%8==0:continue
        p=0 if case%8==1 else i-1 if case%8==2 else r.randrange(i)
        children[p].append(i)
        obj=slots[p];link=LINKS+i*8
        change(link,slots[i]);change(link+4,get(item,obj+0x540-POOL));change(obj+0x540,link)
    valid={ids[k]:k for k in range(nr) if active[k] or k==7}
    choices=[0,ids[0],ids[3],ids[6],ids[7],ids[8],0x1234ffff,0x780002]
    argv=();ptr=slots[0];to_change=set()
    def follow(i):
        if i in to_change:return
        to_change.add(i)
        for t in children[i]:follow(t)
    if kind=='mark':
        ptr=POOL;argv=(0 if case%4==3 else slots[0],)
        if argv[0]:follow(0)
    elif kind=='release':
        ptr=HANDLE;key=choices[case%len(choices)];change(HANDLE,key)
        if key in valid:follow(valid[key])
    elif kind in ('hide_panel','hide_pair'):
        ptr=PANEL if kind=='hide_panel' else 0
        locs=[PANEL+0x40+4*k for k in range(20)] if kind=='hide_panel' else [SCENE+0x5c,SCENE+0xc8]
        for a in locs:
            key=r.choice(choices) if case%7 else 0
            change(a,key)
            if key in valid:follow(valid[key])
    else:follow(0)
    wanted=item.copy()
    if kind=='release':put(wanted,HANDLE-POOL,0)
    for i in to_change:
        p=slots[i]-POOL
        if kind in ('mark','release'):put(wanted,p+0x578,1)
        else:wanted[p+0x4b5]=int(kind=='show')
    return item,wanted,ptr,argv
