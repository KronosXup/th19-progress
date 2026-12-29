"""Offline x86 state probes. No DLL is loaded by the operating system.
All observations are made on disposable memory, never on a game process.
"""

import math
import struct
from collections import Counter

import unicorn as uc
from unicorn import x86_const as x

from gate133 import check, sha, u32

AX, CX, DX, SP, IP, X0 = (
    x.UC_X86_REG_EAX,
    x.UC_X86_REG_ECX,
    x.UC_X86_REG_EDX,
    x.UC_X86_REG_ESP,
    x.UC_X86_REG_EIP,
    x.UC_X86_REG_XMM0,
)
BASE = 0x10000000
OBJ = BASE + 0x1000
SRC = BASE + 0x20000
DEST = BASE + 0x22000
PEER = BASE + 0x24000
MANAGER = BASE + 0x40000
NODE = BASE + 0x42000
BANK = BASE + 0x44000
PAIR = BASE + 0x47000
DIRECT, KEYS, PAD = BASE + 0x50000, BASE + 0x50200, BASE + 0x50400
LOCATOR, SERVICE, ITER, ROW = BASE + 0x51000, BASE + 0x51200, BASE + 0x51400, BASE + 0x51600
STRING = BASE + 0x52000
SYNTH = BASE + 0x54000
POOL = BASE + 0x70000
ARENA = BASE + 0x80000
STACK = BASE + 0xF0000
END = BASE + 0xFF000
STUB = BASE + 0xF8000
MAX = 0xFFFFFFFF
FNS = {
    0x47A070: math.sin,
    0x47A0C0: math.cos,
    0x47A200: math.sqrt,
    0x47A500: math.atan2,
    0x47A510: math.floor,
}
MARKERS = {
    0x596DA0: 4,
    0x5C6418: 4,
    0x5801A0: 24,
    0x5801B8: 24,
    0x5953D8: 1024,
    0x5957D8: 48,
    0x594CF0: 1,
    0x594D10: 1,
    0x594D30: 1,
    0x594D60: 1,
    0x594D94: 1,
    0x594DBC: 1,
    0x5C3D80: 4,
}


def ieee(v):
    return struct.unpack("<I", struct.pack("<f", v))[0]


def flt(v):
    return struct.unpack("<f", struct.pack("<I", v & MAX))[0]


def pack(*values):
    return b"".join(
        struct.pack("<f", w) if isinstance(w, float) else struct.pack("<I", w & MAX) for w in values
    )


def serial(v):
    if isinstance(v, bytes):
        return dict(n=len(v), sha256=sha(v), nonzero=sum(b != 0 for b in v))
    if isinstance(v, float):
        if math.isfinite(v):
            return v
        return str(v)
    if isinstance(v, (tuple, list)):
        return [serial(a) for a in v]
    if isinstance(v, dict):
        return {a: serial(b) for a, b in v.items()}
    return v


class ErrorBoundary(Exception):
    """End an error-path probe at its documented nonreturning call."""


class Machine:
    """One image and one caller context. Monitors first, supplements only listed service boundaries."""

    def __init__(self, img, unit, spec, focus, control, seed):
        self.img, self.unit, self.focus, self.control, self.seed = img, unit, focus, control, seed
        self.o = img.resolve
        self.v = v = uc.Uc(uc.UC_ARCH_X86, uc.UC_MODE_32)
        self.called = Counter()
        self.emulated = Counter()
        self.error_code = 0
        self.root_range = range(0)
        self.injected_failure = False
        self.via = set()
        self.items_seen = 0
        self.reply = 1
        self.edits = set()
        self.input_edits = set()
        self.touched = set()
        self.formats = []
        self.log_labels = []
        self.deleted = []
        self.new_blocks = []
        self.actual = Counter()
        self.extra = []
        self.hooks = {}
        self.virtual = {}
        self.mode = "normal"
        self.stopped = None
        self.boundary = None
        self.pending = {}
        self.fills = []
        self.allocated = set()
        self.instruction_path = set()
        self.track = False
        self.last_pc = None
        self.stack = STACK + (seed % 16) * 4
        self.watch_ranges = []
        self.entries = {}
        self.pointers = {}
        self.typed = spec[unit]
        self.frozen = {}
        size = (len(img.data) + 4095) & -4096
        v.mem_map(img.base, size, uc.UC_PROT_ALL)
        v.mem_write(img.base, img.data)
        v.mem_protect(img.base, size, uc.UC_PROT_READ)
        for s in img.pe.sections:
            sz = (max(s.Misc_VirtualSize, s.SizeOfRawData) + 4095) & -4096
            if sz:
                flags = uc.UC_PROT_READ
                if s.Characteristics & 0x20000000:
                    flags |= uc.UC_PROT_EXEC
                if s.Characteristics & 0x80000000:
                    flags |= uc.UC_PROT_WRITE
                v.mem_protect(img.base + s.VirtualAddress, sz, flags)
        v.mem_map(BASE, 0x100000, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        v.mem_protect(STUB, 0x8000, uc.UC_PROT_ALL)
        v.mem_map(0, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        self.put(0, MAX)
        for name in self.typed["procedures"]:
            a = int(name, 16)
            p = img.resolve(a)
            self.entries[p] = a
            self.pointers[p] = a
        for key, (s, d) in self.typed["anchors"].items():
            a = int(key, 16)
            p = img.resolve(a)
            self.pointers[p] = a
            if d:
                continue
            if a in MARKERS:
                self.watch_ranges.append((p, MARKERS[a], a))
                self.frozen[a] = self.get(p, MARKERS[a])
            if s.startswith("__imp__"):
                service = STUB + len(self.virtual) * 16 + 16
                self.virtual[service] = ("os", a)
                self.put(p, service)
            elif img.code(p):
                self.hooks[p] = a
        # Reference-only support addresses which are not direct relocations of a scored routine.
        if img.mode == "R":
            for a in (0x46230C, 0x46231D, 0x462F2D, 0x4633BD, 0x46338C, 0x4633ED, 0x414160, 0x465370, *FNS):
                self.hooks.setdefault(a, a)
        elif unit == "battle":
            for s, a in [("_runtime_floor", 0x47A510), ("@__security_check_cookie@4", 0x462F2D)]:
                if img.symbols.get(s):
                    self.hooks[img.symbols[s]] = a
        self.pointers.update({p: p for p in [OBJ, SRC, PEER, DEST, NODE, BANK]})
        for num, obj in enumerate((DIRECT, KEYS, PAD, LOCATOR, SERVICE, ITER, ROW)):
            self.put(obj, obj + 0x40)
            for slot in range(26):
                stub = STUB + 0x1000 + num * 0x400 + slot * 16
                self.put(obj + 0x40 + 4 * slot, stub)
                self.virtual[stub] = ("device", obj, slot)
        for a in self.entries:
            check(a not in self.hooks, "a scored entry is intercepted")
        for typ in (uc.UC_HOOK_MEM_READ, uc.UC_HOOK_MEM_WRITE):
            v.hook_add(typ, self._low, begin=0, end=4095)
        v.hook_add(uc.UC_HOOK_MEM_READ, self._read_global, begin=img.base, end=img.base + size - 1)
        v.hook_add(uc.UC_HOOK_CODE, self._step)
        self.track = True

    def close(self):
        self.v = None

    def get(self, p, n):
        return bytes(self.v.mem_read(p, n))

    def d(self, p):
        return u32(self.get(p, 4))

    def f(self, p):
        return flt(self.d(p))

    def set(self, p, data):
        if self.track and self.img.base <= p < self.img.base + len(self.img.data):
            check(not self.img.code(p), "no edits to code")
            self.input_edits.add(hex(self.pointers.get(p, p)))
            for q, n, a in self.watch_ranges:
                if p < q + n and p + len(data) > q:
                    self.edits.add(a)
        self.v.mem_write(p, data)

    def put(self, p, *vs):
        self.set(p, pack(*vs))

    def at(self, a, *vs):
        self.put(self.o(a), *vs)

    def glob(self, a):
        return self.d(self.o(a))

    def xmm(self, k=0):
        return flt(self.v.reg_read(X0 + k))

    def addr(self, p):
        if p in self.pointers:
            return hex(self.pointers[p])
        if self.unit == "tasks" and self.o(0x623E40) <= p < self.o(0x623E40) + 0x1600:
            return hex(0x623E40 + p - self.o(0x623E40))
        return hex(p)

    def _low(self, v, access, p, n, val, data):
        ip = v.reg_read(IP)
        if p == 0 and n == 4 and 0x64 in self.get(ip, min(3, self.last_length)):
            return
        raise ValueError(f"unexpected low address {p:x} at {ip:x}")

    def _read_global(self, v, access, p, n, val, data):
        for base, width, a in self.watch_ranges:
            if base <= p < base + width:
                self.touched.add(a)

    def _float(self, val):
        frac, exp = math.frexp(abs(val))
        sign = 0x8000 if math.copysign(1.0, val) < 0 else 0
        self.v.reg_write(x.UC_X86_REG_FPSW, 0)
        self.v.reg_write(x.UC_X86_REG_FPTAG, 0xFFFC)
        self.v.reg_write(x.UC_X86_REG_FP0, (int(frac * (1 << 64)), sign | (exp + 16382 if frac else 0)))

    def _step(self, v, p, n, data):
        self.last_length = n
        if p in self.entries and self.last_pc is not None:
            self.via.add((self.last_pc, p))
        if p in self.pending:
            action, details = self.pending.pop(p)
            if action == "clear":
                dst, n, byte = details
                diff = sum(x != byte for x in self.get(dst, n))
                self.fills.append((n, diff))
                if (
                    diff
                    and self.focus == "clear"
                    and n == 76
                    and dst < self.stack
                    and self.stack - dst < 0x4000
                ):
                    # An uncleared array of temporary pointers is already a failed postcondition.
                    # Do not follow any of the sentinel values as addresses.
                    self.stopped = {"uninitialised_bytes": diff, "requested": n}
                    v.emu_stop()
                    return
            elif action == "allocate":
                ptr = v.reg_read(AX)
                if ptr == 0:
                    self.stopped = {"allocator_returned_null": True}
                elif ptr in self.allocated:
                    self.stopped = {"same_live_block": True}
                elif (
                    self.img.mode != "R"
                    and ptr == self.img.symbols.get("?block@?1???2@YAPAXI@Z@4PAEA")
                    and details > 40
                ):
                    self.stopped = {"request": details, "available": 40}
                else:
                    self.allocated.add(ptr)
                if self.stopped is not None:
                    v.emu_stop()
                    return
        if p in self.entries:
            self.called[hex(self.entries[p])] += 1
        if self.img.code(p):
            self.instruction_path.add(p)
        if p in self.virtual:
            self.service(self.virtual[p])
        elif p in self.hooks:
            a = self.hooks[p]
            if a == 0x465370:
                dst, byte, width = struct.unpack("<III", self.get(v.reg_read(SP) + 4, 12))
                check(width < 0x18000, "unexpected clear size")
                self.pending[self.d(v.reg_read(SP))] = ("clear", (dst, width, byte & 255))
            if self.focus in ("task_factory", "region_alloc", "allocator") and (
                (a == 0x4D5A60 and self.unit == "pilot")
                or (a == 0x4D6B50 and self.unit == "battle")
                or (a == 0x4633BD and self.unit == "tasks")
            ):
                self.pending[self.d(v.reg_read(SP))] = ("allocate", self.d(v.reg_read(SP) + 4))
            passthrough = (
                a in (0x4026C0, 0x4D4A00, 0x4D4020, 0x4D44E0)
                or (a in FNS and not (self.focus == "math" and self.control))
                or (
                    a == 0x465370
                    and not ((self.focus == "clear" and self.control) or self.focus in ("parse", "search"))
                )
                or (
                    a == 0x4D6B50
                    and self.unit == "battle"
                    and self.focus == "region_alloc"
                    and not self.control
                )
                or (
                    a == 0x4D5A60
                    and self.unit == "pilot"
                    and self.focus == "task_factory"
                    and not self.control
                )
                or (a == 0x401AC0 and self.focus == "label" and not self.control)
                or (a == 0x56C010 and self.focus == "clock" and not self.control)
                or (a == 0x414160 and self.focus == "region_init" and not self.control)
                or (a == 0x46231D and self.focus == "unlock" and not self.control)
                or (
                    a in (0x4D5BB0, 0x4D5C70)
                    and self.unit == "pilot"
                    and self.focus == "task_link"
                    and not self.control
                )
                or (a == 0x464851 and self.focus == "search" and not self.control)
                or (a == 0x402230 and self.focus == "parse" and not self.control)
                or (
                    a == 0x4633BD
                    and self.focus == "allocator"
                    and self.img.mode != "R"
                    and not self.control
                )
            )
            if passthrough:
                self.actual[hex(a)] += 1
            else:
                self.service(("call", a))
        elif not self.img.code(p):
            raise ValueError(f"unexpected branch {p:x}")
        self.last_pc = p

    def service(self, key):
        v = self.v
        sp = v.reg_read(SP)
        cx = v.reg_read(CX)
        dx = v.reg_read(DX)

        def arg(i):
            return self.d(sp + 4 + 4 * i)

        def done(value=None, pop=0):
            if value is not None:
                v.reg_write(AX, value & MAX)
            v.reg_write(SP, sp + 4 + 4 * pop)
            v.reg_write(IP, self.d(sp))

        kind, a = key[:2]
        if kind == "os":
            self.emulated["api:" + hex(a)] += 1
            if a == 0x57B000:
                if self.mode == "direct_error":
                    return done(-1, 5)
                self.put(arg(3), DIRECT)
                return done(0, 5)
            if a == 0x57B0D8:
                self.put(arg(0), 1234, 0)
                return done(1, 1)
            if a == 0x57B2D4:
                return done(2375)
            if a in (0x57B244, 0x57B248):
                if a == 0x57B248:
                    self.set(arg(0), bytes([0, 128]) * 128)
                else:
                    self.extra.append(("key_state", sum(self.get(arg(0), 256))))
                return done(1, 1)
            if a == 0x57B34C:
                return done(1167, 2)
            if a == 0x57B2D0:
                self.put(arg(1) + 8, 600, 401)
                self.put(arg(1) + 32, 1)
                return done(0, 2)
            if a == 0x57B2DC:
                self.put(arg(1) + 0x44, 0, 1000, 0, 1000)
                return done(0, 3)
            if a == 0x57B3D4 and self.focus in ("search", "parse"):
                self.put(arg(4), LOCATOR)
                return done(0, 5)
            if a == 0x57B3DC:
                return done(0, 8)
            if a == 0x57B1F4:
                return done(arg(0), 1)
            if a == 0x57B1F8:
                return done(0, 1)
            if a in (0x57B3D0, 0x57B3D4, 0x57B3D8, 0x57B1FC):
                if a == 0x57B1FC:
                    self.set(arg(0), bytes(16))
                return done(
                    -1 if a == 0x57B3D4 else 0, {0x57B3D0: 1, 0x57B3D4: 5, 0x57B3D8: 0, 0x57B1FC: 1}[a]
                )
        elif kind == "device":
            slot = key[2]
            self.emulated["device:" + str(slot)] += 1
            check(arg(0) == a, "unexpected device instance")
            if a == DIRECT and slot == 3:
                if self.mode == "no_keyboard":
                    return done(-1, 4)
                self.put(arg(2), KEYS if arg(1) == self.o(0x580270) else PAD)
                return done(0, 4)
            if a == LOCATOR and slot == 3:
                self.put(arg(8), SERVICE)
                return done(0, 9)
            if a == SERVICE and slot == 18:
                self.put(arg(4), ITER)
                return done(0, 5)
            if a == ITER and slot == 4:
                more = self.items_seen == 0
                self.put(arg(4), int(more))
                if more:
                    self.put(arg(3), ROW)
                self.items_seen += 1
                return done(0, 5)
            if a == ROW and slot == 4:
                self.put(arg(3), 8, 0, STRING, 0)
                return done(0, 6)
            if a == DIRECT and slot == 4:
                if self.focus == "device":
                    self.put(self.glob(0x5D19B0) + 0x2E14, PAD)
                return done(0, 5)
            if slot == 11:
                desc = arg(1)
                hdr = struct.unpack("<6I", self.get(desc, 24))
                self.formats.append(
                    dict(which="key" if a == KEYS else "pad", count=hdr[4], pointer=bool(hdr[5]))
                )
                if hdr[5]:
                    self.get(hdr[5], hdr[4] * hdr[1])
                # Record the fields at the exact device boundary. No claim about a real driver's return.
                return done(-1 if self.mode == "bad_format" else 0, 2)
            if slot == 13 and self.mode == "coop_fail":
                return done(-1, 3)
            if slot in (2, 3, 4, 6, 7, 8, 9, 13, 25):
                if slot == 9:
                    self.set(arg(2), bytes(arg(1)))
                return done(0, {2: 1, 3: 2, 4: 4, 6: 3, 7: 1, 8: 1, 9: 3, 13: 3, 25: 1}[slot])
        elif kind == "call":
            self.emulated[hex(a)] += 1
            if a == 0x462F2D:
                check(cx == self.glob(0x5C3D80), "unexpected cookie on normal return")
                return done()
            if a == 0x4627E2 and self.error_code:
                check(self.injected_failure and arg(0) == self.error_code, "unexpected error argument")
                raise ErrorBoundary(arg(0))
            if a == 0x46230C or a == 0x46231D:
                lock = arg(0)
                if self.error_code and a == 0x46230C and self.d(sp) in self.root_range:
                    self.injected_failure = True
                    if self.error_code == 5:
                        return done(1)
                    self.put(lock + 44, 0x7FFFFFFF)
                    return done(0)
                self.put(lock + 44, self.d(lock + 44) + (1 if a == 0x46230C else -1))
                return done(0)
            if a in (0x4633ED, 0x46338C):
                self.deleted.append(arg(0))
                return done()
            if a == 0x4633BD:
                n = arg(0)
                check(0 < n <= 0x8000 and len(self.new_blocks) < 6, "invalid request")
                block = ARENA + len(self.new_blocks) * 0x9000
                self.new_blocks.append((block, n))
                return done(block)
            if a == 0x465370:
                dst, byte, n = arg(0), arg(1) & 255, arg(2)
                check(n <= 0x8000, "unexpected clear length")
                self.set(dst, bytes([byte]) * n)
                return done(dst)
            if a in FNS:
                narg = 2 if a == 0x47A500 else 1
                xs = struct.unpack("<" + "d" * narg, self.get(sp + 4, narg * 8))
                self._float(FNS[a](*xs))
                return done()
            if a == 0x56C010:
                val = (dx << 32) | cx
                if val >> 63:
                    val -= 1 << 64
                v.reg_write(X0, int.from_bytes(struct.pack("<d", float(val)), "little"))
                return done()
            if a == 0x4D6B50 and self.unit == "battle":
                check(arg(0) == 200 and arg(1) == 4, "region allocator contract")
                return done(ARENA, 2)
            if a == 0x414160:
                check(cx != 0, "unavailable constructor")
                self.put(cx, 0x1000000)
                return done(cx)
            if a == 0x4D5A60 and self.unit == "pilot":
                self.put(ARENA, 0, 1, arg(0), 0, 0, ARENA, 0, 0, 0, 0)
                return done(ARENA, 1)
            if a in (0x4D5BB0, 0x4D5C70) and self.unit == "pilot":
                self.put(arg(0), arg(1))
                return done(0, 2)
            if a in (0x413A10, 0x4067E0, 0x53A8C0):
                return done()
            if a == 0x4BB8D0:
                self.extra.append(("notice", arg(0), arg(1)))
                return done(0, 2)
            if a == 0x4D6BE0:
                self.log_labels.append(bool(self.get(arg(1), 1)[0]))
                return done()
            if a in (0x464851, 0x402230):

                def wide(p):
                    out = []
                    for j in range(0, 256, 2):
                        w = int.from_bytes(self.get(p + j, 2), "little")
                        if w == 0:
                            return "".join(out)
                        out.append(chr(w))
                    raise ValueError("fixture string truncated")

                subject, pattern = wide(arg(0)), wide(arg(1))
                if a == 0x464851:
                    offset = subject.find(pattern)
                    return done(0 if offset < 0 else arg(0) + offset * 2)
                check(
                    subject.startswith(("VID_", "PID_")) and pattern.startswith(subject[:4]),
                    "hex conversion contract",
                )
                self.put(arg(2), int(subject[4:8], 16))
                return done(1)
            if a == 0x401AC0:
                text = ("Button %d" % arg(3)).encode()[: arg(1) - 1]
                self.set(arg(0), text + b"\0")
                return done(len(text))
        elif kind == "callback":
            self.emulated["callback"] += 1
            return done(self.reply)
        raise ValueError(f"unexpected service {key}, pc {v.reg_read(IP):x}")

    def invoke(self, a, cx=0, dx=0, args=(), fp=(), pop=None):
        if pop is None:
            pop = len(args)
        check(hex(a) in self.typed["procedures"], "not a selected root")
        if not self.control:
            unexpected = self.edits - ({0x5C6418} if self.focus == "slot" else set())
            check(not unexpected, "file data hidden " + str(unexpected))
            for k, initial in self.frozen.items():
                if k not in self.edits and not (
                    k == 0x5C6418 and self.focus == "slot" and self.unit == "pilot"
                ):
                    check(self.get(self.o(k), len(initial)) == initial, "unexpected prefill")
        v = self.v
        sp = self.stack
        self.set(
            sp - 0x4000, (b"\0" if self.focus == "sample" else bytes([0x35 + (self.seed % 60)])) * 0x4000
        )
        self.put(sp, END, *args, 0x11223344)
        for k, w in (
            (AX, 0x5A5A5555),
            (CX, cx),
            (DX, dx),
            (SP, sp),
            (x.UC_X86_REG_EFLAGS, 2),
            (x.UC_X86_REG_MXCSR, 0x1F80),
            (x.UC_X86_REG_FPCW, 0x037F),
            (x.UC_X86_REG_FPSW, 0),
            (x.UC_X86_REG_FPTAG, 0xFFFF),
        ):
            v.reg_write(k, w)
        for k, val in enumerate(fp):
            v.reg_write(X0 + k, ieee(val))
        try:
            v.emu_start(self.o(a), END, count=150000, timeout=2000000)
        except (uc.UcError, ValueError) as exc:
            raise ValueError(
                f"{self.unit}/{self.img.mode} {a:x} {self.focus} ctrl={self.control} at {v.reg_read(IP):x}, sp={v.reg_read(SP):x} after {self.last_pc}: {exc}"
            ) from exc
        check(self.called[hex(a)] > 0, "entry never executed")
        if self.stopped is not None:
            return None
        check(
            v.reg_read(IP) == END
            and v.reg_read(SP) == sp + 4 + 4 * pop
            and self.d(0) == MAX
            and self.d(sp + 4 + 4 * len(args)) == 0x11223344,
            f"invalid return {a:x} {v.reg_read(IP):x} pop={(v.reg_read(SP) - sp - 4) // 4} expected {pop}",
        )
        return v.reg_read(AX)
