"""Opt-in formal static entrypoint. Reuse original bound/native byte predicates."""
import sys,json
sys.path[:0]=["/judge","/libpy"]
import inspect_bounds as frozen
import inspect_module
import inspect_native_bounds_v3 as direct
from gate133 import check,sha
from pathlib import Path
from vendor_map_image_v1 import VendorMapImage,EVIDENCE_SHA

def inspect():
    plan=frozen.load("plan")
    check(plan.get("vendor_map_observation")=={"version":"vendor-map-v1","evidence_sha256":EVIDENCE_SHA},
          "explicit authorized vendor MAP reader route")
    # This input binds the independently rebuilt artifacts. It is supplied by
    # the host formal release/verification path, not a candidate source file.
    receipt=frozen.load("vendor-map-link-v1")
    check(receipt.get("version")=="vendor-map-v1" and receipt.get("plan_sha256")==sha(Path("/accept/plan.json").read_bytes()),
          "actual vendor MAP link receipt")
    observations={}
    for m in "AB":
        folder=Path("/artifacts/trial"+m)
        img=VendorMapImage(folder,"battle",m)
        check(img.vendor_map_observation is not None,"missing actual witnessed vendor MAP records")
        actual={k:sha((folder/k).read_bytes())for k in ("group.dll","group.map","group.pdb")}
        check(receipt["artifacts"][m]==actual and receipt["stock_libraries"]==img.vendor_map_observation["vendor_library_sha256"],
              "actual stock-library and product binding")
        observations[m]=img.vendor_map_observation
    # The old inspectors' original algorithms remain unmodified; only this
    # process-local image dependency receives the opt-in reader.
    old=(frozen.Image,inspect_module.Image,direct.Image)
    try:
        frozen.Image=inspect_module.Image=direct.Image=VendorMapImage
        result=(direct.inspect() if plan.get("native_entries") else frozen.inspect())
    finally:
        frozen.Image,inspect_module.Image,direct.Image=old
    result["vendor_map_observation"]=observations
    return result

if __name__=="__main__":print(json.dumps(inspect(),allow_nan=False))

