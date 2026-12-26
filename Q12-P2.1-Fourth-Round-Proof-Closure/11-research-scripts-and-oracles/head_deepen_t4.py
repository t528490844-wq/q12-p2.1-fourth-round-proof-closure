# -*- coding: utf-8 -*-
"""HEAD deepening: exact leading constants, Yun squarefree multiplicities, lambda recovery,
special/spurious root gcd classification, interval-certified C(λ,v)=0 & surface residual.

Zero R2/T3 imports. Uses t4_poly + mpoly + build_piece from head_symbolic_recompute (our T4 code).
"""
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as F

sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t4_poly as P
import mpoly as M
import head_symbolic_recompute as H

OUT = os.environ.get("T4_TASK_OUT") or os.path.join(HERE, "..", "out")


class Iv:
    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = self.lo if hi is None else F(hi)

    def __add__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        return Iv(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return Iv(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        vs = [self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi]
        return Iv(min(vs), max(vs))

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Iv) else Iv(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("interval division across zero")
        return self * Iv(F(1, 1) / o.hi, F(1, 1) / o.lo)

    def sq(self):
        if self.lo <= 0 <= self.hi:
            return Iv(F(0), max(self.lo * self.lo, self.hi * self.hi))
        a, b = self.lo * self.lo, self.hi * self.hi
        return Iv(min(a, b), max(a, b))

    def contains_zero(self):
        return self.lo <= 0 <= self.hi

    def width(self):
        return self.hi - self.lo


def poly_iv_eval(coeffs, xiv):
    acc = Iv(F(0))
    for c in reversed(coeffs):
        acc = acc * xiv + Iv(c)
    return acc


def univar_from_mpoly(mp, pu, pv, py):
    n = max((k[0] for k in mp), default=0)
    out = []
    for i in range(n + 1):
        s = F(0)
        for k, v in mp.items():
            if k[0] == i:
                s += v * (pu ** k[1]) * (pv ** k[2]) * (py ** k[3])
        out.append(s)
    return P.trim(out)


def yun_layers(fm):
    a = P.monic(fm)
    g = P.pgcd(a, P.deriv(a))
    w = P.div_exact(a, g)
    layers = []
    i = 1
    while P.deg(w) >= 1 and i < 300:
        y = P.pgcd(w, g)
        z = P.div_exact(w, y)
        if P.deg(z) >= 1:
            layers.append((z, i))
        w = y
        g = P.div_exact(g, y) if P.deg(g) >= 1 else [F(1)]
        i += 1
    # exact product identity check against monic(f)
    prod = [F(1)]
    for z, m in layers:
        prod = P.mul(prod, P.pow_(z, m))
    assert prod == P.monic(fm), "Yun product identity failed"
    # pairwise coprime check
    for a1 in range(len(layers)):
        for b1 in range(a1 + 1, len(layers)):
            assert P.deg(P.pgcd(layers[a1][0], layers[b1][0])) == 0, "Yun layers not pairwise coprime"
    return layers


def specialize_c_l(Cm, l0m, l1m, pu, pv, py):
    Cspec = [univar_from_mpoly(Cm[k], pu, pv, py) for k in range(5)]
    l0s = univar_from_mpoly(l0m, pu, pv, py)
    l1s = univar_from_mpoly(l1m, pu, pv, py)
    return Cspec, l0s, l1s


def eval_C_iv(Cspec, lam_iv, v_iv):
    acc = Iv(F(0))
    for k in reversed(range(5)):
        acc = acc * lam_iv + poly_iv_eval(Cspec[k], v_iv)
    return acc


def poly_eval_at_exact(p, x):
    return P.eval_at(p, x)


def main():
    t0 = time.time()
    result = {"schema": "t4-head-deepen/v1", "pieces": {}, "all_ok": True}

    # dump symbolic R coefficients
    sym_dump = {"variables_order": ["v", "pu", "pv", "py"], "pieces": {}}
    built = {}
    for piece in ("I", "II"):
        J_u, G, dG, c, (l0, l1), R, (rx2, rz2) = H.build_piece(piece)
        built[piece] = (J_u, G, dG, c, l0, l1, R, rx2, rz2)
        coeffs_out = []
        for k, val in sorted(R.items()):
            coeffs_out.append({"exp_v_pu_pv_py": list(k), "coeff": str(val)})
        sym_dump["pieces"][piece] = {
            "degree_v": M.max_deg_var(R, 0),
            "monomials": coeffs_out,
            "G_coeffs_v": [str(x) for x in H.G_poly_v(G)] if hasattr(H, "G_poly_v") else None,
        }
        # leading coefficient constants
        lcs = {}
        for kv in sorted(set(k[0] for k in R), reverse=True)[:8]:
            terms = {k[1:]: v for k, v in R.items() if k[0] == kv and v != 0}
            lcs[str(kv)] = {"terms": len(terms), "entries": [[list(kk), str(vv)] for kk, vv in sorted(terms.items())] if len(terms) <= 4 else "many"}
        result["pieces"][piece] = {"top_leading_coefficients": lcs}
    G_paths = {}
    for piece in ("I", "II"):
        G = built[piece][1]
        dg = built[piece][2]
        gv = [G.get((i, 0, 0, 0), F(0)) for i in range(M.max_deg_var(G, 0) + 1)]
        G_paths[piece] = P.trim(gv)
        sym_dump["pieces"][piece]["G_coeffs_v"] = [str(x) for x in G_paths[piece]]
        sym_dump["pieces"][piece]["dG_coeffs_v"] = [str(x) for x in P.trim([dg.get((i, 0, 0, 0), F(0)) for i in range(M.max_deg_var(dg, 0) + 1)])]

    os.makedirs(OUT, exist_ok=True)
    sp = os.path.join(OUT, "head_symbolic_R_coeffs.json")
    with open(sp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(sym_dump, f, ensure_ascii=False, indent=2)
    result["symbolic_R_dump_file"] = "head_symbolic_R_coeffs.json"
    result["symbolic_R_dump_sha256"] = hashlib.sha256(open(sp, "rb").read()).hexdigest()

    param_sets = [
        ("generic_1", F(1, 10), F(7, 100), F(3, 50)),
        ("axis_pu_pv_zero", F(0), F(0), F(3, 50)),
        ("axis_py_at_center", F(0), F(0), F(0)),
        ("sym_px_zero_pu0", F(0), F(7, 100), F(3, 50)),
    ]
    vdoms = {"I": (F(-1), F(1, 4)), "II": (F(1, 4), F(1))}
    rx2, rz2 = F(49, 400) ** 2, F(31, 250) ** 2

    for piece in ("I", "II"):
        Gv = G_paths[piece]
        # dG univariate
        J_u, G, dG, c, l0, l1, R, _, _ = built[piece]
        dGv = P.trim([dG.get((i, 0, 0, 0), F(0)) for i in range(M.max_deg_var(dG, 0) + 1)])
        vdom = vdoms[piece]
        p_out = result["pieces"][piece]
        p_out["G_coeffs_v_asc"] = [str(x) for x in Gv]
        p_out["special_param_analyses"] = []
        for label, pu, pv, py in param_sets:
            Rv = H.eval_R_at_params(R, pu, pv, py)
            Cspec, l0s, l1s = specialize_c_l(c, l0, l1, pu, pv, py)
            # special univariate polynomials in v
            # lambda = -l0/l1; lambda + rx2 = 0 iff l0 - rx2*l1 == 0 (check sign: l0 + lam*l1 = 0 -> lam = -l0/l1 -> lam + rx2 = (rx2*l1 - l0)/l1 = 0 iff rx2*l1 - l0 = 0)
            s_l0_minus_rx = P.sub(P.scale(l1s, rx2), l0s)
            s_l0_minus_rz = P.sub(P.scale(l1s, rz2), l0s)
            specials = [("l1_dG_zero", l1s), ("G_lcC_zero", Gv), ("lambda_pole_x", s_l0_minus_rx), ("lambda_pole_z", s_l0_minus_rz)]
            layers = yun_layers(Rv)
            sturm_total_piece = P.sturm_roots_open(Rv, vdom[0], vdom[1])
            layer_root_sum_piece = 0
            cand_details = []
            for li, (z, mult) in enumerate(layers):
                # roots of this layer in open piece
                cnt_l = P.sturm_roots_open(z, vdom[0], vdom[1])
                layer_root_sum_piece += cnt_l
                iso_l = P.isolate_distinct_roots(z, (vdom[0], vdom[1]))
                for it in iso_l:
                    if it["type"] == "point":
                        v0 = it["value"]
                        l1v = P.eval_at(l1s, v0)
                        if l1v == 0:
                            cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "point_rational_root_special_l1_zero", "v": str(v0)})
                            continue
                        lam = -P.eval_at(l0s, v0) / l1v
                        Cval = P.eval_at(poly_eval_shifted_C(Cspec, v0), lam) if False else sum(P.eval_at(Cspec[k], v0) * (lam ** k) for k in range(5))
                        # surface residual exact: qx^2/rx2 + qz^2/rz2 - G(v) with qx = pu*rx2/(lam+rx2), qz = pv*rz2/(lam+rz2)
                        if lam in (-rx2, -rz2):
                            cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "point_root_lambda_at_pole_spurious", "v": str(v0), "lambda": str(lam)})
                            continue
                        qx = pu * rx2 / (lam + rx2)
                        qz = pv * rz2 / (lam + rz2)
                        gres = qx * qx / rx2 + qz * qz / rz2 - P.eval_at(Gv, v0)
                        cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "point_exact_verified", "v": str(v0), "lambda": str(lam),
                                             "C_value_exact": str(Cval), "surface_residual_exact": str(gres), "on_surface_exact": (gres == 0 and Cval == 0)})
                    else:
                        l, u = F(it["lo"]), F(it["hi"])
                        assert P.sturm_roots_open(z, l, u) == 1
                        sp_hits = []
                        for sname, spoly in specials:
                            if P.deg(spoly) < 1:
                                continue
                            gs = P.pgcd(z, spoly)
                            if P.deg(gs) >= 1 and P.sturm_roots_open(gs, l, u) >= 1:
                                sp_hits.append(sname)
                        if sp_hits:
                            cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "interval_root_special_branch", "lo": str(l), "hi": str(u), "special_flags": sp_hits})
                            continue
                        # regular root: narrow and recover lambda interval; bisect on any wide-interval division issue
                        lo, hi = l, u
                        d2_iv = None
                        residual_ok = False
                        C_contains_zero = False
                        widths = None
                        hit_exact_point = False
                        for step in range(220):
                            v_iv = Iv(lo, hi)
                            l0_iv = poly_iv_eval(l0s, v_iv)
                            l1_iv = poly_iv_eval(l1s, v_iv)
                            ok_div = True
                            try:
                                lam_iv = (Iv(F(0)) - l0_iv) / l1_iv
                            except ZeroDivisionError:
                                ok_div = False
                            if ok_div:
                                denx = lam_iv + Iv(rx2)
                                denz = lam_iv + Iv(rz2)
                                if not denx.contains_zero() and not denz.contains_zero():
                                    qx_iv = Iv(pu * rx2) / denx
                                    qz_iv = Iv(pv * rz2) / denz
                                    gres_iv = qx_iv.sq() / Iv(rx2) + qz_iv.sq() / Iv(rz2) - poly_iv_eval(Gv, v_iv)
                                    C_iv = eval_C_iv(Cspec, lam_iv, v_iv)
                                    C_contains_zero = C_iv.contains_zero()
                                    residual_ok = gres_iv.contains_zero()
                                    d2_iv = (qx_iv - Iv(pu)).sq() + (qz_iv - Iv(pv)).sq() + (Iv(H.RY) * v_iv - Iv(py)).sq()
                                    widths = {"C_width": str(C_iv.width()), "gres_width": str(gres_iv.width()), "d2_width": str(d2_iv.width()), "v_width": str(v_iv.width())}
                                    if C_contains_zero and residual_ok and C_iv.width() < F(1, 10**12) and gres_iv.width() < F(1, 10**14):
                                        break
                            m = (lo + hi) / 2
                            if P.eval_at(z, m) == 0:
                                lo = hi = m
                                hit_exact_point = True
                                break
                            cl = P.sturm_roots_open(z, lo, m)
                            if cl == 1:
                                hi = m
                            else:
                                lo = m
                        if hit_exact_point:
                            v0 = lo
                            l1v = P.eval_at(l1s, v0)
                            if l1v != 0:
                                lam = -P.eval_at(l0s, v0) / l1v
                                if lam not in (-rx2, -rz2):
                                    qx = pu * rx2 / (lam + rx2)
                                    qz = pv * rz2 / (lam + rz2)
                                    gres = qx * qx / rx2 + qz * qz / rz2 - P.eval_at(Gv, v0)
                                    cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "midpoint_exact_rational_root_verified", "v": str(v0),
                                                         "lambda": str(lam), "surface_residual_exact": str(gres), "on_surface_exact": (gres == 0)})
                                    continue
                            cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "point_special_after_refine", "v": str(v0)})
                        else:
                            cand_details.append({"layer_idx": li, "multiplicity": mult, "type": "interval_root_lambda_recovered",
                                                 "lo": str(lo), "hi": str(hi), "special_flags": [],
                                                 "C_interval_contains_zero": C_contains_zero,
                                                 "surface_residual_interval_contains_zero": residual_ok,
                                                 "intervals_widths": widths,
                                                 "d2_interval_lo_float": float(d2_iv.lo) if d2_iv else None,
                                                 "d2_interval_hi_float": float(d2_iv.hi) if d2_iv else None})
            p_out["special_param_analyses"].append({
                "label": label, "pu": str(pu), "pv": str(pv), "py_off": str(py),
                "deg_R_exact": P.deg(Rv), "deg_R_squarefree_part": sum(P.deg(z) for z, _ in layers),
                "yun_layers": [{"poly_coeffs_asc": [str(x) for x in z], "multiplicity": mult, "degree": P.deg(z)} for z, mult in layers],
                "distinct_real_roots_in_open_piece_sturm_non_sf": sturm_total_piece,
                "distinct_real_roots_sum_over_yun_layers": layer_root_sum_piece,
                "cross_check_counts_match": (sturm_total_piece == layer_root_sum_piece),
                "candidates": cand_details,
            })
            ok_case = (sturm_total_piece == layer_root_sum_piece)
            for cd in cand_details:
                if cd["type"] in ("point_exact_verified", "midpoint_exact_rational_root_verified") and not cd.get("on_surface_exact", False):
                    ok_case = False
                if cd["type"] == "interval_root_lambda_recovered" and not (cd["C_interval_contains_zero"] and cd["surface_residual_interval_contains_zero"]):
                    ok_case = False
            if not ok_case:
                result["all_ok"] = False

    result["duration_s"] = round(time.time() - t0, 3)
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": result["all_ok"], "duration_s": result["duration_s"]}))
    return 0 if result["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
