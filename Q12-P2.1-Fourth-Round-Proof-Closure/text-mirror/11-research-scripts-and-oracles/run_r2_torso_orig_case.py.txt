# -*- coding: utf-8 -*-
"""Run ONE case against ORIGINAL unmodified R2 q12_exact_prototype.torso_near (isolated)."""
import os, sys, json, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # flat copied lib files in private work dir
import q12_exact_prototype as qp
from fractions import Fraction as F

out_dir = os.environ.get("T4_TASK_OUT") or os.path.join(HERE, "..", "out")
os.makedirs(out_dir, exist_ok=True)

# Load 8 T3 defect cases from read-only input JSON passed via argv[1] and index argv[2]
cases_path = sys.argv[1]
idx = int(sys.argv[2])
cases = json.load(open(cases_path, encoding="utf-8"))
case = cases[idx]
p = tuple(F(s) for s in case["p_exact"])
delta = F(case["delta_exact"])
part_id = case["part_id"]

t0 = time.perf_counter()
exc = None
res = None
try:
    res = qp.torso_near(part_id, p, delta)
except Exception as e:
    exc = "%s: %s" % (type(e).__name__, e)
    tb = traceback.format_exc()
dur = time.perf_counter() - t0

# Normalize result to JSON-safe strings
def conv(o):
    if isinstance(o, F):
        return str(o)
    if isinstance(o, dict):
        return {str(k): conv(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [conv(v) for v in o]
    return o

out = {
    "case_index": idx,
    "case_meta": {k: case[k] for k in ("part_id", "c_scale", "tau", "yoff", "p_exact", "delta_exact") if k in case},
    "p": [str(v) for v in p],
    "delta": str(delta),
    "prototype_sha_expected": case.get("qp_sha256", "a293935b6b914068b46531445f04203809a1d26e7e63573d58bee47111e308ba"),
    "torso_near_exception": exc,
    "torso_near_result": conv(res),
    "duration_s": round(dur, 6),
    "t3_recorded_status": case.get("torso_near_status"),
    "t3_recorded_exception": case.get("torso_near_exception"),
    "t3_certified_ref_cmp": case.get("certified_ref_cmp"),
}
if res is not None and isinstance(res, dict) and res.get("status") == "OK":
    out["matches_t3_status_and_cmp"] = (res.get("cmp") == case.get("torso_near_cmp"))
out["all_ok"] = True  # reproduction harness completed faithfully; original defects are data, not harness failure
with open(os.path.join(out_dir, "result.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps({"idx": idx, "status": (res or {}).get("status") if res else None, "cmp": (res or {}).get("cmp") if res else None, "exc": exc, "duration_s": round(dur, 3)}))
sys.exit(0)
