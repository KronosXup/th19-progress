"""Recheck MSVC images, including every registered address field. Never executes an image."""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "audit"))
from gate133 import Image, ORIGINAL, check, read_target, scan, sha  # noqa: E402


def rtti(image, table):
    check(not image.code(table) and table - 4 in image.reloc, "vtable COL relocation")
    col = image.ptr(table - 4)
    check(not image.code(col) and col + 12 in image.reloc, "RTTI descriptor relocation")
    descriptor = image.ptr(col + 12)
    check(not image.code(descriptor), "RTTI descriptor data")
    return image.read(descriptor + 8, 128).split(b"\0")[0].decode("ascii")


def native_identity(image, original, doc, kind, index):
    """Verify explicitly named native procedures and direct typed virtual slots."""
    specs = doc.get("native_entries", {})
    credited = doc["entries"]
    seen = {image.symbols.get(e["symbol"]) for h, e in credited.items() if h not in specs}
    for h, s in specs.items():
        check(set(s) == {"kind", "symbol", "pdb_name", "pdb_length", "retail_vtable",
                         "retail_type", "slot", "linked_vtable", "linked_type", "layout_rva"}
              and s["kind"] == "virtual", h + " native schema")
        name = s["symbol"]
        check(isinstance(name, str) and name.startswith("?") and not re.match(r"^\?f_[0-9a-f]{6}@", name),
              h + " decorated symbol")
        p = image.symbols.get(name)
        check(p is not None and image.code(p) and p in image.starts
              and image.units[name] == "battle.obj" and p not in seen, h + " unique native procedure")
        check(image.procs.get(p) == [(s["pdb_name"], s["pdb_length"])], h + " full typed PDB procedure")
        layouts = s["layout_rva"][kind]
        check(len(layouts) == 2 and layouts[0] != layouts[1]
              and p - image.base == int(layouts[index], 16), h + " native layout")
        q = image.symbols.get(s["linked_vtable"])
        slot = s["slot"]
        check(type(slot) is int and 0 <= slot < 128 and q is not None
              and s["linked_vtable"].startswith("??_7") and rtti(image, q) == s["linked_type"],
              h + " actual linked RTTI owner")
        check(q + 4 * slot in image.reloc and image.ptr(q + 4 * slot) == p, h + " direct native virtual slot")
        if original is not None:
            t = int(s["retail_vtable"], 16)
            check(rtti(original, t) == s["retail_type"] and t + 4 * slot in original.reloc
                  and original.ptr(t + 4 * slot) == int(h, 16), h + " direct original virtual slot")
        if h in credited:
            entry = credited[h]
            check(entry["symbol"] == name and entry["pdb_length"] == s["pdb_length"],
                  h + " credited native identity")
        seen.add(p)


def compare(image, original, doc, kind, index):
    """Use independent MAP/PDB information and verify both directions of each reference."""
    native_identity(image, original, doc, kind, index)
    hits = 0
    for h, entry in doc["entries"].items():
        if kind not in entry:
            continue
        item = entry[kind][index]
        start = int(h, 16)
        size = entry["span"]
        p = image.symbols.get(entry["symbol"])
        check(p in image.starts and p - image.base == int(item["rva"], 16), h + " MAP")
        check(min(q for q in image.starts if q > p) - p == size, h + " next entry")
        check([v[1] for v in image.procs[p]] == [entry["pdb_length"]], h + " PDB")
        linked = image.read(p, size)
        layout = {"length": entry["body"], "span": size,
                  "fields": [t[:3] for t in entry["fields"]]}
        scan(image, p, layout)
        if original is not None:
            scan(original, start, layout)
        buf = bytearray(linked)
        covered = set()
        for off, category, target, label, delta in entry["fields"]:
            region = set(range(off, off + 4))
            check(not covered & region and 0 <= off <= size - 4, h + " overlap")
            covered.update(region)
            linked_target = image.symbols.get(label)
            check(linked_target is not None, h + " unresolved " + label)
            check(read_target(linked, p, off, category) == linked_target + delta,
                  h + " symbol at +" + str(off))
            check((p + off in image.reloc) == (category == "abs32"), h + " relocation")
            value = int(target, 16)
            if category == "rel32":
                value -= start + off + 4
            else:
                check(category == "abs32", h + " field kind")
            struct.pack_into("<I", buf, off, value & 0xffffffff)
        check({q - p for q in image.reloc if p <= q < p + size} ==
              {off for off, k, *_ in entry["fields"] if k == "abs32"}, h + " relocations")
        check(sha(linked) == item["digest"], h + " candidate bytes")
        check(sha(buf) == entry["sha256"], h + " interval")
        check(sha(buf[:entry["body"]]) == entry["body_sha256"], h + " body")
        check((linked == buf) == item["raw"], h + " raw status")
        if original is not None:
            check(buf == original.read(start, size), h + " original bytes")
        hits += 1
    check(hits > 0, "empty comparison")
    return hits


def run(group, builds, kind, original=None):
    doc = json.loads((ROOT / "proof" / (group + ".json")).read_bytes())
    counts = []
    for i, mode in enumerate("AB"):
        image = Image(builds / mode, "trial", mode)
        counts.append(compare(image, original, doc, kind, i))
    check(counts[0] == counts[1], "different layout counts")
    return counts[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=sorted(t.stem for t in (ROOT / "proof").glob("*.json")))
    p.add_argument("builds", type=Path, help="parent folder of A and B")
    p.add_argument("--kind", choices=("ordinary", "primary"), default="ordinary")
    p.add_argument("--original", type=Path)
    a = p.parse_args()
    n = run(a.group, a.builds, a.kind, Image(a.original) if a.original else None)
    print(a.group, a.kind, n, "credited intervals checked in both layouts",
          "against original" if a.original else "against reference hashes")


if __name__ == "__main__":
    main()
