"""Runs inside the disconnected judge. Reads no candidate source, prior log or host paths."""

import sys

sys.path[:0] = ["/judge", "/libpy"]
import json
import os
import socket
from pathlib import Path

from gate133 import Image, check, evaluate, read_spec
from review import review
from secondary import characterize


def check_space():
    check(
        sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,
        "unexpected interpreter settings",
    )
    check(
        not any(
            os.path.exists(x)
            for x in ("/home", "/source", "/compiler", "/result", "/workspace", "/root", "/recipe")
        ),
        "judge mount leak",
    )
    check(all(name == "lo" for _, name in socket.if_nameindex()), "network available")
    check("NoNewPrivs:\t1" in Path("/proc/self/status").read_text(), "privileged judge")
    files = 0
    for root in ("/judge", "/artifacts", "/reference", "/libpy"):
        for p in Path(root).rglob("*"):
            if p.is_file():
                check(
                    p.stat().st_mode & 0o222 == 0 and os.statvfs(p).f_flag & os.ST_RDONLY,
                    "unprotected input " + str(p),
                )
                files += 1
    return files


def main():
    count = check_space()
    seed = sys.argv[1]
    spec = read_spec(Path("/judge/catalog.json"))
    ref = Image(Path("/reference/original.exe"))
    images = {(u, m): Image(Path("/artifacts") / (u + m), u, m) for u in spec for m in "AB"}
    stats, entries = evaluate(ref, images, spec)
    mismatches = {
        h: {
            u: [m for m, link in r["links"].items() if not link["symbol_match"]]
            for u, r in parts.items()
            if any(not link["symbol_match"] for link in r["links"].values())
        }
        for h, parts in entries.items()
        if any(not link["symbol_match"] for r in parts.values() for link in r["links"].values())
    }
    result = dict(summary=stats, readonly_files=count, failed_mappings=mismatches, entries=entries)
    if not mismatches:
        res = result["checks"] = review(spec, ref, images, entries, seed)
        svc = result["secondary"] = characterize(ref, images, res["symbols"], entries)
        sup = set().union(*(set(v["modelled_in"]) for v in svc.values() if v.get("difference")))
        c = res["categories"]
        c["unverified_with_separate_helper_difference"] = sorted(sup & set(c["unresolved_or_modelled"]))
        c["remaining_conditional"] = sorted(set(c["unresolved_or_modelled"]) - sup)
        check(
            res["counts"]["unique_executed"] == 133 and res["counts"]["occurrences_executed"] == 137,
            "incomplete coverage",
        )
        unresolved = res["static_application_data"] = []
        for key, item in res["symbols"].items():
            for h, x in item.items():
                if x["same"] is False and x["kind"] != "crt_startup":
                    unresolved.append(dict(module=key, reference=h, name=x["name"], kind=x["kind"]))
                if x["same"] is False and x["kind"] not in (
                    "crt_startup",
                    "device_descriptor",
                    "rate_pointer",
                    "rate_value",
                    "log_text",
                    "label_table",
                ):
                    raise RuntimeError("unexpected static discrepancy " + key + h)
        check(
            res["counts"]["direct_edges"] == 63 and not res["missing_edges"],
            "unexercised direct call relationship",
        )
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
