"""Materialize only the compiler inputs for a specified research module in memory."""
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = "804107d9033601f69c251a5e6e449bd88d9add36591129db394765295893bac6"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def stamp(items):
    lines = (sha(items[name]) + "  " + name + "\n" for name in sorted(items))
    return sha("".join(lines).encode())


class Reference:
    def __init__(self, path):
        self.blob = path.read_bytes()
        require(sha(self.blob) == ORIGINAL, "unexpected original SHA-256")
        pe = struct.unpack_from("<I", self.blob, 60)[0]
        machine, count = struct.unpack_from("<HH", self.blob, pe + 4)
        opt = pe + 24
        require(machine == 332 and self.blob[pe:pe+4] == b"PE\0\0", "expected PE32")
        base = struct.unpack_from("<I", self.blob, opt + 28)[0]
        table = opt + struct.unpack_from("<H", self.blob, pe + 20)[0]
        self.sections = []
        for i in range(count):
            off = table + 40 * i
            size, start, physical, pos = struct.unpack_from("<IIII", self.blob, off + 8)
            self.sections.append((base + start, min(size, physical), pos))
        self.code = self.sections[0]

    def read(self, va, size):
        for start, length, pos in self.sections:
            if start <= va and va + size <= start + length:
                delta = pos + va - start
                return self.blob[delta:delta + size]
        raise ValueError("invalid reference range")


def laser_input(ref, template):
    # Keep the numeric initializers and diagnostic strings outside the repository.
    rows = []
    for i in range(48):
        data = struct.unpack("<86i", ref.read(0x5c6650 + i * 344, 344))
        variants = ["{" + ", ".join(map(str, data[j:j+5])) + "}" for j in range(1, 86, 5)]
        rows.append("{" + str(data[0]) + ",\n" + " " * 32 + "{" +
                    (",\n" + " " * 33).join(variants) + "}}")
    text = template.replace("@STYLES@", (",\n" + " " * 31).join(rows))
    for i, (where, size) in enumerate([(0x59b820, 69), (0x59b868, 65), (0x59b8b0, 66)]):
        word = ref.read(where, size)
        require(word.endswith(b"\0"), "descriptor length")
        text = text.replace(f"@DESC{i}@", json.dumps(word[:-1].decode("ascii")))
    return text.encode()



ANM_MESSAGES = (
    ("NULL_RESOURCE", 0x5966d4, 59, "35f0773ee35798192f67c429f0a3b85abeb9a8d59eadbee3cec935bfda452ad0"),
    ("VERSION_MISMATCH", 0x596710, 31, "b4b7bebc64ecd934af851bf1b95157c746426d6b8c151a64643163194e5b57d3"),
    ("TEXTURE_MISSING", 0x596738, 67, "258250b638ae27b5b26e848c96ad99978592d41c5e99cc2aa321a8deebae25a3"),
)


def anm_input(ref, template):
    # Recover the three diagnostic strings only from the verified local game.
    for name, address, size, fingerprint in ANM_MESSAGES:
        raw = ref.read(address, size)
        require(raw.endswith(b"\0") and sha(raw) == fingerprint,
                "animation diagnostic string identity")
        marker = ("@ANM_" + name + "@").encode("ascii")
        require(template.count(marker) == 1, "animation diagnostic template")
        field = "".join(f"\\x{b:02x}" for b in raw[:-1]).encode("ascii")
        template = template.replace(marker, field)
    return template


def field_desc_input(ref, template):
    # This is the existing laser descriptor 0, used by the field boundary group.
    raw = ref.read(0x59b820, 69)
    require(raw.endswith(b"\0") and sha(raw) == "c71a26fd0887f3d80577340a37d9c3a52aa60fc6239494651cd4fad1d80610c4",
            "laser descriptor identity")
    marker = b"@DESC0@"
    require(template.count(marker) == 1, "field descriptor template")
    return template.replace(marker, json.dumps(raw[:-1].decode("ascii")).encode("ascii"))


STAGE_MESSAGES = (
    ("stage_missing", 0x59899c, 55, "d95bc0ad70b480c9de3f5932561e0404a2058b2311d4f93f2e18f35e5d7cf13f"),
    ("badStageData", 0x5988b4, 55, "61decbdc328f0bc7b2775f5e3e63c638631c75f926e55f3a9d7220d083a15304"),
)


def stage_input(ref, template):
    for name, address, size, fingerprint in STAGE_MESSAGES:
        raw = ref.read(address, size)
        require(raw.endswith(b"\0") and sha(raw) == fingerprint, "stage diagnostic string identity")
        marker = ("@STAGE_" + name + "@").encode("ascii")
        require(template.count(marker) == 1, "stage diagnostic template")
        field = "".join(f"\\x{b:02x}" for b in raw[:-1]).encode("ascii")
        template = template.replace(marker, field)
    return template


TROPHY_MESSAGES = (
    ("bank_full_message", 0x596604, 31, "9f09479a4f5c3f50ad0085fe2c858039e3fecb164402c2e4836908f40a034d4c"),
    ("preload_already", 0x59666c, 28, "57190526f879111380b7522932ee3cc090392beb09163f74345b9d43dd9d2061"),
    ("preload_finished", 0x596688, 23, "7cbc4bc0b4a9ea40923c18d736a5d2ca82ce7c40d698d0d10ee69987e48cc5b5"),
    ("notice_archive_name", 0x59cdac, 11, "7ba147a68b96f16d78f37ec3355d1f868c5343fadece1a54b289bbe404fd8810"),
    ("notice_archive_failure", 0x598534, 55, "8eca8744f4778158b2dc760d60e39bd6754a0bae6f6e45d746a198c69081a35a"),
    ("trophy_archive_name", 0x598528, 11, "2ce7dacc2dda43a1c15682a0d047b42716f77153ff8b6b75d847b81208c0fdef"),
    ("trophy_archive_failure", 0x598534, 55, "8eca8744f4778158b2dc760d60e39bd6754a0bae6f6e45d746a198c69081a35a"),
    ("trophy_title_format", 0x598614, 7, "e802c80041e32cec563d7f1f844b14697b6b0eab459ed9ccf0e3672dff792191"),
    ("trophy_other_format", 0x5a203c, 19, "9044dff9c6afb6131dd829b06e5c5aced0cbf1d71d6f86e39e410bbb058bbc8c"),
)


def trophy_input(ref, template):
    for key, address, size, expected in TROPHY_MESSAGES:
        raw = ref.read(address, size)
        require(raw.endswith(b"\0") and sha(raw) == expected, "resource diagnostic identity")
        marker = ("@RESOURCE_" + key + "@").encode("ascii")
        require(template.count(marker) == 1, "resource diagnostic template")
        value = b"".join(f"\\x{x:02x}".encode("ascii") for x in raw[:-1])
        template = template.replace(marker, value)
    return template


def service_inputs(ref, template):
    """Resolve text in the caller's local reference, preserving source spelling."""
    import re

    def substitute(match):
        kind, va, size, digest = match.groups()
        raw = ref.read(int(va, 16), int(size))
        require(raw.endswith(b"\0") and sha(raw) == digest.decode("ascii"), "service text identity")
        text = raw[:-1]
        if kind == b"json":
            return json.dumps(text.decode("ascii")).encode("ascii")
        if kind == b"error":
            require(text.startswith(b"error : ") and text.endswith(b"\n"), "message syntax")
            return b'"' + text[:8] + escaped(text[8:-1]) + b'\\n"'
        return b'"' + escaped(text) + b'"'

    def escaped(text):
        return "".join(f"\\x{b:02x}" for b in text).encode("ascii")

    return re.sub(rb"@LOCAL_(json|hex|error)_([0-9a-f]+)_([0-9]+)_([0-9a-f]{64})@", substitute, template)


def gather(doc, ref=None):
    root = ROOT / doc["source"] if "source" in doc else ROOT / "modules" / doc["module"]
    data = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
    if "laser_data.inl.in" in data or "services.cpp.in" in data:
        require(ref is not None, doc["module"] + " needs --original for local input data")
    if b"@LOCAL_" in data.get("services.cpp.in", b""):
        data["services.cpp"] = service_inputs(ref, data.pop("services.cpp.in"))
    if "laser_data.inl.in" in data:
        data["laser_data.inl"] = laser_input(ref, data.pop("laser_data.inl.in").decode())
    if "services.cpp.in" in data and doc["module"] in (
        "wk_dot_bank_resource_pair", "wk_dot_script_asset",
        "wk_dot_stage_mesh", "wk_dot_fog_interpolation",
        "wk_dot_card_visual_slot", "wk_dot_card_draw_chain", "wk_dot_native_stage_retirement",
    ):
        template = anm_input(ref, data.pop("services.cpp.in"))
        if doc["module"] == "wk_dot_fog_interpolation":
            template = stage_input(ref, template)
        data["services.cpp"] = template
    if "services.cpp.in" in data and b"@RESOURCE_bank_full_message@" in data["services.cpp.in"]:
        data["services.cpp"] = trophy_input(ref, anm_input(ref, data.pop("services.cpp.in")))
    if "services.cpp.in" in data and b"@DESC0@" in data["services.cpp.in"]:
        data["services.cpp"] = field_desc_input(ref, data.pop("services.cpp.in"))
    if "services.cpp.in" in data:
        msg = ref.read(0x5987c4, 18)
        require(msg[-2:] == b"\n\0", "message length")
        field = "".join(f"\\x{b:02x}" for b in msg[:-2]) + r"\n"
        data["services.cpp"] = data.pop("services.cpp.in").replace(b"@AURA_MSG@", field.encode())
    require(stamp(data) == doc["source_sha256"], "source mismatch in " + doc["module"])
    return data


def client(extra):
    folder = ROOT / "client"
    data = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    marker = data.pop("float-marker.cpp")
    if extra:
        data["portable.cpp"] += b"\n" + marker
    return data
