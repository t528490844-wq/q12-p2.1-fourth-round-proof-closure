# -*- coding: utf-8 -*-
import json
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t4_poly as P

OUT = os.environ.get("T4_TASK_OUT")


def main():
    checks = []

    def check(name, cond):
        checks.append({"name": name, "pass": bool(cond)})
        if not cond:
            raise AssertionError(name)

    # 1. Basic arithmetic, division, gcd, squarefree
    a = P.mul([F(-1), F(0), F(1)], [F(2), F(3), F(1)])  # (x^2-1)(x^2+3x+2)
    check("deg", P.deg(a) == 4)
    check("poly_product_identity", a == P.mul(P.mul([-F(1), F(1)], P.pow_([F(1), F(1)], 2)), [F(2), F(1)]))
    check("gcd", P.deg(P.pgcd(a, P.deriv(a))) == 1)
    check("sf_deg", P.deg(P.squarefree_part_q(a)) == 3)
    q, r = P.divmod_q(a, [F(1), F(1)])
    check("divmod_identity", P.add(P.mul(q, [F(1), F(1)]), r) == a)

    # 2. Sturm distinct root counting on multiple/even/tangent roots
    # roots: -1 (mult 4), 0 (mult 2), 1/2 (mult 3), 3 (mult 1)
    p = P.mul(P.pow_([-F(1), F(1)], 4), P.mul(P.pow_(P.var(), 2), P.mul(P.pow_([-F(1, 2), F(1)], 3), [-F(3), F(1)])))
    check("sturm_total_distinct", P.sturm_roots_open(p, F(-5), F(5)) == 4)
    check("sturm_subinterval", P.sturm_roots_open(p, F(0), F(1)) == 1)
    check("sturm_open_excludes_endpoints_-1_0", P.sturm_roots_open(p, F(-1), F(0)) == 0)
    check("sturm_open_excludes_0_includes_half", P.sturm_roots_open(p, F(0), F(1)) == 1)
    q2 = [F(-2), F(0), F(1)]
    check("sturm_sqrt2", P.sturm_roots_open(q2, F(1), F(2)) == 1)

    # 3. Isolation completeness with multiple roots, midpoint rational root, non-divisor rational root
    # polynomial with rational root 37/101 (not found by naive small divisor) plus irrational roots
    r_big = F(37, 101)
    p_iso = P.mul([-r_big, F(1)], P.pow_([-F(7), F(0), F(1)], 2))
    iso = P.isolate_distinct_roots(p_iso, (F(0), F(4)))
    check("isolation_count_matches_sturm", len(iso) == P.sturm_roots_open(p_iso, F(0), F(4)) == 2)
    pts = [d["value"] for d in iso if d["type"] == "point"]
    check("isolation_point_37_101_present", F(37, 101) in pts or any(d["type"] == "interval" and d["lo"] < F(37, 101) < d["hi"] for d in iso))
    check("isolation_all_point_roots_present_or_isolated", len(iso) == 2)
    # Force exact midpoint hit: roots at 1/2 (mult 3), -sqrt2, sqrt2 in (-2,3)
    pmid = P.mul(P.pow_([-F(1, 2), F(1)], 3), P.mul(q2, [F(1)]))
    iso2 = P.isolate_distinct_roots(pmid, (F(-2), F(3)))
    check("midpoint_rational_root_isolated_as_point", {"type": "point", "value": F(1, 2)} in iso2 and len(iso2) == 3)

    # 4. sign_at_isolated_root: exact zero, positive, negative near root, non-squarefree p_root
    p2mult = P.pow_(q2, 3)  # (x^2-2)^3: alpha=sqrt2 is triple root
    s0 = P.sign_at_isolated_root(p2mult, P.mul(q2, [F(3), F(1)]), (F(1), F(2)))
    check("sign_at_multiple_root_q_zero", s0 == 0)
    check("sign_at_multiple_root_pos", P.sign_at_isolated_root(p2mult, [F(1), F(1)], (F(1), F(2))) == 1)
    check("sign_at_root_neg_refine", P.sign_at_isolated_root(q2, [F(-3, 2), F(1)], (F(1), F(2))) == -1)
    # q touches zero at alpha? q=(x-? ) cannot be sqrt2 rational poly square except x^2-2 -> zero tested.

    # 5. Resultant exact formula and common root equivalence + Bareiss row-swap robustness
    Fbi = P.b_from_t_coeffs_u_polys([[F(-3), F(0), F(1)], [F(-1), F(1)], [F(1)]])
    Gbi = P.b_from_t_coeffs_u_polys([[F(-5), F(0), F(1)], [F(-2), F(1)]])
    res = P.resultant_t(Fbi, Gbi)
    a0, a1, a2 = Fbi[0], Fbi[1], Fbi[2]
    b0, b1 = Gbi[0], Gbi[1]
    expected = P.add(P.sub(P.mul(a2, P.pow_(b0, 2)), P.mul(a1, P.mul(b1, b0))), P.mul(a0, P.pow_(b1, 2)))
    check("resultant_quadratic_linear_formula", res == expected)
    # Direct t-value check for u0 where both share root t0: construct factor lists sharing factor (t - (u^2-3))
    prod1 = P.b_const(1)
    prod2 = P.b_const(1)
    for r in [F(1, 3), F(5, 7), F(-4, 9)]:
        prod1 = P.b_mul(prod1, P.b_add(P.b_add(P.b_t(), P.b_u()), P.b_const(-r)))
    for r in [F(2, 5), F(-1, 6), F(7, 11)]:
        prod2 = P.b_mul(prod2, P.b_add(P.b_add(P.b_t(), P.b_u()), P.b_const(-r)))
    lin_b = P.b_add(P.b_add(P.b_t(), P.b_scale(P.b_mul(P.b_u(), P.b_u()), F(-1))), P.b_const(3))  # t - u^2 + 3
    res_b = P.resultant_t(prod1, lin_b)
    prod_q = [F(1)]
    for r in [F(1, 3), F(5, 7), F(-4, 9)]:
        prod_q = P.mul(prod_q, [F(-r - 3), F(1), F(1)])
    ok_b = all(P.eval_at(res_b, u0) == P.eval_at(prod_q, u0) for u0 in [F(i, 3) for i in range(-8, 9)])
    check("bivar_resultant_substitution_identity", ok_b)

    # Bareiss determinant with identically zero pivot requiring row swap vs Leibniz permutation
    import itertools
    M = [
        [[F(0)], [F(1), F(1)], [F(2)]],
        [[F(1)], [F(0)], [F(3), F(1)]],
        [[F(2), F(1)], [F(1)], [F(0), F(1)]],
    ]
    det_b = P.b_det(M)
    # Leibniz formula over polynomial ring Q[u]
    leib = [F(0)]
    for perm in itertools.permutations(range(3)):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if perm[i] > perm[j])
        term = P.mul(P.mul(M[0][perm[0]], M[1][perm[1]]), M[2][perm[2]])
        if inv % 2:
            leib = P.sub(leib, term)
        else:
            leib = P.add(leib, term)
    check("bareiss_with_zero_pivot_matches_leibniz", det_b == leib)

    # 6. Randomized tests (fixed seed recorded)
    rng = random.Random(20261226)
    for trial in range(30):
        roots = [F(rng.randint(-4, 4), rng.randint(1, 3)) for _ in range(5)]
        poly = [F(1)]
        for r in roots:
            poly = P.mul(poly, [-r, F(1)])
        poly = P.mul(poly, [F(2), F(1)])
        check("rand_sturm_trial_%d" % trial, P.sturm_roots_open(poly, F(-10), F(10)) == len(set(roots) | {F(-2)}))

    res_obj = {
        "schema": "q12-t4-t4-poly-selftest/v1",
        "seed": 20261226,
        "total_checks": len(checks),
        "passed": sum(1 for c in checks if c["pass"]),
        "all_ok": all(c["pass"] for c in checks),
        "checks": checks,
    }
    if OUT:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(res_obj, f, ensure_ascii=False, indent=2)
    print(json.dumps({"all_ok": res_obj["all_ok"], "total": res_obj["total_checks"]}))
    return 0 if res_obj["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
