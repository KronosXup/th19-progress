"""Build a pair of test DLLs from an x86 MSVC developer prompt. No reference is passed to cl/link."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
from source import ROOT, Reference, client, gather, require

COMMON = "/nologo /WX /c /std:c++20 /DNDEBUG /MT /Zc:inline /O2 /Oy- /Gy /GS /GR /EHsc /Zl /Z7".split()
LINK = "/nologo /wx /dll /noentry /nodefaultlib /opt:noref,noicf /incremental:no /ltcg /debug:full".split()


def order(data, native_entries=None):
    names = sorted(re.findall(rb"^ 0001:[0-9a-f]{8} +(\?f_[0-9a-f]{6}@\S+) +[0-9a-f]{8} +f ", data, re.M),
                   reverse=True)
    require(len(names) == len(set(names)), "duplicate address-style MAP entries")
    if native_entries:
        declared = [s["symbol"].encode("ascii") for s in native_entries.values()]
        all_names = re.findall(rb"^ 0001:[0-9a-f]{8} +(\?\S+) +[0-9a-f]{8} +f ", data, re.M)
        require(len(declared) == len(set(declared)) and not set(declared) & set(names)
                and all(all_names.count(n) == 1 for n in declared),
                "explicit native MAP entries")
        names = sorted(names + declared, reverse=True)
    require(names, "empty combined native MAP order")
    return b"".join(t + b"\n" for t in names[::2] + names[1::2])


def commands(mode, kind, source):
    ordinary = kind == "ordinary"
    jobs = [("services", []), ("battle", ["/GL", "/Ob1", "/fp:strict", "/FAcs", "/Fabattle.asm"])]
    parts = ["battle.obj", "services.obj"]
    if ordinary:
        jobs.append(("portable", ["/GL", "/Ob1", "/fp:strict"]))
        parts.insert(1, "portable.obj")
    for name, extra in jobs:
        opt = (["/I" + str(source)] if name == "portable" else [])
        yield ["cl.exe", *COMMON, *opt, *extra, "/Fo" + name + ".obj", str(source / (name + ".cpp"))]
    if mode == "B":
        parts.reverse()
        if not ordinary:
            parts.insert(0, "/order:@" + str(source / "order.txt"))
    base = "0x600000" if mode == "A" else "0x800000"
    yield ["link.exe", *LINK, "/base:" + base, "/pdb:group.pdb", "/map:group.map", "/out:group.dll", *parts]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=sorted(x.name for x in (ROOT / "modules").iterdir() if x.is_dir()))
    p.add_argument("out", type=Path, help="a new output directory outside this repository")
    p.add_argument("--kind", choices=("ordinary", "primary"), default="ordinary")
    p.add_argument("--original", type=Path)
    args = p.parse_args()
    doc = json.loads((ROOT / "proof" / (args.group + ".json")).read_bytes())
    data = gather(doc, Reference(args.original) if args.original else None)
    if args.kind == "ordinary":
        data.update(client(doc["client_float"]))
    dest = args.out.resolve()
    require(ROOT not in dest.parents and not dest.exists(), "use a new directory outside the repository")
    src = dest / "source"
    for name, body in data.items():
        path = src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("CL", "_CL_", "LINK", "_LINK_")}
    for mode in "AB":
        output = dest / mode
        output.mkdir()
        if mode == "B" and args.kind == "primary":
            (src / "order.txt").write_bytes(order((dest / "A" / "group.map").read_bytes(), doc.get("native_entries")))
        for cmd in commands(mode, args.kind, src):
            print(subprocess.list2cmdline(cmd), flush=True)
            subprocess.run(cmd, cwd=output, env=env, check=True)
    print(args.group, args.kind, "built. Check both layouts with tools/image.py.")


if __name__ == "__main__":
    main()
