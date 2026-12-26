# -*- coding: utf-8 -*-
"""T4 independent exact-rational interval oracle for TORSO_SHELL (6) / TORSO_INNER (7).

Independence: NO R2/T3 code imports, NO resultant, NO Lagrange lambda/kappa normal-foot
Möbius formulas, NO symmetry-plane assumptions. Uses only:
  (a) exact closed-topology boundary decomposition theorem:
      int Ω_6 = {0.93 < rho < 1, -0.3 < y < 0.5, y < T(x)}
      ∂Ω_6 = Ω_6 ∩ ({rho=0.93} ∪ {rho=1} ∪ {y=-0.3} ∪ {y=0.5} ∪ {y=T(x)})
           = P_lat_out ∪ P_lat_in ∪ P_bot ∪ P_topflat ∪ P_topcurved
      and analogous 4 closed patches for INNER.
  (b) Best-first partition B&B over parameter box SUPERSETS of those closed patches.
      Union of initial boxes' parameter domains covers all true patch parameter domains;
      children [a,m],[m,b] partition parent box [a,b]; hence active heap parameter domains
      always cover the true boundary. Therefore min_{B in heap} lb(B) <= min_{q in ∂Ω} ||p-q||²,
      and is monotone non-decreasing because children boxes are subsets of parent box.
  (c) Upper bounds ONLY from rational points q with exact rational proof q ∈ ∂Ω.
No epsilon anywhere; budget exhaustion returns UNRESOLVED with near=None, cmp=None.
"""
from fractions import Fraction as F
import heapq
import sys
import time

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

D = F(31, 50)
D2 = D * D

R_KNOTS = [F(-3, 10), F(-3, 25), F(1, 50), F(9, 50), F(17, 50), F(1, 2)]
R_KNOT_VALS = {
    F(-3, 10): F(17, 200),
    F(-3, 25): F(79, 500),
    F(1, 50): F(7, 50),
    F(9, 50): F(17, 100),
    F(17, 50): F(28, 125),
    F(1, 2): F(49, 250),
}

# Segment definitions from regions.js L41-56: (ylo, yhi, kind, r0, rc, pow_num, pow_den, e0, e1)
# kind='pow': R = r0 + rc * S(y)^(q/p) with S=smoothstep(e0,e1,y), S in [0,1]
# kind='poly': R = r0 + rc * S(y)
SEGMENTS = [
    (F(17, 50), F(1, 2), "poly", F(28, 125), F(-7, 250), None, None, F(17, 50), F(1, 2)),
    (F(9, 50), F(17, 50), "pow", F(17, 100), F(27, 500), 9, 10, F(9, 50), F(17, 50)),
    (F(1, 50), F(9, 50), "poly", F(7, 50), F(3, 100), None, None, F(1, 50), F(9, 50)),
    (F(-3, 25), F(1, 50), "poly", F(7, 50), F(9, 500), None, None, F(1, 50), F(-3, 25)),
    (F(-3, 10), F(-3, 25), "pow", F(17, 200), F(73, 1000), 17, 20, F(-3, 10), F(-3, 25)),
]


class IV:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = self.lo if hi is None else F(hi)
        if self.lo > self.hi:
            raise ValueError("bad IV")

    def __add__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        return IV(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        return IV(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return (o if isinstance(o, IV) else IV(o)) - self

    def __mul__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        vs = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return IV(min(vs), max(vs))

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, IV) else IV(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("IV division crossing 0")
        return self * IV(1 / o.hi, 1 / o.lo)

    def sq(self):
        if self.lo <= 0 <= self.hi:
            return IV(F(0), max(self.lo * self.lo, self.hi * self.hi))
        a, b = self.lo * self.lo, self.hi * self.hi
        return IV(min(a, b), max(a, b))

    def min_sq(self):
        return self.sq().lo


def S_exact(y):
    t = max(F(0), min(F(1), (y - F(1, 50)) / F(4, 25)))
    return t * t * (3 - 2 * t)


def smoothstep_iv(e0, e1, yiv):
    tiv = (yiv - IV(e0)) / IV(e1 - e0)
    tlo = max(F(0), min(F(1), tiv.lo))
    thi = max(F(0), min(F(1), tiv.hi))
    if tlo > thi:
        tlo = thi
    s = lambda t: t * t * (3 - 2 * t)
    slo, shi = s(tlo), s(thi)
    if slo > shi:
        slo, shi = shi, slo
    return IV(slo, shi)


def pow_rational_root_iv(siv, q, p, iters=64):
    """Interval [wl,wh] for S^{q/p} with S∈[0,1]: wl^p <= S_lo^q and wh^p >= S_hi^q (exact proof)."""
    slo = max(F(0), min(F(1), siv.lo))
    shi = max(F(0), min(F(1), siv.hi))
    sl = slo ** q
    sh = shi ** q
    # Exact endpoint handling: bisection otherwise converges to but never reaches 0/1,
    # leaking a 2^-64 radius into certified tie witnesses.
    if sl == 0:
        wl = F(0)
    elif sl == 1:
        wl = F(1)
    else:
        lo, hi = F(0), F(1)
        for _ in range(iters):
            m = (lo + hi) / 2
            if m ** p <= sl:
                lo = m
            else:
                hi = m
        wl = lo
    if sh == 0:
        wh = F(0)
    elif sh == 1:
        wh = F(1)
    else:
        lo2, hi2 = F(0), F(1)
        for _ in range(iters):
            m = (lo2 + hi2) / 2
            if m ** p >= sh:
                hi2 = m
            else:
                lo2 = m
        wh = hi2
    assert wl ** p <= sl and wh ** p >= sh and 0 <= wl <= wh <= 1
    return IV(wl, wh)


def R_iv_on_segment(seg, yiv):
    ylo, yhi, kind, r0, rc, q, p, e0, e1 = seg
    siv = smoothstep_iv(e0, e1, yiv)
    if kind == "poly":
        if rc >= 0:
            return IV(r0 + rc * siv.lo, r0 + rc * siv.hi)
        else:
            return IV(r0 + rc * siv.hi, r0 + rc * siv.lo)
    else:
        wiv = pow_rational_root_iv(siv, q, p)
        return IV(r0 + rc * wiv.lo, r0 + rc * wiv.hi) if rc >= 0 else IV(r0 + rc * wiv.hi, r0 + rc * wiv.lo)


def R_interval(yiv):
    """Exact R(y) interval for yiv ⊆ [-3/10,1/2] (splits at knots internally)."""
    if yiv.lo == yiv.hi:
        y = yiv.lo
        if y in R_KNOT_VALS:
            v = R_KNOT_VALS[y]
            return IV(v, v)
        seg = next(s for s in SEGMENTS if s[0] <= y <= s[1])
        return R_iv_on_segment(seg, yiv)
    cuts = sorted(set([yiv.lo, yiv.hi] + [k for k in R_KNOTS if yiv.lo < k < yiv.hi]))
    lo_all, hi_all = None, None
    for a, b in zip(cuts, cuts[1:]):
        if a == b:
            continue
        ym = (a + b) / 2
        seg = None
        for s in SEGMENTS:
            if s[0] <= ym <= s[1]:
                seg = s
                break
        assert seg is not None
        rv = R_iv_on_segment(seg, IV(a, b))
        lo_all = rv.lo if lo_all is None else min(lo_all, rv.lo)
        hi_all = rv.hi if hi_all is None else max(hi_all, rv.hi)
    if lo_all is None:
        # point interval at knot -> get from adjacent segment exact evaluation via small neighborhood? Use exact knot value.
        assert yiv.lo == yiv.hi and yiv.lo in R_KNOT_VALS
        v = R_KNOT_VALS[yiv.lo]
        return IV(v, v)
    return IV(lo_all, hi_all)


def T_exact(x):
    tt = (abs(x) - F(7, 200)) / (F(13, 50) - F(7, 200))
    tt = max(F(0), min(F(1), tt))
    return F(1, 2) - F(3, 40) * (tt * tt * (3 - 2 * tt))


def T_iv(xiv):
    ax_lo = min(abs(xiv.lo), abs(xiv.hi)) if not (xiv.lo <= 0 <= xiv.hi) else F(0)
    ax_hi = max(abs(xiv.lo), abs(xiv.hi))
    axiv = IV(ax_lo, ax_hi)
    siv = smoothstep_iv(F(7, 200), F(13, 50), axiv)
    # T = 1/2 - 3/40*S decreasing in S
    return IV(F(1, 2) - F(3, 40) * siv.hi, F(1, 2) - F(3, 40) * siv.lo)


def R_exact_rational_at_y(y):
    """Exact rational R(y) ONLY where provably rational (knots or polynomial segments)."""
    if y in R_KNOT_VALS:
        return R_KNOT_VALS[y]
    for s in SEGMENTS:
        if s[2] == "poly" and s[0] <= y <= s[1]:
            _, _, _, r0, rc, _, _, e0, e1 = s
            t = (y - e0) / (e1 - e0)
            t = max(F(0), min(F(1), t))
            return r0 + rc * (t * t * (3 - 2 * t))
    raise ValueError("R(y) not rational at generic y in fractional segment")


def trig_interval(tiv, chart):
    # chart R: cos=(1-t^2)/(1+t^2), sin=2t/(1+t^2), t in [-1,1]; chart L: cos=(t^2-1)/(1+t^2), sin=2t/(1+t^2)
    den = IV(1) + tiv.sq()
    s = (IV(2) * tiv) / den
    if chart == "R":
        c = (IV(1) - tiv.sq()) / den
    else:
        c = (tiv.sq() - IV(1)) / den
    return c, s


def member_predicates(part_id, q):
    """Exact rational predicates for closed membership and exact boundary membership.

    Returns (in_closed_Omega, on_boundary_proved) — both 100% sound when True.
    """
    x, y, z = q
    if part_id == 6:
        if y < F(-3, 10) or y > F(1, 2):
            return False, False
        if y > T_exact(x):
            return False, False
        # rho <= 1 via interval R
        Rv = R_interval(IV(y))
        if Rv.lo <= 0:
            return False, False
        rho2_iv = (IV(x * x) + IV(z * z) / D2) / Rv.sq()
        if rho2_iv.hi > 1:
            # if y on a knot or polynomial segment we may have exact rational R
            try:
                Rx = R_exact_rational_at_y(y)
                rho2_ex = (x * x + z * z / D2) / (Rx * Rx)
                if rho2_ex > 1:
                    return False, False
                rho2_exact = rho2_ex
            except ValueError:
                return False, False
        else:
            rho2_exact = None
        in_O = True
        # boundary sufficient exact conditions on q∈Ω_6:
        # 1) y in {-3/10, 1/2} (with rho condition): for y=-0.3 exact R, for y=0.5 exact R
        if y in (F(-3, 10), F(1, 2)):
            Rx = R_exact_rational_at_y(y)
            r2 = (x * x + z * z / D2) / (Rx * Rx)
            if F(93, 100) ** 2 <= r2 <= 1:
                return True, True
            return True, False
        # 2) y = T(x) and rho∈[0.93,1]: rho2_iv bounds already or exact
        if y == T_exact(x):
            if rho2_exact is not None:
                ok = F(93, 100) ** 2 <= rho2_exact <= 1
            else:
                ok = rho2_iv.lo >= F(93, 100) ** 2 and rho2_iv.hi <= 1
            if ok:
                return True, True
        # 3) lateral rho=1 or rho=93/100 with exact R (or exact square equality):
        num = x * x + z * z / D2
        for c in (F(1), F(93, 100)):
            target = num - c * c * Rv.lo * Rv.lo  # handled by interval / exact below
            # rho² == c² iff num == c² R². Using interval R: sufficient exact check via interval equality
            # narrow R interval around point y using tighter bound: for rational y not knot in fractional seg R irrational,
            # only possible if num is perfect structure; test interval inclusion of num in c² R² with tiny check or exact polynomial:
            r2iv = (IV(num)) / Rv.sq()
            # Check strict interior of c² or equality certified:
            if r2iv.lo == r2iv.hi and r2iv.lo == c * c:
                return True, True
            try:
                Rx = R_exact_rational_at_y(y)
                if (x * x + z * z / D2) == c * c * Rx * Rx:
                    return True, True
            except ValueError:
                # For rational x,z,y and algebraic R of degree >1 (S^{9/10} or S^{17/20}), equality num = c² R²
                # implies S^{9/5} rational — can also hold only at special algebraic y; check tighter interval below.
                pass
        # Recompute tighter interval at exact point y for non-knot y (36 bisections already tight ~1e-11):
        Rv2 = R_interval(IV(y))
        r2iv2 = IV(num) / Rv2.sq()
        for c in (F(1), F(93, 100)):
            # equality interval singleton check
            if r2iv2.lo == c * c and r2iv2.hi == c * c:
                return True, True
        return True, False
    elif part_id == 7:
        if y < F(-285, 1000) or y > F(47, 100):
            return False, False
        if y > T_exact(x):
            return False, False
        Rv = R_interval(IV(y))
        num = x * x + z * z / D2
        r2iv = IV(num) / Rv.sq()
        c2 = F(86, 100) ** 2
        in_O = (r2iv.hi <= c2)
        if not in_O:
            # maybe straddles exact boundary? test tighter equality
            if r2iv.lo > c2:
                return False, False
            in_O = None
        # bottom y=-0.285 disk: y < T(x) always since T>=0.425; membership rho<=0.86 proven by interval
        if y == F(-285, 1000):
            if r2iv.hi <= c2:
                return True, True
            return (in_O if in_O is not None else False), False
        if y == F(47, 100):
            Rx = R_exact_rational_at_y(y)
            r2 = num / (Rx * Rx)
            if r2 <= c2:
                return True, True
            return False, False
        if y == T_exact(x):
            if r2iv.hi <= c2:
                return True, True
        if r2iv.lo == r2iv.hi and r2iv.lo == c2:
            return True, True
        return (bool(in_O), False)
    raise ValueError(part_id)


def lateral_point_at_knot(y, tau, c_scale):
    R = R_KNOT_VALS[y]
    Rc = R * c_scale
    den = 1 + tau * tau
    return (Rc * (1 - tau * tau) / den, y, D * Rc * (2 * tau) / den)


def oracle_compare(part_id, p, delta, max_splits=12000, init_y_div=10, witness_grid=True):
    """Return dict {status, cmp, near, lb_d2, ub_d2, certificate, ...} with exact certificates."""
    if part_id not in (6, 7):
        raise ValueError("part_id must be 6 or 7")
    p = tuple(F(v) for v in p)
    delta = F(delta)
    if delta <= 0:
        raise ValueError("delta must be > 0")
    px, py, pz = p
    delta2 = delta * delta
    t_start = time.perf_counter()

    # Build initial parameter boxes (all intervals rational, partition cover of patch supersets)
    # Item representation: (tag, payload) with eval_lb and split functions
    boxes = []

    # Lateral patches: for each segment [ylo,yhi] and scale c, y split into init_y_div boxes, tau R/L into 4 boxes
    if part_id == 6:
        lat_cfg = [(F(1), F(-3, 10), F(1, 2)), (F(93, 100), F(-3, 10), F(1, 2))]
    else:
        lat_cfg = [(F(86, 100), F(-285, 1000), F(47, 100))]
    for c_scale, Y0, Y1 in lat_cfg:
        cuts = sorted(set([Y0, Y1] + [k for k in R_KNOTS if Y0 < k < Y1]))
        for a, b in zip(cuts, cuts[1:]):
            if a == b:
                continue
            seg = next(s for s in SEGMENTS if s[0] <= (a + b) / 2 <= s[1])
            ny = max(2, int(init_y_div * (b - a) / (F(1, 5))))
            for iy in range(ny):
                yl = a + (b - a) * iy / ny
                yh = a + (b - a) * (iy + 1) / ny
                for chart in ("R", "L"):
                    for it in range(4):
                        tl, th = F(-1) + F(2 * it, 4), F(-1) + F(2 * (it + 1), 4)
                        boxes.append(("lat", (seg, c_scale, IV(yl, yh), IV(tl, th), chart)))

    # Flat bottom cap: SHELL y=-0.3 annulus r∈[0.93,1]; INNER y=-0.285 disk r∈[0,0.86]
    yb = F(-3, 10) if part_id == 6 else F(-285, 1000)
    r_lo, r_hi = (F(93, 100), F(1)) if part_id == 6 else (F(0), F(86, 100))
    for ir in range(4):
        rl, rh = r_lo + (r_hi - r_lo) * ir / 4, r_lo + (r_hi - r_lo) * (ir + 1) / 4
        for chart in ("R", "L"):
            for it in range(4):
                tl, th = F(-1) + F(2 * it, 4), F(-1) + F(2 * (it + 1), 4)
                boxes.append(("cap", (yb, IV(rl, rh), IV(tl, th), chart)))

    # Top flat cap: SHELL y=0.5 annulus r∈[0.93,1] (superset of |x|<=0.035); INNER y=0.47 disk r∈[0,0.86] (superset of T>=0.47)
    yt = F(1, 2) if part_id == 6 else F(47, 100)
    rt_lo, rt_hi = (F(93, 100), F(1)) if part_id == 6 else (F(0), F(86, 100))
    for ir in range(3):
        rl, rh = rt_lo + (rt_hi - rt_lo) * ir / 3, rt_lo + (rt_hi - rt_lo) * (ir + 1) / 3
        for chart in ("R", "L"):
            for it in range(4):
                tl, th = F(-1) + F(2 * it, 4), F(-1) + F(2 * (it + 1), 4)
                boxes.append(("topflat", (yt, IV(rl, rh), IV(tl, th), chart)))

    # Curved top 3D boxes: x in [-Xmax, Xmax] split into 16 intervals, z in [-Zmax, Zmax] (y interval from T_iv intersected [Tmin,Tmax])
    c_out = F(1) if part_id == 6 else F(86, 100)
    Xmax = c_out * F(28, 125)
    Zmax = D * c_out * F(28, 125)
    yT_min, yT_max = (F(17, 40), F(1, 2)) if part_id == 6 else (F(17, 40), F(47, 100))
    for ix in range(16):
        xl, xh = -Xmax + 2 * Xmax * ix / 16, -Xmax + 2 * Xmax * (ix + 1) / 16
        tiv = T_iv(IV(xl, xh))
        tlo = max(tiv.lo, yT_min)
        thi = min(tiv.hi, yT_max)
        if tlo <= thi:
            boxes.append(("ctop", (IV(xl, xh), IV(tlo, thi), IV(-Zmax, Zmax))))

    def eval_lb_box(tag, pay):
        if tag == "lat":
            seg, c_scale, yiv, tiv, chart = pay
            Rv = R_iv_on_segment(seg, yiv) * c_scale
            c, s = trig_interval(tiv, chart)
            xiv = Rv * c
            ziv = D * Rv * s
            return (xiv - IV(px)).min_sq() + (yiv - IV(py)).min_sq() + (ziv - IV(pz)).min_sq()
        if tag in ("cap", "topflat"):
            yp, riv, tiv, chart = pay
            Rbase = R_point_iv(yp)
            Rc = Rbase * riv
            c, s = trig_interval(tiv, chart)
            xiv = Rc * c
            ziv = D * Rc * s
            return (xiv - IV(px)).min_sq() + (IV(yp) - IV(py)).min_sq() + (ziv - IV(pz)).min_sq()
        if tag == "ctop":
            xiv, yiv, ziv = pay
            return (xiv - IV(px)).min_sq() + (yiv - IV(py)).min_sq() + (ziv - IV(pz)).min_sq()
        raise ValueError(tag)

    # Note for cap at y=-0.285: R_interval(IV(yp)) on point y=-0.285: R_interval point branch requires knot! Fix R_interval point evaluation:
    # R_interval(IV(a,a)) when a inside segment should compute segment R_iv on IV(a,a) — patch R_interval via helper below.
    def R_point_iv(y):
        if y in R_KNOT_VALS:
            return IV(R_KNOT_VALS[y])
        seg = next(s for s in SEGMENTS if s[0] <= y <= s[1])
        return R_iv_on_segment(seg, IV(y))

    # Rebind flat cap R computation cleanly by wrapping eval_lb_box with corrected version:
    def eval_lb(tag, pay):
        if tag != "cap" and tag != "topflat":
            return eval_lb_box(tag, pay)
        yp, riv, tiv, chart = pay
        Rbase = R_point_iv(yp)
        Rc = Rbase * riv
        c, s = trig_interval(tiv, chart)
        xiv = Rc * c
        ziv = D * Rc * s
        return (xiv - IV(px)).min_sq() + (IV(yp) - IV(py)).min_sq() + (ziv - IV(pz)).min_sq()

    def split_box(tag, pay):
        if tag == "lat":
            seg, c_scale, yiv, tiv, chart = pay
            # choose relative width scaled by typical sensitivity: split y if y width > t width/2 else t
            wy, wt = yiv.hi - yiv.lo, tiv.hi - tiv.lo
            if wy > wt / 4:
                ym = (yiv.lo + yiv.hi) / 2
                return [(tag, (seg, c_scale, IV(yiv.lo, ym), tiv, chart)), (tag, (seg, c_scale, IV(ym, yiv.hi), tiv, chart))]
            tm = (tiv.lo + tiv.hi) / 2
            return [(tag, (seg, c_scale, yiv, IV(tiv.lo, tm), chart)), (tag, (seg, c_scale, yiv, IV(tm, tiv.hi), chart))]
        if tag in ("cap", "topflat"):
            yp, riv, tiv, chart = pay
            if (riv.hi - riv.lo) > (tiv.hi - tiv.lo) / 2:
                rm = (riv.lo + riv.hi) / 2
                return [(tag, (yp, IV(riv.lo, rm), tiv, chart)), (tag, (yp, IV(rm, riv.hi), tiv, chart))]
            tm = (tiv.lo + tiv.hi) / 2
            return [(tag, (yp, riv, IV(tiv.lo, tm), chart)), (tag, (yp, riv, IV(tm, tiv.hi), chart))]
        if tag == "ctop":
            xiv, yiv, ziv = pay
            # split x or z (z is widest initially; split z first to shrink z thickness, or x for T width)
            wx, wz = xiv.hi - xiv.lo, ziv.hi - ziv.lo
            if wz > wx * D:
                zm = (ziv.lo + ziv.hi) / 2
                # Keep yiv from parent? Parent yiv was T interval for full xiv; narrowing z doesn't narrow T. Sub-boxes still contain all patch points of box (superset cover).
                return [(tag, (xiv, yiv, IV(ziv.lo, zm))), (tag, (xiv, yiv, IV(zm, ziv.hi)))]
            xm = (xiv.lo + xiv.hi) / 2
            t1 = T_iv(IV(xiv.lo, xm))
            t2 = T_iv(IV(xm, xiv.hi))
            # T(x) for x in child interval is within [t.lo,t.hi] and within [yT_min,yT_max] -> intersection exact
            y1 = IV(max(t1.lo, yT_min), min(t1.hi, yT_max))
            y2 = IV(max(t2.lo, yT_min), min(t2.hi, yT_max))
            return [(tag, (IV(xiv.lo, xm), y1, ziv)), (tag, (IV(xm, xiv.hi), y2, ziv))]

    # Verified witness upper bound search
    best_ub = None
    best_ub_q = None
    best_ub_eq = False

    def try_witness(q):
        nonlocal best_ub, best_ub_q
        in_O, on_b = member_predicates(part_id, q)
        if not on_b:
            return None
        d2 = sum((q[i] - p[i]) ** 2 for i in range(3))
        if best_ub is None or d2 < best_ub:
            best_ub = d2
            best_ub_q = q
        return d2

    taus = [F(i, 16) for i in range(-16, 17)] + [F(3, 2), F(-3, 2), F(5, 2), F(-5, 2), F(4), F(-4)]
    if witness_grid:
        for yk in R_KNOTS:
            scales = [F(1), F(93, 100)] if part_id == 6 else [F(86, 100)]
            # skip knot outside lateral y range
            if part_id == 6 and not (F(-3, 10) <= yk <= F(1, 2)):
                continue
            if part_id == 7 and not (F(-285, 1000) <= yk <= F(47, 100)):
                continue
            for cs in scales:
                for t in taus:
                    try_witness(lateral_point_at_knot(yk, t, cs))
        # flat caps rational sample points
        # SHELL bottom ring & top ring: rational rho-like via scaled (r rational, tau rational)
        for yp, rlist in ((F(-3, 10), [F(93, 100) + F(7, 100) * F(i, 8) for i in range(9)]),
                          (F(1, 2), [F(93, 100) + F(7, 100) * F(i, 8) for i in range(9)])) if part_id == 6 else (
                          (F(-285, 1000), [F(86, 100) * F(i, 8) for i in range(9)]),
                          (F(47, 100), [F(86, 100) * F(i, 8) for i in range(9)])):
            Rb = R_point_iv(yp)
            for rv in rlist:
                for t in taus[:25]:
                    # exact q coordinates if Rb rational; else compute rational approximations inside disk/ring and verify
                    try:
                        Rx = R_exact_rational_at_y(yp)
                    except ValueError:
                        Rx = None
                    if Rx is not None:
                        Rc = Rx * rv
                        den = 1 + t * t
                        qx = Rc * (1 - t * t) / den if True else None
                        # tau here is ellipse angle tau, radial scale rv already in Rc — don't double apply cos
                        cc, ss = trig_interval(IV(t), "R")
                        # use exact formulas:
                        cval = (1 - t * t) / den
                        sval = 2 * t / den
                        q = (Rc * cval, yp, D * Rc * sval)
                        try_witness(q)
                    else:
                        # inner bottom y=-0.285: choose rational x,z directly inside interval-verified disk rho<=0.86
                        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
                        # use rational upper bound R_hi * rv * c as candidate point? Must be inside disk: multiply by Rb.lo lower bound!
                        Rc_lo = Rb.lo * rv
                        q = (Rc_lo * c, yp, D * Rc_lo * s)
                        # verify inside disk with R_lo lower bound on R and rho<=0.86 -> exact check below in member_predicates? member uses R_interval; direct check:
                        num2 = q[0] ** 2 + q[2] ** 2 / D2
                        if num2 <= (F(86, 100) * Rb.lo) ** 2:
                            # on bottom plane y=-0.285 and rho<=0.86 (strict interval not needed, exact rational inequality num2 <= c² R_lo² proves rho<=0.86)
                            d2 = (q[0] - px) ** 2 + (q[1] - py) ** 2 + (q[2] - pz) ** 2
                            if best_ub is None or d2 < best_ub:
                                best_ub = d2
                                best_ub_q = q
        # curved top rational x samples
        c_out_f = F(1) if part_id == 6 else F(86, 100)
        c_in_f = F(93, 100) if part_id == 6 else F(0)
        for ix in range(-12, 13):
            xq = F(ix, 40)  # rational x
            Tx = T_exact(xq)
            if Tx > F(1, 2) or (part_id == 7 and Tx > F(47, 100)):
                continue
            Rx = R_exact_rational_at_y(Tx)  # T in segment 1 -> exact rational!
            # sample rational z candidates within annulus/disk on curved top
            for zr in range(-20, 21):
                zq = D * c_out_f * Rx * F(zr, 20)
                q = (xq, Tx, zq)
                rho2 = (q[0] * q[0] + q[2] * q[2] / D2) / (Rx * Rx)
                if not (c_in_f * c_in_f <= rho2 <= c_out_f * c_out_f):
                    continue
                try_witness(q)

    # Interval-certified algebraic parametric witnesses on lateral patches:
    # q is the EXACT real point (c R(y) C(t), y, D c R(y) S(t)) for rational y and rational t.
    # Although q's coordinates are algebraic, C(t)^2+S(t)^2=1 holds identically in R, so q lies exactly on rho=c.
    # If y in [Y0,Y1] and y <= T_iv(xiv).lo, then q is inside Omega domain and on rho=c -> q in partial Omega.
    # Its squared distance to p lies in exact rational interval d2_iv, hence d_min^2 <= d2_iv.hi (sound UB).
    r_cache = {}
    ts_cache = {}

    def consider_lat_param(c_scale, Y0, Y1, y, t, chart):
        yk = (c_scale, y)
        if yk not in r_cache:
            seg = next(s for s in SEGMENTS if s[0] <= y <= s[1])
            r_cache[yk] = R_iv_on_segment(seg, IV(y)) * c_scale
        Rv = r_cache[yk]
        tk = (t, chart)
        if tk not in ts_cache:
            den = 1 + t * t
            cc = (1 - t * t) / den if chart == "R" else (t * t - 1) / den
            ss = 2 * t / den
            ts_cache[tk] = (IV(cc), IV(ss))
        civ, siv = ts_cache[tk]
        xiv = Rv * civ
        ziv = IV(D) * Rv * siv
        if y < Y0 or y > Y1:
            return
        # T(x) interval over x in xiv: sound lower bound on T(x_actual)
        try:
            tlo_x = T_iv(xiv).lo
        except Exception:
            return
        if y > tlo_x:
            return
        d2iv = (xiv - IV(px)).sq() + (IV(y - py)).sq() + (ziv - IV(pz)).sq()
        if best_ub_d2_list_append(d2iv.hi):
            pass

    def best_ub_d2_list_append(val):
        nonlocal best_ub
        # val is rational upper bound on squared distance of ONE exact patch point
        if best_ub is None or val < best_ub:
            best_ub = val
            best_ub_q = None  # witness is parametric exact point, upper bound interval recorded
        return True

    if part_id == 6:
        lat_y_specs = [(F(1), F(-3, 10), F(1, 2)), (F(93, 100), F(-3, 10), F(1, 2))]
    else:
        lat_y_specs = [(F(86, 100), F(-285, 1000), F(47, 100))]
    dense_taus = [F(i, 8) for i in range(-8, 9)] + [F(3, 2), F(-3, 2), F(2), F(-2), F(3), F(-3)]
    for cs, Y0, Y1 in lat_y_specs:
        # sample 12 rational y values per segment (including endpoints)
        cuts = sorted(set([Y0, Y1] + [k for k in R_KNOTS if Y0 < k < Y1]))
        ys = set()
        for a, b in zip(cuts, cuts[1:]):
            for j in range(13):
                ys.add(a + (b - a) * F(j, 12))
        for y in sorted(ys):
            for chart in ("R", "L"):
                for t in dense_taus:
                    consider_lat_param(cs, Y0, Y1, y, t, chart)

    # Heap init (no boxes ever dropped -> active partition covers ALL initial parameter boxes forever)
    heap = []
    seq = 0
    for tag, pay in boxes:
        lb = eval_lb(tag, pay)
        heapq.heappush(heap, (lb, seq, tag, pay))
        seq += 1

    lb0 = heap[0][0]
    # Early decisions & loop
    splits = 0
    pop_count = 0
    for it in range(max_splits + 1):
        global_lb = heap[0][0]
        # 1) strict near=true certificate
        if best_ub is not None and best_ub < delta2:
            return {
                "status": "OK", "cmp": -1, "near": True, "part_id": part_id,
                "certificate": "verified_boundary_witness_d2_lt_delta2",
                "d2_witness": str(best_ub), "lb_d2": str(global_lb), "ub_d2": str(best_ub),
                "witness_q": [str(v) for v in best_ub_q],
                "splits": splits, "heap_size": len(heap),
                "duration_s": round(time.perf_counter() - t_start, 6),
            }
        # 2) strict near=false / cmp=+1 certificate
        if global_lb > delta2:
            return {
                "status": "OK", "cmp": 1, "near": False, "part_id": part_id,
                "certificate": "global_lb_gt_delta2",
                "lb_d2": str(global_lb), "ub_d2": str(best_ub) if best_ub is not None else None,
                "splits": splits, "heap_size": len(heap),
                "duration_s": round(time.perf_counter() - t_start, 6),
            }
        # 3) exact tie certificate: global LB == delta² AND verified boundary witness with d² == delta²
        if best_ub is not None and best_ub == delta2 and global_lb == delta2:
            return {
                "status": "OK", "cmp": 0, "near": True, "part_id": part_id,
                "certificate": "global_lb_eq_witness_d2_eq_delta2",
                "lb_d2": str(global_lb), "ub_d2": str(best_ub),
                "witness_q": [str(v) for v in best_ub_q],
                "splits": splits, "heap_size": len(heap),
                "duration_s": round(time.perf_counter() - t_start, 6),
            }
        if splits >= max_splits:
            break
        lb, _, tag, pay = heapq.heappop(heap)
        pop_count += 1
        # Pop without splitting would remove cover! Always split into children covering parent (or push back unchanged).
        children = split_box(tag, pay)
        # Sanity: if split degenerate (children == parent), push back and mark non-splittable? With Fraction midpoint always l<m<u so width halves.
        for ctag, cpay in children:
            clb = eval_lb(ctag, cpay)
            assert clb >= lb, "child lb smaller than parent lb (interval arithmetic bug)"
            heapq.heappush(heap, (clb, seq, ctag, cpay))
            seq += 1
        splits += 1

    global_lb = heap[0][0] if heap else F(10 ** 9)
    # Also derive certified LB on cmp>δ and cmp<δ possibilities from [global_lb, best_ub] interval vs delta²
    return {
        "status": "UNRESOLVED_BUDGET",
        "cmp": None, "near": None, "part_id": part_id,
        "certificate": None,
        "lb_d2": str(global_lb),
        "ub_d2": str(best_ub) if best_ub is not None else None,
        "witness_q": [str(v) for v in best_ub_q] if best_ub_q else None,
        "lb_minus_delta2_sign": 1 if global_lb > delta2 else (-1 if global_lb < delta2 else 0),
        "ub_minus_delta2": str(best_ub - delta2) if best_ub is not None else None,
        "splits": splits, "heap_size": len(heap),
        "duration_s": round(time.perf_counter() - t_start, 6),
    }
