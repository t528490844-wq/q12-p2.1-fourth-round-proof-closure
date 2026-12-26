# -*- coding: utf-8 -*-
"""T4 private-sandbox TORSO prototype reproduction runner (read-only wrt snapshot; writes only --out)."""
import sys, os, json, time, hashlib, shutil, traceback, argparse
from fractions import Fraction as F
sys.dont_write_bytecode = True

ap = argparse.ArgumentParser()
ap.add_argument("--mode", required=True, choices=["phantom_witness", "denom_crash", "symmetry_unresolved"])
ap.add_argument("--work", required=True)
ap.add_argument("--out", required=True)
args = ap.parse_args()

S = r"C:/Users/SHAONVDEMENG/WorkBuddy AI/2026-12-04-17-51-03/.t4_isolated_work/readonly_snapshot"
W = os.path.abspath(args.work)
os.makedirs(W, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

# Build private R2 copy so q12_exact_prototype HERE/vendor resolves to vendor_p2
proto_dir = os.path.join(W, "proto")
vend_dir = os.path.join(proto_dir, "vendor")
os.makedirs(vend_dir, exist_ok=True)
shutil.copy2(os.path.join(S, "r2_prototypes", "q12_exact_prototype.py"), os.path.join(proto_dir, "q12_exact_prototype.py"))
for fn in os.listdir(os.path.join(S, "r2_prototypes", "vendor_p2")):
    if fn.endswith(".py"):
        shutil.copy2(os.path.join(S, "r2_prototypes", "vendor_p2", fn), os.path.join(vend_dir, fn))
ref_dst = os.path.join(W, "independent_torso_ref.py")
shutil.copy2(os.path.join(S, "t3_full_tree", "TORSO-proof-closure", "scripts", "independent_torso_ref.py"), ref_dst)

sys.path.insert(0, proto_dir)
sys.path.insert(0, W)
import q12_exact_prototype as qp
import independent_torso_ref as ref

res = {
    "runner_mode": args.mode,
    "pid": os.getpid(),
    "python_version": sys.version,
    "python_executable": sys.executable,
    "input_sha256": {
        "q12_exact_prototype.py": sha(os.path.join(proto_dir, "q12_exact_prototype.py")),
        "vendor/torso_exact.py": sha(os.path.join(vend_dir, "torso_exact.py")),
        "independent_torso_ref.py": sha(ref_dst),
    },
}
for k in ["q12_exact_prototype.py", "vendor/torso_exact.py"]:
    pass

t_start = time.time()
exit_code = 0
try:
    if args.mode == "phantom_witness":
        tau = F(1, 4); Rc = F(28, 125)
        xq = Rc * (1 - tau * tau) / (1 + tau * tau)
        zq = F(31, 50) * Rc * (2 * tau) / (1 + tau * tau)
        pF = tuple(F.from_float(float(v)) for v in (xq, F(9, 50) + F(1, 200), zq))
        dF = F.from_float(0.02)
    elif args.mode == "denom_crash":
        # exact parameters from witnesses-v2 run 3: tau=1/4, yoff=0
        pF = (F(1780246440937043, 9007199254740992), F(3242591731706757, 18014398509481984), F(4709345251758791, 72057594037927936))
        dF = F(3458764513820541, 288230376151711744)
    else:
        # exact T3 run 0 point: tau=0, pz=0 symmetry plane (non-axis px != 0)
        wj = json.load(open(os.path.join(S, "t3_full_tree", "TORSO-proof-closure", "data", "torso-prototype-defect-witnesses-v2.json"), encoding="utf-8"))
        r0 = wj["full_torso_near_runs"][0]
        pF = tuple(F(v) for v in r0["p_exact"])
        dF = F(r0["delta_exact"])

    res["p_exact_dyadic"] = [str(v) for v in pF]
    res["p_float"] = [float(v) for v in pF]
    res["delta_exact_dyadic"] = str(dF)

    if args.mode == "phantom_witness":
        t0 = time.time()
        rb = ref.certified_distance_bounds(6, pF, dF, depth_budget=60000, init_y_boxes=44)
        res["independent_ref"] = {"duration_s": round(time.time() - t0, 4), "lb_d2": str(rb["lb_d2"]), "ub_d2": str(rb["ub_d2"]) if rb.get("ub_d2") is not None else None, "lb_sqrt_float": float(rb["lb_d2"]) ** 0.5, "lb_gt_delta2": rb["lb_d2"] > dF * dF, "boxes_processed": rb["boxes_processed"]}

        orig_ecmp = qp._ellipse_circle_cmp
        seam_log = []
        def spy(px, pz, R, D_, c_, dy2, delta2_, *a, **kw):
            cmps = orig_ecmp(px, pz, R, D_, c_, dy2, delta2_, *a, **kw)
            seam_log.append({"R": str(R), "min_cmp": min(cmps) if cmps else None})
            return cmps
        qp._ellipse_circle_cmp = spy
        t1 = time.time()
        out = qp.torso_near(6, pF, dF)
        res["torso_near_duration_s"] = round(time.time() - t1, 4)
        qp._ellipse_circle_cmp = orig_ecmp
        res["seam_calls_count"] = len(seam_log)
        res["phantom_R_28_125_cmp_le_0_votes"] = [s for s in seam_log if s["R"] == "28/125" and s["min_cmp"] is not None and s["min_cmp"] <= 0]
        res["true_circle_R_17_100_min_cmp"] = min(orig_ecmp(pF[0], pF[2], F(17, 100), F(31, 50), F(1), (pF[1] - F(9, 50)) ** 2, dF * dF))
        res["torso_near_out"] = {"status": out.get("status"), "near": out.get("near"), "cmp": out.get("cmp"), "candidate_cmps": out.get("detail", {}).get("candidate_cmps")}
        confirmed = (res["independent_ref"]["lb_gt_delta2"] and out.get("status") == "OK" and out.get("near") is True and out.get("cmp") == -1)
        res["counterexample_reproduced_t4"] = confirmed
        if not confirmed:
            exit_code = 3
    elif args.mode == "denom_crash":
        t1 = time.time()
        try:
            out = qp.torso_near(6, pF, dF)
            res["unexpected_return"] = {"status": out.get("status"), "near": out.get("near"), "cmp": out.get("cmp")}
            exit_code = 4
        except Exception as e:
            res["uncaught_exception_type"] = type(e).__name__
            res["uncaught_exception_str"] = str(e)
            res["uncaught_exception_repr"] = repr(e)
            res["traceback_tail"] = traceback.format_exc()[-1800:]
        res["torso_near_duration_s"] = round(time.time() - t1, 4)
        # expected reproduction of T3's uncaught AssertionError is success of the T4 witness script
    else:
        t1 = time.time()
        out = qp.torso_near(6, pF, dF)
        res["torso_near_duration_s"] = round(time.time() - t1, 4)
        res["torso_near_out"] = {"status": out.get("status"), "near": out.get("near"), "cmp": out.get("cmp")}
        res["fail_closed_symmetry_observed"] = (out.get("near") is None and out.get("cmp") is None and out.get("status") != "OK")
except Exception as e:
    res["runner_fatal_exception"] = traceback.format_exc()[-2000:]
    exit_code = 9
res["total_duration_s"] = round(time.time() - t_start, 4)
res["exit_code"] = exit_code
os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
with open(args.out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps({k: res.get(k) for k in ("runner_mode", "exit_code", "total_duration_s", "torso_near_duration_s", "counterexample_reproduced_t4", "uncaught_exception_str", "fail_closed_symmetry_observed")}, ensure_ascii=False))
sys.exit(exit_code)
