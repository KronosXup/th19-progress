"""Separate characterization of unscored service functions.
Do not infer a parent failure by propagating these observations into its score.
"""

import unicorn as uc
from unicorn import x86_const as x

from gate133 import check, dis, u32
from machine import AX, BASE, CX, END, IP, MAX, OBJ, PEER, SP, SRC, STACK, STUB, pack

SAMPLES = {
    0x46230C: "enter_lock",
    0x46231D: "leave_lock",
    0x4BB8D0: "notice",
    0x413A10: "prepare",
    0x4067E0: "finish",
    0x53A8C0: "end_stream_prefix",
}


def check_helper(img, a):
    v = uc.Uc(uc.UC_ARCH_X86, uc.UC_MODE_32)
    v.mem_map(img.base, (len(img.data) + 4095) & -4096)
    v.mem_write(img.base, img.data)
    v.mem_protect(
        img.code_start, ((img.code_end - img.code_start + 4095) & -4096), uc.UC_PROT_EXEC | uc.UC_PROT_READ
    )
    v.mem_map(BASE, 0x100000)
    v.mem_map(0, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)

    def ptr(addr):
        return u32(v.mem_read(addr, 4))

    def write(addr, *words):
        check(not img.code(addr), "code write disallowed")
        v.mem_write(addr, pack(*words))

    write(0, MAX)
    write(STACK, END)
    v.reg_write(CX, OBJ)
    v.reg_write(SP, STACK)
    v.reg_write(x.UC_X86_REG_EFLAGS, 2)
    pop = 0
    events = []
    if a in (0x46230C, 0x46231D):
        write(STACK + 4, OBJ)
        write(OBJ, 1)
        write(OBJ + 40, MAX if a == 0x46230C else 17, 0 if a == 0x46230C else 2)
    elif a == 0x4BB8D0:
        pop = 8
        write(OBJ + 28, MAX)
        write(STACK + 4, 7, 0)
    elif a in (0x4067E0, 0x413A10):
        if img.mode == "R":
            write(0x62AE38, 1)
    elif a == 0x53A8C0 and img.mode == "R":
        write(0x5D1BFC, OBJ)
        write(0x5D1BF8, SRC)
        write(0x5D1A54, PEER)
    api = {}
    if img.mode == "R" and a in (0x46230C, 0x46231D, 0x4067E0, 0x413A10):
        for i, (slot, name) in enumerate(
            [
                (0x57B094, "GetCurrentThreadId"),
                (0x57B1D0, "AcquireSRWLockExclusive"),
                (0x57B1D4, "ReleaseSRWLockExclusive"),
            ]
        ):
            check(img.imports[slot][1] == name, "unexpected kernel import")
            address = STUB + i * 16
            write(slot, address)
            api[address] = name

    def step(vm, p, n, user):
        if p in api:
            name = api[p]
            events.append(name)
            sp = vm.reg_read(SP)
            vm.reg_write(AX, 17 if name == "GetCurrentThreadId" else 0)
            vm.reg_write(SP, sp + (4 if name == "GetCurrentThreadId" else 8))
            vm.reg_write(IP, ptr(sp))
        elif img.mode == "R" and a == 0x53A8C0 and p == 0x539600:
            events.append("prefix_boundary")
            vm.emu_stop()
        else:
            check(img.code(p), "unexpected execution address")

    v.hook_add(uc.UC_HOOK_CODE, step)
    v.emu_start(img.resolve(a), END, count=5000, timeout=2000000)
    if a == 0x53A8C0 and img.mode == "R":
        check("prefix_boundary" in events, "missing prefix")
    else:
        check(v.reg_read(IP) == END and v.reg_read(SP) == STACK + 4 + pop, "helper not returned")
    if a in (0x46230C, 0x46231D):
        out = dict(depth=ptr(OBJ + 44))
    elif a == 0x4BB8D0:
        out = dict(count=ptr(OBJ + 32))
    elif a in (0x413A10, 0x4067E0):
        out = dict(flag=ptr(OBJ + 8))
    elif a == 0x53A8C0:
        out = dict(session_bit=bool(ptr(PEER + 0x140) & 16))
    return dict(observed=out, events=events)


def characterize(ref, links, tables, entries):
    result = {}
    for unit, exts in tables.items():
        for h, item in exts.items():
            if item["kind"] != "stand_in":
                continue
            a = int(h, 16)
            roots = [
                j
                for j, combos in entries.items()
                if unit in combos and h in combos[unit]["evidence"]["used_models"]
            ]
            record = dict(symbol=item["name"], modelled_in=sorted(roots))
            if a in SAMPLES:
                record["probe"] = SAMPLES[a]
                values = {k: check_helper(ref if k == "R" else links[unit, k], a) for k in "RAB"}
                record["result"] = values
                record["difference"] = any(values[k]["observed"] != values["R"]["observed"] for k in "AB")
            # Classify trivial returns without asserting what the allocator or OS would do.
            ins = []
            for key in "AB":
                img = links[unit, key]
                p = img.resolve(a)
                op = next(dis.disasm(img.read(p, 15), p))
                ins.append(op.mnemonic == "ret")
            record["immediate_return_in_both"] = all(ins)
            result[unit + ":" + h] = record
    return result
