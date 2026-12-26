# -*- coding: utf-8 -*-
p = r"C:\Users\SHAONVDEMENG\WorkBuddy AI\2026-12-04-17-51-03\.t4_isolated_work\scripts\head_deepen_t4.py"
lines = open(p, encoding="utf-8").read().splitlines()
assert lines[226].strip() == "else:" and lines[227].strip().startswith("l, u ="), lines[226:230]
assert lines[294].strip().endswith("None})"), lines[294]
new_block = '''                    else:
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
                                                 "d2_interval_hi_float": float(d2_iv.hi) if d2_iv else None})'''
out = lines[:226] + new_block.splitlines() + lines[295:]
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
import ast
ast.parse("\n".join(out))
print("patched + syntax ok; lines", len(out))
