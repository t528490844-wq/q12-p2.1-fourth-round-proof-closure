# -*- coding: utf-8 -*-
"""T4 TORSO oracle exact tie and neighborhood self-test (isolated runner entry)."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
import torso_oracle_t4 as O

out_dir = os.environ.get("T4_TASK_OUT") or os.environ.get("T4_OUT_DIR")
if not out_dir:
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
os.makedirs(out_dir, exist_ok=True)

results = []

# A. Bottom planar cap tie: y=-3/10, Rb=17/200, point directly above inner ring point x0=Rb*193/200
Rb = F(17, 200)
x0 = Rb * F(193, 200)
d = F(1, 500)
for name, py in [
    ("bottom_tie_exact", F(-3, 10) + d),
    ("bottom_tie_plus_2pm60", F(-3, 10) + d + F(1, 2**60)),
    ("bottom_tie_minus_2pm60", F(-3, 10) + d - F(1, 2**60)),
]:
    r = O.oracle_compare(6, (x0, py, F(0)), d, max_splits=25000)
    results.append({"name": name, "expected_cmp": 0 if name == "bottom_tie_exact" else (1 if "plus" in name else -1), "result": r})

# B. Flat top shell y=1/2 restricted to |x|<=7/200 (T(x)=1/2 there). Choose q=(0, 1/2, D*R(1/2)) on outer rim with x=0:
# v3 wrongly used xt=Rt*193/200 (~0.189>0.035, not in T(x)=1/2 strip); keep v3 record as historical failed test-design run.
Rt = F(49, 250)
zt = O.D * Rt
for name, py in [
    ("top_tie_exact", F(1, 2) + d),
    ("top_tie_plus_2pm60", F(1, 2) + d + F(1, 2**60)),
    ("top_tie_minus_2pm60", F(1, 2) + d - F(1, 2**60)),
]:
    r = O.oracle_compare(6, (F(0), py, zt), d, max_splits=30000)
    results.append({"name": name, "expected_cmp": 0 if name == "top_tie_exact" else (1 if "plus" in name else -1), "result": r})

# C. Knot lateral point test (non-tie strong certificate tests: inside band and outside band)
# At knot y=1/50 R=7/50; q=(7/50,1/50,0) is on rho=1 (knot, exact rational R, R'=0 local min of R)
Rk = F(7, 50)
for name, dx in [("knot_outside_delta_plus", d + F(1, 10**7)), ("knot_outside_delta_minus", d - F(1, 10**7))]:
    r = O.oracle_compare(6, (Rk + dx, F(1, 50), F(0)), d, max_splits=25000)
    results.append({"name": name, "expected_cmp": 1 if "plus" in name else -1, "result": r})

checks = []
all_ok = True
for item in results:
    r = item["result"]
    exp = item["expected_cmp"]
    ok = (r["status"] == "OK" and r["cmp"] == exp)
    checks.append({"name": item["name"], "expected_cmp": exp, "actual_status": r["status"], "actual_cmp": r["cmp"], "ok": ok, "duration_s": r["duration_s"], "splits": r["splits"], "certificate": r["certificate"]})
    if not ok:
        all_ok = False

summary = {"schema": "t4-torso-oracle-tie-selftest/v1", "checks": checks, "raw_results": results, "all_ok": all_ok, "passed": sum(1 for c in checks if c["ok"]), "total": len(checks)}
with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps({"all_ok": all_ok, "passed": summary["passed"], "total": summary["total"], "checks": checks}, ensure_ascii=False))
sys.exit(0 if all_ok else 1)
