"""Evaluate every selected entry in three offline images, with explicit paired counterfactuals."""

import gc
import hashlib
from collections import Counter, defaultdict

from cases import caller, design, error_probe
from dependencies import audit_symbols
from gate133 import check, dis
from machine import FNS, Machine, serial

DATA = {"slot", "rate", "names", "device", "logging"}
ENDPOINT = {"device", "logging"}
CONTRACT = {"allocator"}
SUPPORT = {
    "clear",
    "math",
    "task_factory",
    "task_link",
    "clock",
    "label",
    "region_alloc",
    "region_init",
    "search",
    "parse",
    "unlock",
}
ORDINARY = {"sample", "branch", "guard"}
ALL = DATA | SUPPORT | CONTRACT | ORDINARY
EFFECT = {
    "clear": {0x465370},
    "math": set(FNS),
    "clock": {0x56C010},
    "label": {0x401AC0},
    "region_alloc": {0x4D6B50},
    "region_init": {0x414160},
    "allocator": {0x4633BD},
    "task_factory": {0x4D5A60},
    "task_link": {0x4D5BB0, 0x4D5C70},
    "search": {0x464851},
    "parse": {0x402230},
    "unlock": {0x46231D},
}


def token(seed, unit, h, focus, param):
    return int.from_bytes(
        hashlib.sha256(f"{seed}_{unit}_{h}_{focus}_{param}".encode()).digest()[:4], "little"
    )


def probe(img, unit, spec, a, focus, param, control, seed):
    h = hex(a)
    m = Machine(img, unit, spec, focus, control, seed)
    try:
        if focus == "guard":
            value = error_probe(m, a, param)
        else:
            value = caller(m, a, param)
        check(m.called[h] > 0 and value is not None, "not observed " + h)
        check(focus in ALL, "unclassified check")
        if m.stopped is not None:
            check(
                focus in ("clear", "task_factory", "region_alloc", "allocator")
                and img.mode != "R"
                and not control,
                "unexpected premature stop",
            )
        if focus in EFFECT:
            watch = {hex(t) for t in EFFECT[focus]}
            if control:
                check(watch & set(m.emulated), f"{unit} {h} {focus}: missing control")
            elif focus == "allocator" and img.mode == "R":
                check("0x4633bd" in m.emulated, "no comparison to the allocation contract")
            else:
                check(watch & set(m.actual), f"{unit} {h} {focus}: tested service not reached")
                check(not watch & set(m.emulated), "focused callee was replaced")
        if focus in ("names", "rate", "slot"):
            if focus == "names":
                check({0x5953D8, 0x5957D8} <= m.touched, "name tables not read")
            elif focus == "rate" or a == 0x4D4DC0:
                check(0x5C6418 in m.touched, "speed value not read")
            else:
                check(0x596DA0 in m.touched, "slot not read")
        if focus == "device":
            check(len(m.formats) > 0, "no descriptor observed")
        if focus == "clear":
            check(m.fills, "memory fill unobserved")
        if not control:
            allowed = {0x5C6418} if focus == "slot" else set()
            check(m.edits <= allowed, "unexpected change of static input")
        check(not m.pending, "unfinished observer")
        begin = img.resolve(a)
        end = begin + spec[unit]["procedures"][h]["length"]
        seen = [p - begin for p in m.instruction_path if begin <= p < end]
        edges = sorted({hex(m.entries[q]) for p, q in m.via if begin <= p < end and q != begin})
        check(0 in seen, "missing function entry")
        result = dict(
            value=serial(value),
            calls=dict(m.called),
            actual=dict(m.actual),
            models=dict(m.emulated),
            edited_markers=sorted(map(hex, m.edits)),
            reads=sorted(map(hex, m.touched)),
            setup_writes=sorted(m.input_edits),
            edges=edges,
            observed=len(seen),
        )
        if m.stopped:
            result["stopped_before_use"] = m.stopped
        if m.fills:
            result["fill_calls"] = {
                f"{n}/{changed}": count for (n, changed), count in Counter(m.fills).items()
            }
        if m.formats:
            result["format_arguments"] = m.formats
        if m.log_labels:
            result["nonempty_messages"] = m.log_labels
        return result, set(seen)
    finally:
        m.close()


def review(spec, ref, links, entries, seed):
    table, graph = audit_symbols(spec, ref, links)
    totals = Counter()
    missing_edges = []
    by_case = defaultdict(set)
    for unit, section in spec.items():
        for h, proc in section["procedures"].items():
            a = int(h, 16)
            row = entries[h][unit]
            row["dependencies"] = g = graph[unit][h]
            starts = {i.address - a for i in dis.disasm(ref.read(a, proc["length"]), a)}
            coverage = {key: set() for key in "RAB"}
            observed = {key: set() for key in "RAB"}
            issues = set()
            tests = row["tests"] = []
            todo = design(unit, a)
            # The submitted sources have been selected before this input is visible to a compiler.
            # Keep canonical half-speed and 1.5x checks alongside an additional challenge for each reader.
            if any(f == "slot" for f, _ in todo):
                nonce = token(seed, unit, h, "held_rate", 0)
                speed = (125 + nonce % 300 + (1000 if nonce & 0x1000 else 0)) / 1000
                todo.append(("slot", speed))
            if any(t == "0x4627e2" for _, _, t in proc["fields"]):
                todo = todo + [("guard", 5), ("guard", 6)]
            check(todo and len(set(todo)) == len(todo), "empty or duplicate case " + h)
            for focus, param in todo:
                which = token(seed, unit, h, focus, param)
                as_is = {}
                for key in "RAB":
                    img = ref if key == "R" else links[unit, key]
                    obs, seen = probe(img, unit, spec, a, focus, param, False, which)
                    check(seen <= starts, "observed misaligned instruction")
                    coverage[key].update(seen)
                    observed[key].update(obs["edges"])
                    as_is[key] = obs
                    totals["primary_invocations"] += 1
                if focus == "guard":
                    totals["exception_boundaries"] += 1
                else:
                    totals["ordinary_scenarios"] += 1
                case = dict(focus=focus, param=param, raw=as_is)
                wrong = case["disagree"] = [m for m in "AB" if as_is[m]["value"] != as_is["R"]["value"]]
                if focus not in ORDINARY:
                    controls = case["with_support"] = {}
                    for key in "AB":
                        ctrl, _ = probe(links[unit, key], unit, spec, a, focus, param, True, which)
                        controls[key] = ctrl
                        totals["control_invocations"] += 1
                    case["control_matches_original"] = all(
                        controls[key]["value"] == as_is["R"]["value"] for key in "AB"
                    )
                    if not case["control_matches_original"]:
                        totals["unresolved_control"] += 1
                if wrong:
                    totals["disagreements"] += 1
                    if len(wrong) != 2 or as_is["A"]["value"] != as_is["B"]["value"]:
                        totals["layout_sensitive"] += 1
                    if not case.get("control_matches_original"):
                        totals["unexplained"] += 1
                    issues.add(focus)
                    by_case[focus].add(h)
                tests.append(case)
            for key in "RAB":
                for other in set(g["direct_calls"]) - observed[key]:
                    missing_edges.append([unit, h, other, key])
            row["evidence"] = dict(
                differences=sorted(issues),
                root_instructions=len(starts),
                offsets_seen={k: sorted(v) for k, v in coverage.items()},
                observed_direct={k: sorted(set(g["direct_calls"]) & v) for k, v in observed.items()},
                used_models=sorted(
                    {k for t in tests for scenario in t["raw"].values() for k in scenario["models"]}
                ),
                answered_without_models=any(
                    not any(r["models"] for r in t["raw"].values()) for t in tests if t["focus"] != "guard"
                ),
            )
            totals["occurrences_executed"] += 1
            totals["direct_edges"] += len(g["direct_calls"])
            totals["root_instruction_positions"] += len(starts)
            totals["root_seen_in_all_three"] += len(set.intersection(*coverage.values()))
            gc.collect(0)
    sets = {}
    for category, focuses in [
        ("all_differences", ALL),
        ("application_data", DATA),
        ("speed", {"slot", "rate"}),
        ("function_output_with_data_gap", {"slot", "rate", "names"}),
        ("device_arguments", ENDPOINT),
        ("linkage_service", SUPPORT),
        ("allocation_contract", CONTRACT),
        ("other_than_data", ALL - DATA),
        ("real_reference", ALL - CONTRACT),
    ]:
        sets[category] = set().union(*(by_case.get(f, set()) for f in focuses))
    sets["other_only"] = sets["all_differences"] - sets["application_data"]
    sets["contract_only"] = sets["all_differences"] - sets["real_reference"]
    sets["additional_data"] = sets["application_data"] - {"0x549780"}
    sets["none_observed"] = set(entries) - sets["all_differences"]
    sets["no_models_in_probes"] = {
        h for h, occ in entries.items() if not any(v["evidence"]["used_models"] for v in occ.values())
    }
    sets["unresolved_or_modelled"] = sets["none_observed"] - sets["no_models_in_probes"]
    sets["unmodelled_no_difference"] = sets["none_observed"] & sets["no_models_in_probes"]
    sets["unexplained"] = {
        h
        for h, occ in entries.items()
        if any(
            t["disagree"] and not t.get("control_matches_original")
            for v in occ.values()
            for t in v["tests"]
        )
    }
    summaries = {
        u: {
            "total": len(spec[u]["procedures"]),
            "differences": sum(
                bool(entries[h][u]["evidence"]["differences"]) for h in spec[u]["procedures"]
            ),
            "data": sum(
                bool(set(entries[h][u]["evidence"]["differences"]) & DATA) for h in spec[u]["procedures"]
            ),
        }
        for u in spec
    }
    totals["unique_executed"] = sum(all(bool(v.get("tests")) for v in d.values()) for d in entries.values())
    return dict(
        counts=dict(totals),
        missing_edges=missing_edges,
        modules=summaries,
        categories={k: sorted(v) for k, v in sets.items()},
        by_probe={k: sorted(v) for k, v in by_case.items()},
        symbols=table,
    )
