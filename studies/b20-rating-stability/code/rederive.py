"""Blind re-derivation, task 725, project labB-b20.

Written from analysis/plan.md, the catalogue facts and nothing else.
Exploration data only. No depData, no survey columns.

Route differences from the plan's obvious library route:
- Stage A uses closed-form per-play residual cross-products, not per-play lstsq.
- Stage B uses an analytic profile-likelihood gradient (Sherman-Morrison, per-id
  weights in place of duplicated ids), not numeric gradients.
- Rule 2 fallback (if triggered) uses the closed-form sandwich variance under
  AR(1), the limit of the plan's 200-draw per-play parametric bootstrap.
- The return GLM is hand-written IRLS with a hand-written cluster sandwich.
"""
import json
import os
import re
import time
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
from scipy import optimize
from scipy import stats as sps

import factoryplot

T0 = time.time()
BUDGET = float(os.environ.get("FACTORY_SANDBOX_S", "0") or 0)
B_PLAN, K_PLAN = 500, 200
GRID = np.round(np.arange(0, 21) * 0.05, 2)
G = len(GRID)
LB = float(np.log(1e-8))
BOUND = 1.0001e-8

NUMBER_NAMES = """anchor_delta_tau_play_w0 anchor_delta_tau_play_w0_ci_high anchor_delta_tau_play_w0_ci_low
beta_logtp_w0 beta_logtp_w0_ci_high beta_logtp_w0_ci_low beta_logtp_wf bridge_pearson_w0 bridge_pearson_wf
bridge_spearman_w0 bridge_spearman_wf c_cursor_g2 fallback_used_w0 fallback_used_wf falsification_stat
g1_icc_w0 g1_icc_w0_ci_high g1_icc_w0_ci_low g1_icc_wf g1_icc_wf_ci_high g1_icc_wf_ci_low
g1_tau_play_w0 g1_tau_play_w0_ci_high g1_tau_play_w0_ci_low g2_icc_w0 g2_icc_w0_ci_high g2_icc_w0_ci_low
g2_icc_wf g2_icc_wf_ci_high g2_icc_wf_ci_low g2_tau_play_w0 g2_tau_play_w0_ci_high g2_tau_play_w0_ci_low
g2_tau_play_w0_nocursor gamma_g1 gamma_g2 h1_icc_obs_w0 h1_icc_w0 h1_icc_w0_ci_high h1_icc_w0_ci_low h1_p_adj
h2_excess_share_w0 h2_mde_play_share_w0 h2_null_p95_w0 h2_p_adj h2_tau_play_w0 h2_tau_play_w0_ci_high
h2_tau_play_w0_ci_low h3_icc_obs_wf h3_icc_wf h3_icc_wf_ci_high h3_icc_wf_ci_low h3_p_adj h4_mde_play_share_wf
h4_p_equiv_adj h4_play_share_wf h4_play_share_wf_ci90_high h4_play_share_wf_ci90_low h4_tau_play_wf
het_icc_w0_diff het_icc_w0_p_adj het_icc_wf_diff het_icc_wf_p_adj het_tau_play_w0_diff het_tau_play_w0_p_adj
hetero_share_wf id_w0_eb_p10 id_w0_eb_p90 id_w0_eb_sd ident_corr_tau_gamma_w0 ident_corr_tau_gamma_wf
ident_corr_tau_s2_wf ident_mae_share_s0_w0 ident_mae_share_s0_wf ident_pass_w0 ident_pass_wf lopo_calib_slope
lopo_cov90 lopo_drmse_ci_high lopo_drmse_ci_low lopo_drmse_mean lopo_rmse_id_median lopo_rmse_id_p10
lopo_rmse_id_p90 mc_scaled_down median_s_w0 median_s_wf misspec_share_w0 misspec_share_wf mixed_icc_w0
mixed_tau_play_w0 mom_tau_play_w0 mom_tau_play_w0_gap0 mom_tau_play_w0_gap14plus mom_tau_play_w0_gap1_13
mom_tau_play_wf n_ids_10plus n_ids_2plus n_ids_3plus n_ids_5plus n_ids_bridge n_ids_explore n_ids_g1 n_ids_g2
n_ids_lopo n_ids_mixed n_ids_no_gaps n_ids_primary n_plays_excluded n_plays_primary n_plays_return n_plays_valid
nofirst_icc_w0 nogap_icc_w0 null_perm_icc_obs_wf_p95 null_perm_icc_w0_p95 null_tau_play_w0_median
null_tau_play_wf_p95 play_r2_median ppc_r1_null ppc_r1_real recovery_power_share25_w0 recovery_power_share25_wf
ret_or_w0 ret_or_w0_ci_high ret_or_w0_ci_low scale_g1 scale_g2 tau_id_w0 tau_id_wf tau_play_w0_t1 tau_play_w0_t3
tau_play_wf_t1 tau_play_wf_t2 tau_play_wf_t3 tau_play_wf_t3_lrt_p trial1_bias_tau_id_w0 wt_g1 wt_g2""".split()


def log(*a):
    print(f"[{time.time() - T0:8.1f}s]", *a, flush=True)


# ------------------------------------------------------------------ units
_memo = {}


def U(name, f):
    """One factoryplot.unit call per name in this process."""
    if name not in _memo:
        _memo[name] = np.atleast_1d(np.asarray(factoryplot.unit(name, f), dtype=float))
    return _memo[name]


# ------------------------------------------------------------------ loading
def find_table():
    root = "/data/gbe-risk-happiness"
    for base, _dirs, files in os.walk(root):
        for f in sorted(files):
            if f == "subjData.tsv":
                return os.path.join(base, f)
    raise SystemExit(f"INTEGRITY: table subjData.tsv not found under {root}")


NEEDED = ["id", "nPlays", "timesPlayed", "dayNumber", "designVersion", "dataHdr", "data"]
HDR_POS = {"nTrial": 0, "certainValue": 2, "winValue": 3, "loseValue": 4, "choseRisky": 6,
           "outcome": 7, "happiness": 9, "startValue": 10}
KEEP = [0, 2, 3, 4, 6, 7, 9, 10]
TRL, SAFE, WIN, LOSE, RISKY, OUT, HAP, CUR = range(8)


def jparse(s):
    s = s.strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        toks = re.findall(r"nan|NaN|null|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)
        if not toks:
            raise SystemExit(f"INTEGRITY: cannot parse field value: {s[:300]!r}")
        return [float("nan") if t.lower() in ("nan", "null") else float(t) for t in toks]


def parse_vec(s, n, what):
    v = np.ravel(np.array(jparse(s), dtype=float))
    if v.size == 1 and n > 1:
        return np.repeat(v, n)
    if v.size != n:
        raise SystemExit(f"INTEGRITY: {what} has {v.size} values for {n} plays: {s[:200]!r}")
    return v


def to_plays(s, n_declared):
    obj = jparse(s)
    try:
        arr = np.array(obj, dtype=float)
    except (ValueError, TypeError):
        try:
            return [np.array(m, dtype=float) for m in obj]
        except Exception:
            raise SystemExit(f"INTEGRITY: data field has an unknown shape: {s[:300]!r}")
    if arr.ndim == 2:
        if arr.shape == (15, 30):
            arr = arr.T
        if arr.shape[1] != 15:
            raise SystemExit(f"INTEGRITY: data matrix shape {arr.shape}: {s[:200]!r}")
        if n_declared > 1 and arr.shape[0] == 30 * n_declared:
            return [arr[i * 30:(i + 1) * 30] for i in range(n_declared)]
        return [arr]
    if arr.ndim == 3:
        sh = arr.shape
        if sh[1:] == (30, 15):
            return [arr[i] for i in range(sh[0])]
        if sh[:2] == (30, 15):
            return [arr[:, :, i] for i in range(sh[2])]
        if sh[1:] == (15, 30):
            return [arr[i].T for i in range(sh[0])]
        if sh[:2] == (15, 30):
            return [arr[:, :, i].T for i in range(sh[2])]
    raise SystemExit(f"INTEGRITY: data array shape {arr.shape}, nPlays {n_declared}")


path = find_table()
log("reading", path)
head = pd.read_csv(path, sep="\t", nrows=2, dtype=str, keep_default_na=False)
for col in NEEDED:
    if col not in head.columns:
        raise SystemExit(f"INTEGRITY: planned column {col!r} not in subjData.tsv; has {list(head.columns)}")
tab = pd.read_csv(path, sep="\t", usecols=NEEDED, dtype=str, keep_default_na=False)
for hv in tab["dataHdr"].unique():
    h = jparse(hv)
    for name, pos in HDR_POS.items():
        if len(h) <= pos or h[pos] != name:
            raise SystemExit(f"INTEGRITY: dataHdr position {pos + 1} is not {name!r}: {hv[:300]}")

tab["id_num"] = pd.to_numeric(tab["id"])
tab["nPlays_num"] = pd.to_numeric(tab["nPlays"])
N_IDS = len(tab)
nplays_col = tab["nPlays_num"].to_numpy()

_mats, _aid, _atp, _aday, _aver = [], [], [], [], []
n_mismatch = 0
for i, row in enumerate(tab[["nPlays_num", "timesPlayed", "dayNumber", "designVersion", "data"]].itertuples(index=False)):
    declared = int(row.nPlays_num)
    plays = to_plays(row.data, declared)
    n = len(plays)
    if n != declared:
        n_mismatch += 1
    _atp.append(parse_vec(row.timesPlayed, n, "timesPlayed"))
    _aday.append(parse_vec(row.dayNumber, n, "dayNumber"))
    _aver.append(parse_vec(row.designVersion, n, "designVersion"))
    _aid.append(np.full(n, i, dtype=np.int64))
    for m in plays:
        if m.shape[0] > 30 or m.shape[1] != 15:
            raise SystemExit(f"INTEGRITY: play matrix shape {m.shape} in row {i}")
        if m.shape[0] < 30:
            m = np.vstack([m, np.full((30 - m.shape[0], 15), np.nan)])
        _mats.append(m[:, KEEP])
A = np.stack(_mats)
del _mats, tab["data"]
aid = np.concatenate(_aid)
atp = np.concatenate(_atp)
aday = np.concatenate(_aday)
aver = np.concatenate(_aver)
del _aid, _atp, _aday, _aver
N_ALL = A.shape[0]
log(f"ids {N_IDS}, plays {N_ALL}, nPlays mismatches {n_mismatch}")
log("trial column equals row position in share",
    float(np.mean(A[:, :, TRL] == np.arange(1, 31)[None, :])))

# ------------------------------------------------------------------ groups, scale, outcomes
ver_ok = np.isin(aver, [1, 2, 3, 4, 5])
agrp = np.where(np.isin(aver, [1, 2]), 0, 1)
scale = np.zeros(2)
for g in (0, 1):
    scale[g] = np.nanstd(A[ver_ok & (agrp == g), :, OUT], ddof=1)
log("scale", scale, "n ver_ok", int(ver_ok.sum()))

raw_out = A[:, :, OUT].copy()
fill = np.isnan(raw_out) & (A[:, :, RISKY] == 0)
raw_out[fill] = A[:, :, SAFE][fill]
n_other_nan = int(np.isnan(raw_out[ver_ok]).sum())
log("outcome NaN filled from certainValue", int(fill[ver_ok].sum()), "other NaN treated as 0", n_other_nan)
raw_out = np.nan_to_num(raw_out, nan=0.0)
scale_play = scale[agrp]
out_scaled = raw_out / scale_play[:, None]

# Sign convention of loseValue, read from the data, used only for the S10 EV term.
_risky = A[:, :, RISKY] == 1
_ol = A[:, :, OUT]
lose_pos = float(np.nanmean(_ol[_risky] == A[:, :, LOSE][_risky]))
lose_neg = float(np.nanmean(_ol[_risky] == -A[:, :, LOSE][_risky]))
LOSE_SIGN = 1.0 if lose_pos >= lose_neg else -1.0
log("outcome == lose share", lose_pos, "outcome == -lose share", lose_neg)


# ------------------------------------------------------------------ Stage A sufficient statistics
def crossres(n, SF, SFF, Dsafe, Sa, Sb, Sab, SaF, SbF):
    """Residual cross-product of a and b after projecting on [1, F], closed form."""
    return Sab - (SFF * Sa * Sb - SF * (Sa * SbF + Sb * SaF) + n * SaF * SbF) / Dsafe


def build_design(idx):
    rated = ~np.isnan(A[idx, :, HAP])
    n = rated.sum(1)
    P = len(idx)
    grp = agrp[idx]
    rows = np.broadcast_to(np.arange(30), rated.shape)
    y = A[idx, :, HAP][rated]
    t = (rows[rated]) / 29.0
    cur = (A[idx, :, CUR] - 50.0) / 25.0
    cur[grp == 0] = 0.0
    c = cur[rated]
    log("cursor NaN at rated trials", int(np.isnan(c).sum()))
    c = np.nan_to_num(c, nan=0.0)
    F = np.zeros((len(y), G))
    o = out_scaled[idx]
    for g, gam in enumerate(GRID):
        Fp = np.zeros((P, 30))
        prev = o[:, 0].copy()
        for j in range(1, 30):
            prev = gam * prev + o[:, j]
            Fp[:, j] = prev
        F[:, g] = Fp[rated]  # row 0 stays 0: the trial-1 rating comes before trial 1
    starts = np.r_[0, np.cumsum(n)[:-1]]
    add = lambda v: np.add.reduceat(v, starts)
    d = NS(n=n.astype(float), group=grp, id=aid[idx], tp=atp[idx], day=aday[idx], aidx=np.asarray(idx),
           starts=starts, F=F, t=t, c=c, y=y)
    d.St, d.Stt, d.Sc, d.Scc, d.Stc = add(t), add(t * t), add(c), add(c * c), add(t * c)
    d.SF = np.stack([add(F[:, g]) for g in range(G)])
    d.SFF = np.stack([add(F[:, g] ** 2) for g in range(G)])
    d.StF = np.stack([add(t * F[:, g]) for g in range(G)])
    d.ScF = np.stack([add(c * F[:, g]) for g in range(G)])
    d.D = d.n * d.SFF - d.SF ** 2
    d.ok = d.D > 1e-9
    d.Dsafe = np.where(d.ok, d.D, np.inf)
    cr = lambda a, b, ab, aF, bF: crossres(d.n, d.SF, d.SFF, d.Dsafe, a, b, ab, aF, bF)
    d.rtt = cr(d.St, d.St, d.Stt, d.StF, d.StF)
    d.rtc = cr(d.St, d.Sc, d.Stc, d.StF, d.ScF)
    d.rcc = cr(d.Sc, d.Sc, d.Scc, d.ScF, d.ScF)
    d.m0 = np.ones((G, P))
    d.m1 = np.ones((G, P))
    return d


P_KEYS = ("n", "group", "id", "tp", "day", "aidx", "St", "Stt", "Sc", "Scc", "Stc")
GP_KEYS = ("SF", "SFF", "StF", "ScF", "D", "ok", "Dsafe", "rtt", "rtc", "rcc", "m0", "m1")


def sub(d, m):
    lm = np.repeat(m, d.n.astype(int))
    e = NS(**vars(d))
    for k in P_KEYS:
        setattr(e, k, getattr(d, k)[m])
    for k in GP_KEYS:
        setattr(e, k, getattr(d, k)[:, m])
    e.F, e.t, e.c, e.y = d.F[lm], d.t[lm], d.c[lm], d.y[lm]
    e.starts = np.r_[0, np.cumsum(e.n.astype(int))[:-1]]
    return e


def ystats(d, y, gs=None):
    add = lambda v: np.add.reduceat(v, d.starts)
    P = len(d.n)
    Sy, Syy, Syt, Syc = add(y), add(y * y), add(y * d.t), add(y * d.c)
    SyF, rty, rcy, ryy = (np.zeros((G, P)) for _ in range(4))
    for g in (range(G) if gs is None else gs):
        SyF[g] = add(y * d.F[:, g])
        cr = lambda a, b, ab, aF, bF: crossres(d.n, d.SF[g], d.SFF[g], d.Dsafe[g], a, b, ab, aF, bF)
        rty[g] = cr(d.St, Sy, Syt, d.StF[g], SyF[g])
        rcy[g] = cr(d.Sc, Sy, Syc, d.ScF[g], SyF[g])
        ryy[g] = cr(Sy, Sy, Syy, SyF[g], SyF[g])
    return NS(Sy=Sy, Syy=Syy, Syt=Syt, Syc=Syc, SyF=SyF, rty=rty, rcy=rcy, ryy=ryy)


def stage_a(d, ys, pw=None, gfix=None, cursor=True, groups=(0, 1)):
    """gamma by grid, then wt and c by pooled within-play least squares, then per-play OLS."""
    P = len(d.n)
    pw = np.ones(P) if pw is None else pw
    o = NS(w0=np.zeros(P), wf=np.zeros(P), s2w0=np.zeros(P), s2wf=np.zeros(P), ssr=np.zeros(P), sig2=np.zeros(P),
           gi=np.zeros(2, dtype=int), wt=np.zeros(2), c=np.zeros(2))
    for grp in groups:
        idx = np.flatnonzero(d.group == grp)
        cand = range(G) if gfix is None else [gfix[grp]]
        best = (-np.inf, None, 0.0, 0.0)
        for g in cand:
            ok = d.ok[g, idx]
            w = pw[idx] * ok
            b0, b1 = np.sum(w * ys.rty[g, idx]), np.sum(w * ys.rcy[g, idx])
            a00 = np.sum(w * d.rtt[g, idx])
            if grp == 1 and cursor:
                a01, a11 = np.sum(w * d.rtc[g, idx]), np.sum(w * d.rcc[g, idx])
                det = a00 * a11 - a01 * a01
                wt = (a11 * b0 - a01 * b1) / det
                cc = (a00 * b1 - a01 * b0) / det
            else:
                wt, cc = b0 / a00, 0.0
            ssr = (ys.ryy[g, idx] - 2 * wt * ys.rty[g, idx] - 2 * cc * ys.rcy[g, idx]
                   + wt * wt * d.rtt[g, idx] + 2 * wt * cc * d.rtc[g, idx] + cc * cc * d.rcc[g, idx])
            good = ok & (ssr > 1e-9) & (pw[idx] > 0)
            nn = d.n[idx][good]
            val = np.sum(pw[idx][good] * (-(nn / 2) * np.log(ssr[good] / nn)))
            if val > best[0]:
                best = (val, g, wt, cc)
        _, g, wt, cc = best
        o.gi[grp], o.wt[grp], o.c[grp] = g, wt, cc
        n = d.n[idx]
        Sa = ys.Sy[idx] - wt * d.St[idx] - cc * d.Sc[idx]
        SaF = ys.SyF[g, idx] - wt * d.StF[g, idx] - cc * d.ScF[g, idx]
        SF, SFF, Ds = d.SF[g, idx], d.SFF[g, idx], d.Dsafe[g, idx]
        wf = (n * SaF - Sa * SF) / Ds
        w0 = (Sa - wf * SF) / n
        ssr = (ys.ryy[g, idx] - 2 * wt * ys.rty[g, idx] - 2 * cc * ys.rcy[g, idx]
               + wt * wt * d.rtt[g, idx] + 2 * wt * cc * d.rtc[g, idx] + cc * cc * d.rcc[g, idx])
        ssr = np.maximum(ssr, 0.0)
        sig2 = ssr / (n - 2)
        s2w0 = np.maximum(sig2 * SFF / Ds * d.m0[g, idx], 1e-10)
        s2wf = np.maximum(sig2 * n / Ds * d.m1[g, idx], 1e-10)
        bad = ~d.ok[g, idx]
        s2w0[bad], s2wf[bad], wf[bad], w0[bad] = 1e8, 1e8, 0.0, (ys.Sy[idx] / n)[bad]
        o.w0[idx], o.wf[idx], o.s2w0[idx], o.s2wf[idx], o.ssr[idx], o.sig2[idx] = w0, wf, s2w0, s2wf, ssr, sig2
    return o


def long_gamma(d, a):
    """F at the group gamma, and the wt and c terms, per long row."""
    gl = np.repeat(a.gi[d.group], d.n.astype(int))
    Fl = d.F[np.arange(len(gl)), gl]
    wtl = np.repeat(a.wt[d.group], d.n.astype(int))
    cl = np.repeat(a.c[d.group], d.n.astype(int))
    return Fl, wtl, cl


def resid_r1(d, y, a):
    Fl, wtl, cl = long_gamma(d, a)
    nn = d.n.astype(int)
    e = y - wtl * d.t - cl * d.c - np.repeat(a.w0, nn) - np.repeat(a.wf, nn) * Fl
    pl = np.repeat(np.arange(len(nn)), nn)
    same = pl[1:] == pl[:-1]
    return float(np.sum(e[1:][same] * e[:-1][same]) / np.sum(e * e))


# ------------------------------------------------------------------ Stage B
def ml_eval(lv, th, s2, X, st, wi, wp, cl, ncl, rep, want_beta=False):
    tid = np.exp(lv[0])
    tps = np.exp(lv[1:])
    v = tps[cl] + s2
    a = 1.0 / v
    Ai = np.add.reduceat(a, st)
    f = tid / (1.0 + tid * Ai)
    ax = a[:, None] * X
    Xa = np.add.reduceat(ax, st, axis=0)
    axw = ax * wp[:, None]
    wf_ = (wi * f)[:, None]
    XVX = axw.T @ X - (Xa * wf_).T @ Xa
    ath = np.add.reduceat(a * th, st)
    XVy = axw.T @ th - (Xa * wf_).T @ ath
    beta = np.linalg.solve(XVX, XVy)
    r = th - X @ beta
    ar = a * r
    Ri = np.add.reduceat(ar, st)
    quad = np.sum(wp * ar * r) - np.sum(wi * f * Ri * Ri)
    logdet = np.sum(wp * np.log(v)) + np.sum(wi * np.log1p(tid * Ai))
    nll = 0.5 * (logdet + quad)
    if want_beta:
        return nll, beta
    den = 1.0 + tid * Ai
    g_id = 0.5 * np.sum(wi * (Ai / den - (Ri / den) ** 2)) * tid
    fp = np.repeat(f, rep)
    Rp = np.repeat(Ri, rep)
    vinvr = ar - a * fp * Rp
    tr = a - fp * a * a
    g_pl = 0.5 * np.bincount(cl, weights=wp * (tr - vinvr * vinvr), minlength=ncl) * tps
    return nll, np.r_[g_id, g_pl]


def fit_arrays(th, s2, X, st, rep, wi, start=None, cl=None, ncl=1, fix=()):
    cl = np.zeros(len(th), dtype=int) if cl is None else cl
    wp = np.repeat(wi, rep)
    N = wp.sum()
    floor = float(np.log(max(1e-3 * np.median(s2), 1e-7)))
    if start is None:
        v = max(float(np.var(th)), 1e-6)
        lv0 = np.r_[np.log(0.4 * v), np.full(ncl, np.log(0.2 * v))]
    else:
        lv0 = np.array(start, dtype=float)
        if len(lv0) != ncl + 1:
            lv0 = np.r_[lv0[0], np.full(ncl, lv0[1])]
        lv0 = np.maximum(lv0, floor)
    for j in fix:
        lv0[j] = LB
    free = [j for j in range(ncl + 1) if j not in fix]
    args = (th, s2, X, st, wi, wp, cl, ncl, rep)

    def fun(z):
        lv = lv0.copy()
        lv[free] = z
        nll, g = ml_eval(lv, *args)
        return nll / N, g[free] / N

    res = optimize.minimize(fun, lv0[free], jac=True, method="L-BFGS-B", bounds=[(LB, 30.0)] * len(free),
                            options=dict(ftol=1e-13, gtol=1e-7, maxiter=500, maxfun=1500))
    lv = lv0.copy()
    lv[free] = res.x
    nll, beta = ml_eval(lv, *args, want_beta=True)
    # the log scale flattens the gradient near the bound, so test the bound itself
    for j in free:
        if lv[j] < floor + 2.0:
            trial = lv.copy()
            trial[j] = LB
            nt, bt = ml_eval(trial, *args, want_beta=True)
            if nt <= nll + 1e-9:
                lv, nll, beta = trial, nt, bt
    return NS(tid2=float(np.exp(lv[0])), tp2s=np.exp(lv[1:]), tp2=float(np.exp(lv[1])), beta=beta, nll=float(nll),
              lv=lv)


def make_sample(d, p, g2=True):
    p = np.asarray(p)
    ids = d.id[p]
    st = np.r_[0, np.flatnonzero(ids[1:] != ids[:-1]) + 1]
    rep = np.diff(np.r_[st, len(p)])
    cols = [np.ones(len(p)), np.log(d.tp[p])]
    if g2:
        cols.append((d.group[p] == 1).astype(float))
    return NS(p=p, st=st, rep=rep, idi=ids[st], X=np.column_stack(cols))


def fit_s(th, s2, S, idw, start=None, **kw):
    return fit_arrays(th[S.p], s2[S.p], S.X, S.st, S.rep, idw[S.idi], start=start, **kw)


def mom_arrays(th, s2, X, st, rep, wi):
    """Plan fallback: consecutive-pair tau_play^2, distinct-play cross-product tau_id^2."""
    wp = np.repeat(wi, rep)
    sw = np.sqrt(wp)[:, None]
    beta = np.linalg.lstsq(X * sw, th * sw[:, 0], rcond=None)[0]
    r = th - X @ beta
    idr = np.repeat(np.arange(len(st)), rep)
    pair = idr[1:] == idr[:-1]
    dd = ((th[1:] - th[:-1]) ** 2 - s2[1:] - s2[:-1])[pair] / 2.0
    wpair = wp[:-1][pair]
    tp2 = max(float(np.sum(wpair * dd) / np.sum(wpair)), 0.0)
    Sr, Sr2 = np.add.reduceat(r, st), np.add.reduceat(r * r, st)
    use = rep >= 2
    cross = ((Sr * Sr - Sr2)[use]) / (rep[use] * (rep[use] - 1.0))
    tid2 = max(float(np.sum(wi[use] * cross) / np.sum(wi[use])), 0.0)
    return NS(tid2=tid2, tp2=tp2, tp2s=np.array([tp2]), beta=beta, nll=np.nan,
              lv=np.log(np.maximum([tid2, tp2], 1e-8)))


FLAG = {"w0": False, "wf": False}


def est(name, th, s2, S, idw, start=None):
    if FLAG[name]:
        return mom_arrays(th[S.p], s2[S.p], S.X, S.st, S.rep, idw[S.idi])
    return fit_s(th, s2, S, idw, start=start)


def icc(f):
    if f.tid2 <= BOUND and f.tp2 <= BOUND:
        return 0.0
    return f.tid2 / (f.tid2 + f.tp2)


def eb(th, s2, S, f):
    th_, s2_ = th[S.p], s2[S.p]
    a = 1.0 / (f.tp2 + s2_)
    r = th_ - S.X @ f.beta
    Ai = np.add.reduceat(a, S.st)
    Ri = np.add.reduceat(a * r, S.st)
    den = 1.0 + f.tid2 * Ai
    return NS(b=f.tid2 * Ri / den, var=f.tid2 / den, r=r)


def shape_stats(v):
    z = (v - v.mean()) / v.std()
    return float(np.mean(z ** 3)), float(np.mean(z ** 4) - 3.0)


def consecutive_mom(th, s2, ids):
    same = ids[1:] == ids[:-1]
    dd = ((th[1:] - th[:-1]) ** 2 - s2[1:] - s2[:-1])[same] / 2.0
    return float(np.sqrt(max(dd.mean(), 0.0)))


def bh(ps):
    ps = np.asarray(ps, dtype=float)
    o = np.argsort(ps)
    m = len(ps)
    adj = np.minimum.accumulate((ps[o] * m / np.arange(1, m + 1))[::-1])[::-1]
    out = np.zeros(m)
    out[o] = np.minimum(adj, 1.0)
    return out


def pct(v, q):
    return float(np.percentile(np.asarray(v, dtype=float), q))


def corr(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


# ------------------------------------------------------------------ counts, valid plays
cand_mask = ver_ok & (np.sum(~np.isnan(A[:, :, HAP]), axis=1) >= 10) & np.isfinite(atp) & (atp > 0)
cand_idx = np.flatnonzero(cand_mask)
cand_idx = cand_idx[np.lexsort((atp[cand_idx], aid[cand_idx]))]
log("candidates (version, >=10 ratings, usable timesPlayed)", len(cand_idx),
    "unusable timesPlayed among version-ok", int((ver_ok & ~(np.isfinite(atp) & (atp > 0))).sum()))
d_c = build_design(cand_idx)
ys_c = ystats(d_c, d_c.y)
a_c = stage_a(d_c, ys_c)
valid = np.zeros(len(cand_idx), dtype=bool)
alt_valid = np.zeros(len(cand_idx), dtype=bool)
for grp in (0, 1):
    idx = d_c.group == grp
    valid[idx] = d_c.ok[a_c.gi[grp], idx] & (a_c.ssr[idx] > 1e-9)
    alt_valid[idx] = d_c.ok[a_c.gi[grp], idx] & (ys_c.ryy[a_c.gi[grp], idx] > 1e-9)
log("valid under model SSR (wt, c removed):", int(valid.sum()),
    "| valid under SSR of rating on [1, F] only:", int(alt_valid.sum()))
d = sub(d_c, valid)
ys = ystats(d, d.y)
a = stage_a(d, ys)
del d_c, ys_c
n_valid = len(d.n)

nv_by_id = np.bincount(d.id, minlength=N_IDS)
g1_by_id = np.bincount(d.id, weights=(d.group == 0).astype(float), minlength=N_IDS)
g2_by_id = np.bincount(d.id, weights=(d.group == 1).astype(float), minlength=N_IDS)
mixed_id = (g1_by_id > 0) & (g2_by_id > 0)
primary_id = (nv_by_id >= 2) & ~mixed_id
max_tp = np.full(N_IDS, -np.inf)
_fin = np.isfinite(atp)
np.maximum.at(max_tp, aid[_fin], atp[_fin])
n_missing = max_tp - nplays_col
prim_group_id = np.where(g2_by_id > 0, 1, 0)

pm = primary_id[d.id]
p_all = np.flatnonzero(pm)
dp = sub(d, pm)
Sp = make_sample(d, p_all)
Sg = [make_sample(d, p_all[d.group[p_all] == g], g2=False) for g in (0, 1)]
S_self = NS(**vars(Sp))
S_self.p = np.arange(len(p_all))
log("primary ids", int(primary_id.sum()), "primary plays", len(p_all), "valid", n_valid)
ONES = np.ones(N_IDS)

R = {}
R["n_ids_explore"] = N_IDS
for k, nm in ((2, "n_ids_2plus"), (3, "n_ids_3plus"), (5, "n_ids_5plus"), (10, "n_ids_10plus")):
    R[nm] = int((nplays_col >= k).sum())
R["n_plays_valid"] = n_valid
R["n_plays_excluded"] = N_ALL - n_valid
R["n_ids_primary"] = int(primary_id.sum())
R["n_plays_primary"] = len(p_all)
R["n_ids_g1"] = int((primary_id & (prim_group_id == 0)).sum())
R["n_ids_g2"] = int((primary_id & (prim_group_id == 1)).sum())
R["n_ids_mixed"] = int(mixed_id.sum())
R["n_ids_no_gaps"] = int((primary_id & (n_missing == 0)).sum())
R["gamma_g1"], R["gamma_g2"] = float(GRID[a.gi[0]]), float(GRID[a.gi[1]])
R["scale_g1"], R["scale_g2"] = float(scale[0]), float(scale[1])
R["c_cursor_g2"] = float(a.c[1])
R["wt_g1"], R["wt_g2"] = float(a.wt[0]), float(a.wt[1])
log({k: R[k] for k in R})

# dry check of names and of /out
unknown = set(R) - set(NUMBER_NAMES)
if unknown:
    raise SystemExit(f"internal: names outside the list: {unknown}")
with open("/out/dry_names.json", "w") as fh:
    json.dump(NUMBER_NAMES, fh)

# ------------------------------------------------------------------ first ML, Rule 2 check
SK = np.random.SeedSequence(20261106).spawn(K_PLAN)
SP = np.random.SeedSequence(20261105).spawn(K_PLAN)
SB = np.random.SeedSequence(20261104).spawn(B_PLAN)
SREC = {s: np.random.SeedSequence(20261110 + s).spawn(K_PLAN) for s in (0, 1, 2, 3, 4, 9, 10)}
NN_P = dp.n.astype(int)


def null_y(rng, fit_w, fit_f, eb_w, eb_f, a_ref):
    Fl, wtl, cl = long_gamma(dp, a_ref)
    xw = S_self.X @ fit_w.beta + np.repeat(eb_w.b, Sp.rep)
    xf = S_self.X @ fit_f.beta + np.repeat(eb_f.b, Sp.rep)
    sig = np.sqrt(a_ref.sig2[p_all])
    mu = np.repeat(xw, NN_P) + np.repeat(xf, NN_P) * Fl + wtl * dp.t + cl * dp.c
    y = mu + rng.standard_normal(len(mu)) * np.repeat(sig, NN_P)
    return np.clip(np.round(y), 0.0, 100.0), a_ref.gi


f0w = fit_s(a.w0, a.s2w0, Sp, ONES)
f0f = fit_s(a.wf, a.s2wf, Sp, ONES)
eb0w, eb0f = eb(a.w0, a.s2w0, Sp, f0w), eb(a.wf, a.s2wf, Sp, f0f)
log("first ML w0", f0w.tid2, f0w.tp2, f0w.beta, "wf", f0f.tid2, f0f.tp2, f0f.beta)

a_main_p = NS(gi=a.gi, wt=a.wt, c=a.c, w0=a.w0[p_all], wf=a.wf[p_all])
r1_real = resid_r1(dp, dp.y, a_main_p)
ref0 = NS(gi=a.gi, wt=a.wt, c=a.c, sig2=a.sig2)


def nullr1(k):
    rng = np.random.default_rng(SK[k])
    y, gi = null_y(rng, f0w, f0f, eb0w, eb0f, ref0)
    ysim = ystats(dp, y, gs=sorted(set(gi.tolist())))
    asim = stage_a(dp, ysim, gfix=gi)
    return float(resid_r1(dp, y, asim))


t_ = time.time()
K_R1 = np.array([U(f"nullr1_{k:04d}", lambda k=k: nullr1(k))[0] for k in range(K_PLAN)])
r1_excess = r1_real - float(np.median(K_R1))
rule2 = r1_excess > 0.20
log(f"rule 2: r1 real {r1_real:.4f}, null median {np.median(K_R1):.4f}, excess {r1_excess:.4f}, trigger {rule2}",
    f"({time.time() - t_:.1f}s)")


def ar_multipliers(dd, rho):
    m0 = np.ones_like(dd.D)
    m1 = np.ones_like(dd.D)
    nn = dd.n.astype(int)
    for k in np.unique(nn):
        k = int(k)
        pidx = np.flatnonzero(nn == k)
        rows = dd.starts[pidx][:, None] + np.arange(k)
        Rm = rho ** np.abs(np.subtract.outer(np.arange(k), np.arange(k)))
        one = np.ones(k)
        R1 = Rm @ one
        oRo = float(one @ R1)
        for g in range(G):
            Fm = dd.F[rows, g]
            ok = dd.ok[g, pidx]
            Ds = dd.Dsafe[g, pidx]
            i00, i01, i11 = dd.SFF[g, pidx] / Ds, -dd.SF[g, pidx] / Ds, k / Ds
            fr1 = Fm @ R1
            frf = np.sum((Fm @ Rm) * Fm, axis=1)
            v0 = i00 ** 2 * oRo + 2 * i00 * i01 * fr1 + i01 ** 2 * frf
            v1 = i01 ** 2 * oRo + 2 * i01 * i11 * fr1 + i11 ** 2 * frf
            m0[g, pidx[ok]] = (v0[ok] / i00[ok])
            m1[g, pidx[ok]] = (v1[ok] / i11[ok])
    return m0, m1


if rule2:
    rho = float(min(r1_excess, 0.95))
    d.m0, d.m1 = ar_multipliers(d, rho)
    dp.m0, dp.m1 = d.m0[:, pm], d.m1[:, pm]
    a = stage_a(d, ys)
    log("rule 2 fallback applied, rho", rho, "median multipliers",
        float(np.median(d.m0[a.gi[0]])), float(np.median(d.m1[a.gi[0]])))

# ------------------------------------------------------------------ Rule 3 and final primary fit
fw_ml = fit_s(a.w0, a.s2w0, Sp, ONES)
ff_ml = fit_s(a.wf, a.s2wf, Sp, ONES)
for name, th_, s2_, f_ in (("w0", a.w0, a.s2w0, fw_ml), ("wf", a.wf, a.s2wf, ff_ml)):
    e_ = eb(th_, s2_, Sp, f_)
    res_ = (e_.r - np.repeat(e_.b, Sp.rep)) / np.sqrt(f_.tp2 + s2_[Sp.p])
    sk1, ku1 = shape_stats(res_)
    sk2, ku2 = shape_stats(e_.b)
    FLAG[name] = bool(abs(sk1) > 1.0 or ku1 > 4.0 or abs(sk2) > 1.0 or ku2 > 4.0)
    log(f"rule 3 {name}: play skew {sk1:.3f} kurt {ku1:.3f}, id skew {sk2:.3f} kurt {ku2:.3f}, fallback {FLAG[name]}")

fw = est("w0", a.w0, a.s2w0, Sp, ONES)
ff = est("wf", a.wf, a.s2wf, Sp, ONES)
ebw, ebf = eb(a.w0, a.s2w0, Sp, fw), eb(a.wf, a.s2wf, Sp, ff)
med_s2w0 = float(np.median(a.s2w0[p_all]))
med_s2wf = float(np.median(a.s2wf[p_all]))
ref = NS(gi=a.gi, wt=a.wt, c=a.c, sig2=a.sig2)
SG_FIT = {}
for g in (0, 1):
    SG_FIT[g] = (est("w0", a.w0, a.s2w0, Sg[g], ONES), est("wf", a.wf, a.s2wf, Sg[g], ONES))
a_nc = stage_a(d, ys, cursor=False, groups=(1,))
fnc = est("w0", a_nc.w0, a_nc.s2w0, Sg[1], ONES)
log("primary w0", fw.tid2, fw.tp2, "wf", ff.tid2, ff.tp2, "G2 no cursor tau_play", np.sqrt(fnc.tp2),
    "gamma without cursor", GRID[a_nc.gi[1]])

R["h1_icc_w0"] = icc(fw)
R["h1_icc_obs_w0"] = fw.tid2 / (fw.tid2 + fw.tp2 + med_s2w0)
R["tau_id_w0"] = float(np.sqrt(fw.tid2))
R["median_s_w0"] = float(np.sqrt(med_s2w0))
R["h2_tau_play_w0"] = float(np.sqrt(fw.tp2))
R["h2_excess_share_w0"] = fw.tp2 / (fw.tp2 + med_s2w0)
R["h3_icc_wf"] = icc(ff)
icc_obs_wf_real = ff.tid2 / (ff.tid2 + ff.tp2 + med_s2wf)
R["h3_icc_obs_wf"] = icc_obs_wf_real
R["tau_id_wf"] = float(np.sqrt(ff.tid2))
R["median_s_wf"] = float(np.sqrt(med_s2wf))
R["h4_tau_play_wf"] = float(np.sqrt(ff.tp2))
R["h4_play_share_wf"] = 1.0 - icc(ff)
R["beta_logtp_w0"] = float(fw.beta[1])
R["beta_logtp_wf"] = float(ff.beta[1])
R["g1_icc_w0"], R["g1_icc_wf"] = icc(SG_FIT[0][0]), icc(SG_FIT[0][1])
R["g2_icc_w0"], R["g2_icc_wf"] = icc(SG_FIT[1][0]), icc(SG_FIT[1][1])
R["g1_tau_play_w0"] = float(np.sqrt(SG_FIT[0][0].tp2))
R["g2_tau_play_w0"] = float(np.sqrt(SG_FIT[1][0].tp2))
R["g2_tau_play_w0_nocursor"] = float(np.sqrt(fnc.tp2))
R["anchor_delta_tau_play_w0"] = R["g2_tau_play_w0_nocursor"] - R["g2_tau_play_w0"]
R["het_icc_w0_diff"] = R["g1_icc_w0"] - R["g2_icc_w0"]
R["het_icc_wf_diff"] = R["g1_icc_wf"] - R["g2_icc_wf"]
R["het_tau_play_w0_diff"] = R["g1_tau_play_w0"] - R["g2_tau_play_w0"]
R["fallback_used_w0"] = int(FLAG["w0"])
R["fallback_used_wf"] = int(FLAG["wf"])

# id-level EB
xbar = np.add.reduceat(S_self.X @ fw.beta, Sp.st) / Sp.rep
id_level = xbar + ebw.b
R["id_w0_eb_sd"] = float(np.std(id_level, ddof=1))
R["id_w0_eb_p10"] = pct(id_level, 10)
R["id_w0_eb_p90"] = pct(id_level, 90)
log("EB b_i only reading: sd", float(np.std(ebw.b, ddof=1)), "p10", pct(ebw.b, 10), "p90", pct(ebw.b, 90))

# ------------------------------------------------------------------ robustness without Monte Carlo
tp_p = d.tp[p_all]
ids_p = d.id[p_all]
R["mom_tau_play_w0"] = consecutive_mom(a.w0[p_all], a.s2w0[p_all], ids_p)
R["mom_tau_play_wf"] = consecutive_mom(a.wf[p_all], a.s2wf[p_all], ids_p)
same = ids_p[1:] == ids_p[:-1]
gap = d.day[p_all][1:] - d.day[p_all][:-1]
ddw = ((a.w0[p_all][1:] - a.w0[p_all][:-1]) ** 2 - a.s2w0[p_all][1:] - a.s2w0[p_all][:-1]) / 2.0
for nm, mask in (("mom_tau_play_w0_gap0", gap == 0), ("mom_tau_play_w0_gap1_13", (gap > 0) & (gap <= 13)),
                 ("mom_tau_play_w0_gap14plus", gap > 13)):
    use = same & mask
    log(nm, "pairs", int(use.sum()))
    if use.any():
        R[nm] = float(np.sqrt(max(ddw[use].mean(), 0.0)))

# tertiles of info_wf, pooled cut points over primary plays
info = 1.0 / a.s2wf[p_all]
cuts = np.percentile(info, [100 / 3, 200 / 3])
cl_t = np.searchsorted(cuts, info, side="right")
tw = fit_arrays(a.w0[p_all], a.s2w0[p_all], Sp.X, Sp.st, Sp.rep, ONES[Sp.idi], cl=cl_t, ncl=3)
tf = fit_arrays(a.wf[p_all], a.s2wf[p_all], Sp.X, Sp.st, Sp.rep, ONES[Sp.idi], cl=cl_t, ncl=3)
tf_r = fit_arrays(a.wf[p_all], a.s2wf[p_all], Sp.X, Sp.st, Sp.rep, ONES[Sp.idi], cl=cl_t, ncl=3, fix=(3,))
R["tau_play_wf_t1"], R["tau_play_wf_t2"], R["tau_play_wf_t3"] = [float(np.sqrt(v)) for v in tf.tp2s]
R["tau_play_w0_t1"], R["tau_play_w0_t3"] = float(np.sqrt(tw.tp2s[0])), float(np.sqrt(tw.tp2s[2]))
lrt_t3 = max(2 * (tf_r.nll - tf.nll), 0.0)
R["tau_play_wf_t3_lrt_p"] = float(0.5 * sps.chi2.sf(lrt_t3, 1)) if lrt_t3 > 0 else 1.0

# version-mixed sensitivity
p_mix = np.flatnonzero(nv_by_id[d.id] >= 2)
Sm = make_sample(d, p_mix)
fmix = est("w0", a.w0, a.s2w0, Sm, ONES)
R["mixed_icc_w0"] = icc(fmix)
R["mixed_tau_play_w0"] = float(np.sqrt(fmix.tp2))

# no gaps
p_ng = p_all[n_missing[d.id[p_all]] == 0]
R["nogap_icc_w0"] = icc(est("w0", a.w0, a.s2w0, make_sample(d, p_ng), ONES))

# no first play, ids with 3+ valid plays
first_mask = np.r_[True, ids_p[1:] != ids_p[:-1]]
keep = (~first_mask) & (nv_by_id[ids_p] >= 3)
R["nofirst_icc_w0"] = icc(est("w0", a.w0, a.s2w0, make_sample(d, p_all[keep]), ONES))

# PPC real
R["ppc_r1_real"] = r1_real

# play R2, on the stated OLS (rating minus wt and c terms, on [1, F])
Fl_m, wtl_m, cl_m = long_gamma(dp, a_main_p)
yadj = dp.y - wtl_m * dp.t - cl_m * dp.c
sa = np.add.reduceat(yadj, dp.starts)
saa = np.add.reduceat(yadj * yadj, dp.starts)
sst = saa - sa * sa / dp.n
ssr_p = a.ssr[p_all]
use_r2 = sst > 1e-9
R["play_r2_median"] = float(np.median(1.0 - ssr_p[use_r2] / sst[use_r2]))
sy_raw = np.add.reduceat(dp.y, dp.starts)
syy_raw = np.add.reduceat(dp.y * dp.y, dp.starts)
sst_raw = syy_raw - sy_raw * sy_raw / dp.n
ur = sst_raw > 1e-9
log("play R2 against raw rating SST", float(np.median(1.0 - ssr_p[ur] / sst_raw[ur])))

# return-selection logistic GLM, all valid plays
later = d.tp < max_tp[d.id]
fbt = (out_scaled[d.aidx]).sum(1)
zs = lambda v: (v - v.mean()) / v.std(ddof=1)
Xr = np.column_stack([np.ones(n_valid), zs(a.w0), zs(fbt), np.log(d.tp), (d.group == 1).astype(float)])
yr = later.astype(float)
br = np.zeros(Xr.shape[1])
conv = False
for _ in range(100):
    eta = np.clip(Xr @ br, -30, 30)
    mu = 1.0 / (1.0 + np.exp(-eta))
    W = mu * (1 - mu)
    step = np.linalg.solve((Xr * W[:, None]).T @ Xr, Xr.T @ (yr - mu))
    br = br + step
    if np.max(np.abs(step)) < 1e-10:
        conv = True
        break
R["n_plays_return"] = n_valid
if conv:
    eta = Xr @ br
    mu = 1.0 / (1.0 + np.exp(-eta))
    W = mu * (1 - mu)
    bread = np.linalg.inv((Xr * W[:, None]).T @ Xr)
    u = Xr * (yr - mu)[:, None]
    uniq, inv = np.unique(d.id, return_inverse=True)
    Uc = np.zeros((len(uniq), Xr.shape[1]))
    np.add.at(Uc, inv, u)
    Gc, Nr, Kr = len(uniq), n_valid, Xr.shape[1]
    cov = bread @ (Uc.T @ Uc) @ bread * (Gc / (Gc - 1.0)) * ((Nr - 1.0) / (Nr - Kr))
    se = float(np.sqrt(cov[1, 1]))
    zc = float(sps.norm.ppf(0.975))
    R["ret_or_w0"] = float(np.exp(br[1]))
    R["ret_or_w0_ci_low"] = float(np.exp(br[1] - zc * se))
    R["ret_or_w0_ci_high"] = float(np.exp(br[1] + zc * se))
else:
    log("return GLM did not converge: ret_or_w0 left out, the plan's rank fallback has no named number")

# bridge
first_w0, later_w0, first_wf, later_wf = [], [], [], []
vst = np.r_[0, np.flatnonzero(d.id[1:] != d.id[:-1]) + 1, n_valid]
for i in range(len(vst) - 1):
    lo, hi = vst[i], vst[i + 1]
    if hi - lo < 2 or not np.isfinite(d.day[lo]):
        continue
    gaps = d.day[lo + 1:hi] - d.day[lo]
    w = np.flatnonzero(gaps > 13)
    if w.size:
        j = lo + 1 + w[0]
        first_w0.append(a.w0[lo])
        later_w0.append(a.w0[j])
        first_wf.append(a.wf[lo])
        later_wf.append(a.wf[j])
R["n_ids_bridge"] = len(first_w0)
R["bridge_pearson_w0"] = corr(first_w0, later_w0)
R["bridge_pearson_wf"] = corr(first_wf, later_wf)
R["bridge_spearman_w0"] = corr(sps.rankdata(first_w0), sps.rankdata(later_w0))
R["bridge_spearman_wf"] = corr(sps.rankdata(first_wf), sps.rankdata(later_wf))

# leave-last-play-out
last_mask = np.r_[ids_p[1:] != ids_p[:-1], True]
p_early = p_all[~last_mask]
p_last = p_all[last_mask]
S_all_e = make_sample(d, p_early)
n_early_id = np.bincount(d.id[p_early], minlength=N_IDS)
S_fit_e = make_sample(d, p_early[n_early_id[d.id[p_early]] >= 2])
lf_w = est("w0", a.w0, a.s2w0, S_fit_e, ONES)
lf_f = est("wf", a.wf, a.s2wf, S_fit_e, ONES)
eb_lw = eb(a.w0, a.s2w0, S_all_e, lf_w)
eb_lf = eb(a.wf, a.s2wf, S_all_e, lf_f)
S_last = make_sample(d, p_last)
xl_w = S_last.X @ lf_w.beta
xl_f = S_last.X @ lf_f.beta
assert np.array_equal(S_all_e.idi, S_last.idi)
med_sig2_e = np.array([np.median(a.sig2[p_early[lo:lo + cnt]]) for lo, cnt in zip(S_all_e.st, S_all_e.rep)])
ZC90 = float(sps.norm.ppf(0.95))
inside, tot = 0, 0
obs_all, pred_all = [], []
rmse_id, rmse_pop = np.zeros(len(p_last)), np.zeros(len(p_last))
for i, pl in enumerate(p_last):
    s0_, cnt = int(d.starts[pl]), int(d.n[pl])
    grp = d.group[pl]
    F_ = d.F[s0_:s0_ + cnt, a.gi[grp]]
    t_v, c_v, y_v = d.t[s0_:s0_ + cnt], d.c[s0_:s0_ + cnt], d.y[s0_:s0_ + cnt]
    w_id, f_id = xl_w[i] + eb_lw.b[i], xl_f[i] + eb_lf.b[i]
    base = a.wt[grp] * t_v + a.c[grp] * c_v
    pred = w_id + f_id * F_ + base
    pred_pop = xl_w[i] + xl_f[i] * F_ + base
    var_ = (eb_lw.var[i] + lf_w.tp2) + (eb_lf.var[i] + lf_f.tp2) * F_ ** 2 + med_sig2_e[i]
    hw = ZC90 * np.sqrt(var_)
    inside += int(np.sum(np.abs(y_v - pred) <= hw))
    tot += cnt
    obs_all.append(y_v)
    pred_all.append(pred)
    rmse_id[i] = np.sqrt(np.mean((y_v - pred) ** 2))
    rmse_pop[i] = np.sqrt(np.mean((y_v - pred_pop) ** 2))
obs_all, pred_all = np.concatenate(obs_all), np.concatenate(pred_all)
R["lopo_cov90"] = inside / tot
R["lopo_calib_slope"] = float(np.sum((pred_all - pred_all.mean()) * (obs_all - obs_all.mean()))
                              / np.sum((pred_all - pred_all.mean()) ** 2))
R["lopo_rmse_id_median"] = float(np.median(rmse_id))
R["lopo_rmse_id_p10"] = pct(rmse_id, 10)
R["lopo_rmse_id_p90"] = pct(rmse_id, 90)
drmse = rmse_id - rmse_pop
R["lopo_drmse_mean"] = float(drmse.mean())
R["n_ids_lopo"] = len(p_last)
log("deterministic part done")

# ------------------------------------------------------------------ Monte Carlo units
valid_ids = np.flatnonzero(nv_by_id > 0)
strata = []
for lab_mask in ((primary_id & (prim_group_id == 0)), (primary_id & (prim_group_id == 1)),
                 (~primary_id & ~mixed_id & (prim_group_id == 0)), (~primary_id & ~mixed_id & (prim_group_id == 1)),
                 mixed_id):
    strata.append(np.flatnonzero(lab_mask & (nv_by_id > 0)))
assert sum(len(st_) for st_ in strata) == len(valid_ids)


def weighted_median(v, w):
    return float(np.median(np.repeat(v, w.astype(int))))


def boot_draw(b):
    rng = np.random.default_rng(SB[b])
    idw = np.zeros(N_IDS)
    for stratum in strata:
        if len(stratum):
            idw += np.bincount(stratum[rng.integers(len(stratum), size=len(stratum))], minlength=N_IDS)
    pw = idw[d.id]
    ab = stage_a(d, ys, pw=pw)
    fw_b = est("w0", ab.w0, ab.s2w0, Sp, idw, start=fw.lv)
    ff_b = est("wf", ab.wf, ab.s2wf, Sp, idw, start=ff.lv)
    g1w = est("w0", ab.w0, ab.s2w0, Sg[0], idw, start=SG_FIT[0][0].lv)
    g2w = est("w0", ab.w0, ab.s2w0, Sg[1], idw, start=SG_FIT[1][0].lv)
    g1f = est("wf", ab.wf, ab.s2wf, Sg[0], idw, start=SG_FIT[0][1].lv)
    g2f = est("wf", ab.wf, ab.s2wf, Sg[1], idw, start=SG_FIT[1][1].lv)
    anc = stage_a(d, ys, pw=pw, cursor=False, groups=(1,))
    fncb = est("w0", anc.w0, anc.s2w0, Sg[1], idw, start=fnc.lv)
    wp = pw[p_all]
    return np.array([
        (GRID[ab.gi[0]] + GRID[ab.gi[1]]) / 2.0,
        np.sqrt(fw_b.tp2), icc(fw_b), fw_b.beta[1],
        np.sqrt(ff_b.tp2), icc(ff_b),
        weighted_median(ab.s2w0[p_all], wp), weighted_median(ab.s2wf[p_all], wp),
        icc(g1w), np.sqrt(g1w.tp2), icc(g1f),
        icc(g2w), np.sqrt(g2w.tp2), icc(g2f),
        np.sqrt(fncb.tp2),
    ], dtype=float)


def perm_null(k):
    rng = np.random.default_rng(SP[k])
    Pp = len(p_all)
    gp = d.group[p_all]
    order = np.arange(Pp)
    for g in (0, 1):
        w = np.flatnonzero(gp == g)
        order[w] = w[rng.permutation(len(w))]
    idr = np.repeat(np.arange(len(Sp.st)), Sp.rep)
    if FLAG["w0"] or FLAG["wf"]:
        order = order[np.lexsort((tp_p[order], idr))]
    S = NS(**vars(S_self))
    S.X = Sp.X[order]
    w0p, s0p, wfp, sfp = a.w0[p_all][order], a.s2w0[p_all][order], a.wf[p_all][order], a.s2wf[p_all][order]
    fa = est("w0", w0p, s0p, S, ONES, start=fw.lv)
    fb = est("wf", wfp, sfp, S, ONES, start=ff.lv)
    return np.array([icc(fa), fb.tid2 / (fb.tid2 + fb.tp2 + med_s2wf)], dtype=float)


def null_fit(k):
    rng = np.random.default_rng(SK[k])
    y, gi = null_y(rng, fw, ff, ebw, ebf, ref)
    ysim = ystats(dp, y, gs=sorted(set(gi.tolist())))
    asim = stage_a(dp, ysim, gfix=gi)
    fa = est("w0", asim.w0, asim.s2w0, S_self, ONES, start=fw.lv)
    fb = est("wf", asim.wf, asim.s2wf, S_self, ONES, start=ff.lv)
    return np.array([np.sqrt(fa.tp2), np.sqrt(fb.tp2), resid_r1(dp, y, asim)], dtype=float)


# weights for the Rutledge generative scenario S10, pooled within-play regression, all valid plays
def rutledge_terms(dd, a_ref):
    idx = dd.aidx
    gam = GRID[a_ref.gi[dd.group]]
    sc = scale[dd.group][:, None]
    risky = A[idx, :, RISKY] == 1
    safe = A[idx, :, RISKY] == 0
    cv = np.nan_to_num(A[idx, :, SAFE], nan=0.0)
    ev_full = np.nan_to_num((A[idx, :, WIN] + LOSE_SIGN * A[idx, :, LOSE]) / 2.0, nan=0.0)
    o_raw = raw_out[idx]
    cr = np.where(safe, cv, 0.0) / sc
    ev = np.where(risky, ev_full, 0.0) / sc
    rp = np.where(risky, o_raw - ev_full, 0.0) / sc
    rated = ~np.isnan(A[idx, :, HAP])
    out = []
    for m in (cr, ev, rp):
        acc = np.zeros(m.shape)
        prev = m[:, 0].copy()
        for j in range(1, 30):
            prev = gam * prev + m[:, j]
            acc[:, j] = prev
        out.append(acc[rated])
    return out


CR_l, EV_l, RP_l = rutledge_terms(d, a)
RW = np.zeros((2, 3))
_nn = d.n.astype(int)
_gl = np.repeat(d.group, _nn)
_add = lambda v: np.add.reduceat(v, d.starts)
_demean = lambda v: v - np.repeat(_add(v) / d.n, _nn)
_dm_cols = [_demean(CR_l), _demean(EV_l), _demean(RP_l), _demean(d.t), _demean(d.c)]
_dm_y = _demean(d.y)
for g in (0, 1):
    Mg = _gl == g
    Xg = np.column_stack(_dm_cols[:5 if g == 1 else 4])[Mg]
    RW[g] = np.linalg.lstsq(Xg, _dm_y[Mg], rcond=None)[0][:3]
del _dm_cols, _dm_y
log("Rutledge weights CR, EV, RPE per SD by group", RW.tolist())
_pml = np.repeat(pm, _nn)
CR_p, EV_p, RP_p = CR_l[_pml], EV_l[_pml], RP_l[_pml]
del CR_l, EV_l, RP_l
GP = np.repeat(d.group[p_all], NN_P)
xb_w = S_self.X @ fw.beta
xb_f = S_self.X @ ff.beta
mean_wf_g = np.array([xb_f[d.group[p_all] == g].mean() for g in (0, 1)])
SHARE = {0: 0.0, 1: 0.05, 2: 0.10, 3: 0.25, 4: 0.50, 9: 0.0, 10: 0.0}


def rec_sim(scen, k):
    rng = np.random.default_rng(SREC[scen][k])
    nids = len(Sp.st)
    s = SHARE[scen]
    tid_w, tid_f = np.sqrt(fw.tid2), np.sqrt(ff.tid2)
    tp_w = np.sqrt(fw.tid2 * s / (1 - s))
    tp_f = np.sqrt(ff.tid2 * s / (1 - s))
    bw = np.repeat(rng.standard_normal(nids) * tid_w, Sp.rep)
    bf = np.repeat(rng.standard_normal(nids) * tid_f, Sp.rep)
    Pp = len(p_all)
    w0p = xb_w + bw + rng.standard_normal(Pp) * tp_w
    wfp = xb_f + bf + rng.standard_normal(Pp) * tp_f
    Fl, wtl, cl = long_gamma(dp, ref)
    sig = np.sqrt(a.sig2[p_all])
    if scen == 9:
        sig = sig * np.where(rng.random(Pp) < 0.5, 1.5, 1.0)
    if scen == 10:
        mp = np.repeat(wfp / mean_wf_g[d.group[p_all]], NN_P)
        feed = mp * (RW[GP, 0] * CR_p + RW[GP, 1] * EV_p + RW[GP, 2] * RP_p)
    else:
        feed = np.repeat(wfp, NN_P) * Fl
    mu = np.repeat(w0p, NN_P) + feed + wtl * dp.t + cl * dp.c
    y = np.clip(np.round(mu + rng.standard_normal(len(mu)) * np.repeat(sig, NN_P)), 0.0, 100.0)
    ysim = ystats(dp, y)
    asim = stage_a(dp, ysim)
    out = []
    for name, th, s2, st_lv in (("w0", asim.w0, asim.s2w0, fw_ml.lv), ("wf", asim.wf, asim.s2wf, ff_ml.lv)):
        full = fit_s(th, s2, S_self, ONES, start=st_lv)
        rest = fit_s(th, s2, S_self, ONES, start=st_lv, fix=(1,))
        lrt = max(2 * (rest.nll - full.nll), 0.0)
        chosen = est(name, th, s2, S_self, ONES) if FLAG[name] else full
        out += [1.0 - icc(chosen), float(lrt > 2.71), np.sqrt(chosen.tid2)]
    return np.array(out, dtype=float)


# budget projection, per the plan's scale-down rule. Timed outside any unit, stored once.
_t = time.time()
U("boot_0000", lambda: boot_draw(0))
_tb = time.time() - _t
_t = time.time()
U("rec_s00_0000", lambda: rec_sim(0, 0))
_tr = time.time() - _t
_t = time.time()
U("nullfit_0000", lambda: null_fit(0))
_tn = time.time() - _t
_t = time.time()
U("perm_0000", lambda: perm_null(0))
_tp = time.time() - _t
_full = (time.time() - T0) + B_PLAN * _tb + K_PLAN * (7 * _tr + _tn + _tp)
_half = (time.time() - T0) + B_PLAN / 2 * _tb + K_PLAN / 2 * (7 * _tr + _tn + _tp)
log(f"unit times boot {_tb:.2f}s rec {_tr:.2f}s null {_tn:.2f}s perm {_tp:.2f}s, "
    f"projection {_full:.0f}s full, {_half:.0f}s scaled, budget {BUDGET}")
scaled = bool(U("mc_decision", lambda: float(bool(BUDGET and _full > 0.9 * BUDGET)))[0] > 0.5)
if scaled and BUDGET and _half > 0.95 * BUDGET:
    raise SystemExit(f"STOP: projected {_half:.0f}s after the plan's scale-down exceeds the sandbox {BUDGET}s")
B = B_PLAN // 2 if scaled else B_PLAN
K = K_PLAN // 2 if scaled else K_PLAN
R["mc_scaled_down"] = int(scaled)
log("B", B, "K", K)

Pm = np.array([U(f"perm_{k:04d}", lambda k=k: perm_null(k)) for k in range(K)])
log("id-permutation null done")
Nf = np.array([U(f"nullfit_{k:04d}", lambda k=k: null_fit(k)) for k in range(K)])
log("parametric null done")
Bt = np.array([U(f"boot_{b:04d}", lambda b=b: boot_draw(b)) for b in range(B)])
log("bootstrap done")
Rc = {}
for scen_ in (0, 1, 2, 3, 4, 9, 10):
    Rc[scen_] = np.array([U(f"rec_s{scen_:02d}_{k:04d}", lambda s=scen_, k=k: rec_sim(s, k)) for k in range(K)])
    log("scenario", scen_, "median share w0, wf", np.median(Rc[scen_][:, 0]), np.median(Rc[scen_][:, 3]),
        "LRT rate w0, wf", Rc[scen_][:, 1].mean(), Rc[scen_][:, 4].mean())

# ------------------------------------------------------------------ Monte Carlo numbers
B_GAM, B_TW, B_ICW, B_BETA, B_TF, B_ICF, B_S0, B_SF, B_G1IW, B_G1TW, B_G1IF, B_G2IW, B_G2TW, B_G2IF, B_NC = range(15)


def ci(col, lo=2.5, hi=97.5):
    return pct(Bt[:, col], lo), pct(Bt[:, col], hi)


R["h1_icc_w0_ci_low"], R["h1_icc_w0_ci_high"] = ci(B_ICW)
R["falsification_stat"] = R["h1_icc_w0_ci_high"]
R["h2_tau_play_w0_ci_low"], R["h2_tau_play_w0_ci_high"] = ci(B_TW)
R["h3_icc_wf_ci_low"], R["h3_icc_wf_ci_high"] = ci(B_ICF)
share_b = 1.0 - Bt[:, B_ICF]
R["h4_play_share_wf_ci90_low"], R["h4_play_share_wf_ci90_high"] = pct(share_b, 5), pct(share_b, 95)
R["beta_logtp_w0_ci_low"], R["beta_logtp_w0_ci_high"] = ci(B_BETA)
R["g1_icc_w0_ci_low"], R["g1_icc_w0_ci_high"] = ci(B_G1IW)
R["g1_tau_play_w0_ci_low"], R["g1_tau_play_w0_ci_high"] = ci(B_G1TW)
R["g1_icc_wf_ci_low"], R["g1_icc_wf_ci_high"] = ci(B_G1IF)
R["g2_icc_w0_ci_low"], R["g2_icc_w0_ci_high"] = ci(B_G2IW)
R["g2_tau_play_w0_ci_low"], R["g2_tau_play_w0_ci_high"] = ci(B_G2TW)
R["g2_icc_wf_ci_low"], R["g2_icc_wf_ci_high"] = ci(B_G2IF)
anch = Bt[:, B_NC] - Bt[:, B_G2TW]
R["anchor_delta_tau_play_w0_ci_low"], R["anchor_delta_tau_play_w0_ci_high"] = pct(anch, 2.5), pct(anch, 97.5)

# H-family p values, BH over 4
p_h1 = (1 + int(np.sum(Bt[:, B_ICW] <= 0.50))) / (B + 1)
p_h2 = (1 + int(np.sum(Nf[:, 0] >= R["h2_tau_play_w0"]))) / (K + 1)
p_h3 = (1 + int(np.sum(Pm[:, 1] >= icc_obs_wf_real))) / (K + 1)
p_h4 = (1 + int(np.sum(share_b >= 0.10))) / (B + 1)
log("raw p H1-H4", p_h1, p_h2, p_h3, p_h4)
adj = bh([p_h1, p_h2, p_h3, p_h4])
R["h1_p_adj"], R["h2_p_adj"], R["h3_p_adj"], R["h4_p_equiv_adj"] = [float(v) for v in adj]

# heterogeneity, BH over 3
het = []
for diff, c1, c2 in ((R["het_icc_w0_diff"], B_G1IW, B_G2IW), (R["het_tau_play_w0_diff"], B_G1TW, B_G2TW),
                     (R["het_icc_wf_diff"], B_G1IF, B_G2IF)):
    se2 = np.var(Bt[:, c1], ddof=1) + np.var(Bt[:, c2], ddof=1)
    het.append(float(2 * sps.norm.sf(abs(diff) / np.sqrt(se2))))
adjb = bh(het)
R["het_icc_w0_p_adj"], R["het_tau_play_w0_p_adj"], R["het_icc_wf_p_adj"] = [float(v) for v in adjb]

# nulls
R["h2_null_p95_w0"] = pct(Nf[:, 0], 95)
R["null_tau_play_w0_median"] = float(np.median(Nf[:, 0]))
R["null_tau_play_wf_p95"] = pct(Nf[:, 1], 95)
R["ppc_r1_null"] = float(np.median(Nf[:, 2]))
R["null_perm_icc_w0_p95"] = pct(Pm[:, 0], 95)
R["null_perm_icc_obs_wf_p95"] = pct(Pm[:, 1], 95)

# recovery: columns are share_w0, lrt_w0, tauid_w0, share_wf, lrt_wf, tauid_wf
R["recovery_power_share25_w0"] = float(Rc[3][:, 1].mean())
R["recovery_power_share25_wf"] = float(Rc[3][:, 4].mean())
R["ident_mae_share_s0_w0"] = float(np.mean(np.abs(Rc[0][:, 0])))
R["ident_mae_share_s0_wf"] = float(np.mean(np.abs(Rc[0][:, 3])))
R["trial1_bias_tau_id_w0"] = float((np.median(Rc[0][:, 2]) - np.sqrt(fw.tid2)) / np.sqrt(fw.tid2))
R["misspec_share_w0"] = float(np.median(Rc[10][:, 0]))
R["misspec_share_wf"] = float(np.median(Rc[10][:, 3]))
R["hetero_share_wf"] = float(np.median(Rc[9][:, 3]))
for nm, col_ in (("h2_mde_play_share_w0", 1), ("h4_mde_play_share_wf", 4)):
    hits = [SHARE[sc_] for sc_ in (1, 2, 3, 4) if Rc[sc_][:, col_].mean() >= 0.80]
    if hits:
        R[nm] = float(min(hits))
    else:
        log(nm, "no grid share reached 0.80, left out as not derived")

# identifiability
R["ident_corr_tau_gamma_w0"] = corr(Bt[:, B_TW], Bt[:, B_GAM])
R["ident_corr_tau_gamma_wf"] = corr(Bt[:, B_TF], Bt[:, B_GAM])
R["ident_corr_tau_s2_wf"] = corr(Bt[:, B_TF], Bt[:, B_SF])
c_s2_w0 = corr(Bt[:, B_TW], Bt[:, B_S0])
log("corr tau_play(w0), median s2_w0", c_s2_w0)


def absok(v, lim=0.70):
    return (not np.isfinite(v)) or abs(v) <= lim


R["ident_pass_w0"] = int(R["ident_mae_share_s0_w0"] <= 0.10 and absok(R["ident_corr_tau_gamma_w0"])
                         and absok(c_s2_w0) and float(np.median(Rc[9][:, 0])) <= 0.10
                         and R["misspec_share_w0"] <= 0.10)
R["ident_pass_wf"] = int(R["ident_mae_share_s0_wf"] <= 0.10 and absok(R["ident_corr_tau_gamma_wf"])
                         and absok(R["ident_corr_tau_s2_wf"]) and R["hetero_share_wf"] <= 0.10
                         and R["misspec_share_wf"] <= 0.10)

# LOPO bootstrap of the id-level mean difference, stratified by version group, seed 20261104
rng_l = np.random.default_rng(np.random.SeedSequence(20261104).spawn(B_PLAN + 1)[B_PLAN])
g_last = d.group[p_last]
idx_l = [np.flatnonzero(g_last == g) for g in (0, 1)]
boot_l = np.zeros(B)
for b in range(B):
    vals = [drmse[w_[rng_l.integers(len(w_), size=len(w_))]] for w_ in idx_l]
    boot_l[b] = np.mean(np.concatenate(vals))
R["lopo_drmse_ci_low"], R["lopo_drmse_ci_high"] = pct(boot_l, 2.5), pct(boot_l, 97.5)

# ------------------------------------------------------------------ output
final = {}
for k, v in R.items():
    if k not in NUMBER_NAMES:
        raise SystemExit(f"internal: name outside the list: {k}")
    v = float(v)
    if np.isfinite(v):
        final[k] = v
    else:
        log("not finite, left out:", k)
missing = sorted(set(NUMBER_NAMES) - set(final))
log("not derived:", missing)
log(json.dumps(final, indent=0, sort_keys=True))
factoryplot.results(final)
log("done")
