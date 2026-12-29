"""Test inputs only. Reference observations are obtained at runtime in a fresh emulator."""

import struct
from functools import partial

from machine import (
    ARENA,
    BANK,
    DEST,
    DIRECT,
    KEYS,
    MANAGER,
    NODE,
    OBJ,
    PAD,
    PAIR,
    PEER,
    POOL,
    SRC,
    STRING,
    STUB,
    SYNTH,
    X0,
    ErrorBoundary,
)
from space import check

TIMER = {0x4026C0, 0x404810, 0x4D5D50, 0x4D6970}
LIFE = {0x51FA20, 0x51FA30, 0x51FC00, 0x549780}
DEVICE = {0x4B93D0, 0x4B9460, 0x4B8B80, 0x4B9080, 0x4B8D70}
MATH = {
    0x404420,
    0x404450,
    0x405000,
    0x407490,
    0x4D50D0,
    0x4D5170,
    0x4D5200,
    0x4D5290,
    0x4D4420,
    0x41E110,
    0x423910,
    0x54A0C0,
}
INIT = [0x51EC60, 0x51EDD0, 0x51EF40, 0x51F0B0, 0x51F220]
FACTORY = [0x51F320, 0x51F4E0, 0x51F6A0, 0x51F860, 0x5200F0]
CLEAR = {
    0x402310,
    0x401F60,
    0x432CE0,
    0x4B7E60,
    0x4B8760,
    0x4B9380,
    0x4B9670,
    0x5562D0,
    0x567380,
    0x567400,
    *INIT,
    *FACTORY,
    0x4B8D70,
}
REGISTRATION = {0x4D69F0, 0x4D6A20}
ALLOCATION = {0x4D5A60, 0x4D6B50}
CALLBACK = STUB + 0x6400
FRONT = POOL + 0x6414
FREE = POOL + 0x643C
SIDE = 0x5D1A60
RATE = 0x5C6418
SPEED_SLOT = 0x596DA0
INPUT = 0x623E40
VIEW = 0x5D19A0
DEVICE_MANAGER = 0x5D19B0
TABLE = 0x5D1A24


def design(unit, a):
    probes = []
    if a in TIMER or a == 0x4D4DC0:
        probes.extend([("rate", None), ("slot", 0.5), ("slot", 1.5)])
    if a in LIFE:
        probes.extend([("slot", 0.5), ("slot", 1.5), ("sample", None)])
    if a in DEVICE:
        probes.append(("device", None))
    if a == 0x4B8680:
        probes.extend([("names", None), ("label", None)])
    if a in MATH or a in LIFE - {0x549780}:
        probes.append(("math", None))
    if a in CLEAR:
        probes.append(("clear", None))
    if a == 0x51EAC0 or a in FACTORY:
        probes.extend([("region_alloc", None), ("region_init", None)])
    if a == 0x51EAC0:
        probes.append(("sample", None))
    if a == 0x4B5920:
        probes.extend([("clock", None), ("sample", None)])
    if unit == "pilot" and a in REGISTRATION:
        probes.append(("task_factory", None))
    if unit == "tasks" and a in {*REGISTRATION, 0x4D5930, 0x4D5960, 0x4B8D70}:
        probes.extend([("allocator", None), ("sample", None)] if a != 0x4B8D70 else [("allocator", None)])
    if a in ALLOCATION:
        probes.extend([("allocator", None), ("sample", None)])
    if a == 0x4D6AF0:
        probes.append(("sample", None))
    if a in (0x402310, 0x432CE0, 0x4B7E60, 0x4B8760, 0x4B9380, 0x4B9670, 0x5562D0, 0x567380, 0x567400):
        probes.append(("sample", None))
    if a in (0x4B9670, 0x4B9380):
        probes.extend([("search", None), ("parse", None)])
    if a == 0x4B9460:
        probes.extend(
            [("logging", i) for i in ("direct_error", "no_keyboard", "bad_format", "coop_fail", "normal")]
        )
    if a == 0x4B93D0:
        probes.append(("logging", "normal"))
    if a == 0x4018B0:
        probes.append(("unlock", 2))
    if unit == "pilot" and a in REGISTRATION:
        probes.append(("task_link", None))
    if a in (
        0x4D7000,
        0x4D71A0,
        0x4D5990,
        0x402140,
        0x4B8FC0,
        0x520320,
        0x51FA20,
        0x51FA30,
        0x51FC00,
        0x550120,
        0x550750,
        0x550130,
        0x550940,
    ):
        probes.extend([("sample", None), ("branch", 1)])
    if a == 0x4D4DC0:
        probes.extend([("rate", 16), ("rate", 4)])
    return list(dict.fromkeys(probes)) or [("sample", None)]


def error_probe(m, a, code):
    # Fail only lock acquisitions coming directly from this function. All caller objects
    # are fresh. Observe the argument at the non-returning exception boundary.
    m.root_range = range(m.o(a), m.o(a) + m.typed["procedures"][hex(a)]["length"])
    m.error_code = code
    if a in (0x520320, 0x402140, 0x4B8FC0, 0x4D5990, 0x4D7000, 0x4D71A0):
        m.focus = "branch"
    elif a == 0x4B8680:
        m.focus = "label"
    else:
        m.focus = "sample"
    try:
        caller(m, a, None)
    except ErrorBoundary as ex:
        return dict(raised=ex.args[0])
    raise ValueError("unobserved failure at " + hex(a))


def caller(m, a, opt):
    focus, control, seed = m.focus, m.control, m.seed
    call = partial(m.invoke, a)
    k = seed % 101 + 13
    dirty = bytes([33 + seed % 60])
    if a in TIMER | LIFE | {0x4D4DC0}:
        if focus == "rate" and control:
            m.at(RATE, 1.0)
        if focus == "slot":
            if a in TIMER:
                m.invoke(0x404A10, m.o(RATE), fp=(0.0, opt))
                check(m.get(m.o(RATE), 4) == struct.pack("<f", opt), "writer failed")
            else:
                m.at(RATE, opt)
            if control and a in LIFE:
                m.at(SPEED_SLOT, m.o(RATE))
        if a in TIMER:
            m.put(OBJ, 8, 9, 9.0, 0, 1)
            call(OBJ, args=(0,) if a in (0x4026C0, 0x404810) else (), fp=(0.0, 2.0))
            return dict(timer=m.f(OBJ + 8), integer=m.d(OBJ + 4))
        if a == 0x4D4DC0:
            m.put(OBJ + 24, 4.0, 0.0)
            m.put(OBJ + 36, 0.5)
            if focus == "rate" and opt is not None:
                m.put(OBJ + 68, opt)
            call(OBJ)
            return dict(dx=m.f(OBJ + 56), dy=m.f(OBJ + 60), orientation=m.f(OBJ + 28), phase=m.f(OBJ + 48))
        if a == 0x549780:
            call(OBJ, args=(10,))
            return dict(timer=m.f(OBJ + 8), counter=m.d(OBJ + 0x44))
        # A live single-member list. Freeze motion except for the quantization probe.
        # The actual position, velocity, update and timer code are all allowed to run.
        m.put(FRONT + 4, OBJ + 4)
        m.put(FRONT + 16, OBJ + 4)
        m.put(FREE + 16, FREE)
        m.put(OBJ, 0, OBJ, 0, FRONT, FRONT, 3, 10.0, 0.0, 0.5, 0.125, 0.25)
        m.put(OBJ + 0x78, 0 if focus == "math" else 32)
        if focus == "math":
            m.put(OBJ + 0x34, 0.125, 0.25, 0.0)
        m.put(OBJ + 0x7C, 9, 10, 10.0, 0, 1, 7)
        if focus == "branch":
            m.put(OBJ + 0x7C, 0, 1, 1.0, 0, 1, 7)
            m.put(m.o(SIDE) + 48, POOL)
        m.put(OBJ + 0xA8, 13, 5)
        m.put(OBJ + 0xC4, m.o(SIDE))
        m.put(POOL + 0x6464, 0, 0, 0, 0.0, 0, 1)
        if a == 0x51FC00:
            call(OBJ)
        elif a == 0x51FA30:
            call(POOL)
        else:
            call(args=(POOL,), pop=0)
        if focus == "math":
            return dict(quantised_x=m.f(OBJ + 0x34))
        return dict(
            lifetime=m.f(OBJ + 0x84),
            age=m.f(POOL + 0x6470),
            cooldown=m.d(OBJ + 0xAC),
            visited=m.d(POOL + 0x6464),
        )

    if a in (0x402310, 0x402260, 0x430340):
        if a == 0x402310:
            if focus == "clear":
                m.set(OBJ, dirty * 704)
            result = call(OBJ)
            return dict(valid_return=result == OBJ, nonzero=sum(c != 0 for c in m.get(OBJ, 704)))
        m.put(OBJ, k, 5, 1, 4)
        m.put(OBJ + 0x29C, k, 7)
        call(OBJ)
        return m.get(OBJ, 704)
    if a in REGISTRATION or a in (0x4D5930, 0x4D5960):
        if m.unit == "tasks" or (focus == "task_link" and m.img.mode == "R"):
            m.at(TABLE, MANAGER)
        out = call(k, CALLBACK, (DEST,), pop=0)
        if m.stopped is not None:
            return m.stopped
        if focus == "allocator":
            other = call(k + 1, CALLBACK, (PEER,), pop=0)
            if m.stopped is not None:
                return m.stopped
            return {"same_live_block": out == other}
        return dict(
            success=bool(out), priority=m.d(out), flags=m.d(out + 4), argument=m.d(out + 36) == DEST
        )

    if m.unit == "pilot":
        if a in (0x402540, 0x402630, 0x4042B0, 0x404B70, 0x404BD0, 0x404C40, 0x404C90):
            # Exercise the public state transition, not any external generator.
            m.put(OBJ, 0, seed % 0x7FFFFFFE + 1, 0, 0, 65536, 0)
            r = call(OBJ, args=(k,) if a == 0x402630 else (), fp=(0.0, 2.0))
            return m.get(OBJ, 24), r if a in (0x402540, 0x402630) else m.xmm()
        if a == 0x4049D0:
            m.put(OBJ + 0x564, PEER)
            m.put(PEER + 0x56C, 3.25)
            call(OBJ)
            return m.xmm()
        if a == 0x404A10:
            call(m.o(RATE), fp=(0.0, 0.5))
            return m.f(m.o(RATE))
        if a == 0x404A70:
            call(fp=(7.5,))
            return m.xmm()
        if a == 0x4CB8B0:
            ix = seed % 11
            address = OBJ + 0x754 + ix * 0x64C
            tag = 0x120000 | ix
            m.put(address + 0x4D8, tag)
            m.put(address + 0x644, 1)
            return call(OBJ, args=(tag,)) == address
        if a in (0x402690, 0x402760):
            m.put(OBJ + 4, k)
            return call(OBJ, args=(k,)) & 255
        if a == 0x402770:
            m.put(OBJ + 8, 1.25)
            call(OBJ)
            return m.xmm()
        m.set(OBJ, dirty * 64)
        if a == 0x4026A0:
            call(OBJ, fp=(0.0, 0.75, 2.0, 3.0))
        elif a == 0x402780:
            call(OBJ)
        elif a in (0x402650, 0x402B90):
            call(OBJ, args=(k,))
        elif a == 0x402BA0:
            call(OBJ)
        elif a == 0x402BE0:
            m.put(SRC, k)
            call(OBJ, args=(SRC,))
        elif a == 0x4D5D30:
            m.put(OBJ, 0, 1, 1.0, 0)
            call(OBJ, fp=(0.0, 3.125))
        else:
            raise ValueError("missing pilot probe " + hex(a))
        return m.get(OBJ, 64)

    if focus == "logging":
        m.mode = opt
    if m.unit == "tasks":
        return task(m, a, call, k, dirty)
    return battle(m, a, call, k, dirty)


def support(m, a, call, k):
    m.at(TABLE, MANAGER)
    m.virtual[CALLBACK] = ("callback", 1)
    if a == 0x4018B0:
        m.put(OBJ, BANK)
        m.put(BANK + 44, 2 if m.focus == "unlock" else 1)
        call(OBJ)
        return m.d(BANK + 44)
    if a in (0x401D70, 0x401DB0):
        call(OBJ, args=(1,) if a == 0x401D70 else ())
        return m.addr(m.d(OBJ)), len(m.deleted)
    if a == 0x401DA0:
        return call(OBJ, args=(PEER,)) & 255
    if a == 0x4D6AF0:
        m.put(OBJ, m.o(0x5A7220))
        call(OBJ, args=(NODE, 40, 4))
        return m.deleted == [NODE]
    if a in ALLOCATION:
        m.put(OBJ, m.o(0x5A7220))
        fn = (lambda: call(OBJ, args=(40, 4))) if a == 0x4D6B50 else (lambda: call(args=(CALLBACK,)))
        p = fn()
        if m.focus == "allocator":
            q = fn()
            if m.stopped is not None:
                return m.stopped
            return dict(nonnull=bool(p and q), distinct_live_blocks=p != q)
        return bool(p), m.d(p + 8) == CALLBACK if a == 0x4D5A60 else m.d(p) == 0
    if a == 0x4B5920:
        if m.focus == "clock":
            m.at(0x62CE68, 1000, 0)
        call()
        return struct.unpack("<d", struct.pack("<Q", m.v.reg_read(X0) & ((1 << 64) - 1)))[0]
    if m.focus == "branch":
        m.reply = 0
        m.set(m.o(0x62B059), b"\1")
    draw = a in (0x4D71A0, 0x4D5BB0)
    head = MANAGER + (40 if draw else 0)
    m.put(NODE, k, 3 if m.focus == "branch" else 2, CALLBACK, 0, 0, NODE, 0, 0, 0, DEST)
    if a in (0x4D5BB0, 0x4D5C70):
        ret = call(args=(NODE, k + 2))
        return ret, m.d(head + 24) == NODE + 20, m.d(NODE)
    m.put(head + 24, NODE + 20)
    m.put(NODE + 28, head + 20)
    if a == 0x4057A0:
        call(NODE + 20)
    elif a in (0x4D5990, 0x4D6A50):
        call(MANAGER, args=(NODE,))
    elif a == 0x4D5B00:
        call(MANAGER, args=(head,))
    elif a == 0x4D73E0:
        call(MANAGER)
    elif a in (0x4D7000, 0x4D71A0):
        return call(MANAGER), m.emulated["callback"]
    else:
        raise ValueError("missing task probe " + hex(a))
    return m.get(MANAGER, 88), m.get(NODE, 40)


def task(m, a, call, k, dirty):
    if a in (0x4018B0, 0x401D70, 0x401DA0, 0x401DB0, 0x4057A0, 0x4B5920) or 0x4D0000 <= a < 0x4E0000:
        return support(m, a, call, k)
    if a == 0x4B8680:
        if m.focus == "label":
            p = call(1, 8)
            return dict(buffer_returned=p == m.o(0x62EF2C), nonempty=m.get(p, 1) != b"\0")
        out = []
        for t, base, n in ((0, 0x5953D8, 256), (2, 0x5957D8, 12)):
            if m.control:
                m.set(SYNTH, b"TEST\0")
                m.at(base, *([SYNTH] * n))
            out.append(sum(bool(call(t, i)) for i in range(n)))
        return dict(keyboard_nonnull=out[0], pad_nonnull=out[1])
    if a == 0x432CE0:
        m.put(PAIR + 0x40, 7, 6, 0 if m.focus == "clear" else 11)
        for i in range(2):
            m.put(PAIR + 0x98 + 704 * i, k, 5, 6, 23, 9, 10)
        call(PAIR, args=(3, 4))
        return m.get(PAIR + 0x98, 1408)
    if a in (0x4B7C80, 0x4B7CE0):
        m.at(0x5D1C28, PAIR)
        call(1)
        return [m.addr(m.glob(VIEW + 4 * i)) for i in range(4)]
    if a in (0x4B7D10, 0x4B9B30):
        m.put(m.o(0x62EF38) + 68, 0, 1000, 0, 1000)
        val = call()
        return val, m.get(m.o(INPUT), 704)
    if a == 0x4B7E40:
        m.put(OBJ, 42)
        call(OBJ, 4, (0, 16), pop=0)
        return m.d(OBJ)
    if a == 0x4B8650:
        m.set(SRC + 2, b"\x80")
        return call(OBJ, 2, (0x400, SRC), pop=0), m.d(OBJ)
    if a == 0x4B8750:
        return call(args=(OBJ,), pop=0)
    if a == 0x4B99C0:
        return call(), m.glob(0x62C48C), m.get(m.o(0x62EF38), 2 * 0x2D8)
    if a == 0x4B9A80:
        call()
        return m.extra
    if a == 0x401F60:
        m.set(OBJ, dirty * 0x2FA0)
        val = call(OBJ)
        return val == OBJ, m.glob(DEVICE_MANAGER) == OBJ, m.get(OBJ + 4, 0x2F9C)
    if a in DEVICE:
        m.at(TABLE, MANAGER)
        if a != 0x4B8D70:
            m.at(DEVICE_MANAGER, OBJ)
        if m.focus == "logging" and m.control:
            for p in (0x594CF0, 0x594D10, 0x594D30, 0x594D60, 0x594D94, 0x594DBC):
                m.set(m.o(p), b"X\0")
        if m.focus == "device" and m.control:
            # No original descriptor or string is copied. Only test pointer presence.
            for p in (0x5801A0, 0x5801B8):
                m.put(m.o(p) + 20, SYNTH)
        if a == 0x4B93D0:
            m.put(OBJ + 0x2E14, PAD)
            call(OBJ + 0x20, args=(0, 3))
        elif a == 0x4B8D70:
            if m.focus == "clear":
                m.set(ARENA, dirty * 0x2FA0)
            p = call()
            if m.stopped is not None:
                return m.stopped
            if m.focus == "allocator":
                return dict(allocated=bool(p), count=len(m.allocated))
            if m.focus == "clear":
                return m.get(p + 0x20 + 0x2D0, 256)
        else:
            call(OBJ)
        if m.focus == "logging":
            check(m.log_labels, "no log call observed")
            return m.log_labels
        check(m.formats, "no call reached SetDataFormat")
        return m.formats
    if a in (0x4B9670, 0x4B9380):
        m.at(DEVICE_MANAGER, OBJ)
        m.put(OBJ + 28, DIRECT)
        if m.focus in ("parse", "search"):
            m.set(STRING, "TEST_VID_1357&PID_2468&IG_01\0".encode("utf-16-le"))
            m.put(SRC + (20 if a == 0x4B9380 else 0), 0x24681357)
        ret = call(SRC) if a == 0x4B9670 else call(args=(SRC, 0))
        if m.stopped is not None:
            return m.stopped
        return ret, m.d(OBJ + 0x2E14) == PAD
    if a == 0x4B9300:
        m.at(0x62EF28, PAD)
        m.put(SRC + 24, 1)
        return call(args=(SRC, 0))
    if a == 0x4B9280:
        return call(OBJ)
    if a in (0x4B8A40, 0x4B8D10, 0x4B8FC0, 0x402140):
        m.at(DEVICE_MANAGER, OBJ)
        m.at(TABLE, MANAGER)
        m.put(OBJ, m.o(0x5A7260))
        m.put(OBJ + 0x2E10, KEYS)
        m.put(OBJ + 28, DIRECT)
        if m.focus == "branch":
            m.put(OBJ + 8, NODE)
            m.put(NODE + 20, NODE, 0, MANAGER + 20, 0)
            m.put(MANAGER + 24, NODE + 20)
        call(OBJ, args=(int(m.focus == "branch"),) if a == 0x402140 else ())
        return m.glob(DEVICE_MANAGER) == 0, m.d(OBJ + 0x2E10), m.d(OBJ + 28), len(m.deleted)
    if a in (0x4B7E60, 0x4B8760):
        m.at(DEVICE_MANAGER, OBJ)
        slot = OBJ + 32
        m.put(OBJ + 20, 1)
        m.set(slot + 0x2D0, dirty * 256)
        m.set(m.o(0x62CE58), bytes([int(m.focus != "clear")]))
        r = call(slot) if a == 0x4B7E60 else call()
        return r, m.get(slot + 0x2D0, 256), m.get(m.o(INPUT), 704)
    if a in (0x51ACF0, 0x51AD40, 0x559B30, 0x559B80):
        m.at(VIEW, OBJ, OBJ, OBJ, OBJ)
        m.put(OBJ + 16, 4)
        return call(PEER, 4)
    if a in (0x5562D0, 0x567380, 0x567400):
        m.at(DEVICE_MANAGER, OBJ)
        target = m.o(0x638D10 if a == 0x5562D0 else 0x6386C0)
        m.set(target, b"\x80" * 256)
        m.set(m.o(0x62CE58), bytes([int(m.focus != "clear")]))
        m.put(OBJ + 0x2E10, KEYS)
        call(PEER)
        return m.get(target, 256), m.d(PEER + 0x11F8)
    if a == 0x522180:
        m.at(DEVICE_MANAGER, OBJ)
        m.at(0x62B254, 2)
        call()
        return m.get(OBJ + 0x2E24, 20)
    if a == 0x523050:
        m.set(SRC, bytes(range(18)))
        call(DEST, SRC)
        return m.get(DEST, 18)
    if a == 0x5230A0:
        m.at(DEVICE_MANAGER, OBJ)
        call(DEST, args=(3, 45))
        return m.get(DEST + 0xEC, 96), m.get(DEST + 0x1C0, 20), m.extra
    if a in (0x550120, 0x550130, 0x550750, 0x550940):
        m.at(0x5D1A54, PEER)
        m.at(INPUT, k)
        m.put(OBJ + 0xB8, SRC, 0, DEST, BANK, 0)
        m.put(BANK + 8, 8)
        m.put(SRC, 0x00020004, 1)
        m.put(DEST, 7)
        if m.focus == "branch":
            if a in (0x550120, 0x550750):
                m.set(SRC, b"\xff" * 6)
            else:
                m.at(0x5D1C28, PAIR)
        if a in (0x550120, 0x550130):
            out = call(args=(OBJ,), pop=0)
        else:
            out = call(OBJ)
        return out, m.d(OBJ + 0x1D4), m.get(m.o(INPUT), 704)
    raise ValueError("missing device probe " + hex(a))


def battle(m, a, call, k, dirty):
    if a in (0x404420, 0x404450, 0x405000, 0x407490):
        params = {0x404420: (0.0,), 0x404450: (1.0,), 0x405000: (4.0,), 0x407490: (1.0, 1.0)}
        call(fp=params[a])
        return m.xmm()
    if a in (0x4D50D0, 0x4D5170, 0x4D5200, 0x4D5290):
        m.put(SRC, *[float(i + 1) for i in range(12)])
        call(DEST, SRC, fp=(0.0, 0.0, 0.0))
        return [m.f(DEST), m.f(DEST + 4)]
    if a == 0x54A0C0:
        m.put(OBJ + 0x68C, 1.0, 1.0)
        call(OBJ, args=(SRC,))
        return m.xmm()
    if a in (0x41E110, 0x423910):
        m.put(SRC, 20.0, 20.0)
        m.put(OBJ + 0x9C, 2.0)
        m.put(OBJ + 0xCC, 3.0, 4.0, 0, 0.0)
        return call(OBJ, args=(SRC, 0.5)) & 255
    if a == 0x4D4420:
        return call(args=(3.0, 4.0, 0.0), fp=(20.0, 20.0, 0.0, 0.0), pop=0) & 255
    if a in (0x403BC0, 0x404530, 0x4074F0, 0x407570, 0x40FDF0):
        m.put(OBJ, 2.25)
        m.put(SRC, 0.75)
        if a == 0x403BC0:
            call(OBJ, args=(DEST, SRC))
        elif a == 0x4074F0:
            call(OBJ, args=(DEST,), fp=(0.0, 0.0, 1.5))
        else:
            call(OBJ, fp=(0.0, 1.5))
        return m.f(DEST), m.f(OBJ), m.f(OBJ + 28)
    if a == 0x408230:
        m.put(OBJ + 0x5170, 1 << 20)
        return call(args=(OBJ, k))
    if a == 0x4D3880:
        r = call(DEST, DEST + 4, args=(3.0, 4.0), pop=0, fp=(0.0, 0.0, 0.0, 1.0))
        return r, m.f(DEST), m.f(DEST + 4)
    if a == 0x4D3AE0:
        return call(args=(0.0, 1.0, 1.0, 0.0), fp=(0.0, 0.0, 1.0, 1.0), pop=0) & 255
    if a in (0x40FB70, 0x51E9F0, 0x520240):
        if a == 0x51E9F0:
            m.put(OBJ + 0x94, k)
            m.put(OBJ + 0xC4, BANK)
            m.put(BANK + 4, PEER)
            addr, idfield = PEER + 0x14B34, 0x10
        elif a == 0x40FB70:
            addr, idfield = OBJ + 0x4B4C, 0x6858
        else:
            addr, idfield = OBJ + 0x6414, 0x90
        m.put(addr + 4, NODE)
        m.put(NODE, SRC, 0, addr, addr)
        m.put(SRC + idfield, k)
        return call(OBJ, args=() if a == 0x51E9F0 else (k,)) == SRC
    if a == 0x544BE0:
        m.put(m.o(SIDE) + 44, BANK)
        m.put(BANK + 0xA0, 68000)
        call(OBJ, args=(0,))
        return m.d(OBJ), m.d(OBJ + 24), m.d(BANK + 0xA0)
    if a in (0x54A120, 0x54A190):
        m.put(OBJ + 0x124, SRC)
        m.put(SRC + 4, PEER)
        m.put(SRC + 24, BANK)
        m.put(PEER + 0x698, 10, 20, 50, 60)
        m.put(PEER + 0x21AC, 25, 35)
        m.put(OBJ + 0x80, 7, 11)
        call(OBJ)
        return m.get(OBJ + 0x70, 32)
    if a in (*INIT, *FACTORY, 0x51EAC0, 0x520320):
        m.put(POOL + 0x6410, k)
        m.put(FRONT + 16, FRONT)
        m.put(FREE + 16, FREE)
        m.put(m.o(SIDE) + 48, POOL)
        if (a in FACTORY or a == 0x51EAC0) and m.focus not in ("region_alloc", "region_init"):
            m.put(FREE + 4, OBJ + 4)
            m.put(OBJ, 0, OBJ, 0, FREE, FREE)
            m.put(FREE + 16, OBJ + 4)
        if a == 0x51EAC0:
            p = call(POOL)
            if m.stopped is not None:
                return m.stopped
            return dict(valid=bool(p), id=m.d(p + 0x90))
        if a == 0x520320:
            m.put(OBJ + 4, OBJ, 0, FRONT, FRONT)
            m.put(FRONT + 4, OBJ + 4)
            m.put(FRONT + 16, OBJ + 4)
            if m.focus == "branch":
                m.put(OBJ, 0x1000000)
            m.put(OBJ + 0x90, k | (0x1000000 if m.focus == "branch" else 0))
            m.put(OBJ + 0xC4, m.o(SIDE))
            call(OBJ)
            return m.d(OBJ + 0x90), m.d(FREE + 4) == OBJ + 4
        m.put(SRC, 2.0, 5.0, 7.0)
        m.set(OBJ + 0x34, dirty * 72)
        m.put(OBJ + 0x90, k)
        options = (
            (3.0, 2.0, 1.0, 12, 4),
            (3.0, 2.0, 1.0, 12, 4),
            (3.0, 2.0, 1.0, 7, 12, 4),
            (3.0, 1.0, 7, 12, 4),
            (3.0, 2.0, 12, 4),
        )
        if a in INIT:
            val = options[INIT.index(a)]
            call(OBJ, args=(SRC, *val[2:]), fp=(0.0, 0.0, *val[:2]))
        else:
            val = options[FACTORY.index(a)]
            call(POOL, args=(DEST, SRC, *val[1:]), fp=(0.0, 0.0, 0.0, val[0]))
        if m.stopped is not None:
            return m.stopped
        if m.focus in ("region_alloc", "region_init"):
            return dict(heap_bit=bool(m.d(ARENA) & 0x1000000), id=m.d(DEST))
        return dict(
            nonzero_motion_tail=sum(x != 0 for x in m.get(OBJ + 0x34 + 12, 60)), region_id=m.d(OBJ + 0x90)
        )
    raise ValueError("missing battle probe " + hex(a))
