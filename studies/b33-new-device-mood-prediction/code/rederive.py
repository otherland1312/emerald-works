"""Blind re-derivation, task 1351, project labB-b33 (exploration only).

Independent route from the frozen plan (analysis/plan.md). Derives the core H1 chain:
sample counts, s_reward, EM fit of P (three starts, own batched 5x5 Gaussian algebra
in the Woodbury form, no library mixed model), H and P scoring under the stage 5
censored-normal contingency, fixed-target curve, P+pos, permutation null point
values, N(3) at k=0, R5 and R9, and the fixed-prior bootstrap CIs that the plan's
verification note (section 9.2) allows. Widened CIs (need R = 400 refits) and the
I / I+T / I+T+RPE / C models are not derived.
"""
import os
import json
import time
import hashlib
import re

import numpy as np
import pandas as pd
from scipy.special import log_ndtr, ndtr, logsumexp
from scipy.stats import binom

import factoryplot

T0 = time.time()
BUDGET = float(os.environ.get("FACTORY_SANDBOX_S", "1800"))


def left():
    return BUDGET - (time.time() - T0)


ROOT = "/data/gbe-risk-happiness"
GAM = np.array([0.05, 0.20, 0.35, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95])
SIG = np.geomspace(2.0, 40.0, 12)
S2 = SIG ** 2
LOGFLOOR = np.log(1e-12)
HL2P = 0.5 * np.log(2 * np.pi)
B = 2000

# ---------------------------------------------------------------- read
cand = []
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if f.startswith("subjData"):
            cand.append(os.path.join(dp, f))
if not cand:
    raise SystemExit("integrity: subjData table not found under " + ROOT)
cand.sort(key=lambda p: (0 if p.endswith(".tsv") else 1, p))
path = cand[0]
need = ["id", "data", "dataHdr", "timesPlayed", "designVersion", "nPlays", "age"]
if path.endswith(".parquet"):
    df = pd.read_parquet(path, columns=need)
    df = df.astype(str)
else:
    head = pd.read_csv(path, sep="\t", nrows=0).columns.tolist()
    miss = [c for c in need if c not in head]
    if miss:
        raise SystemExit("integrity: planned columns missing: " + ",".join(miss))
    df = pd.read_csv(path, sep="\t", usecols=need, dtype=str, keep_default_na=False)
for c in need:
    if c not in df.columns:
        raise SystemExit("integrity: planned column missing: " + c)

# header check (plan 1.1)
hdr = json.loads(df["dataHdr"].iloc[0])
expect = {2: "certainValue", 3: "winValue", 4: "loseValue", 6: "choseRisky",
          7: "outcome", 9: "happiness", 10: "startValue"}
for i, nm in expect.items():
    if hdr[i] != nm:
        raise SystemExit("integrity: dataHdr order differs at column %d: %s" % (i + 1, hdr[i]))


def parse_list(s):
    s = str(s).strip()
    try:
        v = json.loads(s)
    except Exception:
        nums = re.findall(r"NaN|nan|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)
        return np.array([float(x) for x in nums], dtype=float)
    if v is None:
        return np.array([], dtype=float)
    return np.array(v, dtype=float).ravel()


def parse_plays(s, nplay):
    v = json.loads(s)
    if not isinstance(v, list):
        return []
    try:
        a = np.array(v, dtype=float)
        if a.ndim == 2:
            if nplay > 1 and a.shape[0] == 30 * nplay:
                return [a[30 * i:30 * (i + 1)] for i in range(nplay)]
            return [a]
        if a.ndim == 3:
            return [a[i] for i in range(a.shape[0])]
    except Exception:
        pass
    out = []
    for p in v:
        try:
            out.append(np.array(p, dtype=float))
        except Exception:
            out.append(None)
    return out


ids_all = np.array([int(float(x)) for x in df["id"].values])
n_units_explore = len(np.unique(ids_all))

n_excl_tie = 0
n_excl_play = 0
V_id, V_mat, V_dv, V_tp, V_age = [], [], [], [], []
for i in range(len(df)):
    tp = parse_list(df["timesPlayed"].iat[i])
    dv = parse_list(df["designVersion"].iat[i])
    if tp.size == 0 or not np.isfinite(tp).any():
        n_excl_play += 1
        continue
    mn = np.nanmin(tp)
    if np.sum(tp == mn) > 1:
        n_excl_tie += 1
        continue
    j = int(np.nanargmin(tp))
    plays = parse_plays(df["data"].iat[i], len(tp))
    if j >= len(plays) or plays[j] is None or j >= dv.size:
        n_excl_play += 1
        continue
    m = plays[j]
    if m.shape != (30, 15):
        n_excl_play += 1
        continue
    r = m[:, 9]
    fin = np.isfinite(r)
    if fin.sum() != 12 or not fin[0] or np.any(r[fin] < 0) or np.any(r[fin] > 100):
        n_excl_play += 1
        continue
    V_id.append(ids_all[i])
    V_mat.append(m)
    V_dv.append(dv[j])
    V_tp.append(tp[j])
    try:
        V_age.append(float(df["age"].iat[i]))
    except Exception:
        V_age.append(np.nan)
del df

order = np.argsort(V_id)
vid = np.array(V_id)[order]
mats = np.stack([V_mat[k] for k in order])
vdv = np.array(V_dv)[order]
vtp = np.array(V_tp)[order]
vage = np.array(V_age)[order]
del V_mat
nv = len(vid)


def h8(prefix, i):
    return int(hashlib.sha256((prefix + str(int(i))).encode()).hexdigest()[:8], 16)


is_train = np.array([h8("b33-inner-v1:", i) / 2 ** 32 < 0.5 for i in vid])
tr_idx = np.where(is_train)[0]
te_idx = np.where(~is_train)[0]
fit_keys = [hashlib.sha256(("b33-fit-v1:" + str(int(vid[i]))).encode()).hexdigest() for i in tr_idx]
fit_idx = np.sort(tr_idx[np.argsort(fit_keys, kind="stable")[:min(6000, len(tr_idx))]])

Y = np.zeros((nv, 12))
POS = np.zeros((nv, 12), dtype=int)
CUR = np.zeros((nv, 12))
for i in range(nv):
    p = np.where(np.isfinite(mats[i, :, 9]))[0]
    POS[i] = p
    Y[i] = mats[i, p, 9]
    CUR[i] = mats[i, p, 10]

# s_reward: SD of column 3 over all trials of valid train first plays
s_reward = float(np.nanstd(mats[tr_idx, :, 2].ravel(), ddof=1))

c3, c4, c5, c7, c8 = (mats[:, :, k] for k in (2, 3, 4, 6, 7))
gam = c7 == 1
safe = c7 == 0
ev = (c4 + c5) / 2.0
Z = np.stack([np.where(safe, c3, 0.0), np.where(gam, ev, 0.0), np.where(gam, c8 - ev, 0.0)], -1)
Z = np.nan_to_num(Z) / s_reward


def build_X(idx):
    n = len(idx)
    X = np.zeros((n, 9, 12, 5))
    X[..., 0] = 1.0
    z = Z[idx]
    pos = POS[idx]
    for gi, g in enumerate(GAM):
        acc = np.zeros((n, 3))
        S = np.zeros((n, 30, 3))
        for t in range(30):
            acc = g * acc + z[:, t]
            S[:, t] = acc
        X[:, gi, :, 1:4] = np.take_along_axis(S, np.repeat(pos[:, :, None], 3, 2), axis=1)
    X[..., 4] = (pos / 29.0)[:, None, :]
    X[:, :, 0, 1:] = 0.0
    return X


Xf = build_X(fit_idx)
yf = Y[fit_idx]
Xt = build_X(te_idx)
yt = Y[te_idx]
nt = len(te_idx)
dvt = vdv[te_idx]
g12 = (dvt == 1) | (dvt == 2)
g35 = (dvt >= 3) & (dvt <= 5)

# ---------------------------------------------------------------- model algebra


def post(X, y, k, mu, Sig):
    """Posterior of beta per (gamma, sigma) after the first k ratings, Woodbury form."""
    Si = np.linalg.inv(Sig)
    Xk = X[:, :, :k, :]
    r = y[:, None, :k] - np.einsum("ngkp,p->ngk", Xk, mu)
    XtX = np.einsum("ngkp,ngkq->ngpq", Xk, Xk)
    Xtr = np.einsum("ngkp,ngk->ngp", Xk, r)
    rtr = (r ** 2).sum(-1)
    A = Si + XtX[:, :, None] / S2[None, None, :, None, None]
    Ainv = np.linalg.inv(A)
    b = Xtr[:, :, None, :] / S2[None, None, :, None]
    Ab = np.einsum("ngspq,ngsq->ngsp", Ainv, b)
    _, ld = np.linalg.slogdet(A)
    _, ldS = np.linalg.slogdet(Sig)
    q = rtr[:, :, None] / S2[None, None, :] - (b * Ab).sum(-1)
    lml = -0.5 * (k * np.log(2 * np.pi) + k * np.log(S2)[None, None, :] + ldS + ld + q)
    return lml, mu + Ab, Ainv


def em(X, y, mu, Sig, maxit=60, tol=1e-5, chunk=600):
    N = len(y)
    lpg = np.log(np.full(9, 1 / 9))
    lps = np.log(np.full(12, 1 / 12))
    prev = None
    it = 0
    while True:
        LL = 0.0
        sRm = np.zeros(5)
        sRV = np.zeros((5, 5))
        sRmm = np.zeros((5, 5))
        Rg = np.zeros(9)
        Rs = np.zeros(12)
        for a in range(0, N, chunk):
            lml, m, V = post(X[a:a + chunk], y[a:a + chunk], 12, mu, Sig)
            lj = lpg[None, :, None] + lps[None, None, :] + lml
            ld = logsumexp(lj, axis=(1, 2))
            LL += ld.sum()
            R = np.exp(lj - ld[:, None, None])
            sRm += np.einsum("ngs,ngsp->p", R, m)
            sRV += np.einsum("ngs,ngspq->pq", R, V)
            Rm = (R[..., None] * m).reshape(-1, 5)
            sRmm += Rm.T @ m.reshape(-1, 5)
            Rg += R.sum((0, 2))
            Rs += R.sum((0, 1))
        LL /= N
        if prev is not None and abs(LL - prev) < tol:
            break
        if it >= maxit:
            break
        mu = sRm / N
        Sig = (sRV + sRmm) / N - np.outer(mu, mu)
        Sig = (Sig + Sig.T) / 2
        lpg = np.log(Rg / N)
        lps = np.log(Rs / N)
        prev = LL
        it += 1
    return np.concatenate([mu, Sig.ravel(), lpg, lps, [LL, it]])


def unpack(v):
    return v[:5], v[5:30].reshape(5, 5), v[30:39], v[39:51], v[51]


# profile start: pooled OLS per gamma
rss = []
coefs = []
for gi in range(9):
    A_ = Xf[:, gi].reshape(-1, 5)
    c, *_ = np.linalg.lstsq(A_, yf.ravel(), rcond=None)
    rss.append(float(((yf.ravel() - A_ @ c) ** 2).sum()))
    coefs.append(c)
gprof = int(np.argmin(rss))
em_gamma_start = float(GAM[gprof])
Sig0 = np.diag([100.0, 1.0, 1.0, 1.0, 100.0])
starts = {"profile": gprof, "g020": 1, "g090": 7}
fits = {}
for nm, gi in starts.items():
    fits[nm] = np.asarray(factoryplot.unit("em_P_" + nm, lambda gi=gi: em(Xf, yf, coefs[gi].copy(), Sig0.copy())))
lls = {nm: float(fits[nm][51]) for nm in fits}
best = "profile"
for nm in ("g020", "g090"):
    if lls[nm] > lls[best]:
        best = nm
em_start_maxdiff_ll = max(lls.values()) - min(lls.values())

mu_b, Sig_b, lpg_b, lps_b, _ = unpack(fits[best])
# P+pos offsets on fit devices
pmean_fit = np.einsum("g,ngrp,p->nr", np.exp(lpg_b), Xf, mu_b)
d_pos = (yf - pmean_fit).mean(0)

rngV = np.random.default_rng(20261114)
Vt = rngV.random(nt * 12).reshape(nt, 12)

# permutation partners
rngP = np.random.default_rng(4242)
partner = np.arange(nt)
for grp in (g12, g35):
    gi_ = np.where(grp)[0]
    if len(gi_) < 2:
        continue
    while True:
        p = rngP.permutation(len(gi_))
        if not np.any(p == np.arange(len(gi_))):
            break
    partner[gi_] = gi_[p]


def pred(lw, mean, var, y, v):
    sd = np.sqrt(var)
    z = (y[:, None, None] - mean) / sd
    lo = (y <= 0)[:, None, None]
    hi = (y >= 100)[:, None, None]
    comp = np.where(lo, log_ndtr(z), np.where(hi, log_ndtr(-z), -0.5 * z * z - np.log(sd) - HL2P))
    L = np.maximum(logsumexp(lw + comp, axis=(1, 2)), LOGFLOOR)
    F = (np.exp(lw) * ndtr(z)).sum((1, 2))
    u = np.where(y <= 0, v * F, np.where(y >= 100, F + v * (1 - F), F))
    return L, u


def score(fitv, full, chunk=500):
    mu, Sig, lpg, lps, _ = unpack(fitv)
    lprior = lpg[:, None] + lps[None, :]
    out = {k: np.zeros((nt, 12)) for k in ("LH", "LP", "uH", "uP", "LPpos", "LHperm", "LHft")}
    out["LN3"] = np.zeros(nt)
    out["uN3"] = np.zeros(nt)
    ms = float((np.exp(lps) * np.log(SIG)).sum())
    sN = SIG[int(np.argmin(np.abs(np.log(SIG) - ms)))]
    for a in range(0, nt, chunk):
        sl = slice(a, a + chunk)
        X = Xt[sl]
        y = yt[sl]
        v = Vt[sl]
        n = X.shape[0]
        Xp = Xt[partner[sl]]
        yp = yt[partner[sl]]
        x12 = X[:, :, 11, :]
        for k in range(12):
            lml, m, Ai = post(X, y, k, mu, Sig)
            lw = lprior + lml
            lw = lw - logsumexp(lw, axis=(1, 2), keepdims=True)
            x = X[:, :, k, :]
            mean = (x[:, :, None, :] * m).sum(-1)
            var = np.einsum("ngp,ngspq,ngq->ngs", x, Ai, x) + S2
            out["LH"][sl, k], out["uH"][sl, k] = pred(lw, mean, var, y[:, k], v[:, k])
            lw0 = np.broadcast_to(lprior - logsumexp(lprior), (n, 9, 12))
            mP = np.broadcast_to(np.einsum("ngp,p->ng", x, mu)[:, :, None], (n, 9, 12))
            vP = np.einsum("ngp,pq,ngq->ng", x, Sig, x)[:, :, None] + S2
            out["LP"][sl, k], out["uP"][sl, k] = pred(lw0, mP, vP, y[:, k], v[:, k])
            if not full:
                continue
            out["LPpos"][sl, k], _ = pred(lw0, mP + d_pos[k], vP, y[:, k], v[:, k])
            if k <= 10:
                mean12 = (x12[:, :, None, :] * m).sum(-1)
                var12 = np.einsum("ngp,ngspq,ngq->ngs", x12, Ai, x12) + S2
                out["LHft"][sl, k], _ = pred(lw, mean12, var12, y[:, 11], v[:, 11])
            if k >= 1:
                lmlp, mp, Aip = post(Xp, yp, k, mu, Sig)
                lwp = lprior + lmlp
                lwp = lwp - logsumexp(lwp, axis=(1, 2), keepdims=True)
                meanp = (x[:, :, None, :] * mp).sum(-1)
                varp = np.einsum("ngp,ngspq,ngq->ngs", x, Aip, x) + S2
                out["LHperm"][sl, k], _ = pred(lwp, meanp, varp, y[:, k], v[:, k])
        if full:
            mN = np.full((n, 1, 1), mu[0])
            vN = np.full((n, 1, 1), sN ** 2)
            out["LN3"][sl], out["uN3"][sl] = pred(np.zeros((n, 1, 1)), mN, vN, y[:, 0], v[:, 0])
    keys = ("LH", "LP", "uH", "uP", "LPpos", "LHperm", "LHft")
    return np.concatenate([out[k].ravel() for k in keys] + [out["LN3"], out["uN3"]])


def unpack_scores(arr):
    keys = ("LH", "LP", "uH", "uP", "LPpos", "LHperm", "LHft")
    o = {}
    s = nt * 12
    for i, k in enumerate(keys):
        o[k] = arr[i * s:(i + 1) * s].reshape(nt, 12)
    o["LN3"] = arr[7 * s:7 * s + nt]
    o["uN3"] = arr[7 * s + nt:7 * s + 2 * nt]
    return o


S = unpack_scores(np.asarray(factoryplot.unit("score_full_" + best, lambda: score(fits[best], True))))

res = {}
res["n_units_explore"] = n_units_explore
res["n_valid_explore"] = nv
res["n_excluded_play"] = n_excl_play
res["n_excluded_tie"] = n_excl_tie
res["n_first_tp_gt1"] = int(np.sum(vtp > 1))
res["n_valid_age_1to6"] = int(np.sum((vage >= 1) & (vage <= 6)))
res["n_train"] = len(tr_idx)
res["n_train_fit"] = len(fit_idx)
res["n_test"] = nt
res["n_test_dv12"] = int(g12.sum())
res["n_test_dv35"] = int(g35.sum())
tp1 = vtp[te_idx] == 1
res["n_test_tp1"] = int(tp1.sum())
res["s_reward"] = s_reward
res["em_gamma_start"] = em_gamma_start
res["em_start_maxdiff_ll"] = em_start_maxdiff_ll

D = S["LH"] - S["LP"]  # k = 0..11
gdev = D[:, 1:].mean(1)
h1 = float(gdev.mean())
res["h1_gain_pooled"] = h1
for k in range(1, 12):
    res["h1_gain_k%d" % k] = float(D[:, k].mean())
for k in range(12):
    res["p_logscore_k%d" % k] = float(S["LP"][:, k].mean())
kk = np.arange(1, 12)
ck = (kk - kk.mean()) / ((kk - kk.mean()) ** 2).sum()
res["h2_gain_slope"] = float(D[:, 1:].mean(0) @ ck)

LPft = S["LP"][:, 11]
res["p_ft_logscore"] = float(LPft.mean())
DF = S["LHft"][:, :11] - LPft[:, None]  # k = 0..10
for k in range(1, 11):
    res["ft_h_gain_k%d" % k] = float(DF[:, k].mean())
res["ft_h_gain_pooled"] = float(DF[:, 1:11].mean())
kf = np.arange(1, 11)
cf = (kf - kf.mean()) / ((kf - kf.mean()) ** 2).sum()
ftslope_dev = DF[:, 1:11] @ cf
res["ft_h_slope"] = float(ftslope_dev.mean())

res["h1_gain_dv12"] = float(gdev[g12].mean()) if g12.sum() >= 20 else float("nan")
res["h1_gain_dv35"] = float(gdev[g35].mean()) if g35.sum() >= 20 else float("nan")
res["rob_tp1_gain_pooled"] = float(gdev[tp1].mean()) if tp1.sum() >= 20 else float("nan")

res["gain_dev_q10"] = float(np.percentile(gdev, 10))
res["gain_dev_median"] = float(np.median(gdev))
res["gain_dev_q90"] = float(np.percentile(gdev, 90))
res["gain_dev_pos_share"] = float(np.mean(gdev > 0))

res["ppos_minus_p_pooled"] = float((S["LPpos"] - S["LP"])[:, 1:].mean())
res["null_perm_gain_pooled"] = float((S["LHperm"] - S["LP"])[:, 1:].mean())
res["null_perm_minus_ppos_pooled"] = float((S["LHperm"] - S["LPpos"])[:, 1:].mean())

res["h3_np0_gain"] = float((S["LN3"] - S["LP"][:, 0]).mean())
u0 = S["uN3"]
res["n3_k0_cov90"] = float(np.mean((u0 >= 0.05) & (u0 <= 0.95)))
res["n3_k0_cov50"] = float(np.mean((u0 >= 0.25) & (u0 <= 0.75)))
res["n3_k0_pit_bin1"] = float(np.mean(u0 < 0.1))
res["n3_k0_pit_bin10"] = float(np.mean(u0 >= 0.9))

inside = (S["uH"][:, 1:] >= 0.05) & (S["uH"][:, 1:] <= 0.95)
res["h5_H_cov90_pooled"] = float(inside.mean())
res["h5_H_cov90_maxdev"] = float(np.max(np.abs(inside.mean(0) - 0.90)))
res["h_dev_cov90_low_share"] = float(np.mean(inside.sum(1) <= 7))
res["h_dev_cov90_low_expected"] = float(binom.cdf(7, 11, 0.9))

# R5
res["rob_share_end_ratings"] = float(np.mean((yt == 0) | (yt == 100)))
atc = np.isfinite(CUR[te_idx]) & (yt == CUR[te_idx])
res["rob_share_at_cursor_dv12"] = float(atc[g12].mean()) if g12.any() else float("nan")
res["rob_share_at_cursor_dv35"] = float(atc[g35].mean()) if g35.any() else float("nan")
res["h5_approx_flag"] = int(any(res[k] > 0.05 for k in ("rob_share_end_ratings", "rob_share_at_cursor_dv12", "rob_share_at_cursor_dv35")))


# fixed-prior bootstrap, fresh default_rng(33) per statistic, test devices in id order
def boot(vec):
    rng = np.random.default_rng(33)
    n = len(vec)
    reps = np.empty(B)
    for b in range(B):
        reps[b] = vec[rng.integers(0, n, n)].mean()
    return reps


def ci(reps):
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return float(lo), float(hi)


def bp(reps):
    return max(2 * min(np.mean(reps <= 0), np.mean(reps >= 0)), 1.0 / B)


r_h1 = boot(gdev)
res["h1_gain_ci_low"], res["h1_gain_ci_high"] = ci(r_h1)
res["falsification_stat"] = res["h1_gain_ci_high"]
res["h1_p"] = float(bp(r_h1))
r_ft = boot(ftslope_dev)
res["ft_h_slope_ci_low"], res["ft_h_slope_ci_high"] = ci(r_ft)

# R9
nr = (atc.sum(1) <= 1)
r9 = {}
for nm, grp in (("dv12", g12), ("dv35", g35)):
    sel = grp & nr
    res["n_r9_excl_" + nm] = int((grp & ~nr).sum())
    n_ = int(sel.sum())
    r9[nm] = n_
    if n_ >= 20:
        v = gdev[sel]
        res["rob_r9_gain_" + nm] = float(v.mean())
        res["rob_r9_gain_%s_ci_low" % nm], res["rob_r9_gain_%s_ci_high" % nm] = ci(boot(v))
    else:
        res["rob_r9_gain_" + nm] = float("nan")
        res["rob_r9_gain_%s_ci_low" % nm] = float("nan")
        res["rob_r9_gain_%s_ci_high" % nm] = float("nan")


def shrink(nm):
    h = res["h1_gain_" + nm]
    g = res["rob_r9_gain_" + nm]
    if np.isfinite(h) and h > 0 and np.isfinite(g):
        return 1 - g / h
    return 99.0


s12, s35 = shrink("dv12"), shrink("dv35")
res["rob_r9_rel_shrink_dv12"] = s12
res["rob_r9_rel_shrink_dv35"] = s35
G12, G35 = res["h1_gain_dv12"], res["h1_gain_dv35"]
if r9["dv12"] < 20 or r9["dv35"] < 20 or (G12 <= 0 and G35 <= 0):
    lab = -9
else:
    c12 = s12 != 99 and s12 >= 0.5
    c35 = s35 != 99 and s35 >= 0.5
    d_ = (s35 == 99) or (s12 - s35 >= 0.25)
    if G12 > 0 and G12 >= 2 * max(G35, 0) and c12 and d_:
        lab = 1
    elif c12 or c35:
        lab = 2
    else:
        lab = 0
res["rob_r9_label"] = lab

# R8: h1 under the other two starts (only H and P scored)
if left() > 420:
    h1s = {best: h1}
    for nm in fits:
        if nm == best:
            continue
        o = unpack_scores(np.asarray(factoryplot.unit("score_h1_" + nm, lambda nm=nm: score(fits[nm], False))))
        h1s[nm] = float((o["LH"] - o["LP"])[:, 1:].mean())
    res["em_start_maxdiff_h1"] = max(h1s.values()) - min(h1s.values())

out = {}
for k, v in res.items():
    v = float(v)
    out[k] = None if not np.isfinite(v) else v
factoryplot.results(out)
