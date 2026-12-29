"""Run read-only negative controls on the ordinary wk_aura pair."""
import argparse
import copy
import json
import shutil
import tempfile
from pathlib import Path
from image import ROOT, Image, check, compare


def reject(fn, expected):
    try:
        fn()
    except ValueError as exc:
        if expected not in str(exc):
            raise
    else:
        raise AssertionError("negative control was accepted: " + expected)
    print("Rejected:", expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builds", type=Path)
    args = parser.parse_args()
    doc = json.loads((ROOT / "proof/wk_aura.json").read_bytes())
    for index, mode in enumerate("AB"):
        folder = args.builds / mode
        img = Image(folder, "trial", mode)

        def trial(data):
            return compare(img, None, data, "ordinary", index)

        check(trial(doc) == 2, "positive control")
        h = "0x4e95c0"
        row = doc["entries"][h]
        bad = copy.deepcopy(doc)
        bad["entries"][h]["span"] -= 1
        reject(lambda: trial(bad), "next entry")
        bad = copy.deepcopy(doc)
        bad["entries"][h]["fields"][0][3] = row["symbol"]
        reject(lambda: trial(bad), "symbol at")
        # Flip a non-address byte in the in-memory copy only. Leave the DLL untouched.
        offset = img.symbols[row["symbol"]] - img.base + 1
        blob = bytearray(img.data)
        blob[offset] ^= 1
        img.data = bytes(blob)
        reject(lambda: trial(doc), "candidate bytes")
    with tempfile.TemporaryDirectory() as tmp:
        pair = Path(tmp)
        for suffix in ("dll", "map", "pdb"):
            name = "group." + suffix
            shutil.copyfile(args.builds / ("A" if suffix == "pdb" else "B") / name, pair / name)
        reject(lambda: Image(pair, "trial", "B"), "PDB not paired")


if __name__ == "__main__":
    main()
