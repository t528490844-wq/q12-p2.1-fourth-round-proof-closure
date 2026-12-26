# -*- coding: utf-8 -*-
"""Independent pure-Python exact polynomial algebra for T4 (stdlib only, zero R2 imports).

Univariate Q[x]: list of Fraction ASCENDING [c0,c1,...], trimmed (zero = [Fraction(0)]).
Bivariate (t,u): ascending list over t of u-polynomial lists (Fraction).
All algorithms exact; Sturm chain uses exact Q[x] remainders so it counts DISTINCT real roots
even for non-squarefree polynomials (multiple/even/tangent roots handled without loss).
"""
from fractions import Fraction as F


def trim(p):
    p = [F(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p if p else [F(0)]


def deg(p):
    p = trim(p)
    return 0 if (len(p) == 1 and p[0] == 0) else len(p) - 1


def is_zero(p):
    p = trim(p)
    return len(p) == 1 and p[0] == 0


def const(c):
    return [F(c)]


def var():
    return [F(0), F(1)]


def add(a, b):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def sub(a, b):
    n = max(len(a), len(b))
    return trim([(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n)])


def neg(a):
    return [-c for c in a]


def scale(a, s):
    s = F(s)
    if s == 0:
        return [F(0)]
    return trim([c * s for c in a])


def mul(a, b):
    if is_zero(a) or is_zero(b):
        return [F(0)]
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        if ca:
            for j, cb in enumerate(b):
                if cb:
                    out[i + j] += ca * cb
    return trim(out)


def pow_(a, n):
    out = [F(1)]
    base = a
    while n:
        if n & 1:
            out = mul(out, base)
        base = mul(base, base)
        n >>= 1
    return out


def deriv(p):
    if len(p) <= 1:
        return [F(0)]
    return trim([p[i] * i for i in range(1, len(p))])


def eval_at(p, x):
    x = F(x)
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def divmod_q(a, b):
    a, b = trim(a), trim(b)
    if is_zero(b):
        raise ZeroDivisionError("polynomial division by zero")
    db = deg(b)
    lcb = b[-1]
    q = [F(0)] * max(1, deg(a) - db + 1)
    r = list(a)
    while not is_zero(r) and deg(r) >= db:
        dr = deg(r)
        c = r[-1] / lcb
        q[dr - db] = c
        for j in range(db + 1):
            r[dr - db + j] -= c * b[j]
        r = trim(r)
    return trim(q), r


def div_exact(a, b):
    q, r = divmod_q(a, b)
    if not is_zero(r):
        raise ValueError("non-exact polynomial division")
    return q


def monic(p):
    p = trim(p)
    return p if is_zero(p) else scale(p, F(1) / p[-1])


def pgcd(a, b):
    a, b = monic(a), monic(b)
    while not is_zero(b):
        _, r = divmod_q(a, b)
        a, b = b, monic(r)
    return a


def squarefree_part_q(p):
    p = monic(p)
    if deg(p) <= 0:
        return p
    g = pgcd(p, deriv(p))
    return div_exact(p, g) if deg(g) >= 1 else p


def sturm_chain_q(p):
    p = trim(p)
    if is_zero(p):
        raise ValueError("Sturm chain of zero polynomial")
    if deg(p) == 0:
        return [p]
    chain = [p, deriv(p)]
    while deg(chain[-1]) > 0:
        _, r = divmod_q(chain[-2], chain[-1])
        if is_zero(r):
            break
        chain.append(neg(r))
    return chain


def _variations_at(chain, x):
    signs = []
    for p in chain:
        v = eval_at(p, x)
        s = 1 if v > 0 else (-1 if v < 0 else 0)
        if s != 0:
            signs.append(s)
    return sum(1 for i in range(len(signs) - 1) if signs[i] != signs[i + 1])


def sturm_roots_open(p, a, b):
    """Exact number of DISTINCT real roots of p in OPEN interval (a,b), even if a or b is a root."""
    a, b = F(a), F(b)
    assert a < b
    p = trim(p)
    if deg(p) < 1:
        return 0
    q = p
    for r in (a, b):
        while deg(q) >= 1 and eval_at(q, r) == 0:
            q = div_exact(q, [-r, F(1)])
    if deg(q) < 1:
        return 0
    ch = sturm_chain_q(q)
    return _variations_at(ch, a) - _variations_at(ch, b)


def cauchy_bound(p):
    p = trim(p)
    lc = abs(p[-1])
    return F(1) + max([abs(c) for c in p[:-1]] + [F(0)]) / lc


def isolate_distinct_roots(p, domain=(None, None), max_width=None):
    """Complete exact isolation of ALL distinct real roots of p in open (a,b).

    Uses Sturm chain and midpoint deflation: if midpoint m is an exact root, all copies of (x-m)
    are exactly divided out and Sturm chain rebuilt; (l,m) and (m,u) continue on deflated poly.
    Never uses divisor enumeration of large integers; never drops point roots; never raises on
    rational midpoint roots; intervals have endpoints NOT roots of the polynomial.
    Returns sorted list of {"type":"point","value":r} and {"type":"interval","lo":l,"hi":u}.
    """
    p = trim(p)
    if deg(p) < 1:
        return []
    a, b = domain
    lo, hi = a, b
    if lo is None or hi is None:
        cb = cauchy_bound(p)
        if lo is None:
            lo = -cb
        if hi is None:
            hi = cb
    lo, hi = F(lo), F(hi)
    assert lo < hi
    points = {}

    def register_point(r):
        points[r] = True

    # Handle roots at domain endpoints: they are NOT in open (lo,hi), deflate them from working poly
    # so endpoints of working polynomial are non-roots, while returning them ONLY if caller asks.
    rem = p
    # Deflate endpoints (excluded from open interval): keep track separately
    endpoint_roots = []
    changed = True
    while changed and deg(rem) >= 1:
        changed = False
        for r in (lo, hi):
            if deg(rem) >= 1 and eval_at(rem, r) == 0:
                # full multiplicity removal for endpoint exclusion
                while deg(rem) >= 1 and eval_at(rem, r) == 0:
                    rem = div_exact(rem, [-r, F(1)])
                endpoint_roots.append(r)
                changed = True

    # Initial chain for interior count: also deflate all rational roots lazily via recursion
    def isolate_on(l, u, poly):
        if deg(poly) < 1:
            return []
        # verify endpoints non-roots (l,u guaranteed non-roots by construction; l/u for initial handled above)
        assert eval_at(poly, l) != 0 and eval_at(poly, u) != 0
        ch = sturm_chain_q(poly)
        cnt = _variations_at(ch, l) - _variations_at(ch, u)
        out = []

        def rec(ll, uu, poly2, ch2, c2):
            if c2 == 0 or deg(poly2) < 1:
                return
            if c2 == 1:
                out.append((ll, uu, poly2, ch2))
                return
            m = (ll + uu) / 2
            vm = eval_at(poly2, m)
            if vm == 0:
                # exact rational root m found inside (ll,uu): record once, deflate fully
                register_point(m)
                p3 = poly2
                while deg(p3) >= 1 and eval_at(p3, m) == 0:
                    p3 = div_exact(p3, [-m, F(1)])
                if deg(p3) >= 1:
                    # endpoints ll, uu, m non-roots of p3? ll,uu non-roots of poly2 hence of divisor p3;
                    # m non-root of p3 after full deflation.
                    assert eval_at(p3, ll) != 0 and eval_at(p3, uu) != 0 and eval_at(p3, m) != 0
                    ch3 = sturm_chain_q(p3)
                    cl = _variations_at(ch3, ll) - _variations_at(ch3, m)
                    cr = _variations_at(ch3, m) - _variations_at(ch3, uu)
                    rec(ll, m, p3, ch3, cl)
                    rec(m, uu, p3, ch3, cr)
                return
            # vm != 0: m is not root, splits cleanly
            ml = _variations_at(ch2, ll) - _variations_at(ch2, m)
            mr = _variations_at(ch2, m) - _variations_at(ch2, uu)
            rec(ll, m, poly2, ch2, ml)
            rec(m, uu, poly2, ch2, mr)

        rec(l, u, poly, ch, cnt)
        return out

    brackets = isolate_on(lo, hi, rem)
    # Optional narrow refinement (purely optional; caller never relies on width for exactness)
    out = []
    for (l, u, poly2, ch2) in brackets:
        if max_width is not None:
            # unique root of original poly in (l,u)? poly2 may have other roots of original removed only at midpoints;
            # count in (l,u) for p is <= count for poly2. Refine only with poly2 count (still exact bracket of 1 root of p since c2==1 of poly2 => at most 1 root of poly2 hence exactly 1 root of p? Need p root exists!
            pass
        out.append({"type": "interval", "lo": l, "hi": u})
    for r in sorted(points.keys()):
        out.append({"type": "point", "value": r})
    out.sort(key=lambda d: d["value"] if d["type"] == "point" else (d["lo"] + d["hi"]) / 2)

    # Soundness verification built-in: every bracket must isolate exactly ONE distinct root of original p
    # and endpoints of brackets/points must be disjoint. Verify count matches sturm_roots_open(p, lo, hi).
    expected_n = sturm_roots_open(p, lo, hi)
    assert len(out) == expected_n, "isolation count mismatch: got %d expected %d" % (len(out), expected_n)
    for item in out:
        if item["type"] == "point":
            r = item["value"]
            assert eval_at(p, r) == 0
        else:
            l, u = item["lo"], item["hi"]
            assert l < u
            assert sturm_roots_open(p, l, u) == 1, "bracket does not isolate unique root of p"
    # Disjointness and completeness cross-check: sort all lower/upper bounds; verify open boxes pairwise disjoint
    # and no point root lies inside another candidate's open box or equals its open-box endpoint.
    for i, a_it in enumerate(out):
        la = a_it["value"] if a_it["type"] == "point" else a_it["lo"]
        ua = a_it["value"] if a_it["type"] == "point" else a_it["hi"]
        for b_it in out[i + 1:]:
            lb = b_it["value"] if b_it["type"] == "point" else b_it["lo"]
            ub = b_it["value"] if b_it["type"] == "point" else b_it["hi"]
            if a_it["type"] == "point" and b_it["type"] == "point":
                assert la != lb
            elif a_it["type"] == "interval" and b_it["type"] == "interval":
                assert ua <= lb or ub <= la
            elif a_it["type"] == "point":
                assert not (lb < la < ub)
            else:
                assert not (la < lb < ua)
    return out


def sign_at_isolated_root(p_root, q, interval):
    """Exact sign of q(alpha) where p_root(alpha)=0 and alpha is the UNIQUE real root of p_root in (lo,hi)
    with p_root(lo), p_root(hi) != 0. Works for non-squarefree p_root (uses distinct root Sturm count).
    Exact zero detected via gcd(p_root,q) root count in bracket after ensuring single root of p_root.
    Never uses epsilon. Guaranteed finite termination when q(alpha)!=0 (continuity + root isolation).
    """
    lo, hi = F(interval[0]), F(interval[1])
    assert lo < hi
    # Narrow to unique root of p_root in (ll,uu) with non-root endpoints, keeping alpha inside
    # Strategy: bisect on Sturm root count of p_root (chain of p_root computed once)
    p_root = trim(p_root)
    q = trim(q)
    if is_zero(q):
        return 0
    chp = sturm_chain_q(p_root)

    def root_in(l, u):
        return _variations_at(chp, l) - _variations_at(chp, u) if (eval_at(p_root, l) != 0 and eval_at(p_root, u) != 0) else None

    # Find clean non-root endpoint rationals near lo/hi if endpoints happen to be roots
    ll, uu = lo, hi
    for _ in range(50):
        if eval_at(p_root, ll) == 0:
            ll = ll + (uu - ll) / (1 << 8)
        if eval_at(p_root, uu) == 0:
            uu = uu - (uu - ll) / (1 << 8)
        if eval_at(p_root, ll) != 0 and eval_at(p_root, uu) != 0:
            break
    assert sturm_roots_open(p_root, ll, uu) == 1, "interval must contain exactly one root of p_root"

    chq = sturm_chain_q(q) if deg(q) >= 1 else None
    for _ in range(3000):
        # Check exact common root via gcd once per outer iteration on current bracket:
        g = pgcd(p_root, q) if deg(p_root) >= 1 else p_root
        if deg(g) >= 1 and sturm_roots_open(g, ll, uu) >= 1:
            # Since ll,uu bracket exactly one root of p_root, any root of g in (ll,uu) must be alpha!
            assert sturm_roots_open(p_root, ll, uu) == 1
            return 0
        if chq is not None and _variations_at(chq, ll) - _variations_at(chq, uu) == 0:
            v = eval_at(q, ll)
            if v != 0:
                return 1 if v > 0 else -1
        m = (ll + uu) / 2
        if eval_at(p_root, m) == 0:
            # midpoint is the root alpha itself (rational)
            v = eval_at(q, m)
            return 0 if v == 0 else (1 if v > 0 else -1)
        # Maintain exactly one root of p_root in new interval using Sturm count
        cl = _variations_at(chp, ll) - _variations_at(chp, m)
        if cl == 1:
            uu = m
        else:
            ll = m
    raise RuntimeError("sign_at_isolated_root did not converge")


# ---------------- Bivariate polynomials in (t,u) ----------------

def b_trim(B):
    B = [trim(c) for c in B]
    while len(B) > 1 and is_zero(B[-1]):
        B.pop()
    return B if B else [[F(0)]]


def b_deg_t(B):
    B = b_trim(B)
    return 0 if (len(B) == 1 and is_zero(B[0])) else len(B) - 1


def b_deg_u(B):
    B = b_trim(B)
    return max((deg(c) for c in B), default=0)


def b_add(A, B):
    n = max(len(A), len(B))
    out = []
    for i in range(n):
        a = A[i] if i < len(A) else [F(0)]
        b = B[i] if i < len(B) else [F(0)]
        out.append(add(a, b))
    return b_trim(out)


def b_sub(A, B):
    return b_add(A, b_scale(B, F(-1)))


def b_scale(B, s):
    s = F(s)
    if s == 0:
        return [[F(0)]]
    return b_trim([scale(c, s) for c in B])


def b_mul(A, B):
    if is_zero(A[0]) and len(A) == 1:
        return [[F(0)]]
    if is_zero(B[0]) and len(B) == 1:
        return [[F(0)]]
    out = [[F(0)] for _ in range(len(A) + len(B) - 1)]
    for i, ai in enumerate(A):
        if is_zero(ai):
            continue
        for j, bj in enumerate(B):
            if is_zero(bj):
                continue
            out[i + j] = add(out[i + j], mul(ai, bj))
    return b_trim(out)


def b_pow(B, n):
    out = b_const(1)
    base = B
    while n:
        if n & 1:
            out = b_mul(out, base)
        base = b_mul(base, base)
        n >>= 1
    return out


def b_const(c):
    return [[F(c)]]


def b_u():
    return [[F(0), F(1)]]


def b_t():
    return [[F(0)], [F(1)]]


def b_eval_t_at_u(B, u_val):
    u_val = F(u_val)
    return trim([eval_at(cu, u_val) for cu in B])


def _bareiss_poly_domain(M):
    n = len(M)
    A = [[trim(M[i][j]) for j in range(n)] for i in range(n)]
    sign = 1
    prev = [F(1)]
    for k in range(n - 1):
        if is_zero(A[k][k]):
            swap = None
            for r in range(k + 1, n):
                if not is_zero(A[r][k]):
                    swap = r
                    break
            if swap is None:
                return [F(0)]
            A[k], A[swap] = A[swap], A[k]
            sign = -sign
        akk = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = sub(mul(A[i][j], akk), mul(A[i][k], A[k][j]))
                A[i][j] = div_exact(num, prev)
        for i in range(k + 1, n):
            A[i][k] = [F(0)]
        prev = akk
    return scale(A[n - 1][n - 1], F(sign))


def b_det(M):
    return _bareiss_poly_domain(M)


def resultant_t(F_bi, G_bi):
    F_bi, G_bi = b_trim(F_bi), b_trim(G_bi)
    m, n = b_deg_t(F_bi), b_deg_t(G_bi)
    if is_zero(F_bi[0]) and len(F_bi) == 1 or (is_zero(G_bi[0]) and len(G_bi) == 1):
        return [F(0)]
    if m == 0 or n == 0:
        c = F_bi[0] if m == 0 else G_bi[0]
        return pow_(c, n if m == 0 else m)
    size = m + n
    M = [[None for _ in range(size)] for _ in range(size)]
    for i in range(n):
        for j in range(m + 1):
            M[i][i + j] = F_bi[j]
    for i in range(m):
        for j in range(n + 1):
            M[n + i][i + j] = G_bi[j]
    for i in range(size):
        for j in range(size):
            if M[i][j] is None:
                M[i][j] = [F(0)]
    return trim(_bareiss_poly_domain(M))


def b_from_t_coeffs_u_polys(coeffs_u_polys):
    return b_trim(coeffs_u_polys)
