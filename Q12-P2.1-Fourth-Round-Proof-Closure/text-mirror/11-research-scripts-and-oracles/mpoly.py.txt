# -*- coding: utf-8 -*-
"""Sparse multivariate polynomials over Q: dict {exp_tuple: Fraction} in fixed variable order."""
from fractions import Fraction as F


def clean(d):
    return {k: v for k, v in d.items() if v != 0}


def const(c, nvars):
    c = F(c)
    return {(0,) * nvars: c} if c != 0 else {}


def var(i, nvars):
    e = [0] * nvars
    e[i] = 1
    return {tuple(e): F(1)}


def add(a, b):
    out = dict(a)
    for k, v in b.items():
        nv = out.get(k, F(0)) + v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def neg(a):
    return {k: -v for k, v in a.items()}


def sub(a, b):
    return add(a, neg(b))


def scale(a, s):
    s = F(s)
    if s == 0:
        return {}
    return {k: v * s for k, v in a.items()}


def mul(a, b):
    if not a or not b:
        return {}
    out = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            out[k] = out.get(k, F(0)) + va * vb
    return clean(out)


def pow_(a, n):
    nvars = len(next(iter(a.keys()), (0,))) if a else 1
    out = const(1, nvars)
    base = a
    while n:
        if n & 1:
            out = mul(out, base)
        base = mul(base, base)
        n >>= 1
    return out


def deriv(a, i):
    out = {}
    for k, v in a.items():
        if k[i] > 0:
            e = list(k)
            e[i] -= 1
            out[tuple(e)] = out.get(tuple(e), F(0)) + v * k[i]
    return clean(out)


def subst(a, idx_val):
    """Substitute variable index idx -> exact Fraction value."""
    out = {}
    for k, v in a.items():
        e = list(k)
        val = v
        if k[idx_val[0]] != 0:
            val = v * (idx_val[1] ** k[idx_val[0]])
        e[idx_val[0]] = 0
        kk = tuple(e)
        out[kk] = out.get(kk, F(0)) + val
    return clean(out)


def eval_all(a, values):
    """Evaluate all variables at given tuple of Fraction values -> exact Fraction."""
    s = F(0)
    for k, v in a.items():
        t = v
        for exp, x in zip(k, values):
            if exp:
                t *= x ** exp
        s += t
    return s


def to_univariate_v(a):
    """Extract univariate polynomial in variable index 0 (v), asserting all other exponents 0."""
    p = {}
    for k, v in a.items():
        assert all(e == 0 for e in k[1:]), "polynomial still depends on other variables"
        p[k[0]] = v
    if not p:
        return [F(0)]
    n = max(p)
    return [p.get(i, F(0)) for i in range(n + 1)]


def max_deg_var(a, i):
    return max((k[i] for k in a.keys()), default=0)
