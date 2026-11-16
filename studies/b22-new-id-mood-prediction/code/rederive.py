#!/usr/bin/env python3
# Blind re-derivation, task 756, project labB-b22. Written from analysis/plan.md only.
# Exploratory. Own routes: Kalman recursions for posteriors, Woodbury and eigen form for
# training marginals, count matrix times data for the bootstrap, normal equations for OLS.
# All grids are at compute_level 0 (the result file with the real level is not readable here).
import collections
import hashlib
import json
import os
import sys
import time

import numpy as np
import pandas as pd
from scipy import optimize, special, stats

import factoryplot

np.seterr(all="ignore")
T0 = time.time()
BUDGET = float(os.environ.get("FACTORY_SANDBOX_S", "21600"))
DS = "gbe-dryad-prr4xgxkk"
ROOT = "/data/" + DS
B = 2000
GRID = np.round(np.arange(1, 20) * 0.05, 2)
NG = len(GRID)
NS = 20
DELTA = 0.02
FLOOR = np.log(1e-300)
R = {}  # every derived number


def log(*a):
    print(f"[{time.time() - T0:8.0f}s]", *a, flush=True)


def left():
    return BUDGET - (time.time() - T0)


# ---------------------------------------------------------------- raw table
def find_table():
    p = os.path.join(ROOT, "subjData.tsv")
    if os.path.exists(p):
        return p
    found = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            found.append(os.path.join(d, f))
    hits = [f for f in found if "subjData" in os.path.basename(f) and ".tsv" in f]
    if not hits:
        sys.exit(f"INTEGRITY: table subjData.tsv not found. Files: {found[:30]}")
    return sorted(hits)[0]


def jparse(s):
    try:
        return json.loads(s)
    except Exception:
        try:
            return json.loads(s.replace("nan", "NaN"))
        except Exception:
            try:
                return float(s)
            except Exception:
                sys.exit(f"FORMAT: cannot parse cell, start of cell: {s[:300]!r}")


def num_list(s):
    a = np.array(jparse(s), dtype=float)
    return a.ravel()


def to_plays(parsed, nplay):
    """Return the list of play matrices (rows x 15) from a parsed data cell."""
    if isinstance(parsed, dict):
        sys.exit(f"FORMAT: data cell is a dict with keys {list(parsed)[:10]}")
    try:
        a = np.array(parsed, dtype=float)
    except (ValueError, TypeError):
        out = []
        for p in parsed:
            out.extend(to_plays(p, 1))
        return out
    a = np.squeeze(a) if a.ndim > 3 else a
    if a.ndim == 2:
        if a.shape[1] == 15:
            return [a]
        if a.shape[0] == 15:
            return [a.T]
    if a.ndim == 3:
        s = a.shape
        if s[1] == 15:
            if s[2] == nplay or s[0] != nplay:
                return [a[:, :, i] for i in range(s[2])]
            return [a[i, :, :].T for i in range(s[0])]
        if s[2] == 15:
            if s[0] == nplay or s[1] != nplay:
                return [a[i] for i in range(s[0])]
            return [a[:, i, :] for i in range(s[1])]
        if s[0] == 15:
            return [a[:, :, i].T for i in range(s[2])]
    sys.exit(f"FORMAT: data cell has shape {a.shape}, no axis of length 15")


def load():
    path = find_table()
    log("reading", path)
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)
    need = ["id", "age", "data", "dataHdr", "designVersion", "deviceType", "location", "timesPlayed"]
    for c in need:
        if c not in df.columns:
            sys.exit(f"INTEGRITY: planned column {c} missing. Columns: {list(df.columns)}")
    hdr = json.loads(df["dataHdr"].iloc[0])
    col = {}
    for c in ["certainValue", "winValue", "loseValue", "choseRisky", "outcome", "happiness", "startValue", "happinessRT"]:
        if c not in hdr:
            sys.exit(f"INTEGRITY: dataHdr has no column {c}: {hdr}")
        col[c] = hdr.index(c)

    # rating mask rule, fixed from the count of rating rows per play on a sample
    def masks(M):
        h = M[:, col["happiness"]]
        rt = M[:, col["happinessRT"]]
        st = M[:, col["startValue"]]
        return {
            "finite": np.isfinite(h),
            "rt": np.isfinite(h) & np.isfinite(rt) & (rt > 0),
            "start": np.isfinite(h) & np.isfinite(st),
            "nonzero": np.isfinite(h) & (h != 0),
        }

    cnt = {k: collections.Counter() for k in ["finite", "rt", "start", "nonzero"]}
    shapes = collections.Counter()
    tp_has1 = 0
    nsample = min(500, len(df))
    for i in range(nsample):
        tp = num_list(df["timesPlayed"].iloc[i])
        tp_has1 += int(np.any(tp == 1))
        for M in to_plays(jparse(df["data"].iloc[i]), len(tp)):
            shapes[M.shape] += 1
            for k, v in masks(M).items():
                cnt[k][int(v.sum())] += 1
    log("play shapes in sample", shapes.most_common(5))
    log("rating rows per play in sample", {k: v.most_common(3) for k, v in cnt.items()})
    log("sample share of ids with a timesPlayed == 1", tp_has1 / nsample)
    mode = None
    for k in ["finite", "rt", "start", "nonzero"]:
        tot = sum(cnt[k].values())
        if cnt[k][12] / tot > 0.9:
            mode = k
            break
    if mode is None:
        sys.exit(f"FORMAT: no rule gives 12 rating rows per play: { {k: v.most_common(3) for k, v in cnt.items()} }")
    log("rating row rule:", mode)
    use_counter = tp_has1 / nsample >= 0.5
    if not use_counter:
        log("timesPlayed has no 1 for most ids: falling back to the first play element")

    all_r = []
    rows = []
    fails = collections.Counter()
    before_mode = 0
    nan_outcome = 0
    for i in range(len(df)):
        tp = num_list(df["timesPlayed"].iloc[i])
        plays = to_plays(jparse(df["data"].iloc[i]), len(tp))
        for M in plays:
            all_r.append(M[masks(M)[mode], col["happiness"]])
        if use_counter:
            w = np.where(tp == 1)[0]
            if len(w) == 0:
                fails["no_first_play"] += 1
                continue
            ip = int(w[0])
        else:
            ip = 0
        if ip >= len(plays):
            fails["play_index_out_of_range"] += 1
            continue
        M = plays[ip]
        dv = num_list(df["designVersion"].iloc[i])
        dvv = dv[ip] if len(dv) > ip else (dv[0] if len(dv) else np.nan)
        dev = df["deviceType"].iloc[i].strip()
        if not np.isfinite(dvv) or dev in ("", "nan", "NaN", "null"):
            fails["design_or_device_missing"] += 1
            continue
        cert, win, lose = M[:, col["certainValue"]], M[:, col["winValue"]], M[:, col["loseValue"]]
        cho, outc = M[:, col["choseRisky"]], M[:, col["outcome"]]
        tm = np.isfinite(cert) & np.isfinite(win) & np.isfinite(lose) & np.isfinite(cho)
        tm &= (np.abs(np.nan_to_num(win)) + np.abs(np.nan_to_num(lose))) > 0
        rm = masks(M)[mode]
        if tm.sum() != 30:
            fails["not_30_trials"] += 1
            continue
        if rm.sum() != 12:
            fails["not_12_ratings"] += 1
            continue
        ridx = np.where(rm)[0]
        cum = np.cumsum(tm)
        if tm[ridx[0]] and not tm[ridx[-1]]:
            tc = cum[ridx] - tm[ridx].astype(int)  # rating stored before the trial on its row
            before_mode += 1
        else:
            tc = cum[ridx].copy()
            tc[0] = 0
        c, w_, l_, ch, o = cert[tm], win[tm], lose[tm], cho[tm], outc[tm]
        gam = ch == 1
        ev = np.where(gam, (w_ + l_) / 2.0, 0.0)
        cr = np.where(gam, 0.0, c)
        nan_outcome += int(np.sum(gam & ~np.isfinite(o)))
        rpe = np.where(gam & np.isfinite(o), o - ev, 0.0)
        s_id = df["id"].iloc[i]
        try:
            f = float(s_id)
            s_id = str(int(f)) if f == int(f) else s_id
        except ValueError:
            pass
        rows.append(
            dict(id=s_id, raw=M[ridx, col["happiness"]], X=np.c_[cr, ev, rpe] / 100.0, tc=tc, design=int(dvv), device=dev,
                 age=df["age"].iloc[i], loc=df["location"].iloc[i])
        )
    all_r = np.concatenate(all_r)
    smin, smax = float(np.min(all_r)), float(np.max(all_r))
    u = np.unique(np.round((all_r - smin) / (smax - smin), 6))
    steps = np.round(np.diff(u), 6)
    vals, c = np.unique(steps[steps > 0], return_counts=True)
    r = max(float(vals[np.argmax(c)]), 1e-4)
    log(f"scale min {smin} max {smax}, r {r}, distinct {len(u)}, exclusions {dict(fails)}")
    log(f"before-trial rating rows in {before_mode} plays, gamble trials with no outcome {nan_outcome}")
    tcs = np.array([x["tc"] for x in rows])
    log("trials before rating, mean per rating", np.round(tcs.mean(0), 2).tolist(), "share last==30", float(np.mean(tcs[:, -1] == 30)))
    return df.shape[0], rows, r, smin, smax


def sha_frac(seed, s):
    return int(hashlib.sha256((seed + ":" + s).encode()).hexdigest(), 16) / 2.0**256


def kernels(Xt, tc, g):
    n = Xt.shape[0]
    g = np.asarray(g, float).reshape(-1, 1) if np.ndim(g) else float(g)
    S = np.zeros((n, 31, 3))
    for t in range(30):
        S[:, t + 1] = g * S[:, t] + Xt[:, t]
    return S[np.arange(n)[:, None], tc]


def make_D(y, Xt, tc, r, logit_n=None):
    n = y.shape[0]
    L = np.c_[np.zeros(n), y[:, :-1]]
    first = np.zeros_like(y)
    first[:, 0] = 1.0
    return dict(y=y, K=[kernels(Xt, tc, g) for g in GRID], T=tc / 30.0, L=L, first=first, r=r, logit_n=logit_n, n=n)


def tf(x, n):
    if n is None:
        return x
    z = (x * (n - 1) + 0.5) / n
    return np.log(z / (1 - z))


def edges(y, r, n):
    lo, hi = y - r / 2.0, y + r / 2.0
    return np.where(lo <= 0, -np.inf, tf(lo, n)), np.where(hi >= 1, np.inf, tf(hi, n))


def make_C(design, device, tr, use=True):
    """Dummies: designVersion with level 3 as reference, deviceType with >= 1% of training ids, rest other."""
    n = len(design)
    if not use:
        return np.zeros((n, 0))
    cols = []
    for lv in [1, 2, 4, 5]:
        c = (design == lv).astype(float)
        if c[tr].sum() > 0:
            cols.append(c)
    lv, cnt = np.unique(device[tr], return_counts=True)
    keep = sorted(lv[cnt >= 0.01 * len(tr)].tolist())
    d2 = np.array([x if x in keep else "__other__" for x in device])
    levels = sorted(set(d2[tr].tolist()))
    ct = {l: int(np.sum(d2[tr] == l)) for l in levels}
    ref = max(levels, key=lambda l: (ct[l], l))
    for l in levels:
        if l != ref:
            cols.append((d2 == l).astype(float))
    return np.array(cols).T if cols else np.zeros((n, 0))


# ---------------------------------------------------------------- population fit
def ols_ne(Z, y):
    A = Z.T @ Z
    b = np.linalg.lstsq(A, Z.T @ y, rcond=1e-12)[0]
    res = y - Z @ b
    return b, float(res @ res)


def stack(*cols):
    return np.concatenate([c[..., None] if c.ndim == 2 else c for c in cols], axis=-1)


def rep_C(C, J=12):
    return np.repeat(C[:, None, :], J, axis=1)


def moments(Xr, res):
    n, J, p = Xr.shape
    ok = np.linalg.matrix_rank(Xr) == p
    X, y = Xr[ok], res[ok]
    Xt = X.transpose(0, 2, 1)
    inv = np.linalg.inv(Xt @ X)
    beta = (inv @ (Xt @ y[..., None]))[..., 0]
    e = y - (X @ beta[..., None])[..., 0]
    s2i = (e**2).sum(1) / (J - p)
    Cov = np.atleast_2d(np.cov(beta.T, ddof=1))
    Sig = Cov - (s2i[:, None, None] * inv).mean(0)
    w, Q = np.linalg.eigh((Sig + Sig.T) / 2.0)
    w = np.maximum(w, 1e-8)
    return (Q * w) @ Q.T, int((~ok).sum()), np.sqrt(s2i)


def marg(Xr, res, m, Sig, s2):
    """Log marginal of all ratings per id and sigma: Woodbury form, not the filter."""
    n, J, p = Xr.shape
    Lc = np.linalg.cholesky(Sig)
    XL = Xr @ Lc
    lam, Q = np.linalg.eigh(XL.transpose(0, 2, 1) @ XL)
    lam = np.maximum(lam, 0.0)
    r = res - Xr @ m
    rr = (r**2).sum(1)
    b = (Q.transpose(0, 2, 1) @ (XL.transpose(0, 2, 1) @ r[..., None]))[..., 0]
    den = lam[:, None, :] + s2[None, :, None]
    logdet = (J - p) * np.log(s2)[None, :] + np.log(den).sum(-1)
    quad = np.maximum(rr[:, None] - (b[:, None, :] ** 2 / den).sum(-1), 0.0) / s2[None, :]
    return -0.5 * (J * np.log(2 * np.pi) + logdet + quad)


def em(logL):
    n, c = logL.shape
    Ln = np.exp(logL - logL.max(1, keepdims=True))
    pi = np.full(c, 1.0 / c)
    prev = -np.inf
    for _ in range(500):
        den = Ln @ pi
        ll = np.log(den).sum()
        if abs(ll - prev) < 1e-6:
            break
        prev = ll
        pi = pi * (Ln.T @ (1.0 / den)) / n
    return pi


def fit_pop(D, tr, C, joint=True):
    """Pooled OLS per gamma, moments, sigma grid, joint EM for H."""
    ym = tf(D["y"], D["logit_n"])
    T, n = D["T"], len(tr)
    c = C.shape[1]
    ms, al, sg, rss, nrd, sd = [], [], [], [], [], []
    Ct = rep_C(C[tr])
    for gi in range(NG):
        K = D["K"][gi][tr]
        Xr = stack(np.ones_like(T[tr]), K, T[tr])
        Z = np.concatenate([Xr, Ct], axis=-1).reshape(n * 12, 5 + c)
        b, rs = ols_ne(Z, ym[tr].ravel())
        res = ym[tr] - C[tr] @ b[5:][:, None] if c else ym[tr].copy()
        res = res.reshape(n, 12) if c == 0 else (ym[tr] - (C[tr] @ b[5:])[:, None])
        S_, nr, sdi = moments(Xr, res)
        ms.append(b[:5])
        al.append(b[5:])
        sg.append(S_)
        rss.append(rs)
        nrd.append(nr)
        sd.append(sdi)
    gs = int(np.argmin(rss))
    lo = max(np.percentile(sd[gs], 2.5), D["r"] / 2.0)
    hi = np.percentile(sd[gs], 97.5)
    S = np.exp(np.linspace(np.log(lo), np.log(hi), NS))
    fit = dict(ms=np.array(ms), al=np.array(al), sg=np.array(sg), gs=gs, S=S, nrd=nrd, rss=rss, C=C)
    if joint:
        s2 = S**2
        logL = np.empty((n, NG * NS))
        for gi in range(NG):
            Xr = stack(np.ones_like(T[tr]), D["K"][gi][tr], T[tr])
            res = ym[tr] - (C[tr] @ fit["al"][gi])[:, None]
            logL[:, gi * NS : (gi + 1) * NS] = marg(Xr, res, fit["ms"][gi], fit["sg"][gi], s2)
        pi = em(logL).reshape(NG, NS)
        fit["pi"] = pi
        fit["logpi"] = np.log(pi)
    return fit


# ---------------------------------------------------------------- filter and scoring
def kf(X, yt, s2, m, Sig, Xp=None, extra=None):
    n, J, p = X.shape
    Sn = len(s2)
    mu = np.broadcast_to(m, (n, Sn, p)).copy()
    P = np.broadcast_to(Sig, (n, Sn, p, p)).copy()
    pm, pv, ll = np.empty((n, Sn, J)), np.empty((n, Sn, J)), np.empty((n, Sn, J))
    L = np.zeros((n, Sn))
    s2b = s2[None, :]
    for j in range(J):
        x = X[:, j, :]
        ll[:, :, j] = L
        Px = (P @ x[:, None, :, None])[..., 0]
        q = np.maximum((Px * x[:, None, :]).sum(-1), 0.0)
        xm = (mu * x[:, None, :]).sum(-1)
        ex = 0.0 if extra is None else extra[:, j][:, None]
        F = q + s2b + ex
        if Xp is None:
            pm[:, :, j], pv[:, :, j] = xm, F
        else:
            xp = Xp[:, j, :]
            pm[:, :, j] = (mu * xp[:, None, :]).sum(-1)
            Pp = (P @ xp[:, None, :, None])[..., 0]
            pv[:, :, j] = np.maximum((Pp * xp[:, None, :]).sum(-1), 0.0) + s2b + ex
        e = yt[:, j][:, None] - xm
        L = L - 0.5 * (np.log(2 * np.pi * F) + e**2 / F)
        K = Px / F[..., None]
        mu = mu + K * e[..., None]
        P = P - K[..., None] * Px[..., None, :]
    return pm, pv, ll


def bins(pm, pv, lo, hi):
    sd = np.sqrt(pv)
    zl = (lo[:, None, :] - pm) / sd
    zh = (hi[:, None, :] - pm) / sd
    Fl = special.ndtr(zl)
    p = special.ndtr(zh) - Fl
    fl = zl > 0
    p[fl] = special.ndtr(-zl[fl]) - special.ndtr(-zh[fl])
    return np.log(np.maximum(p, 0.0)), np.log(Fl)


def lse(a, axis):
    return special.logsumexp(a, axis=axis)


def floor(a):
    return np.maximum(a, FLOOR)


def prior_comp(X, off, m, Sig, s2, extra=None):
    pm0 = (X @ m + off)[:, None, :]
    q = ((X @ Sig) * X).sum(-1)
    if extra is not None:
        q = q + extra
    return pm0, q[:, None, :] + s2[None, :, None]


def score_joint(comp, S, logpi, ym, lo, hi, donor=None, prior=False, mass=False, want_F=False):
    """H style joint mixture, streamed over gamma so nothing large stays in memory."""
    s2 = S**2
    n = ym.shape[0]
    A = {k: np.full((n, 12), -np.inf) for k in ["d", "p", "F", "M", "p0", "F0"]}
    for gi in range(NG):
        X, off, m, Sig = comp(gi)
        if donor is None:
            pm, pv, ll = kf(X, ym - off, s2, m, Sig)
        else:
            pm, pv, ll = kf(X[donor], ym[donor] - off[donor], s2, m, Sig, Xp=X)
        pm = pm + off[:, None, :]
        lp, lF = bins(pm, pv, lo, hi)
        lw = logpi[gi][None, :, None] + ll
        A["d"] = np.logaddexp(A["d"], lse(lw, 1))
        A["p"] = np.logaddexp(A["p"], lse(lw + lp, 1))
        if want_F:
            A["F"] = np.logaddexp(A["F"], lse(lw + lF, 1))
        if mass:
            sd = np.sqrt(pv)
            ms = special.ndtr((0.0 - pm) / sd) + special.ndtr((pm - 1.0) / sd)
            A["M"] = np.logaddexp(A["M"], lse(lw + np.log(ms), 1))
        if prior:
            pm0, pv0 = prior_comp(X, off, m, Sig, s2)
            lp0, lF0 = bins(pm0, pv0, lo, hi)
            lw0 = logpi[gi][None, :, None]
            A["p0"] = np.logaddexp(A["p0"], lse(lw0 + lp0, 1))
            if want_F:
                A["F0"] = np.logaddexp(A["F0"], lse(lw0 + lF0, 1))
    out = {"ls": floor(A["p"] - A["d"])}
    if want_F:
        out["F"] = np.exp(A["F"] - A["d"])
    if mass:
        out["M"] = np.exp(A["M"] - A["d"])
    if prior:
        out["ls0"] = floor(A["p0"])
        if want_F:
            out["F0"] = np.exp(A["F0"])
    return out


def h_comp(D, he, fit):
    T = D["T"][he]
    C = fit["C"][he]

    def comp(gi):
        X = stack(np.ones_like(T), D["K"][gi][he], T)
        off = np.repeat((C @ fit["al"][gi])[:, None], 12, axis=1)
        return X, off, fit["ms"][gi], fit["sg"][gi]

    return comp


def score_H(D, he, fit, y=None, donor=None, prior=False, mass=False, want_F=False):
    y = D["y"][he] if y is None else y
    n_ = D["logit_n"]
    lo, hi = edges(y, D["r"], n_)
    return score_joint(h_comp(D, he, fit), fit["S"], fit["logpi"], tf(y, n_), lo, hi, donor, prior, mass, want_F)


def score_Hw(D, he, fit, y=None, prior=False):
    """H_w, H_wg, H_wgm share components. Conditional form of plan section 3."""
    y = D["y"][he] if y is None else y
    n_ = D["logit_n"]
    lo, hi = edges(y, D["r"], n_)
    ym = tf(y, n_)
    T = D["T"][he]
    C = fit["C"][he]
    S, s2, pi, lpi = fit["S"], fit["S"] ** 2, fit["pi"], fit["logpi"]
    n = len(he)
    pig, pis = pi.sum(1), pi.sum(0)
    lg_s = np.where(pis[None, :] > 0, lpi - np.log(pis)[None, :], -np.inf)

    def new():
        return dict(d=np.full((n, 12), -np.inf), p=np.full((n, 12), -np.inf), a=np.full((n, NS, 12), -np.inf),
                    b=np.full((n, NS, 12), -np.inf), m=np.full((n, 12), -np.inf))

    def add(acc, gi, ll, lp):
        lw = lpi[gi][None, :, None] + ll
        acc["d"] = np.logaddexp(acc["d"], lse(lw, 1))
        acc["p"] = np.logaddexp(acc["p"], lse(lw + lp, 1))
        acc["a"] = np.logaddexp(acc["a"], lw)
        acc["b"] = np.logaddexp(acc["b"], lg_s[gi][None, :, None] + lp)
        if pig[gi] > 0:
            a = lpi[gi][None, :, None] - np.log(pig[gi]) + ll
            acc["m"] = np.logaddexp(acc["m"], lse(a + lp, 1) - lse(a, 1) + np.log(pig[gi]))

    def fin(acc):
        wk = acc["a"] - lse(acc["a"], 1)[:, None, :]
        return floor(acc["p"] - acc["d"]), floor(lse(wk + acc["b"], 1)), floor(acc["m"])

    A1, A0 = new(), new()
    for gi in range(NG):
        m, Sig = fit["ms"][gi], fit["sg"][gi]
        U, W = [0, 4], [1, 2, 3]
        Suu = Sig[np.ix_(U, U)]
        Swu = Sig[np.ix_(W, U)]
        Sww = Sig[np.ix_(W, W)]
        Am = Swu @ np.linalg.inv(Suu)
        Sc = Sww - Am @ Swu.T
        xw = D["K"][gi][he]
        z = stack(np.ones_like(T), T) + xw @ Am
        off = (C @ fit["al"][gi])[:, None] + xw @ (m[W] - Am @ m[U])
        ex = ((xw @ Sc) * xw).sum(-1)
        pm, pv, ll = kf(z, ym - off, s2, m[U], Suu, extra=ex)
        lp, _ = bins(pm + off[:, None, :], pv, lo, hi)
        add(A1, gi, ll, lp)
        if prior:
            pm0, pv0 = prior_comp(z, off, m[U], Suu, s2, extra=ex)
            lp0, _ = bins(pm0, pv0, lo, hi)
            add(A0, gi, np.zeros_like(ll), lp0)
    o = dict(zip(["H_w", "H_wg", "H_wgm"], fin(A1)))
    if prior:
        o.update(zip(["H_w_prior", "H_wg_prior", "H_wgm_prior"], fin(A0)))
    return o


def score_mix(X, off, ym, lo, hi, m, Sig, s2, logpi, extra=None, frozen=False, want_F=False, map_var=None):
    pm, pv, ll = kf(X, ym - off, s2, m, Sig, extra=extra)
    pm = pm + off[:, None, :]
    lp, lF = bins(pm, pv, lo, hi)
    lw = logpi[None, :, None] + ll
    den = lse(lw, 1)
    o = {"ls": floor(lse(lw + lp, 1) - den)}
    if want_F:
        o["F"] = np.exp(lse(lw + lF, 1) - den)
    pm0, pv0 = prior_comp(X, off, m, Sig, s2, extra=extra)
    lp0, lF0 = bins(pm0, pv0, lo, hi)
    o["ls0"] = floor(lse(logpi[None, :, None] + lp0, 1))
    if frozen:
        o["frozen"] = floor(lse(logpi[None, :, None] + lp, 1))
    if map_var is not None:
        lpm, lFm = bins(pm, np.full_like(pv, map_var), lo, hi)
        o["map"] = floor(lpm[:, 0, :])
        o["mapF"] = np.exp(lFm[:, 0, :])
    return o


def fixed_models(D, tr, he, fit, need):
    """All models at gamma_star. need names the models; the rest are not fitted."""
    y = D["y"]
    T, L, first = D["T"], D["L"], D["first"]
    C = fit["C"]
    gs = fit["gs"]
    m, al, Kg = fit["ms"][gs], fit["al"][gs], D["K"][gs]
    S, s2 = fit["S"], fit["S"] ** 2
    lo, hi = edges(y[he], D["r"], None)
    ones = np.ones_like(T)
    offc = (C @ al)[:, None] * ones
    offk = Kg @ m[1:4]
    out, extra_info = {}, {}

    def emS(Xr, res, mv, Sg):
        return np.log(em(marg(Xr[tr], res[tr], mv, Sg, s2)))

    if need & {"H0", "H0s", "H0m", "H_fix", "N"}:
        X1 = ones[..., None]
        off0 = offk + T * m[4] + offc
        res0 = y - off0
        S0, _, _ = moments(X1[tr], res0[tr])
        mv0 = m[:1]

    sigP = None
    if need & {"H0", "H_fix", "N"}:
        def nll(s):
            return -marg(X1[tr], res0[tr], mv0, S0, np.array([s**2])).sum()

        sigP = float(optimize.minimize_scalar(nll, bounds=(1e-3, 1.0), method="bounded", options=dict(xatol=1e-7)).x)
        extra_info["sigma_P"] = sigP

    if "H0" in need:
        o = score_mix(X1[he], off0[he], y[he], lo, hi, mv0, S0, np.array([sigP**2]), np.zeros(1))
        out["H0"], out["H0_prior"] = o["ls"], o["ls0"]
    if need & {"H0s", "H0m"}:
        lp = emS(X1, res0, mv0, S0)
        o = score_mix(X1[he], off0[he], y[he], lo, hi, mv0, S0, s2, lp, frozen=True)
        out["H0s"], out["H0s_prior"], out["H0m"] = o["ls"], o["ls0"], o["frozen"]
    if need & {"H0sd", "H0sd_w"}:
        X2 = stack(ones, T)
        off2 = offk + offc
        res2 = y - off2
        S2, _, _ = moments(X2[tr], res2[tr])
        mv2 = np.array([m[0], m[4]])
        lp2 = emS(X2, res2, mv2, S2)
        o = score_mix(X2[he], off2[he], y[he], lo, hi, mv2, S2, s2, lp2, want_F=True)
        out["H0sd"], out["H0sd_prior"], out["F_H0sd"] = o["ls"], o["ls0"], o["F"]
        # frozen drift slope
        a = S2[1, 0] / S2[0, 0]
        cv = S2[1, 1] - a * S2[0, 1]
        zw = (1.0 + a * T)[..., None]
        offw = off2 + T * (mv2[1] - a * mv2[0])
        ex = T**2 * cv
        o = score_mix(zw[he], offw[he], y[he], lo, hi, mv2[:1], S2[:1, :1], s2, lp2, extra=ex[he])
        out["H0sd_w"], out["H0sd_w_prior"] = o["ls"], o["ls0"]
    if "H0sda" in need:
        n = len(tr)
        Z = np.concatenate([ones[tr][..., None], Kg[tr], T[tr][..., None], rep_C(C[tr]), L[tr][..., None], first[tr][..., None]], axis=-1)
        b, _ = ols_ne(Z.reshape(n * 12, Z.shape[-1]), y[tr].ravel())
        c = C.shape[1]
        Xa = stack(ones, T, L)
        offa = Kg @ b[1:4] + (C @ b[5 : 5 + c])[:, None] + first * b[-1]
        resa = y - offa
        Sa, _, _ = moments(Xa[tr], resa[tr])
        mva = np.array([b[0], b[4], b[-2]])
        lpa = emS(Xa, resa, mva, Sa)
        o = score_mix(Xa[he], offa[he], y[he], lo, hi, mva, Sa, s2, lpa)
        out["H0sda"], out["H0sda_prior"] = o["ls"], o["ls0"]
    if "Hg" in need:
        Xg = stack(ones, T, offk)
        resg = y - offc
        Sg, _, _ = moments(Xg[tr], resg[tr])
        mvg = np.array([m[0], m[4], 1.0])
        lpg = emS(Xg, resg, mvg, Sg)
        o = score_mix(Xg[he], offc[he], y[he], lo, hi, mvg, Sg, s2, lpg)
        out["Hg"], out["Hg_prior"] = o["ls"], o["ls0"]
    if need & {"H_fix", "N"}:
        Xh = stack(ones, Kg, T)
        Sh = fit["sg"][gs]
        s2P = np.array([sigP**2])
        o = score_mix(Xh[he], offc[he], y[he], lo, hi, m[:5], Sh, s2P, np.zeros(1))
        out["H_fix"], out["H_fix_prior"] = o["ls"], o["ls0"]
        for mult, tag in [(3.0, ""), (1.0, "1"), (10.0, "10")]:
            o = score_mix(Xh[he], offc[he], y[he], lo, hi, m[:5], np.diag(mult**2 * np.diag(Sh)), s2P, np.zeros(1),
                          want_F=True, map_var=sigP**2)
            out["N" + tag], out["F_N" + tag] = o["ls"], o["F"]
            out["N_map" + tag], out["F_Nmap" + tag] = o["map"], o["mapF"]
            if tag == "":
                out["N_prior"] = o["ls0"]
    if "R1" in need:
        Zr = np.concatenate([ones[..., None], L[..., None], T[..., None], Kg[..., None] if Kg.ndim == 2 else Kg, rep_C(C)], axis=-1)
        Ztr = Zr[tr][:, 1:, :]
        b, rs = ols_ne(Ztr.reshape(-1, Zr.shape[-1]), y[tr][:, 1:].ravel())
        sdv = rs / (Ztr.shape[0] * 11 - Zr.shape[-1])
        pm = (Zr[he] @ b)[:, None, :]
        lp, _ = bins(pm, np.full_like(pm, sdv), lo, hi)
        lsr = floor(lp[:, 0, :])
        lsr[:, 0] = 0.0
        out["R1"] = lsr
    return out, extra_info


def fit_Ha(D, tr, fit):
    y, T, L, first, C = D["y"], D["T"], D["L"], D["first"], fit["C"]
    n = len(tr)
    s2 = fit["S"] ** 2
    c = C.shape[1]
    logL = np.empty((n, NG * NS))
    pars = []
    for gi in range(NG):
        Kt = D["K"][gi][tr]
        Xr = stack(np.ones_like(T[tr]), Kt, T[tr], L[tr])
        Z = np.concatenate([stack(np.ones_like(T[tr]), Kt, T[tr]), rep_C(C[tr]), L[tr][..., None], first[tr][..., None]], axis=-1)
        b, _ = ols_ne(Z.reshape(n * 12, Z.shape[-1]), y[tr].ravel())
        res = y[tr] - (C[tr] @ b[5 : 5 + c])[:, None] - first[tr] * b[-1]
        Sg, _, _ = moments(Xr, res)
        mv = np.r_[b[:5], b[-2]]
        pars.append((mv, Sg, b[5 : 5 + c], b[-1]))
        logL[:, gi * NS : (gi + 1) * NS] = marg(Xr, res, mv, Sg, s2)
    pi = em(logL).reshape(NG, NS)
    return pars, np.log(pi)


def score_Ha(D, tr, he, fit):
    pars, lpi = fit_Ha(D, tr, fit)
    T, L, first, C = D["T"][he], D["L"][he], D["first"][he], fit["C"][he]

    def comp(gi):
        mv, Sg, al, bf = pars[gi]
        X = stack(np.ones_like(T), D["K"][gi][he], T, L)
        return X, (C @ al)[:, None] + first * bf, mv, Sg

    y = D["y"][he]
    lo, hi = edges(y, D["r"], None)
    return score_joint(comp, fit["S"], lpi, y, lo, hi, prior=True)


# ---------------------------------------------------------------- units
def U(name, fn, keys, n):
    def compute():
        o = fn()
        return np.concatenate([np.asarray(o[k], float).ravel() for k in keys])

    v = np.asarray(factoryplot.unit(name, compute), float).ravel()
    if v.size != len(keys) * n * 12:
        raise RuntimeError(f"unit {name}: size {v.size}, expected {len(keys) * n * 12}")
    a = v.reshape(len(keys), n, 12)
    return {k: a[i] for i, k in enumerate(keys)}


def memo(fn):
    box = []

    def g():
        if not box:
            box.append(fn())
        return box[0]

    return g


# ---------------------------------------------------------------- bootstrap and stats
def counts(n, seed=22022):
    rng = np.random.default_rng(seed)
    C = np.empty((B, n))
    for b in range(B):
        C[b] = np.bincount(rng.integers(0, n, n), minlength=n)
    return C


class St:
    def __init__(self, d, Cn):
        n = d.shape[0]
        D = d[:, 1:12]
        self.d = d
        self.k0 = float(np.mean(d[:, 0]))
        self.g = D.mean(0)
        self.perid = D.mean(1)
        self.bk = Cn @ D / n
        self.mean = float(self.perid.mean())
        bm = self.bk.mean(1)
        self.ci = np.percentile(bm, [2.5, 97.5])
        self.se_mean = float(bm.std(ddof=1))
        se = self.bk.std(0, ddof=1)
        tt = np.abs(self.bk - self.g) / np.where(se > 0, se, np.inf)
        c = np.percentile(tt.max(1), 95)
        self.hw = c * se
        self.low, self.high = self.g - self.hw, self.g + self.hw

    def k(self, i):
        return float(self.g[i - 1])

    def rng_ci(self, a, b):
        return np.percentile(self.bk[:, a - 1 : b].mean(1), [2.5, 97.5])

    def rng_mean(self, a, b):
        return float(self.g[a - 1 : b].mean())


def put_set(pref, s, band=True, ks=True, ci=True, mean=True):
    if mean:
        R[pref + "_mean"] = s.mean
    if ci:
        R[pref + "_ci_low"], R[pref + "_ci_high"] = s.ci
    if ks:
        for i in (1, 5, 11):
            R[f"{pref}_k{i}"] = s.k(i)
    if band:
        R[pref + "_band_min_low"] = s.low.min()
        R[pref + "_band_max_high"] = s.high.max()


def tp(x):
    """Two-sided p with the plan's assumption checks and the sign-flip fallback."""
    n = len(x)
    z = x - x.mean()
    sd2 = np.mean(z**2)
    g1 = np.mean(z**3) / sd2**1.5
    g2 = np.mean(z**4) / sd2**2 - 3
    if n >= 500 and abs(g1) <= 2 and g2 <= 7:
        t = x.mean() / (x.std(ddof=1) / np.sqrt(n))
        return float(2 * stats.t.sf(abs(t), n - 1)), "t"
    rng = np.random.default_rng(22025)
    obs = abs(x.mean())
    hit = 0
    for _ in range(20):
        sg = rng.integers(0, 2, (500, n)) * 2.0 - 1.0
        hit += int(np.sum(np.abs(sg @ x / n) >= obs))
    return (hit + 1) / 10001.0, "signflip"


def bh(p):
    p = np.asarray(p, float)
    ok = np.isfinite(p)
    out = np.full(len(p), np.nan)
    v = p[ok]
    o = np.argsort(v)
    adj = np.minimum.accumulate((v[o] * len(v) / np.arange(1, len(v) + 1))[::-1])[::-1]
    r = np.empty(len(v))
    r[o] = np.minimum(adj, 1.0)
    out[ok] = r
    return out


def code_rule(low, high, Elow=None):
    if np.all(low > -DELTA) and np.all(high < DELTA):
        return 0
    ok1 = np.all(low[5:] > DELTA)
    if ok1 and Elow is not None:
        ok1 = np.all(Elow[5:] > DELTA)
    if ok1:
        return 1
    if np.all(high[5:] < -DELTA):
        return -1
    return 2


def calib(F, ls, V, Cn, mask=None):
    """Coverage and PIT on targets k = 1 to 11."""
    n = F.shape[0]
    u = F[:, 1:12] + V * np.exp(ls[:, 1:12])
    c90 = ((u >= 0.05) & (u <= 0.95)).mean(1)
    c50 = ((u >= 0.25) & (u <= 0.75)).mean(1)
    b = np.minimum((u * 10).astype(int), 9)
    bc = np.stack([(b == i).mean(1) for i in range(10)], 1)
    o = dict(c90=c90.mean(), c50=c50.mean(), pit=float(np.abs(bc.mean(0) - 0.1).max()), c90_id=c90)
    if Cn is not None:
        o["c90_ci"] = np.percentile(Cn @ c90 / n, [2.5, 97.5])
        o["c50_ci"] = np.percentile(Cn @ c50 / n, [2.5, 97.5])
        o["pit_hi"] = np.percentile(np.abs(Cn @ bc / n - 0.1).max(1), 95)
    return o


def calib_noends(F, ls, V, y):
    u = F[:, 1:12] + V * np.exp(ls[:, 1:12])
    inn = (y[:, 1:12] > 0) & (y[:, 1:12] < 1)
    keep = inn.sum(1) > 0
    w = inn[keep] / inn[keep].sum(1, keepdims=True)
    u = u[keep]
    c90 = (((u >= 0.05) & (u <= 0.95)) * w).sum(1).mean()
    c50 = (((u >= 0.25) & (u <= 0.75)) * w).sum(1).mean()
    b = np.minimum((u * 10).astype(int), 9)
    share = np.array([((b == i) * w).sum(1).mean() for i in range(10)])
    pooled = ((u[inn[keep]] >= 0.05) & (u[inn[keep]] <= 0.95)).mean()
    log("noends pooled cov90 (other reading)", pooled)
    return c90, c50, float(np.abs(share - 0.1).max())


def noends_mean(d, y):
    inn = (y[:, 1:12] > 0) & (y[:, 1:12] < 1)
    keep = inn.sum(1) > 0
    return float(((d[:, 1:12] * inn)[keep].sum(1) / inn[keep].sum(1)).mean())


# ---------------------------------------------------------------- synthetic dry run
def gen_sim(name, idx, r):
    wsd = {"S0": 0, "S1": 0.2, "S1g": 0, "S0d": 0, "S1d": 0, "S1d_half": 0}[name]
    dsd = {"S0": 0.05, "S1": 0.05, "S1g": 0.05, "S0d": 0, "S1d": 0.2, "S1d_half": 0.1}[name]
    N = 28300
    rng = np.random.default_rng(np.random.SeedSequence(22029, spawn_key=(idx,)))
    risky = np.array([59, 66, 72, 79, 85, 92, 98, 105, 111, 118, 124, 131, 137, 144, 150.0])
    safe = np.array([35, 45, 55.0])
    gs, gr = np.meshgrid(safe, risky, indexing="ij")
    gain = np.c_[gs.ravel(), gr.ravel(), np.zeros(45)]
    loss = np.c_[-gs.ravel(), np.zeros(45), -gr.ravel()]
    mg, ml = np.meshgrid([40, 55, 75.0], [10, 19, 28, 37, 46, 54, 63, 72, 81, 90.0], indexing="ij")
    mix = np.c_[np.zeros(30), mg.ravel(), -ml.ravel()]
    ig = rng.random((N, 45)).argsort(1)[:, :11]
    im = rng.random((N, 30)).argsort(1)[:, :8]
    il = rng.random((N, 45)).argsort(1)[:, :11]
    tri = np.concatenate([gain[ig], mix[im], loss[il]], axis=1)
    order = rng.random((N, 30)).argsort(1)
    tri = np.take_along_axis(tri, order[..., None], axis=1)
    c, w, l = tri[..., 0], tri[..., 1], tri[..., 2]
    gam = rng.random((N, 30)) < 0.5
    win = rng.random((N, 30)) < 0.5
    ev = np.where(gam, (w + l) / 2.0, 0.0)
    cr = np.where(gam, 0.0, c)
    rpe = np.where(gam, np.where(win, w, l) - ev, 0.0)
    Xt = np.stack([cr, ev, rpe], 2) / 100.0
    iv = np.tile(np.r_[np.full(8, 3), np.full(3, 2)], (N, 1))
    iv = np.take_along_axis(iv, rng.random((N, 11)).argsort(1), axis=1)
    tc = np.c_[np.zeros(N, int), np.cumsum(iv, 1)]
    g_true = np.random.default_rng(22028).uniform(0.3, 0.9, N) if name == "S1g" else 0.6
    Ktrue = kernels(Xt, tc, g_true)
    w_i = 0.3 + wsd * rng.standard_normal((N, 3))
    b0 = 0.6 + 0.15 * rng.standard_normal(N)
    dr = -0.05 + dsd * rng.standard_normal(N)
    sg = np.exp(np.log(0.08) + 0.4 * rng.standard_normal(N))
    T = tc / 30.0
    y = b0[:, None] + (Ktrue * w_i[:, None, :]).sum(-1) + dr[:, None] * T + sg[:, None] * rng.standard_normal((N, 12))
    y = np.clip(np.round(np.clip(y, 0, 1) / r) * r, 0, 1)
    return make_D(y, Xt, tc, r)


def perm_keys(parts, rep):
    """Permutation repeat over a list of (tag, D, tr, he, fit_fn) parts, joined by id."""
    outs = []
    for pi, (tag, D, tr, he, fit_fn) in enumerate(parts):
        def run(D=D, he=he, fit_fn=fit_fn, pi=pi):
            rng = np.random.default_rng(np.random.SeedSequence(22027, spawn_key=(rep, pi)))
            yp = rng.permuted(D["y"][he], axis=1)
            fit = fit_fn()
            h = score_H(D, he, fit, y=yp)
            w = score_Hw(D, he, fit, y=yp)
            return {"H": h["ls"], "H_w": w["H_w"], "H_wg": w["H_wg"]}

        outs.append(U(f"{tag}_perm{rep}", run, ["H", "H_w", "H_wg"], len(he)))
    return {k: np.concatenate([o[k] for o in outs]) for k in outs[0]}


def core_keys(parts):
    outs = []
    for tag, D, tr, he, fit_fn in parts:
        def run(D=D, he=he, fit_fn=fit_fn):
            fit = fit_fn()
            h = score_H(D, he, fit, prior=True, want_F=True)
            w = score_Hw(D, he, fit)
            return {"H": h["ls"], "F_H": h["F"], "P": h["ls0"], "H_w": w["H_w"], "H_wg": w["H_wg"]}

        outs.append(U(f"{tag}_core", run, ["H", "F_H", "P", "H_w", "H_wg"], len(he)))
    return {k: np.concatenate([o[k] for o in outs]) for k in outs[0]}


def h2_raw_code(parts, HHwg, Cn, st):
    """Rule on HHwg; the permutation null is run only if the HHwg band clears delta at k 6 to 11."""
    if not np.all(st.low[5:] > DELTA):
        return code_rule(st.low, st.high)
    perms = [perm_keys(parts, r) for r in range(5)]
    pm = np.mean([p["H"] - p["H_wg"] for p in perms], axis=0)
    E = St(HHwg - pm, Cn)
    return code_rule(st.low, st.high, E.low)


# ---------------------------------------------------------------- main
def main():
    n_explore, rows, r, smin, smax = load()
    R["n_ids_explore"] = n_explore
    R["n_ids_valid"] = len(rows)
    R["n_ids_excluded"] = n_explore - len(rows)
    ids = [x["id"] for x in rows]
    y = (np.array([x["raw"] for x in rows]) - smin) / (smax - smin)
    Xt = np.array([x["X"] for x in rows])
    tc = np.array([x["tc"] for x in rows])
    design = np.array([x["design"] for x in rows])
    device = np.array([x["device"] for x in rows])
    age = np.array([x["age"] for x in rows])
    locs = np.array([x["loc"] for x in rows])
    del rows
    frac = np.array([sha_frac("b22-dev-v1", s) for s in ids])
    tr, he = np.where(frac < 0.6)[0], np.where(frac >= 0.6)[0]
    n = len(he)
    R["n_ids_train"], R["n_ids_heldout"] = len(tr), n
    R["n_ratings_scored"] = n * 11
    R["n_ids_endheavy"] = int((((y[he] == 0) | (y[he] == 1)).sum(1) > 6).sum())
    log("counts", {k: R[k] for k in ["n_ids_explore", "n_ids_valid", "n_ids_train", "n_ids_heldout"]})
    log("design levels", np.unique(design, return_counts=True))
    bad = set(np.unique(design).tolist()) - {1, 2, 3, 4, 5}
    if bad:
        sys.exit(f"INTEGRITY: designVersion has levels outside 1 to 5: {bad}")

    D = make_D(y, Xt, tc, r)
    C = make_C(design, device, tr)
    fit_main = memo(lambda: fit_pop(D, tr, C))

    def hyper():
        f = fit_main()
        pi = f["pi"]
        pg, ps = pi.sum(1, keepdims=True), pi.sum(0, keepdims=True)
        mask = pi > 0
        mi = float((pi[mask] * np.log(pi[mask] / (pg @ ps)[mask])).sum())
        return np.array([GRID[f["gs"]], f["nrd"][f["gs"]], mi, min(f["nrd"]), max(f["nrd"])])

    hy = np.asarray(factoryplot.unit("main_hyper", hyper), float).ravel()
    R["gamma_star"], R["n_ids_rankdef"], R["pi_gs_mi"] = hy[0], hy[1], hy[2]
    log("gamma_star", hy[0], "rankdef at gamma_star", hy[1], "range over grid", hy[3], hy[4])

    def h_main():
        h = score_H(D, he, fit_main(), prior=True, mass=True, want_F=True)
        return {"H": h["ls"], "F_H": h["F"], "M_H": h["M"], "P": h["ls0"], "F_P": h["F0"]}

    def w_main():
        return score_Hw(D, he, fit_main(), prior=True)

    fix_keys = ["H0", "H0_prior", "H0s", "H0s_prior", "H0m", "H0sd", "H0sd_prior", "F_H0sd", "H0sd_w", "H0sd_w_prior",
                "H0sda", "H0sda_prior", "Hg", "Hg_prior", "H_fix", "H_fix_prior", "N", "N_prior", "F_N", "N_map", "F_Nmap",
                "N1", "F_N1", "N_map1", "F_Nmap1", "N10", "F_N10", "N_map10", "F_Nmap10", "R1", "SIGP"]

    def fix_main():
        need = {"H0", "H0s", "H0m", "H0sd", "H0sd_w", "H0sda", "Hg", "H_fix", "N", "R1"}
        o, info = fixed_models(D, tr, he, fit_main(), need)
        o["SIGP"] = np.full((n, 12), info["sigma_P"])
        return o

    def p0_main():
        Cz = make_C(design, device, tr, use=False)
        f0 = fit_pop(D, tr, Cz)
        return {"P0": score_H(D, he, f0, prior=True)["ls0"]}

    S = {}
    t_ = time.time()
    S.update(U("main_H", h_main, ["H", "F_H", "M_H", "P", "F_P"], n))
    log("main H done")
    S.update(U("main_Hw", w_main, ["H_w", "H_wg", "H_wgm", "H_w_prior", "H_wg_prior", "H_wgm_prior"], n))
    log("main H_w done")
    S.update(U("main_fixed", fix_main, fix_keys, n))
    log("main fixed models done")
    S.update(U("main_Ha", lambda: (lambda o: {"Ha": o["ls"], "Ha_prior": o["ls0"]})(score_Ha(D, tr, he, fit_main())), ["Ha", "Ha_prior"], n))
    log("main Ha done")
    S.update(U("main_P0", p0_main, ["P0"], n))
    t_core = time.time() - t_
    R["sigma_P"] = float(S["SIGP"][0, 0])
    log("sigma_P", R["sigma_P"], "floored log scores in H", int(np.sum(S["H"] <= FLOOR)))

    Cn = counts(n)
    yh = y[he]
    st = lambda d: St(d, Cn)

    # H1 and falsification
    HP = st(S["H"] - S["P"])
    R["h1_gain_HP_mean"] = HP.mean
    R["h1_gain_HP_ci_low"], R["h1_gain_HP_ci_high"] = HP.ci
    R["gain_HP_k0"] = HP.k0
    for i in (1, 5, 11):
        R[f"gain_HP_k{i}"] = HP.k(i)
    R["gain_HP_band_min_low"], R["gain_HP_band_max_high"] = HP.low.min(), HP.high.max()
    kv = np.arange(1, 12) - 6.0
    slopes = (HP.d[:, 1:12] @ kv) / (kv @ kv)
    bs = Cn @ slopes / n
    R["h1b_slope_HP"] = slopes.mean()
    R["h1b_slope_ci_low"], R["h1b_slope_ci_high"] = np.percentile(bs, [2.5, 97.5])
    R["falsification_stat"] = min(HP.ci[0], HP.low.min())
    a, b_ = HP.ci[0] <= 0, HP.low.min() <= 0
    R["falsification_trigger"] = 3 if (a and b_) else (1 if a else (2 if b_ else 0))
    hit = np.where(HP.low <= 0)[0]
    R["falsification_k_first"] = float(hit[0] + 1) if len(hit) else float("nan")
    R["falsification_n_k"] = len(hit)
    R["gain_HP_perid_q10"], R["gain_HP_perid_q50"], R["gain_HP_perid_q90"] = np.percentile(HP.perid, [10, 50, 90])

    # update gains
    upd_pairs = dict(H0=("H0", "H0_prior"), H0s=("H0s", "H0s_prior"), H0sd=("H0sd", "H0sd_prior"), H0sda=("H0sda", "H0sda_prior"),
                     Hg=("Hg", "Hg_prior"), N=("N", "N_prior"), Ha=("Ha", "Ha_prior"), Hfix=("H_fix", "H_fix_prior"),
                     Hw=("H_w", "H_w_prior"), Hwg=("H_wg", "H_wg_prior"), H0sdw=("H0sd_w", "H0sd_w_prior"))
    Ud = {k: S[a] - S[b] for k, (a, b) in upd_pairs.items()}
    Ud["H"] = S["H"] - S["P"]
    k0s = [abs(np.mean(v[:, 0])) for v in Ud.values()]
    R["upd_k0_maxabs"] = max(k0s)
    for k, v in Ud.items():
        if k != "H":
            put_set("upd_" + k, st(v))
    R["hw_prior_maxabs"] = np.abs(S["H_w_prior"] - S["P"]).max()
    R["hwg_prior_maxabs"] = np.abs(S["H_wg_prior"] - S["P"]).max()
    R["hwgm_prior_maxabs"] = np.abs(S["H_wgm_prior"] - S["P"]).max()
    R["h0sdw_prior_maxabs"] = np.abs(S["H0sd_w_prior"] - S["H0sd_prior"]).max()

    for nm, key in [("H0P", "H0"), ("H0sP", "H0s"), ("H0sdP", "H0sd"), ("H0sdaP", "H0sda"), ("HgP", "Hg"), ("NP", "N")]:
        R[f"gain_{nm}_k0"] = float(np.mean(S[key][:, 0] - S["P"][:, 0]))

    # H2 contrasts
    HHwg = st(S["H"] - S["H_wg"])
    put_set("h2_HHwg", HHwg)
    R["h2_HHwg_k0"] = HHwg.k0
    R["h2_HHwg_band_min_low_k6to11"] = HHwg.low[5:].min()
    R["h2_HHwg_band_max_high_k6to11"] = HHwg.high[5:].max()
    R["h2_HHwg_band_halfwidth_max"] = HHwg.hw.max()
    s_ = st(S["H"] - S["H_w"])
    put_set("h2_HHw", s_)
    R["h2_HHw_k0"] = s_.k0
    s_ = st(S["H_w"] - S["H_wg"])
    put_set("gamma_HwHwg", s_)
    R["gamma_HwHwg_k0"] = s_.k0
    s_ = st(S["H"] - S["H_wgm"])
    put_set("h2_HHwgm", s_)
    R["h2_HHwgm_k0"] = s_.k0
    s_ = st(Ud["H"] - Ud["H0sd"])
    put_set("h2_Dm", s_)
    R["h2_Dm_k0"] = s_.k0
    s_ = st(S["H"] - S["H0sd"])
    put_set("h2_D", s_, band=False)
    R["h2_D_k0"] = s_.k0
    R["h2_D_band_min_low_k6to11"], R["h2_D_band_max_high_k6to11"] = s_.low[5:].min(), s_.high[5:].max()

    # inertia
    s_ = st(S["H"] - S["H0sda"])
    put_set("gain_HH0sda", s_, band=False, ci=False)
    R["gain_HH0sda_k6to11_mean"] = s_.rng_mean(6, 11)
    R["gain_HH0sda_k6to11_ci_low"], R["gain_HH0sda_k6to11_ci_high"] = s_.rng_ci(6, 11)
    R["gain_HH0sda_band_min_low_k6to11"] = s_.low[5:].min()
    s_ = st(Ud["H"] - Ud["H0sda"])
    put_set("m_HH0sda", s_, band=False, ci=False)
    R["m_HH0sda_k6to11_mean"] = s_.rng_mean(6, 11)
    R["m_HH0sda_k6to11_ci_low"], R["m_HH0sda_k6to11_ci_high"] = s_.rng_ci(6, 11)
    R["m_HH0sda_band_min_low_k6to11"] = s_.low[5:].min()
    R["gain_H0sdaH0sd_mean"] = float((S["H0sda"] - S["H0sd"])[:, 1:12].mean())
    s_ = st(Ud["H0sda"] - Ud["H0sd"])
    R["m_H0sdaH0sd_mean"] = s_.mean
    R["m_H0sdaH0sd_band_min_low"], R["m_H0sdaH0sd_band_max_high"] = s_.low.min(), s_.high.max()

    # H3, H4, H5, Hg
    UH0 = st(Ud["H0"])
    s_ = st(S["H0"] - S["P"])
    put_set("gain_H0P", s_, band=False, ks=False)
    H4 = st(S["H0s"] - S["H0m"])
    put_set("h4_gain_H0sH0m", H4, band=False, ks=False)
    R["h4_gain_H0sH0m_band_min_low"] = H4.low.min()
    put_set("gain_H0sH0", st(S["H0s"] - S["H0"]), band=False, ks=False)
    H5 = st(S["H0sd"] - S["H0sd_w"])
    put_set("h5_H0sdH0sdw", H5)
    R["h5_H0sdH0sdw_k0"] = H5.k0
    R["h5_H0sdH0sdw_band_halfwidth_max"] = H5.hw.max()
    put_set("h5_upddiff", st(Ud["H0sd"] - Ud["H0s"]), band=False, ks=False)
    R["gain_H0sdH0s_mean"] = float((S["H0sd"] - S["H0s"])[:, 1:12].mean())
    R["gain_HgH0sd_mean"] = float((S["Hg"] - S["H0sd"])[:, 1:12].mean())
    R["gain_HHg_mean"] = float((S["H"] - S["Hg"])[:, 1:12].mean())
    R["m_HgH0sd_mean"] = float((Ud["Hg"] - Ud["H0sd"])[:, 1:12].mean())
    R["m_HHg_mean"] = float((Ud["H"] - Ud["Hg"])[:, 1:12].mean())

    # H7
    H7 = st(S["H_fix"] - S["N"])
    R["h7_gain_HfixN_k1to3_mean"] = H7.rng_mean(1, 3)
    R["h7_gain_HfixN_ci_low"], R["h7_gain_HfixN_ci_high"] = H7.rng_ci(1, 3)
    s_ = st(S["H"] - S["N"])
    R["h7_gain_HN_k1to3_mean"] = s_.rng_mean(1, 3)
    R["h7_gain_HN_ci_low"], R["h7_gain_HN_ci_high"] = s_.rng_ci(1, 3)
    m13 = lambda a, b: float((S[a] - S[b])[:, 1:4].mean())
    R["gain_HHfix_k1to3_mean"] = m13("H", "H_fix")
    R["h7_gain_HfixNmap_k1to3_mean"] = m13("H_fix", "N_map")
    R["h7_gain_HNmap_k1to3_mean"] = m13("H", "N_map")
    R["gain_NP_mean"] = float((S["N"] - S["P"])[:, 1:12].mean())
    R["rb1_sd1_h7_HfixN_mean"] = m13("H_fix", "N1")
    R["rb1_sd10_h7_HfixN_mean"] = m13("H_fix", "N10")
    R["rb1_sd1_h7_HfixNmap_mean"] = m13("H_fix", "N_map1")
    R["rb1_sd10_h7_HfixNmap_mean"] = m13("H_fix", "N_map10")

    # Family A
    pv = {}
    pv["h1"] = tp(HP.perid)
    pv["h1b"] = tp(slopes)
    pv["h3"] = tp(UH0.perid)
    pv["h4"] = tp(H4.perid)
    pv["h7"] = tp(H7.d[:, 1:4].mean(1))
    log("family A raw p", pv)
    adj = bh([pv[k][0] for k in ["h1", "h1b", "h3", "h4", "h7"]])
    R["h1_p_adj"], R["h1b_p_adj"], R["h3_p_adj"], R["h4_p_adj"], R["h7_p_adj"] = adj

    # R1
    s_ = st(S["H0"] - S["R1"])
    put_set("gain_H0R1", s_, band=False)
    R["gain_H0R1_band_min_low"] = s_.low.min()
    put_set("gain_HR1", st(S["H"] - S["R1"]), band=False, ks=False)

    # calibration
    V = np.random.default_rng(22024).random((n, 11))
    ch = calib(S["F_H"], S["H"], V, Cn)
    for tag, F, ls in [("H", S["F_H"], S["H"]), ("P", S["F_P"], S["P"]), ("N", S["F_N"], S["N"])]:
        c = calib(F, ls, V, Cn)
        R[f"cov90_{tag}"], R[f"cov50_{tag}"], R[f"pit_maxdev_{tag}"] = c["c90"], c["c50"], c["pit"]
        R[f"cov90_{tag}_ci_low"], R[f"cov90_{tag}_ci_high"] = c["c90_ci"]
        R[f"cov50_{tag}_ci_low"], R[f"cov50_{tag}_ci_high"] = c["c50_ci"]
        R[f"pit_maxdev_{tag}_ci_high"] = c["pit_hi"]
    R["h6_decision_code"] = int(ch["c90_ci"][0] >= 0.88 and ch["c90_ci"][1] <= 0.92 and ch["c50_ci"][0] >= 0.47 and ch["c50_ci"][1] <= 0.53 and ch["pit_hi"] <= 0.01)
    R["cov90_H0sd"] = calib(S["F_H0sd"], S["H0sd"], V, None)["c90"]
    R["cov90_Nmap"] = calib(S["F_Nmap"], S["N_map"], V, None)["c90"]
    R["rb1_sd1_cov90_N"] = calib(S["F_N1"], S["N1"], V, None)["c90"]
    R["rb1_sd10_cov90_N"] = calib(S["F_N10"], S["N10"], V, None)["c90"]
    R["end_mass_obs"] = float(((yh[:, 1:12] == 0) | (yh[:, 1:12] == 1)).mean())
    R["end_mass_pred_H"] = float(S["M_H"][:, 1:12].mean())
    R["cov90_H_noends"], R["cov50_H_noends"], R["pit_maxdev_H_noends"] = calib_noends(S["F_H"], S["H"], V, yh)
    R["cov90_H_perid_sd"] = float(ch["c90_id"].std(ddof=1))
    R["cov90_H_perid_sd_binom_ratio"] = R["cov90_H_perid_sd"] / 0.0905
    R["gain_HP_noends_mean"] = noends_mean(HP.d, yh)
    R["gain_H0P_noends_mean"] = noends_mean(S["H0"] - S["P"], yh)
    R["upd_H0_noends_mean"] = noends_mean(Ud["H0"], yh)
    eh = ((yh == 0) | (yh == 1)).sum(1) > 6
    R["gain_HP_endheavy_share"] = HP.perid[eh].sum() / HP.perid.sum()
    R["gain_PP0_mean"] = float((S["P"] - S["P0"])[:, 1:12].mean())
    pk = S["P"][:, 1:12].mean(0)
    R["p_logscore_k1"], R["p_logscore_k11"] = pk[0], pk[10]
    R["p_logscore_slope"] = float(pk @ kv / (kv @ kv))
    R["upd_H0_k1"]  # set by put_set, a missing key here is a code error
    # H3 values are in the upd_H0 set; rb10
    put_set("rb10_h4_upddiff", st(Ud["H0s"] - Ud["H0"]), band=False, ks=False)

    # groups
    dv_he, de_he = design[he], device[he]

    def rank_slots(vals, trn, hel):
        lv, c = np.unique(trn, return_counts=True)
        order = sorted(zip(-c, lv.tolist()))
        top = [x[1] for x in order[:3]]
        return top

    dev_top = rank_slots(device, device[tr], de_he)
    loc_top = rank_slots(locs, locs[tr], locs[he])
    log("device slots", dev_top, "location slots", loc_top)
    age_num = pd.to_numeric(pd.Series(age[he]), errors="coerce").values
    slots = collections.OrderedDict()
    slots["design12"] = dv_he <= 2
    slots["design35"] = dv_he >= 3
    dev_rest = np.ones(n, bool)
    for i, lv in enumerate(dev_top):
        m_ = de_he == lv
        if m_.sum() >= 200:
            slots[f"dev{i + 1}"] = m_
            dev_rest &= ~m_
    slots["devother"] = dev_rest
    # age codes 1 to 7 from the facts file; the code meaning is not in the readable docs (see handoff)
    slots["age18to29"] = np.isin(age_num, [1, 2])
    slots["age30to39"] = age_num == 3
    slots["age40to49"] = age_num == 4
    slots["age50to59"] = age_num == 5
    slots["age60plus"] = np.isin(age_num, [6, 7])
    lo_he = locs[he]
    loc_rest = np.ones(n, bool)
    for i, lv in enumerate(loc_top):
        m_ = lo_he == lv
        if m_.sum() >= 200:
            slots[f"loc{i + 1}"] = m_
            loc_rest &= ~m_
    slots["locother"] = loc_rest
    rng_g = np.random.default_rng(22026)
    GR = {}
    dHP, dW = HP.perid, HHwg.perid
    for nm, m_ in slots.items():
        idx = np.where(m_)[0]
        if len(idx) == 0:
            continue
        cm = np.empty((B, len(idx)))
        for b in range(B):
            cm[b] = np.bincount(rng_g.integers(0, len(idx), len(idx)), minlength=len(idx))
        o = {}
        for lab, d_ in [("gain_HP", dHP), ("HHwg", dW)]:
            bm = cm @ d_[idx] / len(idx)
            mean = float(d_[idx].mean())
            R[f"{lab}_{nm}_mean"] = mean
            R[f"{lab}_{nm}_ci_low"], R[f"{lab}_{nm}_ci_high"] = np.percentile(bm, [2.5, 97.5])
            o[lab] = (mean, float(bm.std(ddof=1)))
        GR[nm] = (o, len(idx))

    def cochran(names, lab):
        vals = [GR[x][0][lab] for x in names if x in GR and GR[x][1] >= 200]
        if len(vals) < 2:
            return np.nan, np.nan, np.nan
        m_ = np.array([v[0] for v in vals])
        w = 1.0 / np.array([v[1] for v in vals]) ** 2
        mw = (w * m_).sum() / w.sum()
        Q = float((w * (m_ - mw) ** 2).sum())
        df = len(vals) - 1
        return Q, max(0.0, (Q - df) / Q) if Q > 0 else 0.0, float(stats.chi2.sf(Q, df))

    fam = dict(design=["design12", "design35"], device=["dev1", "dev2", "dev3", "devother"],
               age=["age18to29", "age30to39", "age40to49", "age50to59", "age60plus"],
               location=["loc1", "loc2", "loc3", "locother"])
    ps, keys = [], []
    for f_, names in fam.items():
        for lab, tag in [("gain_HP", "HP"), ("HHwg", "HHwg")]:
            Q, I2, p = cochran(names, lab)
            ps.append(p)
            keys.append(f"het_p_{tag}_{f_}_adj")
            if f_ == "design":
                if tag == "HP":
                    R["het_Q_HP_design"] = Q
                R[f"het_I2_{tag}_design"] = I2
    for k, v in zip(keys, bh(ps)):
        R[k] = v

    # permutation null, main
    hhwg_perm = []
    for rep in range(5):
        hhwg_perm.append((lambda p: p["H"] - p["H_wg"])(perm_keys([("main", D, tr, he, fit_main)], rep)))
        log("perm repeat", rep)
    reps = np.array([p[:, 1:12].mean() for p in hhwg_perm])
    R["h2_HHwgperm_mean"] = reps.mean()
    R["h2_HHwgperm_k6to11_mean"] = np.mean([p[:, 6:12].mean() for p in hhwg_perm])
    R["h2_HHwgperm_sd_repeats"] = reps.std(ddof=1)
    E = St(HHwg.d - np.mean(hhwg_perm, axis=0), Cn)
    R["h2_E_k6to11_mean"] = float(E.d[:, 6:12].mean())
    R["h2_E_band_min_low_k6to11"] = E.low[5:].min()

    # donor swap
    fam_he = np.where(dv_he <= 2, "d12", "d35")
    cell = np.array([a_ + "|" + b_ for a_, b_ in zip(fam_he, de_he)])
    sw = []
    for rep in range(5):
        def run(rep=rep):
            rng = np.random.default_rng(np.random.SeedSequence(22023, spawn_key=(rep,)))
            don = np.arange(n)
            for c_ in sorted(set(cell.tolist())):
                ix = np.where(cell == c_)[0]
                if len(ix) > 1:
                    off_ = rng.integers(1, len(ix), len(ix))
                    don[ix] = ix[(np.arange(len(ix)) + off_) % len(ix)]
            return {"H": score_H(D, he, fit_main(), donor=don)["ls"]}

        sw.append(U(f"donor{rep}", run, ["H"], n)["H"] - S["P"])
    rm = np.array([d_[:, 1:12].mean() for d_ in sw])
    R["null_gain_HP_mean"] = rm.mean()
    R["null_swap_sd"] = rm.std(ddof=1)
    s_ = st(sw[0])
    R["null_gain_HP_ci_low"], R["null_gain_HP_ci_high"] = s_.ci

    # m_Ha
    s_ = st(Ud["Ha"] - Ud["H0sda"])
    put_set("m_HaH0sda", s_, ci=False)
    log("main numbers done, core time", t_core)

    # dry run
    sim_codes = {}
    sim_ok = True
    r_sim = r
    gaps = {}
    for idx_, name in enumerate(["S0", "S1", "S1g"]):
        if left() < 3 * t_core + 600:
            log("SKIP dry run", name, "time left", left())
            sim_ok = False
            break
        Ds = memo(lambda name=name, idx_=idx_: gen_sim(name, idx_, r_sim))
        trs, hes = np.arange(17000), np.arange(17000, 28300)
        Cz = np.zeros((28300, 0))
        fits = memo(lambda Ds=Ds: fit_pop(Ds(), trs, Cz))

        def run_fix(Ds=Ds, fits=fits):
            o, _ = fixed_models(Ds(), trs, hes, fits(), {"H0sd", "H0sd_w"})
            return {"H0sd": o["H0sd"], "H0sd_prior": o["H0sd_prior"], "F_H0sd": o["F_H0sd"]}

        Y = U(f"sim{name}_y", lambda Ds=Ds: {"y": Ds()["y"][hes]}, ["y"], 11300)["y"]
        fx = U(f"sim{name}_fix", run_fix, ["H0sd", "H0sd_prior", "F_H0sd"], 11300)
        parts = [(f"sim{name}", _LazyD(Ds), trs, hes, fits)]
        co = core_keys(parts)
        cs = gaps.setdefault("Cn", counts(11300))
        sW = St(co["H"] - co["H_wg"], cs)
        code = h2_raw_code(parts, sW.d, cs, sW)
        sim_codes[name] = code
        R[f"sim_h2_decision_code_{name}"] = code
        if name == "S0":
            R["sim_mde_HHwg"] = 2.8 * sW.se_mean
            R["sim_band_halfwidth_HHwg_max"] = sW.hw.max()
            R["sim_D_raw_mean_S0"] = float((co["H"] - fx["H0sd"])[:, 1:12].mean())
        if name == "S1":
            R["sim_HHwg_mean_S1"] = sW.mean
            R["sim_HHw_mean_S1"] = float((co["H"] - co["H_w"])[:, 1:12].mean())
            R["sim_D_raw_mean_S1"] = float((co["H"] - fx["H0sd"])[:, 1:12].mean())
            R["sim_Dm_mean_S1"] = float(((co["H"] - co["P"]) - (fx["H0sd"] - fx["H0sd_prior"]))[:, 1:12].mean())
            Vs = np.random.default_rng(22024).random((11300, 11))
            R["sim_cov90_H_S1"] = calib(co["F_H"], co["H"], Vs, None)["c90"]
            R["sim_cov90_H0sd_S1"] = calib(fx["F_H0sd"], fx["H0sd"], Vs, None)["c90"]
        if name == "S1g":
            R["sim_HHwg_mean_S1g"] = sW.mean
            R["sim_HHw_mean_S1g"] = float((co["H"] - co["H_w"])[:, 1:12].mean())
            R["sim_HwHwg_mean_S1g"] = float((co["H_w"] - co["H_wg"])[:, 1:12].mean())
        log("sim", name, "code", code)

    h5_ok = True
    for idx_, name in zip([3, 4, 5], ["S0d", "S1d", "S1d_half"]):
        if left() < t_core + 300:
            log("SKIP dry run", name)
            h5_ok = False
            break
        trs, hes = np.arange(17000), np.arange(17000, 28300)

        def run_d(name=name, idx_=idx_):
            Dd = gen_sim(name, idx_, r_sim)
            f = fit_pop(Dd, trs, np.zeros((28300, 0)), joint=False)
            o, _ = fixed_models(Dd, trs, hes, f, {"H0s", "H0sd", "H0sd_w"})
            return {"H0s": o["H0s"], "H0sd": o["H0sd"], "H0sd_w": o["H0sd_w"]}

        o = U(f"sim{name}_d", run_d, ["H0s", "H0sd", "H0sd_w"], 11300)
        cs = gaps.setdefault("Cn", counts(11300))
        s5 = St(o["H0sd"] - o["H0sd_w"], cs)
        code = code_rule(s5.low, s5.high)
        sim_codes[name] = code
        R[f"sim_h5_decision_code_{name}"] = code
        if name == "S0d":
            R["sim_band_halfwidth_H5_max"] = s5.hw.max()
        if name == "S1d":
            R["sim_D5_raw_mean_S1d"] = float((o["H0sd"] - o["H0s"])[:, 1:12].mean())
        log("sim", name, "code", code)
    gaps.clear()

    def report_h2(raw):
        c_ = raw
        if c_ == 0 and (R["sim_band_halfwidth_HHwg_max"] > DELTA or sim_codes["S1"] != 1 or sim_codes["S1g"] != 1):
            c_ = 2
        if c_ == 1 and sim_codes["S0"] == 1:
            c_ = 2
        return c_

    if sim_ok:
        raw = code_rule(HHwg.low, HHwg.high, E.low)
        R["h2_decision_code"] = report_h2(raw)
        c_ = R["h2_decision_code"]
        raw_ok = R["gain_HH0sda_band_min_low_k6to11"] > DELTA or R["gain_HH0sda_k6to11_ci_low"] > DELTA
        mat_ok = R["m_HH0sda_band_min_low_k6to11"] > DELTA or R["m_HH0sda_k6to11_ci_low"] > DELTA
        R["h2_label_code"] = int(c_ == 1 and raw_ok and mat_ok)
    if h5_ok:
        c5 = code_rule(H5.low, H5.high)
        if c5 == 0 and (R["sim_band_halfwidth_H5_max"] > DELTA or sim_codes["S1d"] != 1):
            c5 = 2
        if c5 == 1 and sim_codes["S0d"] == 1:
            c5 = 2
        R["h5_decision_code"] = c5

    # robustness blocks with refits
    def rb_block(pref, parts):
        if left() < 2 * t_core + 300:
            log("SKIP", pref, "time left", left())
            return
        co = core_keys(parts)
        nn = co["H"].shape[0]
        cc = counts(nn)
        HPr = St(co["H"] - co["P"], cc)
        HWr = St(co["H"] - co["H_wg"], cc)
        if pref != "tb":
            R[f"{pref}_n_ids_heldout"] = nn
        R[f"{pref}_gain_HP_mean"] = HPr.mean
        R[f"{pref}_gain_HP_ci_low"], R[f"{pref}_gain_HP_ci_high"] = HPr.ci
        R[f"{pref}_HHwg_mean"] = HWr.mean
        R[f"{pref}_HHwg_ci_low"], R[f"{pref}_HHwg_ci_high"] = HWr.ci
        if pref == "tb":
            return
        R[f"{pref}_HHwg_band_min_low"], R[f"{pref}_HHwg_band_max_high"] = HWr.low.min(), HWr.high.max()
        Vr = np.random.default_rng(22024).random((nn, 11))
        R[f"{pref}_cov90_H"] = calib(co["F_H"], co["H"], Vr, None)["c90"]
        if sim_ok:
            R[f"{pref}_h2_decision_code"] = report_h2(h2_raw_code(parts, HWr.d, cc, HWr))
        log(pref, "done")

    def block_rb(tag, Dx, keep_tr, keep_he, use_design=None):
        """Refit with covariate levels recounted on the block's own training ids."""
        Cx = make_C(design if use_design is None else use_design, device, keep_tr)
        f = memo(lambda: fit_pop(Dx, keep_tr, Cx))
        return (tag, Dx, keep_tr, keep_he, f)

    d35 = design >= 3
    tr35 = tr[d35[tr]]
    he35 = he[d35[he]]
    tr12 = tr[~d35[tr]]
    he12 = he[~d35[he]]
    rb_block("tb", [block_rb("tb", D, tr35, he12)])

    nv = 12 * R["n_ids_valid"]
    R["rb4_squeeze_n"] = nv
    Dl = dict(D)
    Dl["logit_n"] = nv
    rb_block("rb4", [block_rb("rb4", Dl, tr, he)])

    nz = np.ptp(y, axis=1) > 0
    rb_block("rb6", [block_rb("rb6", D, tr[nz[tr]], he[nz[he]])])
    rb_block("rb7", [block_rb("rb7", D, tr35, he35)])
    frac2 = np.array([sha_frac("b22-dev-v2", s) for s in ids])
    rb_block("rb8", [block_rb("rb8", D, np.where(frac2 < 0.6)[0], np.where(frac2 >= 0.6)[0])])
    rb_block("rb9", [block_rb("rb9a", D, tr12, he12), block_rb("rb9b", D, tr35, he35)])

    finish()


class _LazyD(dict):
    """Build the synthetic data set only if a unit really needs it."""

    def __init__(self, getter):
        super().__init__()
        self._g = getter

    def __getitem__(self, k):
        return self._g()[k]


def finish():
    out = {}
    dropped = []
    for k, v in R.items():
        f = float(v)
        if np.isfinite(f):
            out[k] = f
        else:
            dropped.append(k)
    log("not finite, left out of the results:", dropped)
    log("numbers written:", len(out), "time", time.time() - T0)
    factoryplot.results(out)


if __name__ == "__main__":
    main()
