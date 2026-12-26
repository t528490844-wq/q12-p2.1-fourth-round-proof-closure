# -*- coding: utf-8 -*-
"""T4 TORSO cross-check: independent exact oracle vs root-cause-fixed prototype.

Both implementations are pure Fraction, zero R2/T3 imports, and use DIFFERENT
parameterizations (oracle: rational Weierstrass angular charts; fixed prototype:
cartesian (y,z) sqrt branches + square-grid cap cover). Agreement on exact cmp
for all defect cases and exact tie/neighbourhood cases is recorded as independent
cross-verification, not as a shared-code artifact.
"""
import os
import sys
import json
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
import torso_oracle_t4 as O
import torso_fixed_prototype_t4 as X
import torso_knot_tie_exact as K

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

OUT = os.environ.get("T4_TASK_OUT")
cases_path = sys.argv[1]
cases = json.load(open(cases_path, encoding="utf-8"))

# Exact tie + near-tie cases (certified by exact geometry, no oracle agreement assumed).
Rbot = F(17, 200)
Rtop = F(49, 250)
eps = F(1, 500)
TIE_CASES = [
    ("bot_tie_exact", 6, (Rbot * F(193, 200), F(-3, 10) + eps, F(0)), eps, 0),
    ("bot_tie_minus", 6, (Rbot * F(193, 200), F(-3, 10) + eps - F(1, 10**12), F(0)), eps, -1),
    ("bot_tie_plus", 6, (Rbot * F(193, 200), F(-3, 10) + eps + F(1, 10**12), F(0)), eps, 1),
    ("top_tie_exact", 6, (F(0), F(1, 2) + eps, O.D * Rtop), eps, 0),
    ("top_tie_minus", 6, (F(0), F(1, 2) + eps - F(1, 10**12), O.D * Rtop), eps, -1),
    ("top_tie_plus", 6, (F(0), F(1, 2) + eps + F(1, 10**12), O.D * Rtop), eps, 1),
    ("inner_bot_tie_exact", 7, (F(0), F(-285, 1000) + eps, F(0)), eps, 0),
]

t0 = time.time()
results = []
all_ok = True
for i, c in enumerate(cases):
    p = tuple(F(s) for s in c["p_exact"])
    d = F(c["delta_exact"])
    exp = c.get("certified_ref_cmp")
    a = O.oracle_compare(6, p, d, max_splits=40000)
    b = X.torso_fixed_near(6, p, d, max_splits=40000)
    ok = (a["status"] == "OK" and b["status"] == "OK" and a["cmp"] == b["cmp"] == exp)
    results.append({"kind": "defect_case", "case_index": i, "expected_cmp": exp,
                    "oracle_status": a["status"], "oracle_cmp": a["cmp"],
                    "fixed_status": b["status"], "fixed_cmp": b["cmp"],
                    "oracle_duration_s": a["duration_s"], "fixed_duration_s": b["duration_s"],
                    "agrees": ok})
    if not ok:
        all_ok = False

for name, pid, p, d, exp in TIE_CASES:
    a = O.oracle_compare(pid, p, d, max_splits=40000)
    b = X.torso_fixed_near(pid, p, d, max_splits=40000)
    ok = (a["status"] == "OK" and b["status"] == "OK" and a["cmp"] == b["cmp"] == exp)
    results.append({"kind": "tie_case", "name": name, "part_id": pid, "expected_cmp": exp,
                    "oracle_status": a["status"], "oracle_cmp": a["cmp"], "oracle_lb_d2": a["lb_d2"],
                    "oracle_ub_d2": a["ub_d2"], "fixed_status": b["status"], "fixed_cmp": b["cmp"],
                    "fixed_lb_d2": b["lb_d2"], "fixed_ub_d2": b["ub_d2"],
                    "oracle_duration_s": a["duration_s"], "fixed_duration_s": b["duration_s"],
                    "agrees": ok,
                    "oracle_full": a, "fixed_full": b})
    if not ok:
        all_ok = False

knot_checks = K.verify_only()
knot_case = {"part_id": 6, "p": [str(F(7, 50) + eps), str(F(1, 50)), "0"],
             "delta": str(eps), "expected_cmp": 0,
             "bb_interval_status": "UNRESOLVED_BUDGET (observed in T4_torso_crosscheck_v3 for both independent B&B implementations; lb<delta^2, ub=delta^2)",
             "exact_lemma_cmp": 0, "exact_lemma_certificate": "closed_form_rational_inequalities_L1_L7",
             "exact_lemma_checks": knot_checks,
             "exact_lemma_all_ok": (knot_checks["L4_equals_delta2"] and knot_checks["L4_lt_1"] and
                                    knot_checks["L6_x_gap_gt_delta"] and knot_checks["L5_h0_sq_gt_delta2"])}
if not knot_case["exact_lemma_all_ok"]:
    all_ok = False

out = {"schema": "t4-torso-crosscheck/v4",
       "oracle_module": "torso_oracle_t4.py",
       "fixed_prototype_module": "torso_fixed_prototype_t4.py",
       "knot_tie_exact_lemma_module": "torso_knot_tie_exact.py",
       "results": results,
       "knot_tie_exact": knot_case,
       "agree_count": sum(1 for r in results if r["agrees"]),
       "total": len(results),
       "duration_s": round(time.time() - t0, 3),
       "all_ok": all_ok}
with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps({"all_ok": all_ok, "agree": out["agree_count"], "total": len(results),
                  "duration_s": out["duration_s"],
                  "summary": [(r.get("case_index", r.get("name")), r["oracle_status"], r["oracle_cmp"],
                               r["fixed_status"], r["fixed_cmp"], r["agrees"]) for r in results]}))
sys.exit(0 if all_ok else 1)
