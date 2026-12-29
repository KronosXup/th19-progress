"""Standalone auditor. No project module or previous pass/fail output is imported."""

import collections
import json
import re
import struct
import subprocess
import uuid

import capstone as cs
import pefile

from space import check, sha

PIN = "82d7d05c41099896c016155bac613c8d337dd7ea77866a5a4872dcde2f8d65d7"
ORIGINAL = "804107d9033601f69c251a5e6e449bd88d9add36591129db394765295893bac6"
dis = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_32)
dis.detail = True


def u32(b, k=0):
    return struct.unpack_from("<I", b, k)[0]


def read_spec(path):
    b = path.read_bytes()
    check(sha(b) == PIN, "changed roster")
    spec = json.loads(b)
    seen = collections.Counter()
    for unit, n in [("pilot", 29), ("tasks", 65), ("battle", 43)]:
        entries = spec[unit]["procedures"]
        check(len(entries) == n, "missing records " + unit)
        seen.update(entries.keys())
    check(
        len(seen) == 133
        and {a for a, n in seen.items() if n > 1} == {"0x402310", "0x402260", "0x4d69f0", "0x4d6a20"},
        "duplicate accounting",
    )
    return spec


class Image:
    def __init__(self, path, unit="reference", mode="R"):
        self.unit, self.mode = unit, mode
        f = path if mode == "R" else path / "group.dll"
        raw = f.read_bytes()
        if mode == "R":
            check(sha(raw) == ORIGINAL, "reference changed")
        self.pe = pe = pefile.PE(data=raw)
        self.base = base = pe.OPTIONAL_HEADER.ImageBase
        check(
            pe.FILE_HEADER.Machine == 0x14C and base == {"R": 0x400000, "A": 0x600000, "B": 0x800000}[mode],
            "unexpected image",
        )
        self.data = pe.get_memory_mapped_image()
        self.addresses = {}
        self.symbols = {}
        self.starts = set()
        self.procs = collections.defaultdict(list)
        self.units = {}
        self.reloc = set()
        for block in pe.DIRECTORY_ENTRY_BASERELOC:
            for v in block.entries:
                if v.type:
                    check(v.type == 3 and base + v.rva not in self.reloc, "invalid relocation")
                    self.reloc.add(base + v.rva)
        self.imports = {
            f.address: (x.dll.decode().lower(), f.name.decode() if f.name else "#" + str(f.ordinal))
            for x in getattr(pe, "DIRECTORY_ENTRY_IMPORT", [])
            for f in x.imports
        }
        self.code_start = base + pe.sections[0].VirtualAddress
        self.code_end = self.code_start + pe.sections[0].Misc_VirtualSize
        if mode == "R":
            return
        check(pe.OPTIONAL_HEADER.AddressOfEntryPoint == 0, "unexpected program entry")
        mapdata = (path / "group.map").read_text()
        for sec, off, name, location, tail in re.findall(
            r"^ (000[1234]):([0-9a-f]{8}) +(\S+) +([0-9a-f]{8}) +(.+)$", mapdata, re.M
        ):
            n = int(sec, 16)
            pos = int(location, 16)
            check(
                base + pe.sections[n - 1].VirtualAddress + int(off, 16) == pos, "map section disagreement"
            )
            if name.startswith("$LN"):
                continue
            self.symbols.setdefault(name, pos)
            if self.symbols[name] != pos:
                self.symbols[name] = None
            self.units[name] = tail.split()[-1]
            if n == 1 and tail.startswith("f "):
                self.starts.add(pos)
        dump = subprocess.check_output(
            ["/usr/bin/llvm-pdbutil", "dump", "-summary", "-symbols", str(path / "group.pdb")], timeout=30
        ).decode(errors="replace")
        rs = [
            raw[d.struct.PointerToRawData : d.struct.PointerToRawData + d.struct.SizeOfData]
            for d in pe.DIRECTORY_ENTRY_DEBUG
            if d.struct.Type == 2
        ]
        check(
            len(rs) == 1
            and rs[0][:4] == b"RSDS"
            and ("{" + str(uuid.UUID(bytes_le=rs[0][4:20])).upper() + "}") in dump
            and int(re.search(r"\bAge: (\d+)", dump)[1]) == u32(rs[0], 20),
            "PDB not paired",
        )
        for proc, off, size in re.findall(
            r"S_[GL]PROC32[^\n]*`(.+)`\n[^\n]+addr = 0001:(\d+), code size = (\d+)", dump
        ):
            self.procs[self.code_start + int(off)].append((proc, int(size)))
        check(len(self.procs) > 0, "empty PDB")

    def read(self, a, n=4):
        r = a - self.base
        check(0 <= r and 0 < n and r + n <= len(self.data), "image address " + hex(a))
        return self.data[r : r + n]

    def ptr(self, a):
        return u32(self.read(a))

    def resolve(self, p):
        if self.mode == "R":
            return p
        return self.addresses[p]

    def code(self, addr):
        return self.code_start <= addr < self.code_end

    def prepare(self, block):
        self.addresses.clear()
        for h, row in block["procedures"].items():
            a = int(h, 16)
            s = row["label"]
            p = self.symbols[s]
            check(
                self.units[s] == row["unit"] and p in self.starts and self.code(p), "not a code symbol " + s
            )
            check([v[1] for v in self.procs[p]] == [row["pdb"]], f"unexpected PDB size {h} {self.procs[p]}")
            check(min(q for q in self.starts if q > p) == p + row["span"], "interval drift " + h)
            self.addresses[a] = p
        check(len(set(self.addresses.values())) == len(block["procedures"]), "folded procedure")
        for h, (s, offset) in block["anchors"].items():
            a = int(h, 16)
            p = self.symbols[s]
            check(p is not None and a not in self.addresses, "ambiguous symbol " + s)
            self.addresses[a] = p + offset
        check(len(set(self.addresses.values())) == len(self.addresses), "aliased target")


def scan(img, start, entry):
    length = entry["length"]
    span = entry["span"]
    data = img.read(start, span)
    abs_set = {o - start for o in img.reloc if start <= o < start + span}
    abs_seen = set()
    external = set()
    indirect = []
    end = 0
    for op in dis.disasm(data[:length], start):
        off = op.address - start
        end = off + op.size
        if op.disp_size == 4:
            abs_seen.add(off + op.disp_offset)
        if op.imm_size == 4:
            abs_seen.add(off + op.imm_offset)
        if not (op.group(cs.CS_GRP_JUMP) or op.group(cs.CS_GRP_CALL)):
            continue
        operand = op.operands[0]
        if operand.type != cs.x86.X86_OP_IMM:
            indirect.append(off)
        elif not start <= operand.imm < start + span:
            check(op.imm_size == 4, "unexpected out-of-range control transfer")
            external.add(off + op.imm_offset)
    check(end == length, "incomplete decode " + hex(start))
    check(
        all(k in abs_seen or (k >= length and k % 4 == 0) for k in abs_set), "unaccounted absolute operand"
    )
    expect_abs = {k for k, w, _ in entry["fields"] if w == "abs32"}
    expect_rel = {k for k, w, _ in entry["fields"] if w == "rel32"}
    check(
        abs_set == expect_abs and external == expect_rel,
        f"operand mismatch {start:x} abs={abs_set ^ expect_abs}, rel={external ^ expect_rel}",
    )
    return indirect


def read_target(buf, start, k, kind):
    value = u32(buf, k)
    if kind == "abs32":
        return value
    check(kind == "rel32", "unknown fixup")
    return (value + start + k + 4) & 0xFFFFFFFF


def compare(buf, orig, positions, loc):
    cursor = 0
    for k, kind, target in positions:
        if k < cursor or buf[cursor:k] != orig[cursor:k]:
            return False
        if read_target(buf, loc, k, kind) != target:
            return False
        cursor = k + 4
    return len(buf) == len(orig) and buf[cursor:] == orig[cursor:]


def evaluate(ref, links, spec):
    entries = {}
    checks = collections.Counter()
    for unit, block in spec.items():
        for m in "AB":
            links[unit, m].prepare(block)
        for h, entry in block["procedures"].items():
            address = int(h, 16)
            n = entry["span"]
            n2 = n + 32 if h == "0x4d73e0" else n
            src = ref.read(address, n)
            check(sha(ref.read(address, n2)) == entry["reference"], "reference interval " + h)
            indirect = scan(ref, address, entry)
            row = dict(
                name=entry["name"],
                length=entry["length"],
                span=n,
                reference_sha256=sha(src),
                indirect=indirect,
                symbol=entry["label"],
                fields=len(entry["fields"]),
                links={},
            )
            for mode in "AB":
                img = links[unit, mode]
                p = img.resolve(address)
                out = img.read(p, n)
                check(scan(img, p, entry) == indirect, "indirect transfer mismatch")
                expected = []
                for k, kind, h_target in entry["fields"]:
                    target = int(h_target, 16)
                    check(read_target(src, address, k, kind) == target, "reference target " + h)
                    if address <= target < address + n:
                        resolved = p + (target - address)
                    else:
                        resolved = img.resolve(target)
                    if target in ref.imports:
                        check(
                            ref.imports[target] == img.imports[resolved],
                            f"import identity {h_target}: {ref.imports[target]} {img.imports[resolved]}",
                        )
                    expected.append((k, kind, resolved))
                passed = compare(out, src, expected, p)
                row["links"][mode] = dict(
                    address=hex(p),
                    raw=src == out,
                    symbol_match=passed,
                    artifact_sha256=sha(out),
                    same_as_history=sha(img.read(p, n2)) == entry["history"][mode],
                    raw_offsets=[i for i in range(n) if src[i] != out[i]],
                )
                if passed:
                    # One bit at each byte, including addresses, padding and jump tables. Never touch either image.
                    for pos in range(n):
                        test = bytearray(out)
                        test[pos] ^= 1
                        check(not compare(test, src, expected, p), f"false acceptance {unit}:{h}+{pos}")
                    checks["single_byte_rejections"] += n
                    check(
                        not compare(out[:-1], src, expected, p)
                        and not compare(out + b"\x00", src, expected, p),
                        "length check",
                    )
                    checks["length_rejections"] += 2
                if mode == "A":
                    first_start = p - img.base
                    first_values = [out[k : k + 4] for k, _, _ in expected]
                else:
                    check(p - img.base != first_start, "unchanged layout " + h)
                    check(
                        all(
                            prior != out[k : k + 4]
                            for prior, (k, _, _) in zip(first_values, expected, strict=True)
                        ),
                        "unmoved address " + h,
                    )
            entries.setdefault(h, {})[unit] = row

    def count(key):
        return sum(
            all(x[key] for v in row.values() for x in v["links"].values()) for row in entries.values()
        )

    summary = dict(
        unique=len(entries),
        occurrences=sum(map(len, entries.values())),
        raw=count("raw"),
        mapped=count("symbol_match"),
        same_as_history=count("same_as_history"),
        positions=sum(next(iter(x.values()))["span"] for x in entries.values()),
        fields=sum(next(iter(x.values()))["fields"] for x in entries.values()),
        controls=dict(checks),
    )
    return summary, entries
