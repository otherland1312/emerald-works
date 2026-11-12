#!/usr/bin/env python3
"""Blind re-derivation, task 303, project labQ-q04 (stage 5).

Independent implementation from analysis/plan.md and the raw exploration table.
Route: penalised marginal likelihood of the cumulative-logit bifactor model is
maximised DIRECTLY (L-BFGS-B on the analytic gradient of the quadrature marginal
log-likelihood, Fisher identity), not by Bock-Aitkin EM. Same estimator, other route.

Scope (see handoff): primary R1 pipeline (0+Z+C vs 1+Z+C, 7 families x 5 folds x
5 repeats), benchmarks, calibration, ECE, R4, eta, r_V, counts; then, as time allows,
R2b and the R1 robustness arms ridge 5, ridge 1, collapse 10, weighted, screen-out.
Not derived: null model, refit check, k steps, R2 (E+R), model L and recovery.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import json
import hashlib
import warnings
import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.special import expit, logsumexp

warnings.filterwarnings("ignore", category=RuntimeWarning)

T0 = time.time()
DATA = "/data/econographics/econographics.tab"

# name, design J, type, family, orientation group
SCREENS = [
    ("ambAversion1FirstRHSRow", 20, "std", "U", "plus"),
    ("ambAversion2FirstRHSRow", 18, "std", "U", "plus"),
    ("riskAversionMPL1FirstRHSRow", 20, "std", "U", "plus"),
    ("riskAversionMPL2FirstRHSRow", 18, "std", "U", "plus"),
    ("compoundUrnsMPL1FirstRHSRow", 20, "std", "U", "plus"),
    ("compoundUrnsMPL2FirstRHSRow", 18, "std", "U", "plus"),
    ("probWeightMPL1FirstRHSRow", 17, "std", "P", "minus"),
    ("probWeightMPL2FirstRHSRow", 17, "std", "P", "minus"),
    ("probWeightMPL3FirstRHSRow", 17, "std", "P", "minus"),
    ("probWeightMPL4FirstRHSRow", 17, "std", "P", "minus"),
    ("WTA1FirstRHSRow", 20, "std", "V", "plus"),
    ("WTA2FirstRHSRow", 18, "std", "V", "plus"),
    ("WTP1FirstRHSRow", 20, "std", "V", "minus"),
    ("WTP2FirstRHSRow", 18, "std", "V", "minus"),
    ("distPreferenceMPL1FirstRHSRow", 13, "D", "D", "none"),
    ("distPreferenceMPL2FirstRHSRow", 13, "D", "D", "none"),
    ("distPreferenceMPL3FirstRHSRow", 13, "D", "D", "none"),
    ("distPreferenceMPL4FirstRHSRow", 13, "D", "D", "none"),
    ("riskAversionMPL3FirstRHSRow", 19, "std", "M", "plus"),
    ("riskAversionMPL4FirstRHSRow", 16, "std", "M", "plus"),
    ("lossAversionMPL3FirstRHSRow", 18, "std", "M", "plus"),
    ("lossAversionMPL4FirstRHSRow", 16, "std", "M", "plus"),
    ("timeDiscountMPL1FirstRHSRow", 14, "T", "T", "none"),
    ("timeDiscountMPL2FirstRHSRow", 17, "T", "T", "none"),
    ("lossAversionMPL1FirstRHSRow", 20, "std", "X", "plus"),
    ("lossAversionMPL2FirstRHSRow", 20, "std", "X", "plus"),
]
FAMS = ["U", "P", "V", "D", "M", "T", "X"]
FAM_TYPE = {"U": "free", "P": "free", "V": "free", "D": "free", "M": "free",
            "T": "testlet", "X": "testlet"}
NOTD = ["U", "P", "V", "M", "X"]
KMAXC = 20
NQ1 = 21
NR = 15
DELTA = 0.05
B_BOOT = 2000


# ---------------------------------------------------------------- quadrature
def gh(n):
    x, w = np.polynomial.hermite_e.hermegauss(n)
    return x, w / w.sum()


# ---------------------------------------------------------------- model spec
class Spec:
    def __init__(self, K, fam, fam_types, nfac, load_type, P, ridge_sd):
        K = np.asarray(K, int)
        fam = np.asarray(fam, int)
        if np.any(np.diff(fam) < 0):
            raise RuntimeError("families must be contiguous")
        self.K, self.S, self.fam = K, len(K), fam
        self.F = int(fam.max()) + 1
        self.fam_types = list(fam_types)
        self.fcount = np.bincount(fam, minlength=self.F)
        self.fstart = np.concatenate([[0], np.cumsum(self.fcount)[:-1]]).astype(int)
        self.nfac, self.load_type, self.P, self.ridge = nfac, load_type, P, ridge_sd
        if nfac == 0:
            self.thq, self.wq = np.zeros(1), np.ones(1)
        else:
            self.thq, self.wq = gh(NQ1)
        self.eta, self.wr = gh(NR)
        self.logwq, self.logwr = np.log(self.wq), np.log(self.wr)
        self.Kmax = int(K.max())
        i = 0
        self.tau_sl = []
        for s in range(self.S):
            self.tau_sl.append(slice(i, i + K[s] - 1))
            i += K[s] - 1
        self.b_sl = slice(i, i + self.S * P)
        i += self.S * P
        self.lam_sl, self.rp_i = None, None
        if nfac == 1 and load_type == "free":
            self.lam_sl = slice(i, i + self.S)
            i += self.S
        elif nfac == 1 and load_type == "rp":
            self.rp_i = i
            i += 1
        self.a_sc = np.array([s for s in range(self.S) if self.fam_types[fam[s]] == "free"], int)
        self.a_sl = slice(i, i + len(self.a_sc))
        i += len(self.a_sc)
        self.tl_f = [f for f in range(self.F) if self.fam_types[f] == "testlet"]
        self.tl_sl = slice(i, i + len(self.tl_f))
        i += len(self.tl_f)
        self.npar = i


def unpack(spec, th):
    S = spec.S
    tau_pad = np.full((S, spec.Kmax + 1), np.inf)
    tau_pad[:, 0] = -np.inf
    gaps = []
    for s in range(S):
        t = th[spec.tau_sl[s]]
        eg = np.exp(t[1:])
        tau_pad[s, 1:spec.K[s]] = t[0] + np.concatenate([[0.0], np.cumsum(eg)])
        gaps.append(eg)
    B = th[spec.b_sl].reshape(S, spec.P)
    lam = np.zeros(S)
    if spec.lam_sl is not None:
        lam = th[spec.lam_sl].copy()
    elif spec.rp_i is not None:
        lam[:] = np.exp(0.5 * th[spec.rp_i])
    a = np.zeros(S)
    a[spec.a_sc] = th[spec.a_sl]
    tl = th[spec.tl_sl]
    for j, f in enumerate(spec.tl_f):
        a[spec.fam == f] = np.exp(0.5 * tl[j])
    return tau_pad, gaps, B, lam, a


def cell_probs(spec, tau_pad, B, lam, a, X, Yc):
    n, S = Yc.shape
    sidx = np.arange(S)[None, :]
    UP = tau_pad[sidx, Yc + 1]
    LO = tau_pad[sidx, Yc]
    m = X @ B.T
    lin = (m[:, :, None, None] + (lam[:, None] * spec.thq[None, :])[None, :, :, None]
           + (a[:, None] * spec.eta[None, :])[None, :, None, :])
    u = UP[:, :, None, None] - lin
    l = LO[:, :, None, None] - lin
    su = expit(u)
    sl = expit(l)
    P = su - sl
    big = l > 0
    if big.any():
        P[big] = expit(-l[big]) - expit(-u[big])
    np.maximum(P, 1e-300, out=P)
    return su, sl, P, m


def objective(th, spec, X, Yc, M, w):
    tau_pad, gaps, B, lam, a = unpack(spec, th)
    S = spec.S
    su, sl, P, _ = cell_probs(spec, tau_pad, B, lam, a, X, Yc)
    Mf = M.astype(float)
    logP = np.log(P) * Mf[:, :, None, None]
    SF = np.add.reduceat(logP, spec.fstart, axis=1)
    A = logsumexp(SF + spec.logwr, axis=3)
    Bq = A.sum(axis=1)
    ll = logsumexp(Bq + spec.logwq, axis=1)
    pen = -0.5 * np.sum(B ** 2) / spec.ridge ** 2
    if spec.lam_sl is not None:
        pen -= 0.5 * np.sum(lam ** 2) / 4.0
    pen -= 0.5 * np.sum(a[spec.a_sc] ** 2) / 4.0
    val = float(np.sum(w * ll) + pen)
    # gradient (Fisher identity: posterior-weighted complete-data scores)
    pi = np.exp(Bq + spec.logwq - ll[:, None])
    rho = np.exp(SF + spec.logwr - A[..., None])
    om = pi[:, None, :, None] * np.repeat(rho, spec.fcount, axis=1)
    om *= (w[:, None] * Mf)[:, :, None, None]
    r = om / P
    Gu = r * (su * (1.0 - su))
    Gl = r * (sl * (1.0 - sl))
    Glin = Gl - Gu
    gm = Glin.sum(axis=(2, 3))
    grad = np.zeros(spec.npar)
    if spec.P:
        grad[spec.b_sl] = (gm.T @ X).ravel() - B.ravel() / spec.ridge ** 2
    if spec.nfac == 1:
        glam = (Glin.sum(axis=3) * spec.thq[None, None, :]).sum(axis=(0, 2))
        if spec.lam_sl is not None:
            grad[spec.lam_sl] = glam - lam / 4.0
        else:
            grad[spec.rp_i] = np.sum(glam) * lam[0] * 0.5
    ga = (Glin.sum(axis=2) * spec.eta[None, None, :]).sum(axis=(0, 2))
    grad[spec.a_sl] = ga[spec.a_sc] - a[spec.a_sc] / 4.0
    for j, f in enumerate(spec.tl_f):
        sel = spec.fam == f
        grad[spec.tl_sl.start + j] = np.sum(ga[sel] * a[sel]) * 0.5
    GUP = Gu.sum(axis=(2, 3))
    GLO = -Gl.sum(axis=(2, 3))
    Gpad = np.zeros((S, spec.Kmax + 1))
    sfull = np.broadcast_to(np.arange(S)[None, :], Yc.shape)
    np.add.at(Gpad, (sfull, Yc + 1), GUP)
    np.add.at(Gpad, (sfull, Yc), GLO)
    for s in range(S):
        Gt = Gpad[s, 1:spec.K[s]]
        rc = np.cumsum(Gt[::-1])[::-1]
        sls = spec.tau_sl[s]
        grad[sls.start] = Gt.sum()
        if spec.K[s] > 2:
            grad[sls.start + 1:sls.stop] = gaps[s] * rc[1:]
    return -val, -grad


def start_values(spec, Yc, M, seed=None):
    th = np.zeros(spec.npar)
    for s in range(spec.S):
        y = Yc[M[:, s], s]
        cnt = np.bincount(y, minlength=spec.K[s]).astype(float) + 0.5
        cum = np.cumsum(cnt)[:-1] / cnt.sum()
        tau = np.log(cum / (1.0 - cum))
        sls = spec.tau_sl[s]
        th[sls.start] = tau[0]
        if spec.K[s] > 2:
            th[sls.start + 1:sls.stop] = np.log(np.maximum(np.diff(tau), 1e-3))
    load_idx = []
    if spec.lam_sl is not None:
        th[spec.lam_sl] = 0.5
        load_idx += list(range(spec.lam_sl.start, spec.lam_sl.stop))
    if spec.rp_i is not None:
        th[spec.rp_i] = np.log(0.25)
        load_idx.append(spec.rp_i)
    th[spec.a_sl] = 0.5
    load_idx += list(range(spec.a_sl.start, spec.a_sl.stop))
    th[spec.tl_sl] = np.log(0.25)
    load_idx += list(range(spec.tl_sl.start, spec.tl_sl.stop))
    if seed is not None and load_idx:
        rng = np.random.default_rng(seed)
        li = np.array(load_idx)
        th[li] += rng.normal(0.0, 0.1, size=len(li))
    return th


def fit(spec, X, Yc, M, w, seed=None):
    def run(x):
        res = optimize.minimize(objective, x, args=(spec, X, Yc, M, w), jac=True,
                                method="L-BFGS-B",
                                options={"maxiter": 5000, "maxfun": 20000, "ftol": 1e-12,
                                         "gtol": 1e-5, "maxcor": 20})
        conv = bool(res.success) or float(np.max(np.abs(res.jac))) < 1e-3
        return res, conv
    res, conv = run(start_values(spec, Yc, M, seed))
    if not conv:
        res2, conv2 = run(start_values(spec, Yc, M, 7104))
        if conv2 or res2.fun < res.fun:
            res, conv = res2, conv2
    return res.x, conv, -float(res.fun)


def family_terms(spec, th, X, Yc, M):
    tau_pad, gaps, B, lam, a = unpack(spec, th)
    _, _, P, m = cell_probs(spec, tau_pad, B, lam, a, X, Yc)
    logP = np.log(P) * M.astype(float)[:, :, None, None]
    SF = np.add.reduceat(logP, spec.fstart, axis=1)
    A = logsumexp(SF + spec.logwr, axis=3)
    return A, tau_pad, lam, a, m


def predict_family(spec, th, X, Yc, M, f):
    A, tau_pad, lam, a, m = family_terms(spec, th, X, Yc, M)
    BA = A.sum(axis=1) - A[:, f]
    logpi = BA + spec.logwq
    logpi = logpi - logsumexp(logpi, axis=1, keepdims=True)
    joint = logsumexp(logpi + A[:, f], axis=1)
    sc = list(range(spec.fstart[f], spec.fstart[f] + spec.fcount[f]))
    nobs = M[:, sc].sum(axis=1)
    lif = np.where(nobs > 0, joint / np.maximum(nobs, 1), np.nan)
    pi = np.exp(logpi)
    marg = {}
    for s in sc:
        tau = tau_pad[s, 1:spec.K[s]]
        lin = (m[:, s][:, None, None] + lam[s] * spec.thq[None, :, None]
               + a[s] * spec.eta[None, None, :])
        cdf = expit(tau[None, None, None, :] - lin[..., None])
        Fc = np.einsum("nqrk,nq,r->nk", cdf, pi, spec.wr)
        n = Fc.shape[0]
        full = np.concatenate([np.zeros((n, 1)), Fc, np.ones((n, 1))], axis=1)
        marg[s] = np.maximum(np.diff(full, axis=1), 0.0)
    return lif, marg, sc


# ---------------------------------------------------------------- coding
def offered(J, typ):
    if typ == "std":
        rows = list(range(2, J + 1))
        return np.array([(j - 2) / (J - 2) for j in rows]), None
    if typ == "T":
        p = [(j - 2) / (J - 1) for j in range(2, J + 1)] + [1.0]
        return np.array(p), J - 1
    p = [(j - 1) / J for j in range(1, J + 1)] + [1.0]
    return np.array(p), J


def map_value(v, J, typ):
    """offered index or None if not mappable; -2 for missing."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return -2
    if abs(v - round(v)) > 1e-9:
        return None
    v = int(round(v))
    if typ == "std":
        return v - 2 if 2 <= v <= J else None
    if typ == "T":
        if 2 <= v <= J:
            return v - 2
        return J - 1 if v == -1 else None
    if 1 <= v <= J:
        return v - 1
    return J if v == -1 else None


def merge_groups(cnt, groups, src, dst):
    cnt[dst] += cnt[src]
    groups[dst] = sorted(groups[src] + groups[dst])
    del cnt[src]
    del groups[src]


def collapse_table(off_counts, obs_off, thr):
    cnt = [int(c) for c in off_counts]
    groups = [[o] for o in range(len(cnt))]
    while len(cnt) > 1 and cnt[0] < thr:
        merge_groups(cnt, groups, 0, 1)
    while len(cnt) > 1 and cnt[-1] < thr:
        merge_groups(cnt, groups, len(cnt) - 1, len(cnt) - 2)
    so = np.sort(obs_off)
    med_off = int(so[(len(so) - 1) // 2])
    while True:
        low = [k for k in range(1, len(cnt) - 1) if cnt[k] < thr]
        if not low:
            break
        k = low[0]
        mc = [gi for gi, g in enumerate(groups) if med_off in g][0]
        if cnt[k - 1] < cnt[k + 1]:
            tgt = k - 1
        elif cnt[k + 1] < cnt[k - 1]:
            tgt = k + 1
        else:
            tgt = k + 1 if mc > k else k - 1
        merge_groups(cnt, groups, k, tgt)
    mp = np.empty(len(off_counts), int)
    for gi, g in enumerate(groups):
        mp[g] = gi
    return mp, med_off


def fold_merge(map0, ytr_off, med_off):
    cat_map = np.arange(int(map0.max()) + 1)
    while True:
        Kc = int(cat_map.max()) + 1
        cnt = np.bincount(cat_map[map0[ytr_off]], minlength=Kc)
        z = np.where(cnt == 0)[0]
        if len(z) == 0 or Kc <= 2:
            break
        k = int(z[0])
        med = int(cat_map[map0[med_off]])
        if k == 0:
            tgt = 1
        elif k == Kc - 1:
            tgt = Kc - 2
        else:
            tgt = k + 1 if med > k else k - 1
        lab = np.arange(Kc)
        lab[k] = tgt
        lab = np.unique(lab, return_inverse=True)[1]
        cat_map = lab[cat_map]
    return cat_map[map0]


def compute_C(pmat, never, meta, f):
    fam = meta["fam"]
    typ = meta["typ"]
    grp = meta["grp"]
    A = fam != f
    td = A & np.isin(typ, ["T", "D"])
    ori = A & (typ == "std")
    eps = 1e-12
    nev = np.where(np.isnan(pmat), np.nan, never.astype(float))
    c1 = np.nanmean(nev[:, td], axis=1) if td.any() else np.full(pmat.shape[0], np.nan)
    po = pmat[:, ori]
    e01 = np.where(np.isnan(po), np.nan, ((po == 0.0) | (po == 1.0)).astype(float))
    c2 = np.nanmean(e01, axis=1)
    pa = pmat[:, A]
    mid = np.where(np.isnan(pa), np.nan,
                   ((pa >= 1 / 3 - eps) & (pa <= 2 / 3 + eps)).astype(float))
    c3 = np.nanmean(mid, axis=1)
    med = np.nanmedian(pa, axis=1)
    c4 = 1.0 - np.nanmean(np.abs(pa - med[:, None]), axis=1)
    pplus = np.nanmean(pmat[:, A & (grp == "plus")], axis=1)
    pminus = np.nanmean(pmat[:, A & (grp == "minus")], axis=1)
    c5 = 0.5 * (pplus + pminus)
    return np.column_stack([c1, c2, c3, c4, c5])


def standardise(Xr, tr):
    Xr = Xr.astype(float).copy()
    mu = np.nanmean(Xr[tr], axis=0)
    for j in range(Xr.shape[1]):
        bad = np.isnan(Xr[:, j])
        if bad.any():
            Xr[bad, j] = mu[j] if np.isfinite(mu[j]) else 0.0
    mu = Xr[tr].mean(axis=0)
    sd = Xr[tr].std(axis=0)
    keep = sd > 1e-12
    return (Xr[:, keep] - mu[keep]) / sd[keep]


def build_categories(t, tr):
    Yoff = t["Yoff"]
    N, S = Yoff.shape
    M = Yoff >= 0
    Ycat = np.full((N, S), -1, int)
    maps, nrows, K = [], [], np.zeros(S, int)
    for s in range(S):
        m0 = t["maps"][s]
        if tr is None:
            fm = m0
        else:
            ytr = Yoff[tr, s]
            ytr = ytr[ytr >= 0]
            fm = fold_merge(m0, ytr, t["med_off"][s])
        maps.append(fm)
        K[s] = int(fm.max()) + 1
        nrows.append(np.bincount(fm, minlength=K[s]))
        ok = M[:, s]
        Ycat[ok, s] = fm[Yoff[ok, s]]
    return Ycat, M, maps, nrows, K


def design(t, f, tr):
    cols = [t["Zraw"]]
    if t["cset"] in ("C", "C-"):
        C = compute_C(t["pmat"], t["never"], t["meta"], f)
        if t["cset"] == "C-":
            C = C[:, :4]
        cols.append(C)
    return standardise(np.column_stack(cols), tr)


MODEL_DEF = {"k0": (0, None), "k1": (1, "free"), "rp": (1, "rp")}


def run_task(t):
    tr, te, f = t["train"], t["test"], t["fam_i"]
    Ycat, M, maps, nrows, K = build_categories(t, tr)
    X = design(t, f, tr)
    nfac, lt = MODEL_DEF[t["model"]]
    spec = Spec(K, t["meta"]["fam"], t["fam_types"], nfac, lt, X.shape[1], t["ridge"])
    Yc = np.where(M, Ycat, 0)
    w = t["w"]
    th, conv, pll = fit(spec, X[tr], Yc[tr], M[tr], w[tr])
    lif, marg, sc = predict_family(spec, th, X[te], Yc[te], M[te], f)
    out = [float(conv), pll]
    for j, i in enumerate(te):
        out.append(lif[j])
        for s in sc:
            pr = np.zeros(KMAXC)
            pr[:K[s]] = marg[s][j]
            if M[i, s]:
                o = int(Ycat[i, s])
                rl = np.log(max(pr[o], 1e-300)) - np.log(nrows[s][o])
                rowp = marg[s][j][maps[s]] / nrows[s][maps[s]]
                Fr = np.cumsum(rowp)
                pv = t["p_off"][s]
                ind = (np.arange(len(pv)) >= t["Yoff"][i, s]).astype(float)
                crps = float(np.sum((Fr[:-1] - ind[:-1]) ** 2 * np.diff(pv)))
            else:
                o, rl, crps = -1, np.nan, np.nan
            out.extend(pr.tolist())
            out.extend([o, K[s], rl, crps])
    return np.array(out, float)


def run_full(t):
    allidx = np.arange(t["Yoff"].shape[0])
    Ycat, M, maps, nrows, K = build_categories(t, None)
    X = design(t, -1, allidx)
    spec = Spec(K, t["meta"]["fam"], t["fam_types"], 1, "free", X.shape[1], t["ridge"])
    Yc = np.where(M, Ycat, 0)
    th, conv, pll = fit(spec, X, Yc, M, t["w"], seed=t["seed"])
    A, _, _, _, _ = family_terms(spec, th, X, Yc, M)
    lp = A.sum(axis=1) + spec.logwq
    pi = np.exp(lp - logsumexp(lp, axis=1, keepdims=True))
    eap = pi @ spec.thq
    return np.concatenate([[pll, float(conv)], eap])


# ---------------------------------------------------------------- checks
def gradient_check():
    rng = np.random.default_rng(1)
    n, K, fam, ft, P = 25, [4, 5, 3, 4], [0, 0, 1, 1], ["free", "testlet"], 2
    X = rng.normal(size=(n, P))
    Y = np.column_stack([rng.integers(0, k, n) for k in K])
    M = np.ones((n, 4), bool)
    M[0, 1] = False
    M[3, 2] = False
    Yc = np.where(M, Y, 0)
    w = rng.uniform(0.5, 1.5, n)
    for nfac, lt in [(0, None), (1, "free"), (1, "rp")]:
        spec = Spec(K, fam, ft, nfac, lt, P, 0.5)
        th = start_values(spec, Yc, M) + rng.normal(0, 0.3, spec.npar)
        _, g = objective(th, spec, X, Yc, M, w)
        num = np.zeros_like(th)
        for j in range(len(th)):
            e = np.zeros_like(th)
            e[j] = 1e-6
            num[j] = (objective(th + e, spec, X, Yc, M, w)[0]
                      - objective(th - e, spec, X, Yc, M, w)[0]) / 2e-6
        err = np.max(np.abs(num - g)) / max(1.0, np.max(np.abs(g)))
        if err > 1e-4:
            raise RuntimeError(f"gradient check failed nfac={nfac} {lt}: {err}")
    print("gradient check passed", flush=True)


def ordered_model_check(Ycat_s, Ks, X):
    try:
        from statsmodels.miscmodels.ordinal_model import OrderedModel
        spec = Spec([Ks], [0], ["none"], 0, None, X.shape[1], 1e6)
        M = np.ones((len(Ycat_s), 1), bool)
        Yc = Ycat_s[:, None]
        th, conv, pll = fit(spec, X, Yc, M, np.ones(len(Ycat_s)))
        om = OrderedModel(Ycat_s, X, distr="logit").fit(method="bfgs", disp=False, maxiter=2000)
        print(f"code check vs OrderedModel: mine {pll:.6f} statsmodels {om.llf:.6f}", flush=True)
    except Exception as exc:  # report only
        print(f"OrderedModel check skipped: {exc}", flush=True)


# ---------------------------------------------------------------- stats helpers
def q(x, p):
    return float(np.quantile(np.asarray(x, float), p))


def p_rule(g, seed=4406, nflip=10000):
    g = np.asarray(g, float)
    g = g[np.isfinite(g)]
    n = len(g)
    sk = stats.skew(g, bias=False)
    ku = stats.kurtosis(g, bias=False)
    if abs(sk) <= 1.0 and ku <= 5.0:
        return float(stats.ttest_1samp(g, 0.0).pvalue)
    rng = np.random.default_rng(seed)
    sg = rng.choice(np.array([-1.0, 1.0]), size=(nflip, n))
    pm = (sg * g[None, :]).mean(axis=1)
    return float((1 + np.sum(np.abs(pm) >= abs(g.mean()) - 1e-15)) / (nflip + 1))


def bh(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    ranked = p[o] * m / np.arange(1, m + 1)
    adj = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(m)
    out[o] = np.minimum(adj, 1.0)
    return out


def holm(p):
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    adj = np.maximum.accumulate((m - np.arange(m)) * p[o])
    out = np.empty(m)
    out[o] = np.minimum(adj, 1.0)
    return out


def gain_summary(D, wts, counts, fam_idx):
    Df = D[:, fam_idx]
    mask = np.isfinite(Df)
    Dz = np.where(mask, Df, 0.0)
    wm = wts[:, None] * mask
    point_f = (wts[:, None] * Dz).sum(axis=0) / wm.sum(axis=0)
    cw = counts * wts[None, :]
    bf = (cw @ Dz) / (cw @ mask.astype(float))
    agg = bf.mean(axis=1)
    return float(point_f.mean()), q(agg, 0.05), q(agg, 0.95), point_f, bf


def calib_s(LPm, MASK, obsLP, wc):
    s = 1.0
    for _ in range(200):
        z = np.where(MASK, s * LPm, -np.inf)
        zmax = z.max(axis=1, keepdims=True)
        e = np.exp(z - zmax)
        pw = e / e.sum(axis=1, keepdims=True)
        E = (pw * LPm).sum(axis=1)
        V = (pw * LPm ** 2).sum(axis=1) - E ** 2
        g = np.sum(wc * (obsLP - E))
        h = -np.sum(wc * V)
        if h >= 0:
            break
        s_new = float(np.clip(s - g / h, 0.05, 5.0))
        if abs(s_new - s) < 1e-10:
            s = s_new
            break
        s = s_new
    return s


def ece_sorted(pred_s, ind_s, cnt=None):
    if cnt is not None:
        pred_s = np.repeat(pred_s, cnt)
        ind_s = np.repeat(ind_s, cnt)
    N = len(pred_s)
    qq, rem = divmod(N, 10)
    sizes = np.array([qq + 1] * rem + [qq] * (10 - rem))
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]])
    starts = starts[sizes > 0]
    sp = np.add.reduceat(pred_s, starts)
    sy = np.add.reduceat(ind_s, starts)
    return float(np.sum(np.abs(sp - sy)) / N)


# ---------------------------------------------------------------- main
def main():
    import factoryplot
    from concurrent.futures import ProcessPoolExecutor

    budget = float(os.environ.get("FACTORY_SANDBOX_S", "3600"))
    margin = max(1800.0, 0.05 * budget)

    def remaining():
        return budget - (time.time() - T0)

    res = {}

    def put(name, val):
        try:
            v = float(val)
        except Exception:
            return
        if np.isfinite(v):
            res[name] = v

    df = pd.read_csv(DATA, sep="\t", low_memory=False)
    need = ["caseid", "weight", "birthyr", "gender", "educ", "faminc", "IQ", "CRT"] + [s[0] for s in SCREENS]
    miss = [c for c in need if c not in df.columns]
    if miss:
        raise SystemExit(f"INTEGRITY FAILURE: planned columns not found exactly: {miss}")
    cid = df["caseid"].astype(float).round().astype(np.int64).values
    if len(np.unique(cid)) != len(cid):
        raise SystemExit("INTEGRITY FAILURE: duplicate caseid")
    keys = np.array([hashlib.sha256((str(int(c)) + "labQ-q04-pilot").encode()).hexdigest() for c in cid])
    sel = np.argsort(keys, kind="stable")[:200]
    pil = df.iloc[sel].copy()
    pil["_cid"] = cid[sel]
    pil = pil.sort_values("_cid").reset_index(drop=True)
    N = len(pil)
    put("n_pilot", N)

    # ---- Gate 1 mapping
    used, Ycols, pofs, nevidx = [], [], [], []
    n_missing = 0
    for (name, J, typ, fam, grp) in SCREENS:
        vals = pil[name].values.astype(float)
        mapped = [map_value(v, J, typ) for v in vals]
        if any(mv is None for mv in mapped):
            bad = sorted(set(vals[[mv is None for mv in mapped]].tolist()))
            print(f"screen {name} dropped by Gate 1 rule, unmappable values {bad[:10]}", flush=True)
            continue
        n_missing += int(np.sum([mv == -2 for mv in mapped]))
        used.append((name, J, typ, fam, grp))
        Ycols.append(np.array([mv if mv >= 0 else -1 for mv in mapped], int))
        p, nv = offered(J, typ)
        pofs.append(p)
        nevidx.append(nv)
    put("n_screens_used", len(used))
    put("n_missing_outcome_cells", n_missing)
    fams_used = sorted(set(u[3] for u in used), key=FAMS.index)
    if fams_used != FAMS:
        raise SystemExit(f"a family lost all screens: {set(FAMS) - set(fams_used)}; plan says return to critic")
    S = len(used)
    Yoff = np.column_stack(Ycols)
    Mall = Yoff >= 0
    put("n_units_analysed", int(np.sum(Mall.any(axis=1))))
    fam_i = np.array([FAMS.index(u[3]) for u in used])
    meta = {"fam": fam_i, "typ": np.array([u[2] for u in used]), "grp": np.array([u[4] for u in used])}
    fam_types = [FAM_TYPE[f] for f in FAMS]
    pmat = np.full((N, S), np.nan)
    never = np.zeros((N, S), bool)
    for s in range(S):
        ok = Mall[:, s]
        pmat[ok, s] = pofs[s][Yoff[ok, s]]
        if nevidx[s] is not None:
            never[ok, s] = Yoff[ok, s] == nevidx[s]

    # uniform baseline (design J)
    Jv = np.array([u[1] for u in used], float)
    put("logscore_row_uniform", float(np.mean(np.broadcast_to(-np.log(Jv), (N, S))[Mall])))

    # response-quality screen-out
    ori = meta["typ"] == "std"
    rq_drop = np.zeros(N, bool)
    for i in range(N):
        pv = pmat[i, ori]
        pv = pv[np.isfinite(pv)]
        if len(pv) == 0:
            continue
        all01 = np.all((pv == 0.0) | (pv == 1.0))
        const = len(np.unique(np.round(pv, 2))) == 1
        rq_drop[i] = all01 or const
    put("n_screened_out_rq", int(rq_drop.sum()))

    # ---- collapse tables
    def tables(thr):
        maps, meds = [], []
        for s in range(S):
            y = Yoff[Mall[:, s], s]
            cnt = np.bincount(y, minlength=len(pofs[s]))
            mp, md = collapse_table(cnt, y, thr)
            maps.append(mp)
            meds.append(md)
        return maps, meds
    maps5, meds5 = tables(5)
    maps10, meds10 = tables(10)

    # ---- Z (cut points from pilot covariates)
    by = pil["birthyr"].values.astype(float)
    a1, a2 = np.quantile(by, [1 / 3, 2 / 3])
    ageb = np.where(by <= a1, 0, np.where(by <= a2, 1, 2))
    g = pil["gender"].values.astype(float)
    female = (g == 2).astype(float)
    gmiss = ~np.isin(g, [1, 2])
    ed = pil["educ"].values.astype(float)
    edb = np.where(np.isin(ed, [1, 2]), 0, np.where(np.isin(ed, [3, 4]), 1, np.where(np.isin(ed, [5, 6]), 2, 3)))
    fi = pil["faminc"].values.astype(float)
    fval = (fi >= 1) & (fi <= 16)
    i1, i2 = np.quantile(fi[fval], [1 / 3, 2 / 3])
    incb = np.where(~fval, 3, np.where(fi <= i1, 0, np.where(fi <= i2, 1, 2)))
    zc = [ageb == 1, ageb == 2, female]
    if gmiss.any():
        zc.append(gmiss)
    zc += [edb == 1, edb == 2, edb == 3, incb == 1, incb == 2, incb == 3]
    Zraw = np.column_stack([np.asarray(c, float) for c in zc])
    for col in ["IQ", "CRT"]:
        v = pil[col].values.astype(float)
        Zraw = np.column_stack([Zraw, v])
        if np.isnan(v).any():
            Zraw = np.column_stack([Zraw, np.isnan(v).astype(float)])
    wraw = pil["weight"].values.astype(float)
    wnorm = wraw / wraw.mean()

    # ---- r_V (no model fit)
    wta = [k for k, u in enumerate(used) if u[0].startswith("WTA")]
    wtp = [k for k, u in enumerate(used) if u[0].startswith("WTP")]
    ma = np.nanmean(pmat[:, wta], axis=1)
    mb = np.nanmean(pmat[:, wtp], axis=1)
    okv = np.isfinite(ma) & np.isfinite(mb)
    Zv = Zraw[okv].copy()
    for j in range(Zv.shape[1]):
        bad = np.isnan(Zv[:, j])
        Zv[bad, j] = np.nanmean(Zv[:, j])
    Zv = np.column_stack([np.ones(len(Zv)), Zv])

    def resid(y, Z):
        beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
        return y - Z @ beta
    ya, yb = ma[okv], mb[okv]
    ra, rb = resid(ya, Zv), resid(yb, Zv)
    pearson = abs(stats.skew(ra, bias=False)) <= 1.0 and abs(stats.skew(rb, bias=False)) <= 1.0

    def corr(x, y):
        if not pearson:
            x, y = stats.rankdata(x), stats.rankdata(y)
        return float(np.corrcoef(x, y)[0, 1])
    put("r_V", corr(ra, rb))
    put("r_V_n_units", int(okv.sum()))
    rngv = np.random.default_rng(4401)
    nv_ = int(okv.sum())
    bv = []
    for b in range(B_BOOT):
        ix = rngv.integers(0, nv_, nv_)
        bv.append(corr(resid(ya[ix], Zv[ix]), resid(yb[ix], Zv[ix])))
    bv = np.array(bv)
    bv = bv[np.isfinite(bv)]
    put("r_V_ci_low", q(bv, 0.05))
    put("r_V_ci_high", q(bv, 0.95))
    print(f"r_V {res.get('r_V')} pearson={pearson}", flush=True)

    # ---- checks before the long loop
    gradient_check()
    s0 = 0
    ordered_model_check(maps5[s0][Yoff[:, s0]], int(maps5[s0].max()) + 1,
                        standardise(Zraw, np.arange(N)))
    planned = sorted(set(["n_pilot", "n_units_analysed", "n_screens_used", "n_missing_outcome_cells",
                          "n_fold_fits_nonconverged", "n_screened_out_rq", "r1_gain_mean"]))
    with open("/out/rederive_planned_names.json", "w") as fh:
        json.dump(planned, fh)

    # ---- pool
    try:
        ncpu = len(os.sched_getaffinity(0))
    except Exception:
        ncpu = os.cpu_count() or 1
    W = max(1, min(ncpu, 32))
    pool = None
    try:
        pool = ProcessPoolExecutor(max_workers=W)
        list(pool.map(abs, [1, 2]))
    except Exception as exc:
        print(f"process pool unavailable ({exc}); running serially", flush=True)
        pool = None

    def pmap(fn, items):
        if pool is not None:
            try:
                return list(pool.map(fn, items))
            except Exception as exc:
                print(f"pool failed ({exc}); serial fallback", flush=True)
        return [fn(x) for x in items]

    def base_task(pidx, maps, meds, cset, ridge, wvec):
        return {"Yoff": Yoff[pidx], "pmat": pmat[pidx], "never": never[pidx], "Zraw": Zraw[pidx],
                "maps": maps, "med_off": meds, "meta": meta, "fam_types": fam_types,
                "p_off": pofs, "cset": cset, "ridge": ridge, "w": wvec[pidx]}

    def folds_for(pidx, r):
        rng = np.random.default_rng(20261026 + r)
        eb = edb[pidx]
        loc = np.arange(len(pidx))
        seq = np.concatenate([rng.permutation(loc[eb == b]) for b in [0, 1, 2, 3]])
        fold = np.empty(len(pidx), int)
        fold[seq] = np.arange(len(seq)) % 5
        return fold

    unit_times = {}

    def run_config(cname, models, pidx, maps, meds, cset, ridge, wvec, n1fac):
        Np = len(pidx)
        nm = len(models)
        store = {"LIF": np.full((5, nm, Np, 7), np.nan), "PRB": np.zeros((5, nm, Np, S, KMAXC)),
                 "OBS": np.full((5, nm, Np, S), -1, int), "KC": np.zeros((5, nm, Np, S), int),
                 "RL": np.full((5, nm, Np, S), np.nan), "CR": np.full((5, nm, Np, S), np.nan),
                 "nonconv": 0}
        base = base_task(pidx, maps, meds, cset, ridge, wvec)
        for r in range(5):
            if "prim" in unit_times:
                est = 1.25 * np.mean(unit_times["prim"]) * max(n1fac, 1)
                if est > remaining() - margin:
                    print(f"config {cname}: stop before repeat {r}, est {est:.0f}s left {remaining():.0f}s", flush=True)
                    return None
            fold = folds_for(pidx, r)
            tasks, tmeta = [], []
            for k in range(5):
                tr = np.where(fold != k)[0]
                te = np.where(fold == k)[0]
                for f in range(7):
                    sc = [s for s in range(S) if fam_i[s] == f]
                    for mi, mname in enumerate(models):
                        t = dict(base)
                        t.update({"train": tr, "test": te, "fam_i": f, "model": mname})
                        tasks.append(t)
                        tmeta.append((k, f, mi, te, sc))

            def compute(tasks=tasks):
                t1 = time.time()
                outs = pmap(run_task, tasks)
                return np.concatenate(outs + [np.array([time.time() - t1])])
            vec = np.asarray(factoryplot.unit(f"{cname}_rep{r}", compute), float)
            unit_times.setdefault(cname, []).append(float(vec[-1]) / max(n1fac, 1))
            pos = 0
            bad = set()
            for (k, f, mi, te, sc) in tmeta:
                conv = vec[pos]
                pos += 2
                if conv < 0.5:
                    bad.add((k, f))
                    store["nonconv"] += 1
                for i in te:
                    store["LIF"][r, mi, i, f] = vec[pos]
                    pos += 1
                    for s in sc:
                        store["PRB"][r, mi, i, s] = vec[pos:pos + KMAXC]
                        pos += KMAXC
                        store["OBS"][r, mi, i, s] = int(vec[pos])
                        store["KC"][r, mi, i, s] = int(vec[pos + 1])
                        store["RL"][r, mi, i, s] = vec[pos + 2]
                        store["CR"][r, mi, i, s] = vec[pos + 3]
                        pos += 4
            if pos != len(vec) - 1:
                raise RuntimeError(f"unit layout mismatch in {cname} rep {r}")
            for (k, f) in bad:
                te = np.where(fold == k)[0]
                sc = [s for s in range(S) if fam_i[s] == f]
                for i in te:
                    store["LIF"][r, :, i, f] = np.nan
                    for s in sc:
                        store["OBS"][r, :, i, s] = -1
                        store["RL"][r, :, i, s] = np.nan
                        store["CR"][r, :, i, s] = np.nan
            print(f"{cname} repeat {r} done, {remaining():.0f}s left", flush=True)
        return store

    def boot_counts(n):
        rng = np.random.default_rng(4401)
        idx = rng.integers(0, n, size=(B_BOOT, n))
        cnt = np.zeros((B_BOOT, n))
        for b in range(B_BOOT):
            cnt[b] = np.bincount(idx[b], minlength=n)
        return cnt

    def gains(store, m1, m0):
        D = store["LIF"][:, m1] - store["LIF"][:, m0]
        return np.nanmean(D, axis=0)  # (Np, 7)

    all_f = list(range(7))
    notd = [FAMS.index(f) for f in NOTD]
    pidx_all = np.arange(N)
    ones = np.ones(N)
    cnt_all = boot_counts(N)

    # ================= primary
    prim = run_config("prim", ["k0", "k1"], pidx_all, maps5, meds5, "C", 0.5, ones, 1)
    G = None
    if prim is not None:
        put("n_fold_fits_nonconverged", prim["nonconv"])
        G = gains(prim, 1, 0)
        pt, lo, hi, pf, bf = gain_summary(G, ones, cnt_all, all_f)
        put("r1_gain_mean", pt)
        put("r1_gain_ci_low", lo)
        put("r1_gain_ci_high", hi)
        # repeat SD
        reps = []
        for r in range(5):
            Dr = prim["LIF"][r, 1] - prim["LIF"][r, 0]
            reps.append(np.mean([np.nanmean(Dr[:, f]) for f in all_f]))
        put("r1_gain_repeat_sd", np.std(reps, ddof=1))
        gi = np.nanmean(G, axis=1)
        gfin = gi[np.isfinite(gi)]
        put("r1_n_units", len(gfin))
        put("r1_p", p_rule(gfin))
        put("r1_gain_person_sd", np.std(gfin, ddof=1))
        put("r1_gain_person_q10", q(gfin, 0.10))
        put("r1_gain_person_q50", q(gfin, 0.50))
        put("r1_gain_person_q90", q(gfin, 0.90))
        put("r1_share_positive", np.mean(gfin > 0))
        pfam = []
        for j, f in enumerate(FAMS):
            put(f"r1_gain_fam_{f}", pf[j])
            put(f"r1_gain_fam_{f}_ci_low", q(bf[:, j], 0.05))
            put(f"r1_gain_fam_{f}_ci_high", q(bf[:, j], 0.95))
            pfam.append(p_rule(G[:, j]))
        for f, pa in zip(FAMS, bh(pfam)):
            put(f"r1_p_fam_{f}_bh", pa)
        pt, lo, hi, _, _ = gain_summary(G, ones, cnt_all, notd)
        put("r1_gain_noTD", pt)
        put("r1_gain_noTD_ci_low", lo)
        put("r1_gain_noTD_ci_high", hi)
        # k* (only determinable from R1 when step 0-1 is not above +delta)
        if res["r1_gain_ci_low"] <= DELTA:
            put("k_star", 0 if res["r1_gain_ci_high"] <= DELTA else -1)
        # benchmarks, calibration, ECE
        ece_b = {}
        for mi, mname in enumerate(["k0", "k1"]):
            kk = mname[-1]
            rl, cr, ecs, ss = [], [], [], []
            boot_s = np.zeros((B_BOOT, 5))
            boot_e = np.zeros((B_BOOT, 5))
            for r in range(5):
                OBS = prim["OBS"][r, mi]
                ok = OBS >= 0
                rl.append(np.nanmean(prim["RL"][r, mi][ok]))
                cr.append(np.nanmean(prim["CR"][r, mi][ok]))
                pi_, si_ = np.where(ok)
                PR = prim["PRB"][r, mi][pi_, si_]
                KC = prim["KC"][r, mi][pi_, si_]
                ob = OBS[pi_, si_]
                MASK = np.arange(KMAXC)[None, :] < KC[:, None]
                LPm = np.where(MASK, np.log(np.maximum(PR, 1e-300)), 0.0)
                obsLP = LPm[np.arange(len(ob)), ob]
                ss.append(calib_s(LPm, MASK, obsLP, np.ones(len(ob))))
                cum = np.cumsum(PR, axis=1)
                tm = np.arange(KMAXC)[None, :] < (KC - 1)[:, None]
                pred = cum[tm]
                ind = (ob[:, None] <= np.arange(KMAXC)[None, :])[tm].astype(float)
                per = np.broadcast_to(pi_[:, None], tm.shape)[tm]
                o = np.argsort(pred, kind="stable")
                ps, ys, pe = pred[o], ind[o], per[o]
                ecs.append(ece_sorted(ps, ys))
                for b in range(B_BOOT):
                    wc = cnt_all[b][pi_]
                    boot_s[b, r] = calib_s(LPm, MASK, obsLP, wc)
                    boot_e[b, r] = ece_sorted(ps, ys, cnt_all[b][pe].astype(int))
            put(f"logscore_row_k{kk}", np.mean(rl))
            put(f"crps_k{kk}", np.mean(cr))
            put(f"calib_slope_k{kk}", np.mean(ss))
            bs = boot_s.mean(axis=1)
            put(f"calib_slope_k{kk}_ci_low", q(bs, 0.05))
            put(f"calib_slope_k{kk}_ci_high", q(bs, 0.95))
            put(f"ece_k{kk}", np.mean(ecs))
            ece_b[mname] = (np.mean(ecs), boot_e.mean(axis=1))
        put("ece_diff", ece_b["k1"][0] - ece_b["k0"][0])
        dd = ece_b["k1"][1] - ece_b["k0"][1]
        put("ece_diff_ci_low", q(dd, 0.05))
        put("ece_diff_ci_high", q(dd, 0.95))
        lp1 = np.nanmean(np.nanmean(prim["LIF"][:, 1], axis=0), axis=1)
        lp1 = lp1[np.isfinite(lp1)]
        put("logscore_person_k1_sd", np.std(lp1, ddof=1))
        put("logscore_person_k1_q10", q(lp1, 0.10))
        put("logscore_person_k1_q90", q(lp1, 0.90))
        # R4
        sexb = np.where(g == 1, 0, np.where(g == 2, 1, -1))
        incb4 = np.where(incb == 3, -1, incb)
        edb4 = np.where(edb == 3, -1, edb)
        groups = [("educ", edb4, 3), ("age", ageb, 3), ("sex", sexb, 2), ("income", incb4, 3)]
        r4p = []
        for gname, band, nb in groups:
            means, ses, ns, oks = [], [], [], True
            for b in range(nb):
                gb = gi[(band == b) & np.isfinite(gi)]
                rng = np.random.default_rng(4401)
                bm = gb[rng.integers(0, len(gb), size=(B_BOOT, len(gb)))].mean(axis=1)
                means.append(gb.mean())
                ses.append(np.std(bm, ddof=1))
                ns.append(len(gb))
                put(f"r4_{gname}_b{b + 1}_gain", gb.mean())
                put(f"r4_{gname}_b{b + 1}_ci_low", q(bm, 0.05))
                put(f"r4_{gname}_b{b + 1}_ci_high", q(bm, 0.95))
                put(f"r4_{gname}_b{b + 1}_n", len(gb))
                if len(gb) < 30 or abs(stats.skew(gb, bias=False)) > 1.0:
                    oks = False
            means, ses = np.array(means), np.array(ses)
            wq = 1.0 / ses ** 2

            def Qstat(mv):
                gw = np.sum(wq * mv) / np.sum(wq)
                return float(np.sum(wq * (mv - gw) ** 2))
            Qo = Qstat(means)
            put(f"r4_{gname}_Q", Qo)
            if oks:
                pq = float(stats.chi2.sf(Qo, nb - 1))
            else:
                selp = (band >= 0) & np.isfinite(gi)
                gg, bb = gi[selp], band[selp]
                rng = np.random.default_rng(4406)
                cntq = 0
                for _ in range(10000):
                    pb = rng.permutation(bb)
                    mv = np.array([gg[pb == b].mean() for b in range(nb)])
                    cntq += Qstat(mv) >= Qo - 1e-12
                pq = (1 + cntq) / 10001.0
            r4p.append(pq)
        for (gname, _, _), ph in zip(groups, holm(r4p)):
            put(f"r4_{gname}_p_holm", ph)
        # response-quality arm: identical to primary when nobody is screened out
        if rq_drop.sum() == 0:
            put("r1_gain_rq", res["r1_gain_mean"])
            put("r1_gain_rq_ci_low", res["r1_gain_ci_low"])
            put("r1_gain_rq_ci_high", res["r1_gain_ci_high"])

        # ================= full-pilot 1 + Z + C for eta
        if remaining() - margin > 2 * np.mean(unit_times["prim"]) / 35.0 + 60:
            def compute_full():
                bt = base_task(pidx_all, maps5, meds5, "C", 0.5, ones)
                tl = []
                for sd in (7101, 7102, 7103):
                    t = dict(bt)
                    t["seed"] = sd
                    tl.append(t)
                outs = pmap(run_full, tl)
                best = max(outs, key=lambda v: v[0])
                return np.asarray(best, float)
            fv = np.asarray(factoryplot.unit("full_k1_eap", compute_full), float)
            eap = fv[2:]
            sexb2 = np.where(g == 1, 0, np.where(g == 2, 1, -1))
            for gname, band in [("educ", edb4), ("age", ageb), ("sex", sexb2), ("income", incb4)]:
                okb = band >= 0
                x = eap[okb]
                bb = band[okb]
                mu = x.mean()
                ssb = sum(np.sum(bb == b) * (x[bb == b].mean() - mu) ** 2 for b in np.unique(bb))
                put(f"grp_eta_{gname}", np.sqrt(ssb / np.sum((x - mu) ** 2)))

        # ================= R2b
        r2b = run_config("r2b", ["k0", "rp", "k1"], pidx_all, maps5, meds5, "C-", 0.5, ones, 2)
        if r2b is not None:
            for nm_, m1, m0 in [("r2b_A", 1, 0), ("r2b_B", 2, 1)]:
                pt, lo, hi, _, _ = gain_summary(gains(r2b, m1, m0), ones, cnt_all, all_f)
                put(nm_, pt)
                put(nm_ + "_ci_low", lo)
                put(nm_ + "_ci_high", hi)

        # ================= R1 robustness arms
        arms = [("r1_gain_ridge5", pidx_all, maps5, meds5, 5.0, ones),
                ("r1_gain_ridge1", pidx_all, maps5, meds5, 1.0, ones),
                ("r1_gain_collapse10", pidx_all, maps10, meds10, 0.5, ones),
                ("r1_gain_weighted", pidx_all, maps5, meds5, 0.5, wnorm)]
        if rq_drop.sum() > 0:
            arms.append(("r1_gain_rq", np.where(~rq_drop)[0], maps5, meds5, 0.5, ones))
        for (nm_, pidx, mp, md, rd, wv) in arms:
            st = run_config(nm_, ["k0", "k1"], pidx, mp, md, "C", rd, wv, 1)
            if st is None:
                break
            Gs = gains(st, 1, 0)
            cnts = cnt_all if len(pidx) == N else boot_counts(len(pidx))
            pt, lo, hi, _, _ = gain_summary(Gs, wv[pidx], cnts, all_f)
            put(nm_, pt)
            put(nm_ + "_ci_low", lo)
            put(nm_ + "_ci_high", hi)

    if pool is not None:
        pool.shutdown(wait=False, cancel_futures=True)
    print(f"derived {len(res)} numbers in {time.time() - T0:.0f}s", flush=True)
    factoryplot.results(res)


if __name__ == "__main__":
    main()
