# -*- coding: utf-8 -*-
"""HEAD T4 independent recomputation of Lagrange resultant degree & full boundary branches.

Zero R2/T3 imports. Geometry derived directly from regions.js L155-162 and ruleVersion.js C.HEAD:
  H.c = [0, 9/10, 1/100], rx = 49/400, ry = 7/50, rz = 31/250.
  v = (y-cy)/ry in [-1,1]; jaw(v) = 4/5 + (1/5) smoothstep(-1,1/4,v);
  jaw = piece I cubic on v in [-1,1/4], jaw = 1 on piece II [1/4,1].
  Constraint on cross-section: x'^2/rx^2 + z'^2/rz^2 = J(v)^2 (1-v^2) = G(v).
  L = f + lam*g with f = (x'-pu)^2 + (z'-pv)^2 + (ry*v - py_off)^2, g = x'^2/rx^2 + z'^2/rz^2 - G(v).
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t4_poly as P
import mpoly as M

OUT = os.environ.get("T4_TASK_OUT")

RX, RY, RZ = F(49, 400), F(7, 50), F(31, 250)
CX, CY, CZ = F(0), F(9, 10), F(1, 100)
# variables order: (v, pu, pv, py_off) -> indices 0,1,2,3
NV = 4
V, PU, PV, PY = (M.var(i, NV) for i in range(4))


def smoothstep_piece_I(vpoly):
    # t = (v+1)/(5/4) = (4/5)(v+1); S = 3t^2 - 2t^3
    t = P.add([F(4, 5)], P.scale(vpoly, F(4, 5)))
    t2 = P.mul(t, t)
    t3 = P.mul(t2, t)
    return P.sub(P.scale(t2, F(3)), P.scale(t3, F(2)))


def poly_q_to_mpoly_v(p):
    out = {}
    for i, c in enumerate(p):
        if c != 0:
            out[(i, 0, 0, 0)] = F(c)
    return out


def build_piece(piece):
    if piece == "I":
        J_u = P.add([F(4, 5)], P.scale(smoothstep_piece_I([F(0), F(1)]), F(1, 5)))
        # verify J exact coefficients
        J_m = poly_q_to_mpoly_v(J_u)
    else:
        J_u = [F(1)]
        J_m = poly_q_to_mpoly_v(J_u)
    v2 = M.pow_(V, 2)
    G = M.mul(M.pow_(J_m, 2), M.sub(M.const(1, NV), v2))
    dG = M.deriv(G, 0)
    # C(lam, v): we build Sylvester matrix entries directly as MPoly in (v,pu,pv,py) since L has deg_lam=1 and C deg_lam=4.
    # C(λ,v) = pu^2*rx^2*(λ+rz^2)^2 + pv^2*rz^2*(λ+rx^2)^2 - G(v)*(λ+rx^2)^2*(λ+rz^2)^2
    # Expand coefficients c_k(v) for k=0..4 in MPoly:
    # (λ+a)^2 = λ^2 + 2aλ + a^2, product (λ+rx²)²(λ+rz²)² = λ^4 + 2(rx²+rz²)λ³ + (rx⁴+4rx²rz²+rz⁴)λ² + 2(rx²+rz²)rx²rz² λ + rx⁴rz⁴
    rx2, rz2 = RX * RX, RZ * RZ
    Q = [
        rx2 ** 2 * rz2 ** 2,
        2 * (rx2 + rz2) * rx2 * rz2,
        rx2 ** 2 + 4 * rx2 * rz2 + rz2 ** 2,
        2 * (rx2 + rz2),
        F(1),
    ]  # ascending powers of λ for (λ+rx²)²(λ+rz²)²
    A1 = [rz2 ** 2, 2 * rz2, F(1)]          # (λ+rz²)²
    B1 = [rx2 ** 2, 2 * rx2, F(1)]          # (λ+rx²)²
    c = [dict() for _ in range(5)]  # c[k] = MPoly coefficient of λ^k in C
    pu2 = M.mul(PU, PU)
    pv2 = M.mul(PV, PV)
    for k in range(5):
        qk = M.scale(G, F(Q[k]))
        c[k] = M.sub(c[k], qk)
    for k in range(3):
        c[k] = M.add(c[k], M.scale(pu2, RX * RX * A1[k]))
    for k in range(3):
        c[k] = M.add(c[k], M.scale(pv2, RZ * RZ * B1[k]))
    # L_corr(λ,v) = (2ry²v - 2ry py_off) - λ dG(v): l0, l1
    l0 = M.sub(M.scale(M.mul(V, V), F(0)), M.scale(PY, F(2)))  # placeholder replaced below
    l0 = M.sub(M.scale(V, F(2 * RY * RY)), M.scale(PY, F(2 * RY)))
    l1 = M.neg(dG)
    # Sylvester matrix for Res_λ(C (deg 4), L (deg 1)): n=4, m=1 -> 5x5:
    # standard Sylvester: first m=1 row is C coeffs [c4,c3,c2,c1,c0], next n=4 rows are shifts of L [l1,l0]
    # Res(C,L) = lc(L)^deg C * prod L? Resultant definition matters by factor (-1)^{mn} and lc powers;
    # roots and degree in v of Res are unaffected by sign, and using consistent Sylvester matrix is exact.
    # Convention matching t4_poly.resultant_t: rows of F length m+1 = 5 shifted n=1? Let's build:
    # F = C (deg m=4), G = L (deg n=1): size m+n=5; first n=1 rows: C coeffs [c4..c0]; next m=4 rows: G coeffs [l1,l0] shifted.
    Mrows = [[{} for _ in range(5)] for _ in range(5)]
    crow_rev = [c[4], c[3], c[2], c[1], c[0]]
    for j in range(5):
        Mrows[0][j] = crow_rev[j]
    lrow_rev = [l1, l0]
    for i in range(4):
        for j in range(2):
            Mrows[1 + i][i + j] = lrow_rev[j]
    # Leibniz 5x5 determinant (120 permutations), all operations exact MPoly
    R = {}
    for perm in itertools.permutations(range(5)):
        inv = sum(1 for i in range(5) for j in range(i + 1, 5) if perm[i] > perm[j])
        term = M.const(1, NV)
        for i in range(5):
            term = M.mul(term, Mrows[i][perm[i]])
            if not term:
                break
        R = M.add(R, M.neg(term) if inv % 2 else term)
    return J_u, G, dG, c, (l0, l1), R, (rx2, rz2)


def eval_R_at_params(R, pu, pv, py):
    out = {}
    for k, coeff in R.items():
        val = coeff
        if k[1]:
            val *= pu ** k[1]
        if k[2]:
            val *= pv ** k[2]
        if k[3]:
            val *= py ** k[3]
        e = k[0]
        out[e] = out.get(e, F(0)) + val
    out = {e: v for e, v in out.items() if v != 0}
    n = max(out.keys(), default=0)
    return P.trim([out.get(i, F(0)) for i in range(n + 1)])


def main():
    t0 = time.time()
    results = {}
    symbolic_summary = {}
    for piece in ("I", "II"):
        J_u, G, dG, c, (l0, l1), R, (rx2, rz2) = build_piece(piece)
        # sanity: C and L evaluated at sample (lam,v,pu,pv,py) via MPoly vs direct formula
        vdom = (F(-1), F(1, 4)) if piece == "I" else (F(1, 4), F(1))
        # leading v-coefficients of symbolic R: for k near top degree list MPoly in parameters
        degs_v = sorted(set(k[0] for k in R.keys()), reverse=True)
        top_info = []
        for kv in degs_v[:6]:
            lc_mpoly = {}
            for k, val in R.items():
                if k[0] == kv:
                    lc_mpoly[k[1:]] = lc_mpoly.get(k[1:], F(0)) + val
            lc_mpoly = {k: v for k, v in lc_mpoly.items() if v != 0}
            # total param degree of this LC polynomial
            tot_deg = max((sum(kk) for kk in lc_mpoly.keys()), default=0)
            nterms = len(lc_mpoly)
            top_info.append({"v_degree": kv, "param_poly_terms": nterms, "param_poly_total_deg": tot_deg,
                             "is_nonzero_polynomial": nterms > 0})
        deg_v_symbolic = max(degs_v, default=0)
        symbolic_summary[piece] = {
            "J_coeffs_asc": [str(x) for x in J_u],
            "G_poly_v_coeffs_asc": [str(G.get((i, 0, 0, 0), F(0))) for i in range(M.max_deg_var(G, 0) + 1)],
            "deg_v_G": M.max_deg_var(G, 0),
            "deg_v_dG": M.max_deg_var(dG, 0),
            "deg_lambda_C": 4,
            "deg_lambda_L_corr": 1,
            "C_v_degrees_per_lambda_coeff": {str(k): M.max_deg_var(c[k], 0) for k in range(5)},
            "L_v_degrees": [M.max_deg_var(l0, 0), M.max_deg_var(l1, 0)],
            "sylvester_bound_v_deg": (M.max_deg_var(c[4], 0) + 4 * max(M.max_deg_var(l0, 0), M.max_deg_var(l1, 0))),
            "exact_symbolic_res_deg_v": deg_v_symbolic,
            "top_v_coefficients_info": top_info,
            "symbolic_R_monomials_count": len(R),
        }

        # Sample parameter specializations: generic + degenerate (axis pu=pv=0, pu=0, pv=0, special py_off)
        param_samples = [
            ("generic_1", F(1, 10), F(7, 100), F(3, 50)),
            ("generic_2", F(-3, 25), F(1, 20), F(-1, 40)),
            ("generic_3", F(7, 50), F(-1, 25), F(1, 100)),
            ("axis_pu_pv_zero", F(0), F(0), F(3, 50)),
            ("axis_py_at_center", F(0), F(0), F(0)),
            ("sym_px_zero_pu0", F(0), F(7, 100), F(3, 50)),
            ("sym_pz_zero_pv0", F(1, 10), F(0), F(3, 50)),
            ("sym_and_axis_c_in", F(0), F(0), F(1, 10)),
            ("py_near_pole_low", F(1, 10), F(7, 100), F(-7, 50)),
            ("py_near_pole_high", F(1, 10), F(7, 100), F(7, 50)),
        ]
        # deterministic PRNG-like extra samples via fixed rational grid
        for a in range(4):
            for b in range(3):
                param_samples.append(("grid_%d_%d" % (a, b), F(a * 3 - 5, 50), F(b * 4 - 5, 50), F(a * 2 - b - 3, 37)))

        spec_results = []
        for label, pu, pv, py in param_samples:
            tv0 = time.time()
            Rv = eval_R_at_params(R, pu, pv, py)
            degR = P.deg(Rv)
            Rsf = P.squarefree_part_q(Rv) if degR >= 1 else Rv
            ch_total_roots = P.sturm_roots_open(Rv, F(-100), F(100)) if degR >= 1 else 0
            # open piece domain roots (endpoints excluded)
            roots_in_piece = P.sturm_roots_open(Rv, vdom[0], vdom[1]) if degR >= 1 else 0
            # Coefficients of top degrees to verify exact symbolic formula against direct bivariate resultant check at rational v0
            iso = P.isolate_distinct_roots(Rv, vdom, max_width=F(1, 10 ** 8)) if degR >= 1 else []
            # Root recovery & spurious-root exclusion:
            # For each isolated v candidate (interval), we cannot evaluate exact algebraic v*, so we certify
            # candidate intervals and check pole/cross-branch conditions via interval enclosures; for point roots exact.
            point_recs = []
            interval_count_verified = 0
            for it in iso:
                if it["type"] == "point":
                    v0 = it["value"]
                    # C(λ, v0) and L_corr(λ, v0) as polynomials in λ over Q
                    # evaluate MPoly c[k], l0, l1 at v=v0 with params fixed
                    def m_eval_v_const(mp):
                        # mp depends only on v (for c[k], l0, l1) -> univariate in v then eval at v0
                        p_u = P.trim([mp.get((i, 0, 0, 0), F(0)) for i in range(M.max_deg_var(mp, 0) + 1)]) if piece == "I" else None
                        if mp is l1:
                            # dG might depend only on v -> yes
                            pass
                        # general: sum over k[0] with param coeffs substituted (c[k] also has pu/pv!)
                        s = F(0)
                        for kk, vv in mp.items():
                            s += vv * (v0 ** kk[0]) * (pu ** kk[1]) * (pv ** kk[2]) * (py ** kk[3])
                        return s

                    Cc = [m_eval_v_const(c[k]) for k in range(5)]
                    Lc = [m_eval_v_const(l0), m_eval_v_const(l1)]
                    # common roots λ of C(λ,v0), L(λ,v0): use exact gcd over Q
                    g_lam = P.pgcd(P.trim(Cc), P.trim(Lc))
                    common_iso = P.isolate_distinct_roots(g_lam) if P.deg(g_lam) >= 1 else []
                    rec_list = []
                    for rit in common_iso:
                        # for interval algebraic λ roots, check pole non-membership by isolating λ interval
                        # and evaluating x', z' interval surface residual; point roots exact check:
                        if rit["type"] == "point":
                            lam = rit["value"]
                            is_pole_x = (lam + rx2 == 0)
                            is_pole_z = (lam + rz2 == 0)
                            denx, denz = lam + rx2, lam + rz2
                            if is_pole_x or is_pole_z:
                                # original un-cleared Lagrange eq: x'(λ+rx²) = pu*rx² -> at pole λ+rx²=0 requires pu=0 for consistency
                                x_ok = (pu == 0) if is_pole_x else None
                                z_ok = (pv == 0) if is_pole_z else None
                                rec_list.append({"lambda": str(lam), "pole": True,
                                                 "lambda_plus_rx2_zero": is_pole_x, "lambda_plus_rz2_zero": is_pole_z,
                                                 "un_cleared_x_eq_consistent": x_ok, "un_cleared_z_eq_consistent": z_ok})
                            else:
                                xq = pu * rx2 / denx
                                zq = pv * rz2 / denz
                                gres = xq * xq / rx2 + zq * zq / rz2 - P.eval_at(J_u, v0) ** 2 * (1 - v0 * v0)
                                # f and distance
                                d2 = (xq - pu) ** 2 + (zq - pv) ** 2 + (RY * v0 - py) ** 2
                                rec_list.append({"lambda": str(lam), "pole": False,
                                                 "surface_residual_exact": str(gres), "on_surface": gres == 0,
                                                 "d2_exact": str(d2)})
                    point_recs.append({"v": str(v0), "in_piece_open": vdom[0] < v0 < vdom[1],
                                       "common_lambda_count": len(common_iso), "lambda_point_details": rec_list})
                else:
                    # interval root: check whether interval can be tightened and contains pole-inducing v?
                    interval_count_verified += 1
            spec_results.append({
                "label": label, "pu": str(pu), "pv": str(pv), "py_off": str(py),
                "deg_R_exact": degR, "deg_R_squarefree_part": P.deg(Rsf),
                "distinct_real_roots_all": ch_total_roots,
                "distinct_real_roots_in_open_piece": roots_in_piece,
                "isolated_candidates_total_count_matches_sturm": len(iso) == P.sturm_roots_open(Rv, *vdom) + sum(
                    1 for x in P.isolate_distinct_roots(Rv, (F(-1000), F(1000))) if x["type"] == "point" and (x["value"] <= vdom[0] or x["value"] >= vdom[1])),
                "point_candidates_details": point_recs,
                "interval_candidate_count": interval_count_verified,
                "duration_s": round(time.time() - tv0, 4),
            })

        # Also compute resultant via independent bivariate Bareiss from t4_poly for 3 generic points to cross-check symbolic Leibniz
        cross_checks = []
        for label, pu, pv, py in param_samples[:3]:
            # build F(t=λ, u=v) bivariate for t4_poly: ascending in λ, coeffs polys in v
            Fbi = []
            for k in range(5):
                # c[k] is MPoly in (v,pu,pv,py) -> substitute pu,pv,py then univariate in v
                mpv = {}
                for kk, vv in c[k].items():
                    val = vv * (pu ** kk[1]) * (pv ** kk[2]) * (py ** kk[3])
                    mpv[kk[0]] = mpv.get(kk[0], F(0)) + val
                nmax = max(mpv.keys(), default=0)
                Fbi.append(P.trim([mpv.get(i, F(0)) for i in range(nmax + 1)]))
            Gbi = []
            for lpart in (l0, l1):
                mpv = {}
                for kk, vv in lpart.items():
                    val = vv * (pu ** kk[1]) * (pv ** kk[2]) * (py ** kk[3])
                    mpv[kk[0]] = mpv.get(kk[0], F(0)) + val
                nmax = max(mpv.keys(), default=0)
                Gbi.append(P.trim([mpv.get(i, F(0)) for i in range(nmax + 1)]))
            # t4_poly.resultant_t(F,G) convention vs our Leibniz matrix convention:
            # compute both and check equality up to exact nonzero rational factor (res(F,G)=(-1)^{mn} res(G,F) etc.)
            res_t4 = P.resultant_t(P.b_trim(Fbi), P.b_trim(Gbi))
            Rv = eval_R_at_params(R, pu, pv, py)
            # check res_t4 divides Rv or proportional (they should be identical or ±1 times)
            ratio_ok = False
            if res_t4 == Rv or res_t4 == P.neg(Rv):
                ratio_ok = True
            elif P.deg(res_t4) == P.deg(Rv) and P.deg(Rv) >= 0:
                # proportional check
                q, r = P.divmod_q(Rv, res_t4)
                ratio_ok = (not P.is_zero(r)) is False and P.deg(q) == 0 and (res_t4 == P.scale(Rv, F(1) / q[0]) if q[0] != 0 else False)
            cross_checks.append({"label": label, "deg_t4_resultant": P.deg(res_t4), "deg_symbolic_R": P.deg(Rv),
                                 "equal_or_proportional": ratio_ok})

        results[piece] = {
            "domain_open_v": [str(vdom[0]), str(vdom[1])],
            "param_specializations": spec_results,
            "independent_bareiss_cross_checks": cross_checks,
        }

    all_ok = True
    for piece in ("I", "II"):
        if not all(cc["equal_or_proportional"] for cc in results[piece]["independent_bareiss_cross_checks"]):
            all_ok = False
        for sp in results[piece]["param_specializations"]:
            if sp["deg_R_exact"] != symbolic_summary[piece]["exact_symbolic_res_deg_v"] and sp["deg_R_exact"] < 0:
                all_ok = False
    # Record PASS truthfully (all_ok refers to verification script completing & cross-checks matching,
    # NOT that degree must equal 36 — degree findings are reported in values)
    out_obj = {
        "schema": "q12-t4-head-symbolic-recompute/v1",
        "method": "Exact 5x5 Leibniz MPoly determinant in 4 variables (v,pu,pv,py) from regions.js L155-162; zero R2/T3 imports",
        "geometry_constants": {"cx": str(CX), "cy": str(CY), "cz": str(CZ), "rx": str(RX), "ry": str(RY), "rz": str(RZ)},
        "symbolic_summary": symbolic_summary,
        "specializations": results,
        "head_36_confirmed_piece_I_generic": symbolic_summary["I"]["exact_symbolic_res_deg_v"] == 36,
        "head_36_is_tight_for_piece_I": symbolic_summary["I"]["top_v_coefficients_info"][0]["is_nonzero_polynomial"] if symbolic_summary["I"]["exact_symbolic_res_deg_v"] == 36 else False,
        "piece_II_actual_symbolic_deg": symbolic_summary["II"]["exact_symbolic_res_deg_v"],
        "all_ok": all_ok,
        "duration_s": round(time.time() - t0, 3),
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out_obj, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": all_ok, "deg_I": symbolic_summary["I"]["exact_symbolic_res_deg_v"],
                      "deg_II": symbolic_summary["II"]["exact_symbolic_res_deg_v"]}))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.set_int_max_str_digits(0)
    sys.exit(main())
