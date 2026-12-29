"""Inventory of every external address operand. Check the typed data behind each symbol.
The linked images have no startup code. OS and CRT state is distinguished from application state.
"""

import collections
import struct

from gate133 import check, cs, dis, sha

# Sizes are the portions accessed by the checked methods or the declared public structures.
SIZES = {
    "_game_speed": 4,
    "_speed_rate": 4,
    "_stream_guard": 48,
    "_chain_lock": 48,
    "_timer_lock": 48,
    "_memory_lock": 48,
    "_input_lock": 48,
    "_lock_depth": 1,
    "_synchronize": 1,
    "_is_active": 1,
    "_manager": 4,
    "_chain_manager": 4,
    "_in_session": 4,
    "_pair": 4,
    "_input_view": 16,
    "_window_handle": 4,
    "_app_handle": 4,
    "_axis_target": 4,
    "_caps": 44,
    "_di_guid": 16,
    "_kb_guid": 16,
    "_locator_cls": 16,
    "_locator_iid": 16,
    "_device_input": 8 * 0x2C0,
    "_joy_settings": 2 * 0x2D8,
    "_button_buf": 10,
    "_pad_buttons": 48,
    "_key_layouts": 180,
    "_controller_assignment": 8,
    "_dead_x": 2,
    "_dead_y": 2,
    "_mode_index": 4,
    "_mode_option": 4,
    "_system_flags": 4,
    "_counter_frequency": 8,
    "_counter_start": 8,
    "_time_base": 8,
    "_typing": 256,
    "_previous_keys": 256,
    "_differences": 256,
    "_direct_keys": 256,
    "_repeats": 256,
    "_sides": 120,
    "___security_cookie": 4,
}
WIDE = {
    "_ns_text",
    "_class_text",
    "_property_text",
    "_interface_mark",
    "_vendor_mark",
    "_vendor_format",
    "_product_mark",
    "_product_format",
}
NARROW = {"_di_absent", "_kb_absent", "_kb_invalid", "_kb_error", "_di_ok", "_input_note", "_button_text"}
VTABLES = {
    0x5A7220: [
        (0x401D70, "??_Gdebug_memory_resource@@UAEPAXI@Z"),
        (0x4D6B50, "?do_allocate@debug_memory_resource@@UAEPAXII@Z"),
        (0x4D6AF0, "?do_deallocate@debug_memory_resource@@UAEXPAXII@Z"),
        (0x401DA0, "?do_is_equal@debug_memory_resource@@UBE_NABVmemory_resource@pmr@std@@@Z"),
    ],
    0x5A7260: [
        (0x402140, "??_GController@@UAEPAXI@Z"),
        (0x402440, "?disable@TaskOwner@@UAEXXZ"),
        (0x402460, "?enable@TaskOwner@@UAEXXZ"),
    ],
    0x5A7290: [
        (0x402410, "??_GTaskOwner@@UAEPAXI@Z"),
        (0x402440, "?disable@TaskOwner@@UAEXXZ"),
        (0x402460, "?enable@TaskOwner@@UAEXXZ"),
    ],
}
OPAQUE = {"_logger", "_notice", "_service"}
STUB_OBJECTS = {"standins.obj", "services.obj"}


def cstr(img, a, unit):
    for j in range(0, 512, unit):
        if not any(img.read(a + j, unit)):
            return img.read(a, j + unit)
    raise ValueError("unterminated label")


def short(val):
    return dict(size=len(val), sha256=sha(val))


def data_result(ref, image, a, p, s):
    def valued(k, v, other):
        return dict(kind=k, same=v == other, ref=v, new=other)

    if s in OPAQUE:
        return dict(kind="opaque_handle", same=None)
    if a in VTABLES:
        slots = VTABLES[a]
        found = []
        for i, (addr, method) in enumerate(slots):
            x, y = a + i * 4, p + i * 4
            check(
                ref.ptr(x) == addr
                and x in ref.reloc
                and y in image.reloc
                and image.ptr(y) == image.symbols[method],
                "virtual method identity drift",
            )
            found.append(dict(address=hex(addr), name=method, fixture=image.units[method] in STUB_OBJECTS))
        return dict(kind="vtable", same=True, slots=found)
    if s == "_speed_slots":
        check(a in ref.reloc and ref.ptr(a) == 0x5C6418, "bad retail rate pointer")
        t = image.ptr(p)
        k = image.resolve(0x5C6418)
        wired = t == k and p in image.reloc
        return dict(
            kind="rate_pointer",
            same=wired,
            ref="speed",
            new="speed" if wired else ("null" if t == 0 else "other"),
            initial_value_equal=wired and ref.read(ref.ptr(a)) == image.read(t),
        )
    if s in ("_format_keys", "_format_pad"):

        def shape(img, k):
            header = struct.unpack("<5I", img.read(k, 20))
            base = img.ptr(k + 20)
            fields = header[4]
            check(header[0] == 24 and header[1] == 16 and fields in (164, 256), "descriptor header")
            items = bytearray()
            if base:
                check(k + 20 in img.reloc, "missing table relocation")
                img.read(base, 16 * fields)
                for j in range(fields):
                    addr = base + 16 * j
                    identifier = img.ptr(addr)
                    check((addr in img.reloc) == bool(identifier), "device identifier relocation")
                    check(
                        not any(addr + i in img.reloc for i in range(1, 16)),
                        "unexpected descriptor relocation",
                    )
                    items.extend(b"1" + img.read(identifier, 16) if identifier else b"0")
                    items.extend(img.read(addr + 4, 12))
            return dict(
                header=header,
                count=fields if base else 0,
                has_table=bool(base),
                rows_sha256=sha(items) if base else None,
            )

        orig, out = shape(ref, a), shape(image, p)
        check(orig["has_table"], "missing original table")
        # A non-null placeholder is insufficient. Each descriptor and pointed-to identifier matters.
        return valued("device_descriptor", orig, out)
    if s in ("_key_names", "_pad_names"):
        n = 256 if s == "_key_names" else 12

        def table(img, k):
            result = []
            for i in range(n):
                loc = k + 4 * i
                z = img.ptr(loc)
                if z:
                    check(loc in img.reloc, "missing name relocation")
                result.append(sha(cstr(img, z, 1)) if z else None)
            return result

        left, right = table(ref, a), table(image, p)
        return dict(
            kind="label_table",
            same=left == right,
            count=n,
            retail_nonnull=sum(x is not None for x in left),
            linked_nonnull=sum(x is not None for x in right),
            differences=sum(x != y for x, y in zip(left, right, strict=True)),
        )
    if s in WIDE | NARROW:
        w = 1 if s in NARROW else 2
        return valued(
            "log_text" if s in NARROW - {"_button_text"} else "constant_text",
            short(cstr(ref, a, w)),
            short(cstr(image, p, w)),
        )
    if s.startswith(("__real@", "__xmm@")):
        expected = bytes.fromhex(s.split("@")[1])[::-1]
        check(ref.read(a, len(expected)) == expected, "unexpected original literal")
        return valued("literal", short(expected), short(image.read(p, len(expected))))
    size = SIZES[s]
    x, y = ref.read(a, size), image.read(p, size)
    if s in ("_game_speed", "_speed_rate"):
        return valued("rate_value", struct.unpack("<f", x)[0], struct.unpack("<f", y)[0])
    if s == "___security_cookie":
        return valued("crt_startup", short(x), short(y))
    return valued("object_data", short(x), short(y))


def audit_symbols(spec, ref, links):
    table = {}
    paths = {}
    for unit, block in spec.items():
        exts = table[unit] = {}
        for h, (sym, delta) in block["anchors"].items():
            target = int(h, 16)
            a = target - delta
            name = hex(a)
            if name in exts:
                check(exts[name]["name"] == sym, "ambiguous anchor")
                continue
            evidence = {}
            for mode in "AB":
                img = links[unit, mode]
                p = img.resolve(target) - delta
                check(p == img.symbols[sym], "wrong addend")
                if ref.code(a):
                    check(img.code(p), "wrong section")
                    if sym.startswith("__ehhandler$"):
                        k = "exception"
                    elif sym in ("@__security_check_cookie@4", "___report_rangecheckfailure"):
                        k = "crt_guard"
                    elif img.units[sym] in STUB_OBJECTS:
                        k = "stand_in"
                    elif a in (0x4D4A00, 0x4D4020, 0x4D44E0):
                        k = "unmatched_callee"
                    else:
                        k = "auxiliary_callee"
                    evidence[mode] = dict(kind=k, same=None, unit=img.units[sym])
                elif a in ref.imports:
                    check(img.imports[p] == ref.imports[a], "wrong import")
                    evidence[mode] = dict(kind="os_import", same=None, identity=ref.imports[a])
                else:
                    evidence[mode] = data_result(ref, img, a, p, sym)
            check(evidence["A"] == evidence["B"], "layouts disagree about " + sym)
            exts[name] = dict(name=sym, **evidence["A"])
        calls = paths[unit] = {}
        for h, item in block["procedures"].items():
            first = int(h, 16)
            limit = first + item["span"]
            deps = collections.defaultdict(set)
            children = set()
            pointers = set()
            ops = list(dis.disasm(ref.read(first, item["length"]), first))
            for off, w, t in item["fields"]:
                target = int(t, 16)
                if first <= target < limit:
                    continue
                if t in block["procedures"]:
                    (children if w == "rel32" else pointers).add(t)
                    continue
                sym, delta = block["anchors"][t]
                base = hex(target - delta)
                usage = "call" if w == "rel32" else "address"
                if w != "rel32":
                    op = next(
                        (i for i in ops if i.address - first <= off < i.address - first + i.size), None
                    )
                    if op is not None and op.address - first + op.disp_offset == off:
                        for val in op.operands:
                            if val.type == cs.x86.X86_OP_MEM and op.mnemonic != "lea":
                                usage = {1: "read", 2: "write", 3: "read_write"}.get(val.access, "memory")
                deps[base].add(usage)
            calls[h] = dict(
                direct_calls=sorted(children),
                function_pointers=sorted(pointers),
                operands={k: sorted(v) for k, v in sorted(deps.items())},
            )
        for h, y in calls.items():
            pending = [h]
            seen = set()
            bg = set()
            while pending:
                x = pending.pop()
                if x not in seen:
                    seen.add(x)
                    pending += calls[x]["direct_calls"]
                    bg.update(calls[x]["operands"])
            y["reachable"] = sorted(seen - {h})
            y["transitive_dependencies"] = sorted(bg)
            y["changed_data"] = [v for v in y["operands"] if exts[v]["same"] is False]
            y["stand_ins"] = [v for v in y["operands"] if exts[v]["kind"] == "stand_in"]
    return table, paths
