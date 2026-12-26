# -*- coding: utf-8 -*-
"""T4 automated consistency audit — recomputes all statistics from bottom-level data.

Verifies:
- manifest coverage and per-file SHA-256
- SHA256SUMS.txt lines
- text-mirror byte equality and coverage
- 144/216 obligation matrix: field completeness, counted_in_144 flags, five-level separation,
  recomputed five-level and status counts
- 14 gate audit: item count, status vocabulary, recomputed status counts, NOT PASS / no auth
- 18/18 proof dependency graph: unique part_ids 1..18
- T4 key result JSON SHA-256 index against delivered copies
- frozen baseline / Git HEAD constants in reports
Returns non-zero if any check fails.
"""
import hashlib
import json
import os
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

ROOT = os.path.dirname(os.path.abspath(__file__))
FROZEN_ZIP = "4f06165a4b8e01afc0288687c3a0cfc756671b465f7e5d2858dae1b2bd5f4a67"
FROZEN_VECTORS = "b796fa53e57dd581daee5e3d5b0e94f6e7c287d008497459645e5ba7afb79dbf"
GIT_HEAD = "e0171d8d45b189ed1034cab2a69570ecee786b44"
REQUIRED_FIELDS = [
    "certificate_id", "mathematical_proposition", "algorithm", "input_domain",
    "expected_implementation_behavior", "counterexamples_and_boundary_inputs",
    "research_validation_result", "formal_software_certificate_status",
    "formal_test_status", "evidence_files_and_sha256", "dependencies",
    "incomplete_reason", "required_subsequent_authorization",
]
SELF_EXCLUDED = {
    "19-manifest.json", "20-SHA256SUMS.txt",
}
MIRROR_EXCLUDED = SELF_EXCLUDED | {"21-TEXT-MIRROR-MAPPING.json"}
VOCAB = {"PASS", "NOT PASS", "NOT PROVEN", "NOT RUN", "BLOCKED"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def jload(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    checks = []
    errors = []

    def chk(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            errors.append({"check": name, "detail": detail})

    # 1. Manifest
    man = jload("19-manifest.json")
    mfiles = {e["path"]: e for e in man["files"]}
    chk("manifest_file_count_matches", len(mfiles) == man["file_count"],
        f"{len(mfiles)} vs {man['file_count']}")
    bad = []
    for rel, e in mfiles.items():
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p) or sha256(p) != e["sha256"] or os.path.getsize(p) != e["bytes"]:
            bad.append(rel)
    chk("manifest_all_sha256_ok", not bad, f"mismatches={bad[:10]}")

    # Actual tree vs manifest (excluding self-excluded and text-mirror)
    actual = set()
    for r, dirs, files in os.walk(ROOT):
        rel_r = os.path.relpath(r, ROOT).replace("\\", "/")
        for f in files:
            rel = (f if rel_r == "." else rel_r + "/" + f)
            if rel not in SELF_EXCLUDED:
                actual.add(rel)
    chk("manifest_covers_all_delivery_files", actual == set(mfiles),
        f"extra={sorted(actual - set(mfiles))[:10]} missing={sorted(set(mfiles) - actual)[:10]}")

    # 2. SHA256SUMS
    sums = {}
    with open(os.path.join(ROOT, "20-SHA256SUMS.txt"), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            h, name = line.split("  ", 1)
            sums[name] = h
    chk("sha256sums_count", len(sums) == len(mfiles) + 1, f"{len(sums)} vs {len(mfiles) + 1}")
    sum_bad = [k for k, v in sums.items()
               if (k == "19-manifest.json" and sha256(os.path.join(ROOT, k)) != v) or
                  (k != "19-manifest.json" and (k not in mfiles or mfiles[k]["sha256"] != v))]
    chk("sha256sums_all_match_manifest", not sum_bad, f"mismatches={sum_bad[:10]}")

    # 3. Text mirror
    tm = jload("21-TEXT-MIRROR-MAPPING.json")
    mirrors = tm["mappings"]
    source_actual = {p for p in actual if not p.startswith("text-mirror/")}
    expected_mirror_sources = source_actual - MIRROR_EXCLUDED
    chk("text_mirror_coverage", {m["source"] for m in mirrors} == expected_mirror_sources,
        f"mapped={len(mirrors)} expected={len(expected_mirror_sources)}")
    mir_bad = [m["source"] for m in mirrors
               if not os.path.isfile(os.path.join(ROOT, m["mirror"])) or
               open(os.path.join(ROOT, m["source"]), "rb").read() !=
               open(os.path.join(ROOT, m["mirror"]), "rb").read()]
    chk("text_mirror_byte_exact", not mir_bad, f"mismatches={mir_bad[:10]}")

    # 4. Matrix
    mat = jload("10-144-obligation-matrix.json")
    sub = mat["subset_144"]["entries"]
    ext = mat["full_216_mapping"]["entries"][144:]
    full = mat["full_216_mapping"]["entries"]
    chk("matrix_144_72_216", (len(sub), len(ext), len(full)) == (144, 72, 216),
        f"{(len(sub), len(ext), len(full))}")
    chk("matrix_counted_in_144_flags",
        all(e["counted_in_144"] is True for e in sub) and
        all(e["counted_in_144"] is False for e in ext))
    missing = [e.get("certificate_id", "?") for e in full
               if any(k not in e for k in REQUIRED_FIELDS)]
    chk("matrix_15_required_fields_all_cells", not missing, f"missing={missing[:10]}")
    chk("matrix_no_level_promotion",
        all(e["five_level_separation"]["L4_production_software_certificate_complete"] is False and
            e["five_level_separation"]["L5_formal_test_passed"] is False and
            e["formal_software_certificate_status"] == "NOT-PROVEN" and
            e["formal_test_status"] == "NOT-RUN" and
            e["t4_review"]["no_promotion_of_L2_L3_L4_L5"] is True for e in full))

    def recount(entries):
        return {
            "total": len(entries),
            "five_level_counts": {
                k: sum(1 for e in entries if e["five_level_separation"][k] is True)
                for k in ["L1_research_evidence_exists",
                          "L2_research_validation_passed_research_scope",
                          "L3_software_certificate_preparation_complete",
                          "L4_production_software_certificate_complete",
                          "L5_formal_test_passed"]},
            "formal_software_certificate_status_counts": {
                s: sum(1 for e in entries if e["formal_software_certificate_status"] == s)
                for s in sorted({e["formal_software_certificate_status"] for e in entries})},
            "formal_test_status_counts": {
                s: sum(1 for e in entries if e["formal_test_status"] == s)
                for s in sorted({e["formal_test_status"] for e in entries})},
        }
    for key, entries in [("subset_144", sub), ("extra_72", ext), ("full_216", full)]:
        rec = recount(entries)
        stored = mat["recomputed_from_entries"][key]
        chk(f"matrix_recomputed_{key}",
            all(rec[k] == stored[k] for k in rec),
            f"recomputed={rec['five_level_counts']} stored={stored['five_level_counts']}")

    # 5. Gates
    gate = jload("15-gate-audit.json")
    items = gate["items"]
    gcounts = {s: sum(1 for i in items if i["status"] == s) for s in VOCAB if any(i["status"] == s for i in items)}
    chk("gate_item_count_14", len(items) == 14)
    chk("gate_status_vocabulary", all(i["status"] in VOCAB for i in items))
    chk("gate_counts_recomputed", gcounts == gate["status_counts_from_items"],
        f"{gcounts} vs {gate['status_counts_from_items']}")
    chk("gate_not_pass_no_auth", gate["status"] == "NOT PASS" and
        gate["recommend_pass"] is False and gate["g2_implementation_authorization"] is False)

    # 6. DAG
    dag = jload("03-proof-dependency-graph.json")
    chk("dag_18_unique_parts",
        dag["part_count"] == 18 and sorted(e["part_id"] for e in dag["entries"]) == list(range(1, 19)))
    chk("dag_chain_fields", all(all(k in e for k in
        ["part_id", "definition", "lemmas", "main_theorem", "algorithm", "evidence",
         "independent_recheck_result"]) for e in dag["entries"]))

    # 7. T4 result index vs delivered result copies
    idx = mat["t4_evidence_sha256_index"]
    idx_bad = []
    for task, rec in idx.items():
        p = os.path.join(ROOT, "12-execution-logs", task, "out-result.json")
        if not os.path.isfile(p) or sha256(p) != rec["result_json_sha256"]:
            idx_bad.append(task)
    chk("t4_result_sha_index_matches_delivered", not idx_bad, f"mismatches={idx_bad}")

    # 8. Frozen baseline constants in reports
    rep = open(os.path.join(ROOT, "01-TOTAL-ENGINEERING-REPORT.md"), encoding="utf-8").read()
    chk("frozen_baseline_and_head_constants",
        all(s in rep for s in [FROZEN_ZIP, FROZEN_VECTORS, GIT_HEAD]))

    out = {
        "schema": "q12-t4-automated-consistency-audit/v1",
        "task": "Q12-P2.1-FOURTH-ROUND-PROOF-CLOSURE-AND-G2-READINESS-05",
        "check_count": len(checks),
        "pass_count": sum(1 for c in checks if c["ok"]),
        "fail_count": len(errors),
        "errors": errors,
        "checks": checks,
        "recomputed_statistics": {
            "delivery_file_count": len(mfiles),
            "text_mirror_count": len(mirrors),
            "matrix_144_72_216": [len(sub), len(ext), len(full)],
            "matrix_full_five_level": recount(full)["five_level_counts"],
            "gate_status_counts": gcounts,
            "gate_status": gate["status"],
            "dag_part_count": dag["part_count"],
        },
        "all_ok": not errors,
    }
    with open(os.path.join(ROOT, "14-automated-consistency-audit.json"), "w",
              encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": out["all_ok"], "pass": out["pass_count"],
                      "fail": out["fail_count"], "errors": errors[:5]}))
    return 0 if out["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
