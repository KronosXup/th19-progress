"""Audit the published ledger and optionally check every interval against a private reference."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from source import ROOT, Reference, gather, require, sha


def table(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def files():
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT) and not path.is_symlink(), name)
        require(name not in seen and sha(path.read_bytes()) == digest, "file mismatch " + name)
        seen.add(name)
    return len(seen)


def intervals(rows):
    end = 0
    for r in rows:
        a = int(r["address"], 16)
        require(a >= end and 0 < int(r["body"]) <= int(r["span"]), "overlap or bad length " + r["address"])
        end = a + int(r["span"])


def verify_one(h, e, ref):
    a = int(h, 16)
    used = set()
    if ref:
        base, length, _ = ref.code
        require(base <= a and a + e["span"] <= base + length, h + " section")
        raw = ref.read(a, e["span"])
        require(sha(raw) == e["sha256"] and sha(raw[:e["body"]]) == e["body_sha256"], h + " original")
    for pos, kind, target, name, delta in e["fields"]:
        field = set(range(pos, pos + 4))
        require(not (used & field) and 0 <= pos <= e["span"] - 4 and name, h + " reference")
        require(kind in ("abs32", "rel32") and type(delta) is int, h + " field")
        used.update(field)
        if ref:
            addr = int.from_bytes(raw[pos:pos+4], "little")
            if kind == "rel32":
                addr = (addr + a + pos + 4) & 0xffffffff
            require(addr == int(target, 16), h + " reference target")
    for mode in ("primary", "ordinary"):
        if mode not in e:
            continue
        links = e[mode]
        require(len(links) == 2 and links[0]["rva"] != links[1]["rva"], h + " layout")
        for link in links:
            require(link["raw"] == (link["digest"] == e["sha256"]), h + " digest")
        outcome = "raw" if all(t["raw"] for t in links) else "mapped_only"
        require(outcome == e["class" if mode == "primary" else "ordinary_class"], h + " verdict")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path)
    args = parser.parse_args()
    ref = Reference(args.original) if args.original else None
    print("Files checked:", files())
    entries, groups, history = table("entries"), table("groups"), table("progress")
    intervals(entries)
    last = history[-1]
    for row in history:
        require(int(row["raw"]) + int(row["symbol_mapped_only"]) == int(row["entries"]), "bad grouping")
        ratio = 100 * int(row["body_bytes"]) / int(row["code_section_bytes"])
        require(f"{ratio:.4f}" == row["body_percent"], "coverage")
    if ref:
        require(ref.code[1] == int(last["code_section_bytes"]), "wrong code section")
    docs = {}
    deferred = []
    for path in sorted((ROOT / "proof").glob("*.json")):
        doc = json.loads(path.read_bytes())
        require(doc["module"] == path.stem, "name")
        docs[path.stem] = doc
        if not ref and any((ROOT / "modules" / path.stem).glob("*.in")):
            deferred.append(path.stem)
        else:
            gather(doc, ref)
        for h, e in doc["entries"].items():
            verify_one(h, e, ref)
    require({h for doc in docs.values() for h in doc["entries"]} == {r["address"] for r in entries}, "incomplete ledger")
    for r in entries:
        h = r["address"]
        e = docs[r["proof"]]["entries"][h]
        require((e["body"], e["span"], e["sha256"], e["class"], e["condition"]) ==
                (int(r["body"]), int(r["span"]), r["sha256"], r["class"], r["conditions"]), h)
        require(e.get("ordinary_class", "") == r["ordinary"], h + " ordinary")
    for g in groups:
        doc = docs[g["module"]]
        require(int(g["credited"]) == len(doc["entries"]), g["module"])
        require(sum(e["body"] for e in doc["entries"].values()) == int(g["credited_body"]), "body")
        require(sum(int(g[k]) for k in ("raw", "mapped_only", "unmatched")) == int(g["registered"]), "group")
    for r in table("checks"):
        require(sha((ROOT / "reviewer" / (r["probe"] + ".py")).read_bytes()) == r["sha256"], r["probe"])
    classes = Counter(r["class"] for r in entries)
    total = sum(int(r["body"]) for r in entries)
    span = sum(int(r["span"]) for r in entries)
    require((len(entries), classes["raw"], classes["mapped_only"], total, span) ==
            tuple(int(last[k]) for k in ("entries", "raw", "symbol_mapped_only", "body_bytes", "interval_bytes")), "total")
    print("Entries:", len(entries), dict(classes), "body:", total, "intervals:", span)
    print("Ordinary links:", sum(bool(r["ordinary"]) for r in entries))
    print("Conditions:", dict(Counter(r["conditions"] for r in entries)))
    print("Excluding both separate experiments and the inline x87 entry:",
          sum(int(r["body"]) for r in entries if r["inline_x87"] == "0" and not r["cohort"].startswith("separate")))
    if deferred:
        print("Source reconstruction needs --original:", ", ".join(deferred))
    print("Reference bytes checked" if ref else "Reference NOT supplied")
    print("This command does not build code, read candidate images or replay behavior.")


if __name__ == "__main__":
    main()
