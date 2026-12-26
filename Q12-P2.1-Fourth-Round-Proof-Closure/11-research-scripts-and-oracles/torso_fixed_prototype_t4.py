# -*- coding: utf-8 -*-
"""T4 root-cause-fixed TORSO research comparator (independent implementation).

Independence statement:
- Zero imports from any R2/T3 module or from torso_oracle_t4.py. Pure standard library Fraction + heapq.
- Core geometric parameterization differs from T4 oracle:
  * lateral surface: CARTESIAN (y,z) projection with exact sqrt branch x = +/- sqrt(c^2 R(y)^2 - (z/D)^2),
    whereas oracle uses rational Weierstrass angle t=tan(theta/2) charts.
  * flat caps: (rad,u,v) square-grid cover of unit circle in (u,v) in [-1,1]^2,
    whereas oracle uses polar-radial (r,t) charts.
  * curved top: (x,z) rectangular boxes with T(x) interval evaluation.
- Root-cause fixes relative to R2 q12_exact_prototype.py / vendor/torso_exact.py:
  1. NO phantom seam radii: R(y) is evaluated from the 5 canonical ascending segments only;
     exact knot radii are r0 at segment start and r0+rc at segment end (continuity asserted).
  2. NO kappa normal-foot denominators AN/D2AN and NO "denominator zero" AssertionError:
     squared-distance lower bounds and interval witnesses never divide by a geometric denominator.
  3. NO point_roots omission / skip-without-counter / single-prime squarefree bailout:
     no resultant is used; every closed patch is covered by a partition of parameter boxes.
  4. NO symmetry-plane special branch: coordinate axes are ordinary interior points of the cover.
  5. NO D-factor omission in ellipse z coordinate: z = D*c*R(y)*sin(theta), D=31/50.
  6. NO upper-bound-only cmp=0: cmp=0 requires global_lb == delta^2 AND best_ub == delta^2.
  7. NO silent candidate dropping: all initial boxes are partitioned, never discarded from cover;
     pruning only removes boxes with certified lb > delta^2 during the final global decision.
  8. Certified algebraic parametric witnesses (exact real point with rational interval enclosure
     of its squared distance + rational proof of domain inclusion) support cmp=-1 on curved surfaces.

Semantics: cmp = sign_exact(min_{q in partial Omega} ||p-q||^2 - delta^2); near = (cmp <= 0).
No epsilon, no tolerance fallback; budget exhaustion returns UNRESOLVED_BUDGET with near=None, cmp=None.
"""
from fractions import Fraction as F
import heapq
import sys
import time

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

D = F(31, 50)
D2 = D * D
# Canonical ascending segments (a, b, r0, rc, q, p): R(y)=r0+rc*(S(u))^(q/p), u=(y-a)/(b-a), S(u)=u^2(3-2u).
SEGMENTS = [
    (F(-3, 10), F(-3, 25), F(17, 200), F(73, 1000), 17, 20),
    (F(-3, 25), F(1, 50), F(79, 500), F(-9, 500), 1, 1),
    (F(1, 50), F(9, 50), F(7, 50), F(3, 100), 1, 1),
    (F(9, 50), F(17, 50), F(17, 100), F(27, 500), 9, 10),
    (F(17, 50), F(1, 2), F(28, 125), F(-7, 250), 1, 1),
]
assert all(SEGMENTS[i][2] + SEGMENTS[i][3] == SEGMENTS[i + 1][2] for i in range(4)), "R continuity"
KNOTS = [s[0] for s in SEGMENTS] + [SEGMENTS[-1][1]]
KNOT_R = {s[0]: s[2] for s in SEGMENTS}
KNOT_R[SEGMENTS[-1][1]] = SEGMENTS[-1][2] + SEGMENTS[-1][3]
RMAX = max(KNOT_R.values())


class Ival:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = F(lo)
        self.hi = self.lo if hi is None else F(hi)
        if self.lo > self.hi:
            raise ValueError("bad Ival")

    def __add__(self, o):
        o = o if isinstance(o, Ival) else Ival(o)
        return Ival(self.lo + o.lo, self.hi + o.hi)

    __radd__ = __add__

    def __neg__(self):
        return Ival(-self.hi, -self.lo)

    def __sub__(self, o):
        o = o if isinstance(o, Ival) else Ival(o)
        return Ival(self.lo - o.hi, self.hi - o.lo)

    def __rsub__(self, o):
        return Ival(o) - self

    def __mul__(self, o):
        o = o if isinstance(o, Ival) else Ival(o)
        vs = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Ival(min(vs), max(vs))

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Ival) else Ival(o)
        if o.lo <= 0 <= o.hi:
            raise ZeroDivisionError("Ival division crossing zero")
        return self * Ival(F(1) / o.hi, F(1) / o.lo)

    def sq(self):
        if self.lo <= 0 <= self.hi:
            return Ival(F(0), max(self.lo * self.lo, self.hi * self.hi))
        a, b = self.lo * self.lo, self.hi * self.hi
        return Ival(min(a, b), max(a, b))

    def min_sq(self):
        return self.sq().lo

    def width(self):
        return self.hi - self.lo


def smooth_s(u):
    return u * u * (3 - 2 * u)


def smooth_iv(uiv):
    lo = max(F(0), min(F(1), uiv.lo))
    hi = max(F(0), min(F(1), uiv.hi))
    slo, shi = smooth_s(lo), smooth_s(hi)
    return Ival(min(slo, shi), max(slo, shi))


def pow_root_iv(siv, q, p, iters=64):
    slo = max(F(0), min(F(1), siv.lo))
    shi = max(F(0), min(F(1), siv.hi))
    sl, sh = slo ** q, shi ** q
    # Exact endpoints: bisection otherwise converges to but never reaches 0/1,
    # producing a spurious 2^-64 radius that prevents exact tie certification.
    if sl == 0:
        wl = F(0)
    elif sl == 1:
        wl = F(1)
    else:
        a, b = F(0), F(1)
        for _ in range(iters):
            m = (a + b) / 2
            if m ** p <= sl:
                a = m
            else:
                b = m
        wl = a
    if sh == 0:
        wh = F(0)
    elif sh == 1:
        wh = F(1)
    else:
        a2, b2 = F(0), F(1)
        for _ in range(iters):
            m = (a2 + b2) / 2
            if m ** p >= sh:
                b2 = m
            else:
                a2 = m
        wh = b2
    assert wl ** p <= sl and wh ** p >= sh and 0 <= wl <= wh <= 1
    return Ival(wl, wh)


def sqrt_iv_nonneg(lo, hi, iters=64):
    lo = max(F(0), lo)
    hi = max(lo, hi)
    if lo == 0:
        a = F(0)
    elif lo == 1:
        a = F(1)
    else:
        a, b = F(0), max(F(1), hi)
        for _ in range(iters):
            m = (a + b) / 2
            if m * m <= lo:
                a = m
            else:
                b = m
    if hi == 0:
        b2 = F(0)
    elif hi == 1:
        b2 = F(1)
    else:
        a2, b2 = F(0), max(F(1), hi)
        for _ in range(iters):
            m = (a2 + b2) / 2
            if m * m >= hi:
                b2 = m
            else:
                a2 = m
    assert a * a <= lo and b2 * b2 >= hi and 0 <= a <= b2
    return Ival(a, b2)


def seg_for_y(y):
    for s in SEGMENTS:
        if s[0] <= y <= s[1]:
            return s
    raise ValueError("y outside torso range")


def R_iv(seg, yiv):
    a, b, r0, rc, q, p = seg
    uiv = Ival((yiv.lo - a) / (b - a), (yiv.hi - a) / (b - a))
    siv = smooth_iv(uiv)
    wiv = pow_root_iv(siv, q, p)
    return Ival(r0) + Ival(rc) * wiv


def R_exact_at_knot(y):
    if y in KNOT_R:
        return KNOT_R[y]
    raise ValueError("not a knot")


def T_exact(x):
    t = (abs(x) - F(7, 200)) / (F(13, 50) - F(7, 200))
    t = max(F(0), min(F(1), t))
    return F(1, 2) - F(3, 40) * smooth_s(t)


def T_iv(xiv):
    ax_lo = F(0) if xiv.lo <= 0 <= xiv.hi else min(abs(xiv.lo), abs(xiv.hi))
    ax_hi = max(abs(xiv.lo), abs(xiv.hi))
    siv = smooth_iv(Ival((ax_lo - F(7, 200)) / (F(13, 50) - F(7, 200)),
                         (ax_hi - F(7, 200)) / (F(13, 50) - F(7, 200))))
    return Ival(F(1, 2) - F(3, 40) * siv.hi, F(1, 2) - F(3, 40) * siv.lo)


def pyth_uv(t):
    den = 1 + t * t
    return ((1 - t * t) / den, 2 * t / den)


def torso_fixed_near(part_id, p, delta, max_splits=30000, witness_density=1):
    """Certified comparator for part 6/7. Returns status/cmp/near and exact certificate data."""
    if part_id not in (6, 7):
        raise ValueError("part_id must be 6 or 7")
    px, py, pz = (F(v) for v in p)
    delta = F(delta)
    if delta <= 0:
        raise ValueError("delta > 0 required")
    delta2 = delta * delta
    t0 = time.perf_counter()

    if part_id == 6:
        lat_cfg = [(F(1), F(-3, 10), F(1, 2)), (F(93, 100), F(-3, 10), F(1, 2))]
        cap_lo, cap_hi = F(93, 100), F(1)
        ctop_in, ctop_out = F(93, 100), F(1)
        ybot, ytopflat, ytop = F(-3, 10), F(1, 2), F(1, 2)
        inner = False
    else:
        lat_cfg = [(F(86, 100), F(-285, 1000), F(47, 100))]
        cap_lo, cap_hi = F(0), F(86, 100)
        ctop_in, ctop_out = F(0), F(86, 100)
        ybot, ytopflat, ytop = F(-285, 1000), F(47, 100), F(47, 100)
        inner = True

    boxes = []
    # lateral (y,z) sqrt branches
    for c, Y0, Y1 in lat_cfg:
        Zmax = D * c * RMAX
        for seg in SEGMENTS:
            a, b = seg[0], seg[1]
            if b < Y0 or a > Y1:
                continue
            ya, yb = max(a, Y0), min(b, Y1)
            for iy in range(4):
                yl = ya + (yb - ya) * F(iy, 4)
                yh = ya + (yb - ya) * F(iy + 1, 4)
                for iz in range(4):
                    zl = -Zmax + 2 * Zmax * F(iz, 4)
                    zh = -Zmax + 2 * Zmax * F(iz + 1, 4)
                    for sgn in (1, -1):
                        boxes.append(("lat", (seg, c, Y0, Y1, Ival(yl, yh), Ival(zl, zh), sgn)))

    # flat caps: (rad, u, v) square-grid cover of unit circle in (u,v)
    for yp in (ybot, ytopflat):
        for ir in range(3):
            rlo = cap_lo + (cap_hi - cap_lo) * F(ir, 3)
            rhi = cap_lo + (cap_hi - cap_lo) * F(ir + 1, 3)
            for iu in range(4):
                ulo = -1 + F(iu, 2)
                uhi = -1 + F(iu + 1, 2)
                for iv in range(4):
                    vlo = -1 + F(iv, 2)
                    vhi = -1 + F(iv + 1, 2)
                    boxes.append(("cap", (yp, Ival(rlo, rhi), Ival(ulo, uhi), Ival(vlo, vhi))))

    # curved top (x,z) boxes with y=T(x)
    Xmax = ctop_out * RMAX
    Zmax_c = D * Xmax
    Tmin, Tmax = F(17, 40), (F(47, 100) if inner else F(1, 2))
    for ix in range(10):
        xl = -Xmax + 2 * Xmax * F(ix, 10)
        xh = -Xmax + 2 * Xmax * F(ix + 1, 10)
        tiv = T_iv(Ival(xl, xh))
        ylo = max(tiv.lo, Tmin)
        yhi = min(tiv.hi, Tmax)
        if ylo <= yhi:
            for iz in range(4):
                zl = -Zmax_c + 2 * Zmax_c * F(iz, 4)
                zh = -Zmax_c + 2 * Zmax_c * F(iz + 1, 4)
                boxes.append(("ctop", (Ival(xl, xh), Ival(ylo, yhi), Ival(zl, zh))))

    def eval_lb(tag, pay):
        if tag == "lat":
            seg, c, Y0, Y1, yiv, ziv, sgn = pay
            Rv = R_iv(seg, yiv) * Ival(c)
            rem = Rv.sq() - (ziv / Ival(D)).sq()
            xr = sqrt_iv_nonneg(max(F(0), rem.lo), max(F(0), rem.hi))
            xiv = xr if sgn > 0 else -xr
            return (xiv - Ival(px)).min_sq() + (yiv - Ival(py)).min_sq() + (ziv - Ival(pz)).min_sq()
        if tag == "cap":
            yp, riv, uiv, viv = pay
            seg = seg_for_y(yp)
            Rv = R_iv(seg, Ival(yp))
            xiv = Rv * riv * uiv
            ziv = Ival(D) * Rv * riv * viv
            return (xiv - Ival(px)).min_sq() + (Ival(yp) - Ival(py)).min_sq() + (ziv - Ival(pz)).min_sq()
        if tag == "ctop":
            xiv, yiv, ziv = pay
            return (xiv - Ival(px)).min_sq() + (yiv - Ival(py)).min_sq() + (ziv - Ival(pz)).min_sq()
        raise ValueError(tag)

    def split_box(tag, pay):
        if tag == "lat":
            seg, c, Y0, Y1, yiv, ziv, sgn = pay
            wy, wz = (yiv.hi - yiv.lo) / (Y1 - Y0), (ziv.hi - ziv.lo) / (2 * D * c * RMAX)
            if wy >= wz:
                m = (yiv.lo + yiv.hi) / 2
                return [("lat", (seg, c, Y0, Y1, Ival(yiv.lo, m), ziv, sgn)),
                        ("lat", (seg, c, Y0, Y1, Ival(m, yiv.hi), ziv, sgn))]
            m = (ziv.lo + ziv.hi) / 2
            return [("lat", (seg, c, Y0, Y1, yiv, Ival(ziv.lo, m), sgn)),
                    ("lat", (seg, c, Y0, Y1, yiv, Ival(m, ziv.hi), sgn))]
        if tag == "cap":
            yp, riv, uiv, viv = pay
            wr, wu, wv = (riv.hi - riv.lo) / (cap_hi - cap_lo), (uiv.hi - uiv.lo) / 2, (viv.hi - viv.lo) / 2
            if wr >= wu and wr >= wv:
                m = (riv.lo + riv.hi) / 2
                return [("cap", (yp, Ival(riv.lo, m), uiv, viv)), ("cap", (yp, Ival(m, riv.hi), uiv, viv))]
            if wu >= wv:
                m = (uiv.lo + uiv.hi) / 2
                return [("cap", (yp, riv, Ival(uiv.lo, m), viv)), ("cap", (yp, riv, Ival(m, uiv.hi), viv))]
            m = (viv.lo + viv.hi) / 2
            return [("cap", (yp, riv, uiv, Ival(viv.lo, m))), ("cap", (yp, riv, uiv, Ival(m, viv.hi)))]
        if tag == "ctop":
            xiv, yiv, ziv = pay
            wx, wz = (xiv.hi - xiv.lo) / (2 * Xmax), (ziv.hi - ziv.lo) / (2 * Zmax_c)
            if wz >= wx:
                m = (ziv.lo + ziv.hi) / 2
                return [("ctop", (xiv, yiv, Ival(ziv.lo, m))), ("ctop", (xiv, yiv, Ival(m, ziv.hi)))]
            m = (xiv.lo + xiv.hi) / 2
            ch = []
            for xa, xb in ((xiv.lo, m), (m, xiv.hi)):
                tiv = T_iv(Ival(xa, xb))
                ylo, yhi = max(tiv.lo, Tmin), min(tiv.hi, Tmax)
                if ylo <= yhi:
                    ch.append(("ctop", (Ival(xa, xb), Ival(ylo, yhi), ziv)))
                else:
                    ch.append(("ctop", (Ival(xa, xb), Ival(ylo, ylo), ziv)))
            return ch
        raise ValueError(tag)

    # Certified algebraic parametric witnesses (exact real point q on patch + rational UB on d(q,p)^2)
    best_ub = None
    witness_info = None
    rcache = {}

    def update_ub(ub, info):
        nonlocal best_ub, witness_info
        if ub is not None and (best_ub is None or ub < best_ub):
            best_ub = ub
            witness_info = info

    def consider_lat(c, Y0, Y1, y, t, pyth):
        seg = seg_for_y(y)
        key = (seg, y)
        if key not in rcache:
            rcache[key] = R_iv(seg, Ival(y)) * Ival(c)
        Rv = rcache[key]
        u, v = pyth
        xiv = Rv * Ival(u)
        ziv = Ival(D) * Rv * Ival(v)
        if y < Y0 or y > Y1:
            return
        if y > T_iv(xiv).lo:
            return
        d2iv = (xiv - Ival(px)).sq() + Ival(y - py).sq() + (ziv - Ival(pz)).sq()
        update_ub(d2iv.hi, {"kind": "lat_param", "y": str(y), "c": str(c), "u": str(u), "v": str(v), "d2_hi": str(d2iv.hi)})

    ts = [F(i, 8) for i in range(-8, 9)] + [F(3, 2), F(-3, 2), F(3), F(-3)]
    for c, Y0, Y1 in lat_cfg:
        ys = set()
        for seg in SEGMENTS:
            a, b = seg[0], seg[1]
            if b < Y0 or a > Y1:
                continue
            ya, yb = max(a, Y0), min(b, Y1)
            for j in range(9 * witness_density):
                ys.add(ya + (yb - ya) * F(j, 9 * witness_density))
        for y in sorted(ys):
            for t in ts:
                u, v = pyth_uv(t)
                consider_lat(c, Y0, Y1, y, t, (u, v))
                consider_lat(c, Y0, Y1, y, t, (-u, v))

    for yp in (ybot, ytopflat):
        Rv = R_iv(seg_for_y(yp), Ival(yp))
        for ir in range(4 * witness_density + 1):
            rad = cap_lo + (cap_hi - cap_lo) * F(ir, 4 * witness_density)
            for t in ts[:17]:
                u, v = pyth_uv(t)
                for uu in (u, -u):
                    xiv = Rv * Ival(rad * uu)
                    ziv = Ival(D) * Rv * Ival(rad * v)
                    if yp > T_iv(xiv).lo:
                        continue
                    d2iv = (xiv - Ival(px)).sq() + Ival(yp - py).sq() + (ziv - Ival(pz)).sq()
                    update_ub(d2iv.hi, {"kind": "cap_param", "y": str(yp), "rad": str(rad), "u": str(uu), "v": str(v), "d2_hi": str(d2iv.hi)})

    # Curved top exact rational witnesses
    for ix in range(-14 * witness_density, 14 * witness_density + 1):
        xq = F(ix, 40)
        yq = T_exact(xq)
        if yq > Tmax or yq < Tmin:
            continue
        Rv = R_iv(seg_for_y(yq), Ival(yq))
        for iz in range(-18, 19):
            zq = D * ctop_out * Rv.hi * F(iz, 18)
            num = xq * xq + zq * zq / D2
            if ctop_in > 0:
                if num < ctop_in * ctop_in * Rv.hi * Rv.hi or num > ctop_out * ctop_out * Rv.lo * Rv.lo:
                    continue
            else:
                if num > ctop_out * ctop_out * Rv.lo * Rv.lo:
                    continue
            d2 = (xq - px) ** 2 + (yq - py) ** 2 + (zq - pz) ** 2
            update_ub(d2, {"kind": "ctop_exact", "x": str(xq), "y": str(yq), "z": str(zq), "d2": str(d2)})

    heap = []
    seq = 0
    for tag, pay in boxes:
        heapq.heappush(heap, (eval_lb(tag, pay), seq, tag, pay))
        seq += 1
    splits = 0
    for it in range(max_splits + 1):
        lb = heap[0][0]
        if best_ub is not None and best_ub < delta2:
            return {"part_id": part_id, "status": "OK", "cmp": -1, "near": True,
                    "certificate": "verified_patch_point_UB_lt_delta2", "lb_d2": str(lb), "ub_d2": str(best_ub),
                    "witness": witness_info, "splits": splits, "duration_s": round(time.perf_counter() - t0, 6)}
        if lb > delta2:
            return {"part_id": part_id, "status": "OK", "cmp": 1, "near": False,
                    "certificate": "global_lb_gt_delta2", "lb_d2": str(lb), "ub_d2": str(best_ub),
                    "splits": splits, "duration_s": round(time.perf_counter() - t0, 6)}
        if best_ub is not None and best_ub == delta2 and lb == delta2:
            return {"part_id": part_id, "status": "OK", "cmp": 0, "near": True,
                    "certificate": "global_lb_eq_UB_eq_delta2_squeeze", "lb_d2": str(lb), "ub_d2": str(best_ub),
                    "witness": witness_info, "splits": splits, "duration_s": round(time.perf_counter() - t0, 6)}
        if splits >= max_splits:
            break
        lb0, _, tag, pay = heapq.heappop(heap)
        for ctag, cpay in split_box(tag, pay):
            clb = eval_lb(ctag, cpay)
            assert clb >= lb0, "child lb smaller than parent lb (interval arithmetic bug)"
            heapq.heappush(heap, (clb, seq, ctag, cpay))
            seq += 1
        splits += 1
    return {"part_id": part_id, "status": "UNRESOLVED_BUDGET", "cmp": None, "near": None,
            "certificate": None, "lb_d2": str(heap[0][0]), "ub_d2": str(best_ub),
            "splits": splits, "duration_s": round(time.perf_counter() - t0, 6)}
