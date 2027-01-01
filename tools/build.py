"""Build a pair of test DLLs from an x86 MSVC developer prompt. No reference is passed to cl/link."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path
from source import ROOT, Reference, client, gather, require, sha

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


def stock_inputs(profile, directory):
    """Read only the library and program-database files named in this group's receipt."""
    if not profile:
        return {}
    require(directory is not None, "this group requires --stock-dir (see docs/reproduce.md)")
    names = profile["sha256"]
    require(set(profile["libraries"]) == {k for k in names if k.endswith(".lib")}, "library set")
    result = {}
    for name, digest in names.items():
        require(re.fullmatch(r"[A-Za-z0-9_]+(?:\.i386)?\.(?:lib|pdb)", name), "runtime file name")
        value = (directory / name).read_bytes()
        require(sha(value) == digest, "runtime input mismatch: " + name)
        result[name] = value
    return result


def runtime_objects(profile):
    if not profile:
        return []
    version = profile["profile"]
    require(version in {"vendor-stock-v" + str(i) for i in range(1, 10)} | {"laser-native-v11"}, "unknown stock profile")
    if version in ("vendor-stock-v1", "vendor-stock-v2", "vendor-stock-v3"):
        return ["thread_owner", "network_owner"]
    if version == "vendor-stock-v5":
        return ["archive"]
    return []


def commands(mode, kind, source, stock=None):
    ordinary = kind == "ordinary"
    jobs = [("services", []), ("battle", ["/GL", "/Ob1", "/fp:strict", "/FAcs", "/Fabattle.asm"])]
    owners = runtime_objects(stock)
    jobs += [(t, ["/GL", "/Ob1", "/fp:strict"]) for t in owners]
    version = stock["profile"] if stock else ""
    if version == "vendor-stock-v9":
        jobs.append(("flight_image_retire", ["/GL-", "/Ob1", "/fp:strict"]))
    if version == "laser-native-v11":
        jobs.extend((("beam_legacy", ["/GL", "/Ob0", "/fp:strict"]),
                     ("laser_pool", ["/GL", "/Ob1", "/fp:strict"])))
    parts = ["battle.obj", "services.obj"]
    if ordinary:
        jobs.append(("portable", ["/GL", "/Ob1", "/fp:strict"]))
        parts.insert(1, "portable.obj")
    for name, extra in jobs:
        opt = (["/I" + str(source)] if name == "portable" else [])
        flags = ["/Od" if flag=="/O2" and name in ("beam_legacy", "laser_pool") else flag
                 for flag in COMMON]
        yield ["cl.exe", *flags, *opt, *extra, "/Fo" + name + ".obj", str(source / (name + ".cpp"))]
    if mode == "B":
        parts.reverse()
        if not ordinary:
            parts.insert(0, "/order:@" + str(source / "order.txt"))
    if owners == ["archive"]:
        parts.insert(1 if mode == "A" else -1, "archive.obj")
    else:
        parts.extend(name + ".obj" for name in owners)
    if version == "vendor-stock-v9":
        parts.insert(parts.index("battle.obj") + (mode == "A"), "flight_image_retire.obj")
    if version == "laser-native-v11":
        i = parts.index("battle.obj") + 1
        parts[i:i] = ["beam_legacy.obj", "laser_pool.obj"]
    if stock and version != "laser-native-v11":
        parts.extend(str(source / name) for name in stock["libraries"])
    base = "0x600000" if mode == "A" else "0x800000"
    yield ["link.exe", *LINK, "/base:" + base, "/pdb:group.pdb", "/map:group.map", "/out:group.dll", *parts]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=sorted(x.name for x in (ROOT / "modules").iterdir() if x.is_dir()))
    p.add_argument("out", type=Path, help="a new output directory outside this repository")
    p.add_argument("--kind", choices=("ordinary", "primary"), default="ordinary")
    p.add_argument("--original", type=Path)
    p.add_argument("--stock-dir", type=Path, help="local x86 runtime input directory for stock groups")
    args = p.parse_args()
    doc = json.loads((ROOT / "proof" / (args.group + ".json")).read_bytes())
    data = gather(doc, Reference(args.original) if args.original else None)
    if args.kind == "ordinary":
        data.update(client(doc["client_float"]))
    stock = doc.get("stock")
    data.update(stock_inputs(stock, args.stock_dir))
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
        for cmd in commands(mode, args.kind, src, stock or doc.get("build_recipe")):
            print(subprocess.list2cmdline(cmd), flush=True)
            subprocess.run(cmd, cwd=output, env=env, check=True)
    print(args.group, args.kind, "built. Check both layouts with tools/image.py.")


if __name__ == "__main__":
    main()
