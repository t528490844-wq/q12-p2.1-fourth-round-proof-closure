# -*- coding: utf-8 -*-
"""Run T4 independent oracle on all 8 T3 TORSO defect cases (isolated)."""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
import torso_oracle_t4 as O

out_dir = os.environ.get("T4_TASK_OUT")
cases_path = sys.argv[1]
cases = json.load(open(cases_path, encoding="utf-8"))
results = []
all_ok = True
for i, c in enumerate(cases):
    p = tuple(F(s) for s in c["p_exact"])
    d = F(c["delta_exact"])
    r = O.oracle_compare(6, p, d, max_splits=40000)
    exp_cmp = c.get("certified_ref_cmp")
    ok = (r["status"] == "OK" and r["cmp"] == exp_cmp)
    # Note: T3 ref and T4 oracle are independent; agreement with T3 certified cmp recorded as cross-oracle agreement.
    results.append({"case_index": i, "tau": c["tau"], "yoff": c["yoff"], "t3_ref_cmp": exp_cmp, "t3_proto_status": c.get("torso_near_status"), "t3_proto_cmp": c.get("torso_near_cmp"), "t4_oracle": r, "agrees_with_t3_ref": ok})
    if not ok:
        all_ok = False
with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump({"schema": "t4-torso-oracle-8cases/v1", "results": results, "agree_count": sum(1 for x in results if x["agrees_with_t3_ref"]), "total": len(results), "all_ok": all_ok}, f, ensure_ascii=False, indent=2)
print(json.dumps({"all_ok": all_ok, "agree": sum(1 for x in results if x["agrees_with_t3_ref"]), "total": len(results), "summary": [(x["case_index"], x["t4_oracle"]["status"], x["t4_oracle"]["cmp"], x["t4_oracle"]["duration_s"]) for x in results]}))
sys.exit(0 if all_ok else 1)
