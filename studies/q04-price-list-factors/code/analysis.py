#!/usr/bin/env python3
"""
Task: labQ-q04, card Q04, stage 5 analysis script. Exploratory; nothing here is confirmatory.
Date: 2026-10-26. Role: analyst (statistician), run r20261026152847-d477c1.
Fix round 1 (run r20261026163050-8f32cc): attempt 1 was killed by the sandbox at 1800 s wall. The
  script now bounds the timing run, projects wall time from it, and stops before any real fit
  (BudgetStop, /out/budget_stop.json) when the planned run cannot finish in the sandbox budget.
  No planned computation was removed or shortened.
Budget change (run r20261027104309-d44f2c, owner instruction): the wall budget is read from env
  FACTORY_SANDBOX_S (no default) instead of FACTORY_WALL_S. Nothing else changed.
Checkpoints (run r20261030152426-efd6be, owner instruction D-024): every fit task (held-out fold fit,
  full-pilot fit, model L bootstrap replicate, profile point, recovery set) and every block of 50
  calibration bootstrap replicates is one unit through factoryplot.unit, so a restarted run continues
  where it stopped. Unit names carry everything that changes the value. The null sets, the model L
  bootstrap resamples and the refit-check resamples are now drawn per index from
  SeedSequence(plan seed).spawn(...), so a resumed run gives the same numbers. Before the long work the
  script checks the column mapping, the outcome coding, the unit counts and the result names
  (/out/result_names_dryrun.json). Estimands, decision rules, draw counts and plan seeds are unchanged.
Plan: analysis/plan.md (stage 3 revision 1, run r20261026151939-5d832a, critic ACCEPT r20261026152640-fe57b1).
Inputs:  /data/econographics/econographics.tab (exploration part, read-only)
         /job/vocabulary.csv
Outputs: /out/results.json (factoryplot.results), /out figures (factoryplot.figure),
         /out/numbers_backup.json, /out/result_names_dryrun.json; finished units in /ckpt
         (factoryplot.unit). Nothing is written anywhere else.
Random seeds (all from the plan, fixed here once, used through explicit Generators):
  4401 person bootstrap (B = 2000), 4402 model L refit bootstrap (child b of the SeedSequence per
  replicate), 4403 refit check (child b per replicate, child Bf for the width resampling),
  4404 null model simulation (child j per null set), 4405 / 4407 recovery arms l08 / l04
  ([seed, index] per set), 4406 permutations,
  4408 / 4409 recovery L-noP / L-noWTP, 7101-7103 starts, 7104 retry,
  20261026 + r fold assignment of repeat r. 4400: timing run only (not in the plan).
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import json
import re
import time
import hashlib
import warnings
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED

import numpy as np
import pandas as pd
from scipy import optimize, special, stats
import statsmodels.api as sm
from statsmodels.miscmodels.ordinal_model import OrderedModel
from statsmodels.stats.multitest import multipletests

import factoryplot

# ---------------------------------------------------------------- constants
TABLE_PATH = "/data/econographics/econographics.tab"
VOCAB_PATH = "/job/vocabulary.csv"
OUT_DIR = "/out"

PILOT_N = 200
PILOT_SALT = "labQ-q04-pilot"
DELTA = 0.05
K_FOLDS = 5
N_REPEATS = 5
B_BOOT = 2000
BB_LBOOT = 200
BF_REFIT = 100
N_NULL = 50
N_RECOV = 100
N_PERM = 10000

SEED_BOOT = 4401
SEED_LBOOT = 4402
SEED_REFIT = 4403
SEED_NULL = 4404
SEED_RECOV_L08 = 4405
SEED_PERM = 4406
SEED_RECOV_L04 = 4407
SEED_RECOV_NOP = 4408
SEED_RECOV_NOWTP = 4409
SEED_STARTS = (7101, 7102, 7103)
SEED_RETRY = 7104
SEED_FOLDS = 20261026
SEED_TIMING = 4400

COLLAPSE_MIN = 5
COLLAPSE_MIN_ROBUST = 10
PEN_B = 0.5
PEN_L = 2.0
NQ_GEN = {1: 21, 2: 15, 3: 11}
NQ_SPEC = 15
CPU_H_LIMIT = 700.0
PROFILE_GRID = np.round(np.arange(-0.95, 0.951, 0.1), 2)      # 20 points
PROFILE_GRID_CUT = np.round(np.arange(-0.9, 0.901, 0.2), 2)   # 10 points, timing cut (a)
PROFILE_CUT = 2.706
CHUNK_ELEMS = 1_000_000
STORE_LIMIT = 3_000_000
SENTINEL_CUT = -999.0   # key number not computed because a timing cut dropped it (flag reported)
SENTINEL_INF = 999.0    # stands for +infinity (flag reported)
CAL_BLOCK = 50          # calibration bootstrap replicates per checkpoint unit (B_BOOT / CAL_BLOCK units per model)
NAME_RE = re.compile(r"[A-Za-z0-9_.]+")
# Sandbox wall budget (fix round 1): the runner killed attempt 1 at 1800 s. Not a plan quantity; it only
# decides when the script stops before any real fit (the m4 end state), never what is computed.
# Owner instruction (run r20261027104309-d44f2c): the budget is read only from FACTORY_SANDBOX_S, set by the factory.
if "FACTORY_SANDBOX_S" not in os.environ:
    raise RuntimeError("Environment variable FACTORY_SANDBOX_S (sandbox wall budget in seconds) is not set")
SANDBOX_WALL_S = float(os.environ["FACTORY_SANDBOX_S"])
WALL_MARGIN_S = 120.0
TIMING_WALL_S = 300.0   # the timing run must finish within this, or the script stops

FAMILIES = ["U", "P", "V", "D", "M", "T", "X"]
SPEC_KIND = {"U": "free", "P": "free", "V": "free", "D": "free", "M": "free", "T": "testlet", "X": "testlet"}

# column, family, orientation group, coding kind, J rows (plan 3.1)
SCREENS = [
    ("ambAversion1FirstRHSRow", "U", "plus", "std", 20),
    ("ambAversion2FirstRHSRow", "U", "plus", "std", 18),
    ("riskAversionMPL1FirstRHSRow", "U", "plus", "std", 20),
    ("riskAversionMPL2FirstRHSRow", "U", "plus", "std", 18),
    ("compoundUrnsMPL1FirstRHSRow", "U", "plus", "std", 20),
    ("compoundUrnsMPL2FirstRHSRow", "U", "plus", "std", 18),
    ("probWeightMPL1FirstRHSRow", "P", "minus", "std", 17),
    ("probWeightMPL2FirstRHSRow", "P", "minus", "std", 17),
    ("probWeightMPL3FirstRHSRow", "P", "minus", "std", 17),
    ("probWeightMPL4FirstRHSRow", "P", "minus", "std", 17),
    ("WTA1FirstRHSRow", "V", "plus", "std", 20),
    ("WTA2FirstRHSRow", "V", "plus", "std", 18),
    ("WTP1FirstRHSRow", "V", "minus", "std", 20),
    ("WTP2FirstRHSRow", "V", "minus", "std", 18),
    ("distPreferenceMPL1FirstRHSRow", "D", "none", "D", 13),
    ("distPreferenceMPL2FirstRHSRow", "D", "none", "D", 13),
    ("distPreferenceMPL3FirstRHSRow", "D", "none", "D", 13),
    ("distPreferenceMPL4FirstRHSRow", "D", "none", "D", 13),
    ("riskAversionMPL3FirstRHSRow", "M", "plus", "std", 19),
    ("riskAversionMPL4FirstRHSRow", "M", "plus", "std", 16),
    ("lossAversionMPL3FirstRHSRow", "M", "plus", "std", 18),
    ("lossAversionMPL4FirstRHSRow", "M", "plus", "std", 16),
    ("timeDiscountMPL1FirstRHSRow", "T", "none", "T", 14),
    ("timeDiscountMPL2FirstRHSRow", "T", "none", "T", 17),
    ("lossAversionMPL1FirstRHSRow", "X", "plus", "std", 20),
    ("lossAversionMPL2FirstRHSRow", "X", "plus", "std", 20),
]
COV_COLS = ["caseid", "weight", "birthyr", "gender", "educ", "faminc", "IQ", "CRT", "pew_churatd_pdl"]


def log(*a):
    print(*a, flush=True)


def gh_nodes(n):
    x, w = np.polynomial.hermite_e.hermegauss(n)
    return x, w / w.sum()


# ---------------------------------------------------------------- model structures (plan 7)
def build_spec(model, meta):
    """Loading codes per screen and dimension: 0 zero, 1 free, 2 positive, 3 negative,
    4 one shared positive loading per dimension. Groups: one specific factor per family."""
    fam = np.asarray(meta["fam"])
    orient = np.asarray(meta["orient"])
    names = list(meta["names"])
    S = len(fam)
    svd = model.endswith("_svd")
    base = model[:-4] if svd else model
    plus = orient == "plus"
    minus = orient == "minus"
    is_wtp = np.array([n.startswith("WTP") for n in names])
    is_wta = np.array([n.startswith("WTA") for n in names])
    is_p = np.array([n.startswith("probWeight") for n in names])
    groups = []
    for f in FAMILIES:
        g = np.where(fam == f)[0]
        if len(g) == 0:
            continue
        kind = SPEC_KIND[f]
        if svd and f in ("V", "D"):
            kind = "none"
        if base == "LnoP" and f == "V":
            ga, gp = g[is_wta[g]], g[is_wtp[g]]
            if len(ga):
                groups.append((ga.tolist(), "testlet"))
            if len(gp):
                groups.append((gp.tolist(), "none"))
            continue
        if base == "LnoWTP" and f == "P":
            kind = "none"
        groups.append((g.tolist(), kind))
    e_codes = np.where(plus, 2, np.where(minus, 3, 1))
    corr = False
    if base == "k0":
        codes = np.zeros((S, 0), int)
    elif base in ("k1", "k2", "k3"):
        codes = np.ones((S, int(base[1])), int)
    elif base == "RP":
        codes = np.full((S, 1), 4)
    elif base == "R":
        codes = np.full((S, 1), 2)
    elif base == "E":
        codes = e_codes[:, None]
    elif base == "ER":
        codes = np.column_stack([e_codes, np.full(S, 2)])
    elif base == "EpR":
        codes = np.column_stack([np.where(plus, 2, np.where(minus, 0, 1)), np.full(S, 2)])
    elif base == "L":
        codes = np.column_stack([np.where(plus, 2, 0), np.where(minus, 2, 0)])
        corr = True
    elif base == "LnoP":
        # carried minor m1: the two WTP F- loadings are constrained equal (code 4)
        codes = np.column_stack([np.where(plus, 2, 0), np.where(is_wtp, 4, 0)])
        corr = True
    elif base == "LnoWTP":
        codes = np.column_stack([np.where(plus, 2, 0), np.where(is_p, 2, 0)])
        corr = True
    else:
        raise ValueError("unknown model " + model)
    return dict(D=codes.shape[1], codes=np.asarray(codes, int), corr=corr, groups=groups, rho_fixed=None)


class Engine:
    """Cumulative-logit graded response bifactor model, marginal likelihood by Gauss-Hermite
    quadrature with bifactor dimension reduction (plan 7)."""

    def __init__(self, spec, Y, X, w, K, pen_b=PEN_B, pen_l=PEN_L):
        self.Y = np.asarray(Y, dtype=np.int64)
        self.N, self.S = self.Y.shape
        self.X = np.asarray(X, float).reshape(self.N, -1)
        self.q = self.X.shape[1]
        self.w = np.ones(self.N) if w is None else np.asarray(w, float)
        self.K = np.asarray(K, int)
        self.Kmax = int(self.K.max())
        self.pen_b, self.pen_l = pen_b, pen_l
        D = int(spec["D"])
        self.D = D
        self.codes = np.asarray(spec["codes"], int).reshape(self.S, D)
        self.corr = bool(spec.get("corr", False))
        self.rho_fixed = spec.get("rho_fixed", None)
        self.groups = [(np.asarray(g, int), kind) for g, kind in spec["groups"]]
        self.group_of = np.full(self.S, -1)
        for gi, (g, _) in enumerate(self.groups):
            self.group_of[g] = gi
        if np.any(self.group_of < 0):
            raise ValueError("every screen needs a group")
        lb, ub = [], []

        def new(lo, hi):
            lb.append(-np.inf if lo is None else lo)
            ub.append(np.inf if hi is None else hi)
            return len(lb) - 1

        self.tau_idx, self.screen_params = [], []
        self.b_idx = np.full((self.S, self.q), -1)
        self.l_idx = np.full((self.S, D), -1)
        self.a_idx = np.full(self.S, -1)
        for s in range(self.S):
            k = int(self.K[s])
            ti = []
            if k >= 2:
                ti = [new(-25.0, 25.0)] + [new(-12.0, 5.0) for _ in range(k - 2)]
            self.tau_idx.append(np.array(ti, int))
            sp = list(ti)
            for j in range(self.q):
                self.b_idx[s, j] = new(None, None)
                sp.append(self.b_idx[s, j])
            for d in range(D):
                c = self.codes[s, d]
                if c == 1:
                    self.l_idx[s, d] = new(None, None)
                elif c in (2, 3):
                    self.l_idx[s, d] = new(-12.0, 3.0)
                if self.l_idx[s, d] >= 0:
                    sp.append(self.l_idx[s, d])
            if self.groups[self.group_of[s]][1] == "free":
                self.a_idx[s] = new(None, None)
                sp.append(self.a_idx[s])
            self.screen_params.append(sp)
        self.c_idx = np.full(D, -1)
        for d in range(D):
            if np.any(self.codes[:, d] == 4):
                self.c_idx[d] = new(-12.0, 3.0)
        self.t_idx = np.full(len(self.groups), -1)
        for gi, (g, kind) in enumerate(self.groups):
            if kind == "testlet":
                self.t_idx[gi] = new(-12.0, 3.0)
        self.z_idx = -1
        if self.corr and self.rho_fixed is None:
            self.z_idx = new(-4.0, 4.0)
        self.npar = len(lb)
        self.lb, self.ub = np.array(lb), np.array(ub)
        # quadrature
        if D == 0:
            self.nq = 1
            self.tgrid = np.zeros((1, 0))
            self.logW = np.zeros(1)
            self.full_shape = (self.N, 1)
            xq = np.zeros(1)
        else:
            self.nq = NQ_GEN[D]
            xq, wq = gh_nodes(self.nq)
            mesh = np.meshgrid(*([xq] * D), indexing="ij")
            wmesh = np.meshgrid(*([wq] * D), indexing="ij")
            self.tgrid = np.stack([m.ravel() for m in mesh], axis=1)
            self.logW = np.sum([np.log(m.ravel()) for m in wmesh], axis=0)
            self.full_shape = (self.N,) + (self.nq,) * D
        self.T = self.tgrid.shape[0]
        es, ev = gh_nodes(NQ_SPEC)
        self.ginfo = []
        for gi, (g, kind) in enumerate(self.groups):
            eff = set()
            for d in range(D):
                if np.any(self.codes[g, d] != 0):
                    if self.corr and d == 1:
                        eff |= {0, 1}
                    else:
                        eff.add(d)
            eff = sorted(eff)
            if kind == "none":
                e, logv = np.zeros(1), np.zeros(1)
            else:
                e, logv = es, np.log(ev)
            if D == 0 or not eff:
                tred = np.zeros((1, D))
            else:
                m = np.meshgrid(*([xq] * len(eff)), indexing="ij")
                tred = np.zeros((xq.size ** len(eff), D))
                for j, d in enumerate(eff):
                    tred[:, d] = m[j].ravel()
            shape = tuple(self.nq if d in eff else 1 for d in range(D)) if D else (1,)
            red_axes = tuple(1 + d for d in range(D) if d not in eff)
            Yg = self.Y[:, g]
            miss = Yg < 0
            self.ginfo.append(dict(g=g, kind=kind, eff=eff, tred=tred, shape=shape, red_axes=red_axes,
                                   e=e, logv=logv, miss=miss, yl=np.where(miss, 0, Yg)))
        self.n_obs = int((self.Y >= 0).sum())

    # ---- parameters
    def _clip(self, x):
        return np.clip(x, self.lb, self.ub)

    def start(self, seed):
        rng = np.random.default_rng(seed)
        x = np.zeros(self.npar)
        for s in range(self.S):
            ti = self.tau_idx[s]
            if len(ti) == 0:
                continue
            y = self.Y[:, s]
            ok = y >= 0
            cnt = np.bincount(y[ok], weights=self.w[ok], minlength=self.K[s]).astype(float) + 0.5
            cum = np.cumsum(cnt)[:-1] / cnt.sum()
            t = special.logit(np.clip(cum, 1e-4, 1 - 1e-4))
            x[ti[0]] = t[0]
            if len(ti) > 1:
                x[ti[1:]] = np.log(np.maximum(np.diff(t), 1e-3))

        def jit():
            return max(0.5 + rng.normal(0.0, 0.1), 0.05)

        for s in range(self.S):
            for d in range(self.D):
                c = self.codes[s, d]
                if c == 1:
                    x[self.l_idx[s, d]] = jit()
                elif c in (2, 3):
                    x[self.l_idx[s, d]] = np.log(jit())
        for d in range(self.D):
            if self.c_idx[d] >= 0:
                x[self.c_idx[d]] = np.log(jit())
        for gi, (g, kind) in enumerate(self.groups):
            if kind == "free":
                for s in g:
                    x[self.a_idx[s]] = jit()
            elif kind == "testlet":
                x[self.t_idx[gi]] = np.log(jit())
        return self._clip(x)

    def from_struct(self, st, seed):
        x = self.start(seed)
        for s in range(min(self.S, len(st["thr"]))):
            ti = self.tau_idx[s]
            t = np.asarray(st["thr"][s], float)
            if len(ti) and len(t) == len(ti) and np.all(np.isfinite(t)):
                x[ti[0]] = t[0]
                if len(ti) > 1:
                    x[ti[1:]] = np.log(np.maximum(np.diff(t), 1e-5))
        B = np.asarray(st["B"])
        if self.q and B.shape == (self.S, self.q):
            x[self.b_idx] = B
        Lam = np.asarray(st["Lam"])
        if Lam.shape == (self.S, self.D):
            for s in range(self.S):
                for d in range(self.D):
                    c, v = self.codes[s, d], Lam[s, d]
                    if c == 1:
                        x[self.l_idx[s, d]] = v
                    elif c == 2:
                        x[self.l_idx[s, d]] = np.log(max(v, 1e-5))
                    elif c == 3:
                        x[self.l_idx[s, d]] = np.log(max(-v, 1e-5))
            for d in range(self.D):
                if self.c_idx[d] >= 0:
                    x[self.c_idx[d]] = np.log(max(float(np.mean(Lam[self.codes[:, d] == 4, d])), 1e-5))
        a = np.asarray(st["a"])
        if len(a) == self.S:
            for gi, (g, kind) in enumerate(self.groups):
                if kind == "free":
                    x[self.a_idx[g]] = a[g]
                elif kind == "testlet":
                    x[self.t_idx[gi]] = np.log(max(float(np.mean(a[g])), 1e-5))
        if self.z_idx >= 0:
            x[self.z_idx] = np.arctanh(np.clip(st["rho"], -0.95, 0.95))
        return self._clip(x)

    def struct(self, x):
        thr = []
        for s in range(self.S):
            ti = self.tau_idx[s]
            if len(ti) == 0:
                thr.append(np.zeros(0))
            elif len(ti) == 1:
                thr.append(np.array([x[ti[0]]]))
            else:
                thr.append(x[ti[0]] + np.concatenate(([0.0], np.cumsum(np.exp(x[ti[1:]])))))
        B = x[self.b_idx] if self.q else np.zeros((self.S, 0))
        Lam = np.zeros((self.S, self.D))
        for s in range(self.S):
            for d in range(self.D):
                c = self.codes[s, d]
                if c == 1:
                    Lam[s, d] = x[self.l_idx[s, d]]
                elif c == 2:
                    Lam[s, d] = np.exp(x[self.l_idx[s, d]])
                elif c == 3:
                    Lam[s, d] = -np.exp(x[self.l_idx[s, d]])
                elif c == 4:
                    Lam[s, d] = np.exp(x[self.c_idx[d]])
        a = np.zeros(self.S)
        sig = np.zeros(len(self.groups))
        for gi, (g, kind) in enumerate(self.groups):
            if kind == "free":
                a[g] = x[self.a_idx[g]]
            elif kind == "testlet":
                sig[gi] = np.exp(x[self.t_idx[gi]])
                a[g] = sig[gi]
        rho = 0.0
        if self.corr:
            rho = float(self.rho_fixed) if self.rho_fixed is not None else float(np.tanh(x[self.z_idx]))
        return dict(thr=thr, B=np.array(B, float), Lam=Lam, a=a, sig=sig, rho=rho)

    def free_for_screens(self, screens):
        sset = set(int(s) for s in screens)
        idx = []
        for s in sset:
            idx += [int(i) for i in self.screen_params[s]]
        for gi, (g, kind) in enumerate(self.groups):
            if kind == "testlet" and set(g.tolist()) <= sset:
                idx.append(int(self.t_idx[gi]))
        return np.array(sorted(set(idx)), int)

    # ---- likelihood pieces
    def _A(self, rho):
        A = np.eye(self.D)
        if self.corr:
            A[1, 0] = rho
            A[1, 1] = np.sqrt(max(1.0 - rho * rho, 1e-12))
        return A

    def _thr_ext(self, thr):
        te = np.full((self.S, self.Kmax + 1), np.inf)
        te[:, 0] = -np.inf
        for s in range(self.S):
            if len(thr[s]):
                te[s, 1:self.K[s]] = thr[s]
        return te

    def _tc(self, info):
        per = self.N * len(info["g"]) * len(info["e"])
        return max(1, int(CHUNK_ELEMS // max(per, 1)))

    def _prep(self, gi, te, XB, st, A, extra_miss=None):
        info = self.ginfo[gi]
        g = info["g"]
        miss = info["miss"] if extra_miss is None else (info["miss"] | extra_miss[None, :])
        yl = info["yl"]
        lo = np.where(miss, -np.inf, te[g[None, :], yl])
        hi = np.where(miss, np.inf, te[g[None, :], yl + 1])
        with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
            gap = hi - lo
            logfac = np.where(miss, 0.0, np.log(-np.expm1(-gap)))
            kap = np.where(miss, 0.0, 1.0 / np.expm1(gap))
        if self.D:
            Fred = info["tred"] @ A.T
            gs = Fred @ st["Lam"][g].T
        else:
            Fred = np.zeros((1, 0))
            gs = np.zeros((1, len(g)))
        ae = st["a"][g][:, None] * info["e"][None, :]
        return dict(lo=lo, hi=hi, logfac=logfac, kap=kap, Fred=Fred, gs=gs, ae=ae, xb=XB[:, g])

    def _chunk(self, info, pr, u0, u1, need_grad):
        # P = sigma(hi - eta) * sigma(eta - lo) * (1 - exp(-(hi - lo))): no cancellation
        eta = pr["xb"][:, :, None, None] + pr["gs"][u0:u1].T[None, :, :, None] + pr["ae"][None, :, None, :]
        s_h = special.expit(pr["hi"][:, :, None, None] - eta)
        s_l = special.expit(eta - pr["lo"][:, :, None, None])
        logP = np.log(np.maximum(s_h, 1e-300)) + np.log(np.maximum(s_l, 1e-300)) + pr["logfac"][:, :, None, None]
        lp = logP.sum(axis=1) + info["logv"][None, None, :]
        m = lp.max(axis=2)
        ex = np.exp(lp - m[:, :, None])
        se = ex.sum(axis=2)
        logLG = m + np.log(se)
        if not need_grad:
            return logLG, None
        qq = ex / se[:, :, None]
        r = s_h - s_l
        R1 = np.einsum("nste,nte->nst", r, qq)
        Re = np.einsum("nste,nte->nst", r, qq * info["e"][None, None, :]) if info["kind"] != "none" else None
        Hh = np.einsum("nste,nte->nst", 1.0 - s_h, qq)
        Hl = np.einsum("nste,nte->nst", 1.0 - s_l, qq)
        return logLG, (R1, Re, Hh, Hl)

    def _accum(self, acc, info, parts, om, Fred, dF1, u0, u1):
        g = info["g"]
        R1, Re, Hh, Hl = parts
        omc = om[:, u0:u1]
        acc["dxb"][:, g] += np.einsum("nst,nt->ns", R1, omc)
        if self.D:
            dg = np.einsum("nst,nt->st", R1, omc)
            acc["dlam"][g] += dg @ Fred[u0:u1]
            if dF1 is not None:
                acc["dgf1"][g] += dg @ dF1[u0:u1]
        if Re is not None:
            acc["da"][g] += np.einsum("nst,nt->s", Re, omc)
        acc["hh"][:, g] += np.einsum("nst,nt->ns", Hh, omc)
        acc["hl"][:, g] += np.einsum("nst,nt->ns", Hl, omc)

    def _fwd(self, gi, te, XB, st, A, extra_miss=None):
        info = self.ginfo[gi]
        pr = self._prep(gi, te, XB, st, A, extra_miss)
        Tr = info["tred"].shape[0]
        tc = self._tc(info)
        out = np.empty((self.N, Tr))
        for u0 in range(0, Tr, tc):
            u1 = min(Tr, u0 + tc)
            out[:, u0:u1] = self._chunk(info, pr, u0, u1, False)[0]
        return out

    def _core(self, st, need_grad):
        N, D, S = self.N, self.D, self.S
        te = self._thr_ext(st["thr"])
        XB = self.X @ st["B"].T if self.q else np.zeros((N, S))
        A = self._A(st["rho"])
        store = need_grad and (N * S * self.T <= STORE_LIMIT)
        logLt = np.zeros(self.full_shape)
        preps, stored = [], []
        for gi, info in enumerate(self.ginfo):
            pr = self._prep(gi, te, XB, st, A)
            Tr = info["tred"].shape[0]
            tc = self._tc(info)
            logLG = np.empty((N, Tr))
            full = None
            if store:
                SG = len(info["g"])
                full = [np.empty((N, SG, Tr)), np.empty((N, SG, Tr)) if info["kind"] != "none" else None,
                        np.empty((N, SG, Tr)), np.empty((N, SG, Tr))]
            for u0 in range(0, Tr, tc):
                u1 = min(Tr, u0 + tc)
                l, parts = self._chunk(info, pr, u0, u1, store)
                logLG[:, u0:u1] = l
                if store:
                    for j in range(4):
                        if full[j] is not None:
                            full[j][:, :, u0:u1] = parts[j]
            preps.append(pr)
            stored.append(full)
            logLt += logLG.reshape((N,) + info["shape"])
        z = logLt.reshape(N, self.T) + self.logW[None, :]
        mz = z.max(axis=1)
        logL = mz + np.log(np.exp(z - mz[:, None]).sum(axis=1))
        ll = float(np.dot(self.w, logL))
        if not need_grad:
            return ll, logL, z
        pi = np.exp(z - logL[:, None])
        pif = pi.reshape(self.full_shape)
        acc = dict(dxb=np.zeros((N, S)), dlam=np.zeros((S, D)), dgf1=np.zeros(S), da=np.zeros(S),
                   hh=np.zeros((N, S)), hl=np.zeros((N, S)))
        rho = st["rho"]
        for gi, info in enumerate(self.ginfo):
            pr = preps[gi]
            g = info["g"]
            pir = pif.sum(axis=info["red_axes"]).reshape(N, -1) if info["red_axes"] else pi
            om = self.w[:, None] * pir
            dF1 = None
            if self.corr:
                dF1 = info["tred"][:, 0] - rho / np.sqrt(max(1.0 - rho * rho, 1e-12)) * info["tred"][:, 1]
            if store:
                self._accum(acc, info, stored[gi], om, pr["Fred"], dF1, 0, om.shape[1])
            else:
                tc = self._tc(info)
                for u0 in range(0, om.shape[1], tc):
                    u1 = min(om.shape[1], u0 + tc)
                    _, parts = self._chunk(info, pr, u0, u1, True)
                    self._accum(acc, info, parts, om, pr["Fred"], dF1, u0, u1)
            acc["hh"][:, g] += self.w[:, None] * pr["kap"]
            acc["hl"][:, g] += self.w[:, None] * pr["kap"]
        dte = np.zeros((S, self.Kmax + 1))
        for gi, info in enumerate(self.ginfo):
            g, yl, miss = info["g"], info["yl"], info["miss"]
            gg = np.broadcast_to(g[None, :], yl.shape)
            np.add.at(dte, (gg, yl + 1), np.where(miss, 0.0, acc["hh"][:, g]))
            np.add.at(dte, (gg, yl), np.where(miss, 0.0, -acc["hl"][:, g]))
        dthr = [dte[s, 1:self.K[s]] for s in range(S)]
        dB = acc["dxb"].T @ self.X if self.q else np.zeros((S, 0))
        drho = float(np.sum(st["Lam"][:, 1] * acc["dgf1"])) if self.corr else 0.0
        return ll, dict(dthr=dthr, dB=dB, dLam=acc["dlam"], da=acc["da"], drho=drho)

    def objective(self, x):
        st = self.struct(x)
        ll, gs = self._core(st, True)
        g = np.zeros(self.npar)
        for s in range(self.S):
            ti = self.tau_idx[s]
            if len(ti) == 0:
                continue
            dt = gs["dthr"][s]
            g[ti[0]] += dt.sum()
            if len(ti) > 1:
                rc = np.cumsum(dt[::-1])[::-1]
                g[ti[1:]] += np.exp(x[ti[1:]]) * rc[1:]
        if self.q:
            g[self.b_idx] += gs["dB"]
        Lam, dL = st["Lam"], gs["dLam"]
        for s in range(self.S):
            for d in range(self.D):
                c = self.codes[s, d]
                if c == 1:
                    g[self.l_idx[s, d]] += dL[s, d]
                elif c in (2, 3):
                    g[self.l_idx[s, d]] += dL[s, d] * Lam[s, d]
                elif c == 4:
                    g[self.c_idx[d]] += dL[s, d] * Lam[s, d]
        for gi, (gr, kind) in enumerate(self.groups):
            if kind == "free":
                g[self.a_idx[gr]] += gs["da"][gr]
            elif kind == "testlet":
                g[self.t_idx[gi]] += gs["da"][gr].sum() * st["sig"][gi]
        if self.z_idx >= 0:
            g[self.z_idx] += gs["drho"] * (1.0 - st["rho"] ** 2)
        f = -ll
        g = -g
        pen = 0.0
        if self.pen_b is not None and self.q:
            v = 1.0 / self.pen_b ** 2
            pen += 0.5 * v * float(np.sum(st["B"] ** 2))
            g[self.b_idx] += v * st["B"]
        if self.pen_l is not None:
            v = 1.0 / self.pen_l ** 2
            for s in range(self.S):
                for d in range(self.D):
                    c = self.codes[s, d]
                    if c == 1:
                        pen += 0.5 * v * Lam[s, d] ** 2
                        g[self.l_idx[s, d]] += v * Lam[s, d]
                    elif c in (2, 3):
                        pen += 0.5 * v * Lam[s, d] ** 2
                        g[self.l_idx[s, d]] += v * Lam[s, d] ** 2
            for d in range(self.D):
                if self.c_idx[d] >= 0:
                    lc = np.exp(x[self.c_idx[d]])
                    pen += 0.5 * v * lc ** 2
                    g[self.c_idx[d]] += v * lc ** 2
            for gi, (gr, kind) in enumerate(self.groups):
                if kind == "free":
                    pen += 0.5 * v * float(np.sum(st["a"][gr] ** 2))
                    g[self.a_idx[gr]] += v * st["a"][gr]
                elif kind == "testlet":
                    sg = st["sig"][gi]
                    pen += 0.5 * v * sg ** 2
                    g[self.t_idx[gi]] += v * sg ** 2
        f += pen
        if not np.isfinite(f) or not np.all(np.isfinite(g)):
            return 1e30, np.zeros(self.npar)
        return f, g

    def eap(self, st):
        ll, logL, z = self._core(st, False)
        pi = np.exp(z - logL[:, None])
        return pi @ (self.tgrid @ self._A(st["rho"]).T)

    def predict(self, st, fam_idx, subsets, need_marg):
        """Test persons: posterior over theta from part A (screens outside the family), joint log
        predictive of each subset of family screens with the family factor integrated out."""
        N, D = self.N, self.D
        te = self._thr_ext(st["thr"])
        XB = self.X @ st["B"].T if self.q else np.zeros((N, self.S))
        A = self._A(st["rho"])
        fam_set = set(int(s) for s in fam_idx)
        in_f = [gi for gi, info in enumerate(self.ginfo) if fam_set.intersection(info["g"].tolist())]
        logA = np.zeros(self.full_shape)
        for gi, info in enumerate(self.ginfo):
            if gi not in in_f:
                logA += self._fwd(gi, te, XB, st, A).reshape((N,) + info["shape"])
        zA = logA.reshape(N, self.T) + self.logW[None, :]
        mz = zA.max(axis=1)
        logpi = zA - (mz + np.log(np.exp(zA - mz[:, None]).sum(axis=1)))[:, None]
        res = {}
        for name, sub in subsets.items():
            subset = set(int(s) for s in sub)
            acc = np.zeros(self.full_shape)
            for gi in in_f:
                info = self.ginfo[gi]
                extra = np.array([int(s) not in subset for s in info["g"]])
                acc += self._fwd(gi, te, XB, st, A, extra).reshape((N,) + info["shape"])
            zz = logpi + acc.reshape(N, self.T)
            m2 = zz.max(axis=1)
            joint = m2 + np.log(np.exp(zz - m2[:, None]).sum(axis=1))
            nn = (self.Y[:, sorted(subset)] >= 0).sum(axis=1)
            res[name] = (np.where(nn > 0, joint, np.nan), nn)
        if need_marg:
            pi = np.exp(logpi)
            pif = pi.reshape(self.full_shape)
            margs = {}
            for s in fam_idx:
                s = int(s)
                info = self.ginfo[self.group_of[s]]
                pir = pif.sum(axis=info["red_axes"]).reshape(N, -1) if info["red_axes"] else pi
                gsv = (info["tred"] @ A.T) @ st["Lam"][s] if D else np.zeros(1)
                e, v = info["e"], np.exp(info["logv"])
                eta = XB[:, s][:, None, None] + gsv[None, :, None] + st["a"][s] * e[None, None, :]
                cum = special.expit(st["thr"][s][None, None, None, :] - eta[..., None])
                z0 = np.zeros(cum.shape[:3] + (1,))
                pr_ = np.maximum(np.diff(np.concatenate([z0, cum, z0 + 1.0], axis=3), axis=3), 0.0)
                P = np.einsum("nuk,nu->nk", np.einsum("nuek,e->nuk", pr_, v), pir)
                P = np.maximum(P, 1e-300)
                margs[s] = P / P.sum(axis=1, keepdims=True)
            res["marg"] = margs
        return res


# ---------------------------------------------------------------- fitting
def _optimize(eng, x0, tight=False, free_idx=None):
    """Penalised marginal ML by L-BFGS-B (gradient by the Fisher identity, i.e. the EM M-step
    gradient). Converged: change in penalised log-likelihood below 1e-6 x n_obs for 3
    consecutive iterations, max 1000 iterations (plan 7)."""
    n_obs = max(eng.n_obs, 1)
    if free_idx is None:
        free_idx = np.arange(eng.npar)
    xfull = np.array(x0, float)
    hist = []
    flag = {"conv": False}

    def fun(xf):
        xx = xfull.copy()
        xx[free_idx] = xf
        f, g = eng.objective(xx)
        return f, g[free_idx]

    def cb(intermediate_result):
        hist.append(float(intermediate_result.fun))
        if len(hist) >= 4 and np.all(np.abs(np.diff(hist[-4:])) < 1e-6 * n_obs):
            flag["conv"] = True
            raise StopIteration

    bounds = list(zip(eng.lb[free_idx], eng.ub[free_idx]))
    bounds = [(None if not np.isfinite(a) else a, None if not np.isfinite(b) else b) for a, b in bounds]
    if tight:
        opts = dict(maxiter=20000, maxfun=50000, maxcor=20, ftol=1e-15, gtol=1e-10)
        res = optimize.minimize(fun, xfull[free_idx], jac=True, method="L-BFGS-B", bounds=bounds, options=opts)
    else:
        opts = dict(maxiter=1000, maxfun=20000, maxcor=20, ftol=1e-13, gtol=1e-6)
        res = optimize.minimize(fun, xfull[free_idx], jac=True, method="L-BFGS-B", bounds=bounds,
                                callback=cb, options=opts)
    xx = xfull.copy()
    xx[free_idx] = res.x
    conv = flag["conv"] or bool(res.success)
    if not conv and "ABNORMAL" in str(res.message).upper() and len(hist) >= 2:
        conv = abs(hist[-1] - hist[-2]) < 1e-6 * n_obs
    fval = float(res.fun)
    return dict(x=xx, pl=-fval, conv=bool(conv and fval < 1e29), nit=int(res.nit))


def fit_retry(eng, seed, warm=None):
    x0 = eng.start(seed) if warm is None else eng.from_struct(warm, seed)
    r = _optimize(eng, x0)
    r["retried"] = False
    if not r["conv"]:
        r = _optimize(eng, eng.start(SEED_RETRY))
        r["retried"] = True
    return r


def fit_best(eng, seeds):
    best = None
    for sd in seeds:
        r = _optimize(eng, eng.start(sd))
        if best is None or (r["conv"], r["pl"]) > (best["conv"], best["pl"]):
            best = r
    if not best["conv"]:
        r = _optimize(eng, eng.start(SEED_RETRY))
        if (r["conv"], r["pl"]) > (best["conv"], best["pl"]):
            best = r
    return best


def profile_ci(rho_hat, pl_hat, grid, pls, cut=PROFILE_CUT):
    """90 percent profile CI on the penalised log-likelihood; linear interpolation;
    an end that never crosses the cut inside the grid is set to -1 or +1."""
    pts = [(float(rho_hat), float(pl_hat))] + [(float(r), float(v)) for r, v in zip(grid, pls) if np.isfinite(v)]
    pts.sort()
    r = np.array([p[0] for p in pts])
    v = np.array([p[1] for p in pts])
    d = 2.0 * (v.max() - v)
    i0 = int(np.argmax(v))
    lo, hi = -1.0, 1.0
    for j in range(i0 - 1, -1, -1):
        if d[j] > cut:
            lo = r[j] + (cut - d[j]) * (r[j + 1] - r[j]) / (d[j + 1] - d[j])
            break
    for j in range(i0 + 1, len(r)):
        if d[j] > cut:
            hi = r[j - 1] + (cut - d[j - 1]) * (r[j] - r[j - 1]) / (d[j] - d[j - 1])
            break
    return float(lo), float(hi)


# ---------------------------------------------------------------- simulation and categories
def design_struct(spec, Kd, load, rho):
    """Recovery design (plan 9.4): thresholds equally spaced on [-3, 3], cross loadings `load`,
    specific loadings 0.6, testlet variance 0.5, no Z."""
    S = len(Kd)
    codes = np.asarray(spec["codes"], int).reshape(S, spec["D"])
    thr = [np.linspace(-3.0, 3.0, int(k) - 1) for k in Kd]
    Lam = np.where(codes == 3, -load, np.where(codes != 0, load, 0.0)).astype(float)
    a = np.zeros(S)
    sig = np.zeros(len(spec["groups"]))
    for gi, (g, kind) in enumerate(spec["groups"]):
        g = np.asarray(g, int)
        if kind == "free":
            a[g] = 0.6
        elif kind == "testlet":
            sig[gi] = np.sqrt(0.5)
            a[g] = sig[gi]
    return dict(thr=thr, B=np.zeros((S, 0)), Lam=Lam, a=a, sig=sig, rho=float(rho))


def simulate_y(spec, st, X, K, rng, miss=None):
    N = X.shape[0]
    S = len(K)
    D = spec["D"]
    eta = X @ np.asarray(st["B"]).T if X.shape[1] else np.zeros((N, S))
    if D:
        th = rng.standard_normal((N, D))
        A = np.eye(D)
        if spec.get("corr", False):
            A[1, 0] = st["rho"]
            A[1, 1] = np.sqrt(1.0 - st["rho"] ** 2)
        eta = eta + (th @ A.T) @ st["Lam"].T
    for g, kind in spec["groups"]:
        if kind == "none":
            continue
        e = rng.standard_normal(N)
        g = np.asarray(g, int)
        eta[:, g] += e[:, None] * st["a"][g][None, :]
    u = rng.random((N, S))
    Y = np.zeros((N, S), dtype=np.int64)
    for s in range(S):
        t = np.asarray(st["thr"][s])
        if len(t):
            cum = special.expit(t[None, :] - eta[:, s][:, None])
            Y[:, s] = (u[:, s][:, None] > cum).sum(axis=1)
    if miss is not None:
        Y[miss] = -1
    return Y


def collapse_map(counts, thr):
    """Plan 3.4: ends inward, then interior categories below thr into the smaller neighbour
    (tie: towards the screen median category)."""
    counts = np.asarray(counts, float)
    K = len(counts)
    groups = [[c] for c in range(K)]
    gc = list(counts)

    def merge(i, j):
        a, b = min(i, j), max(i, j)
        groups[a] = groups[a] + groups[b]
        gc[a] += gc[b]
        del groups[b]
        del gc[b]

    while len(groups) > 1 and gc[0] < thr:
        merge(0, 1)
    while len(groups) > 1 and gc[-1] < thr:
        merge(len(groups) - 1, len(groups) - 2)
    tot = float(counts.sum())
    med_cat = int(np.searchsorted(np.cumsum(counts), tot / 2.0)) if tot > 0 else K // 2
    med_cat = min(med_cat, K - 1)
    while len(groups) > 1:
        low = [i for i, c in enumerate(gc) if c < thr]
        if not low:
            break
        i = low[0]
        n = len(groups)
        if i == 0:
            j = 1
        elif i == n - 1:
            j = n - 2
        elif gc[i - 1] < gc[i + 1]:
            j = i - 1
        elif gc[i + 1] < gc[i - 1]:
            j = i + 1
        else:
            mg = next(k for k, gr in enumerate(groups) if med_cat in gr)
            j = i + 1 if i < mg else i - 1
        merge(i, j)
    m = np.empty(K, dtype=np.int64)
    for gi, gr in enumerate(groups):
        m[gr] = gi
    return m


def merge_empty_map(counts):
    """Plan 3.4 fold rule: an empty category is merged with its inner neighbour."""
    K = len(counts)
    groups = [[c] for c in range(K)]
    gc = [float(c) for c in counts]
    while len(groups) > 1:
        zeros = [i for i, c in enumerate(gc) if c == 0]
        if not zeros:
            break
        i = zeros[0]
        j = i + 1 if i < (len(groups) - 1) / 2.0 else i - 1
        a, b = min(i, j), max(i, j)
        groups[a] = groups[a] + groups[b]
        gc[a] += gc[b]
        del groups[b]
        del gc[b]
    m = np.empty(K, dtype=np.int64)
    for gi, gr in enumerate(groups):
        m[gr] = gi
    return m


def collapse_all(Yo, Kd, thr):
    Y = np.full_like(Yo, -1)
    K = np.zeros(Yo.shape[1], int)
    for s in range(Yo.shape[1]):
        ok = Yo[:, s] >= 0
        m = collapse_map(np.bincount(Yo[ok, s], minlength=int(Kd[s])), thr)
        Y[ok, s] = m[Yo[ok, s]]
        K[s] = m.max() + 1
    return Y, K


def fold_merge(ycat, Kc, tr):
    S = ycat.shape[1]
    Yf = np.full_like(ycat, -1)
    Kf = np.zeros(S, int)
    maps = []
    for s in range(S):
        y = ycat[tr, s]
        m = merge_empty_map(np.bincount(y[y >= 0], minlength=int(Kc[s])))
        maps.append(m)
        Kf[s] = m.max() + 1
        ok = ycat[:, s] >= 0
        Yf[ok, s] = m[ycat[ok, s]]
    return Yf, Kf, maps


def l_summary(eng, st):
    """Model L quantities and the boundary rule of plan 9.1."""
    Lam = st["Lam"]
    plus = eng.codes[:, 0] != 0
    minus = eng.codes[:, 1] != 0
    spec_low = False
    for gi, (g, kind) in enumerate(eng.groups):
        if kind == "free":
            v = float(np.sum(st["a"][g] ** 2))
        elif kind == "testlet":
            v = float(st["sig"][gi] ** 2)
        else:
            continue
        if v < 0.01:
            spec_low = True
    rho = float(st["rho"])
    fm_low = bool(np.any(Lam[minus, 1] < 0.01))
    return dict(rho=rho, boundary=bool(abs(rho) > 0.99 or fm_low or spec_low),
                fp_low=bool(np.any(Lam[plus, 0] < 0.01)),
                fp_mean=float(Lam[plus, 0].mean()), fm_mean=float(Lam[minus, 1].mean()))


# ---------------------------------------------------------------- worker tasks
def _w_heldout(p):
    spec = build_spec(p["model"], p["meta"])
    eng = Engine(spec, p["Ytr"], p["Xtr"], p["wtr"], p["K"], pen_b=p["pen_b"])
    if p["thetaA"]:
        # robustness 6: theta from part-A screens of training persons, then family screens mapped
        Y1 = np.array(p["Ytr"]).copy()
        Y1[:, p["fam_idx"]] = -1
        eng1 = Engine(spec, Y1, p["Xtr"], p["wtr"], p["K"], pen_b=p["pen_b"])
        r1 = fit_retry(eng1, SEED_STARTS[0])
        retried = r1["retried"]
        r = r1
        if r1["conv"]:
            free = eng.free_for_screens(p["fam_idx"])
            r = _optimize(eng, r1["x"], free_idx=free)
            if not r["conv"]:
                x0 = r1["x"].copy()
                x0[free] = eng.start(SEED_RETRY)[free]
                r = _optimize(eng, x0, free_idx=free)
                retried = True
        r["retried"] = retried
    else:
        r = fit_retry(eng, SEED_STARTS[0])
    out = dict(conv=r["conv"], retried=r["retried"])
    if not r["conv"]:
        return out
    st = eng.struct(r["x"])
    teng = Engine(spec, p["Yte"], p["Xte"], None, p["K"])
    subsets = {"all": p["fam_idx"]}
    if len(p["minus_idx"]):
        subsets["minus"] = p["minus_idx"]
    pr = teng.predict(st, p["fam_idx"], subsets, p["need_marg"])
    out["joint"], out["n"] = pr["all"]
    if "minus" in pr:
        out["jm"], out["nm"] = pr["minus"]
    if p["need_marg"]:
        out["marg"] = pr["marg"]
    return out


def _w_full(p):
    spec = build_spec(p["model"], p["meta"])
    eng = Engine(spec, p["Y"], p["X"], None, p["K"])
    r = fit_best(eng, p["seeds"])
    st = eng.struct(r["x"])
    out = dict(conv=r["conv"], pl=r["pl"], st=st)
    if p.get("eap"):
        out["eap"] = eng.eap(st)
    if spec["corr"]:
        out["lsum"] = l_summary(eng, st)
    return out


def _w_lboot(p):
    spec = build_spec(p["model"], p["meta"])
    eng = Engine(spec, p["Y"], p["X"], None, p["K"])
    r = fit_retry(eng, SEED_STARTS[0], warm=p["warm"])
    out = dict(conv=r["conv"])
    if r["conv"]:
        out.update(l_summary(eng, eng.struct(r["x"])))
    return out


def _w_lprof(p):
    spec = build_spec(p["model"], p["meta"])
    spec["rho_fixed"] = float(p["rho"])
    eng = Engine(spec, p["Y"], p["X"], None, p["K"])
    r = _optimize(eng, eng.from_struct(p["warm"], SEED_STARTS[0]))
    return dict(conv=r["conv"], pl=r["pl"])


def _w_recov(p):
    spec = build_spec(p["model"], p["meta"])
    rng = np.random.default_rng([int(p["seed"]), int(p["idx"])])
    st0 = design_struct(spec, p["Kd"], p["load"], p["rho"])
    X0 = np.zeros((p["n"], 0))
    Y, K = collapse_all(simulate_y(spec, st0, X0, p["Kd"], rng), p["Kd"], COLLAPSE_MIN)
    eng = Engine(spec, Y, X0, None, K)
    r = fit_retry(eng, SEED_STARTS[0])
    if not r["conv"]:
        return dict(conv=False)
    st = eng.struct(r["x"])
    pls = []
    for rg in p["grid"]:
        sp2 = dict(spec)
        sp2["rho_fixed"] = float(rg)
        e2 = Engine(sp2, Y, X0, None, K)
        pls.append(_optimize(e2, e2.from_struct(st, SEED_STARTS[0]))["pl"])
    lo, hi = profile_ci(st["rho"], r["pl"], p["grid"], pls)
    return dict(conv=True, rho=float(st["rho"]), lo=lo, hi=hi)


def _w_timing(p):
    meta = p["meta"]
    rng = np.random.default_rng([SEED_TIMING, int(p["idx"])])
    gen_spec = build_spec("L", meta)
    st0 = design_struct(gen_spec, p["Kd"], 0.8, 0.0)
    X = rng.standard_normal((p["n"], p["q"]))
    st0["B"] = np.zeros((len(p["Kd"]), p["q"]))
    Y, K = collapse_all(simulate_y(gen_spec, st0, X, p["Kd"], rng), p["Kd"], COLLAPSE_MIN)
    eng = Engine(build_spec(p["model"], meta), Y, X, None, K)
    r = fit_retry(eng, SEED_STARTS[0])
    return dict(conv=r["conv"])


# ---------------------------------------------------------------- checkpoint units (D-024)
# factoryplot.unit stores numbers, numeric arrays or lists of numbers. A task result (nested dicts,
# lists, arrays, scalars) is packed into one flat float array with type tags; non-finite array
# entries are listed separately so the stored values are all finite.
_NF = (np.nan, np.inf, -np.inf)


def _nf_code(v):
    return 0.0 if np.isnan(v) else (1.0 if v > 0 else 2.0)


def _pack(o, out):
    if o is None:
        out.append(5.0)
    elif isinstance(o, str):
        out.extend([4.0, float(len(o))])
        out.extend(float(ord(c)) for c in o)
    elif isinstance(o, dict):
        out.extend([3.0, float(len(o))])
        for k, v in o.items():
            _pack(k, out)
            _pack(v, out)
    elif isinstance(o, (list, tuple)):
        out.extend([2.0, float(len(o))])
        for v in o:
            _pack(v, out)
    elif isinstance(o, np.ndarray):
        a = np.asarray(o, float).ravel()
        fin = np.isfinite(a)
        bad = np.where(~fin)[0]
        out.extend([1.0, float(o.ndim)])
        out.extend(float(d) for d in o.shape)
        out.append(float(len(bad)))
        for i in bad:
            out.extend([float(i), _nf_code(a[i])])
        out.extend(np.where(fin, a, 0.0).tolist())
    elif isinstance(o, (bool, np.bool_)):
        out.extend([0.0, float(o)])
    elif isinstance(o, (int, np.integer)):
        out.extend([7.0, float(o)])
    elif isinstance(o, (float, np.floating)):
        v = float(o)
        if np.isfinite(v):
            out.extend([0.0, v])
        else:
            out.extend([8.0, _nf_code(v)])
    else:
        raise TypeError("cannot pack " + type(o).__name__)


def pack(obj):
    out = []
    _pack(obj, out)
    return np.array(out, dtype=float)


def _unpack(a, i):
    t = int(a[i])
    i += 1
    if t == 5:
        return None, i
    if t == 4:
        n = int(a[i])
        return "".join(chr(int(c)) for c in a[i + 1:i + 1 + n]), i + 1 + n
    if t == 3:
        n = int(a[i])
        i += 1
        d = {}
        for _ in range(n):
            k, i = _unpack(a, i)
            v, i = _unpack(a, i)
            d[k] = v
        return d, i
    if t == 2:
        n = int(a[i])
        i += 1
        lst = []
        for _ in range(n):
            v, i = _unpack(a, i)
            lst.append(v)
        return lst, i
    if t == 1:
        nd = int(a[i])
        i += 1
        shape = tuple(int(x) for x in a[i:i + nd])
        i += nd
        nb = int(a[i])
        i += 1
        bad = a[i:i + 2 * nb].reshape(nb, 2)
        i += 2 * nb
        size = int(np.prod(shape))
        vals = a[i:i + size].copy()
        i += size
        for idx, code in bad:
            vals[int(idx)] = _NF[int(code)]
        return vals.reshape(shape), i
    if t == 0:
        return float(a[i]), i + 1
    if t == 7:
        return int(a[i]), i + 1
    if t == 8:
        return _NF[int(a[i])], i + 1
    raise ValueError(f"bad tag {t} in checkpoint value")


def unpack(v):
    a = np.asarray(v, dtype=float).ravel()
    obj, pos = _unpack(a, 0)
    if pos != len(a):
        raise ValueError("checkpoint value has trailing entries")
    return obj


def ho_unit(label, mk, r, k, fi):
    """Unit name of one held-out fold fit; the label carries the setting (data, weights, rows,
    ridge, theta-A, refit set and its K)."""
    return f"ho_{label}_{mk.replace('|', '__')}_r{r}_k{k}_{FAMILIES[fi]}"


def worker(p):
    name = p.get("unit")
    if name is None:
        return _run_task(p)
    if not NAME_RE.fullmatch(name):
        raise ValueError("bad unit name " + name)
    return unpack(factoryplot.unit(name, lambda: pack(_run_task(p))))


def _run_task(p):
    t0 = time.process_time()
    task = p["task"]
    if task == "heldout":
        out = _w_heldout(p)
    elif task == "full":
        out = _w_full(p)
    elif task == "lboot":
        out = _w_lboot(p)
    elif task == "lprof":
        out = _w_lprof(p)
    elif task == "recov":
        out = _w_recov(p)
    elif task == "timing":
        out = _w_timing(p)
    else:
        raise ValueError(task)
    out["cpu"] = time.process_time() - t0
    return out


def _ping(x):
    return x


class BudgetStop(RuntimeError):
    """Stop before (or instead of) running past the sandbox wall budget; returns to the lab head."""

    def __init__(self, msg, info):
        super().__init__(msg)
        self.info = info


RUNNER = None


class Runner:
    def __init__(self):
        self.deadline = None
        try:
            nw = len(os.sched_getaffinity(0))
        except Exception:
            nw = os.cpu_count() or 1
        self.nw = max(1, nw)
        self.ex = None
        if self.nw > 1:
            try:
                self.ex = ProcessPoolExecutor(max_workers=self.nw)
                list(self.ex.map(_ping, range(self.nw)))
            except Exception as err:
                log("process pool unavailable, running serially:", repr(err))
                self.ex = None
        log(f"workers: {self.nw if self.ex is not None else 1}")

    def _check(self, deadline, n_done):
        if deadline is not None and time.time() > deadline:
            raise BudgetStop(f"wall deadline reached after {n_done} tasks of this batch",
                             dict(stage="batch", tasks_done=n_done))

    def terminate(self):
        if self.ex is None:
            return
        for pr in list(getattr(self.ex, "_processes", {}).values()):
            try:
                pr.terminate()
            except Exception:
                pass

    def run(self, gen, deadline=None):
        deadline = self.deadline if deadline is None else deadline
        out = {}
        if self.ex is None:
            for k, p in gen:
                self._check(deadline, len(out))
                out[k] = worker(p)
            return out
        inflight = {}
        it = iter(gen)
        exhausted = False
        while True:
            while not exhausted and len(inflight) < 4 * self.nw:
                try:
                    k, p = next(it)
                except StopIteration:
                    exhausted = True
                    break
                inflight[self.ex.submit(worker, p)] = k
            if not inflight:
                break
            tmo = None if deadline is None else max(1.0, deadline - time.time())
            done, _ = wait(list(inflight), timeout=tmo, return_when=FIRST_COMPLETED)
            if not done:
                self._check(deadline, len(out))
            for fu in done:
                out[inflight.pop(fu)] = fu.result()
            self._check(deadline, len(out))
        return out


# ---------------------------------------------------------------- data helpers
def integrity_check(header, vocab_labels, needed):
    problems = []
    log("Data integrity check (expected column -> vocabulary entries, exact header matches, variants):")
    for name in needed:
        nv = sum(1 for v in vocab_labels if v == name)
        exact = [h for h in header if h == name]
        near = [h for h in header if h != name and h.strip().lower() == name.strip().lower()]
        log(f"  expected {name!r}: vocabulary {nv}, found exact {exact}, non-exact {near}")
        if nv != 1:
            problems.append(f"{name}: expected 1 vocabulary entry, found {nv}")
        if len(exact) != 1 or near:
            problems.append(f"{name}: expected 1 exact header match, found exact={exact} variants={near}")
    if problems:
        raise ValueError("Data integrity failure: " + "; ".join(problems))


def code_outcomes(dfp, d_alt=False):
    """Plan 3.1 with the row base read from the catalogue facts (1-based: oriented screens
    range 2..J). Never-switch code -1 on T and D. d_alt: D code -1 counted as skipped (missing)."""
    N = len(dfp)
    S = len(SCREENS)
    opt = np.full((N, S), -1, dtype=np.int64)
    never = np.zeros((N, S), bool)
    Kd = np.zeros(S, int)
    unmapped = np.zeros(S, int)
    nan_cells = np.zeros(S, int)
    skipped = np.zeros(S, int)
    for s, (col, fam, orient, kind, J) in enumerate(SCREENS):
        v = dfp[col].to_numpy(dtype=float)
        nonmiss = np.isfinite(v)
        nan_cells[s] = int((~nonmiss).sum())
        vr = np.round(np.where(nonmiss, v, 0.0))
        integ = nonmiss & (np.abs(np.where(nonmiss, v, 0.0) - vr) < 1e-9)
        vi = np.where(integ, vr, -9999).astype(np.int64)
        ok = np.zeros(N, bool)
        if kind == "std":
            m = integ & (vi >= 2) & (vi <= J)
            opt[m, s] = vi[m] - 2
            ok |= m
            Kd[s] = J - 1
        elif kind == "T":
            m = integ & (vi >= 2) & (vi <= J)
            opt[m, s] = vi[m] - 2
            nv = integ & (vi == -1)
            opt[nv, s] = J - 1
            never[nv, s] = True
            ok |= m | nv
            Kd[s] = J
        else:
            m = integ & (vi >= 1) & (vi <= J)
            opt[m, s] = vi[m] - 1
            nv = integ & (vi == -1)
            if d_alt:
                skipped[s] = int(nv.sum())
                Kd[s] = J
            else:
                opt[nv, s] = J
                never[nv, s] = True
                Kd[s] = J + 1
            ok |= m | nv
        unmapped[s] = int((nonmiss & ~ok).sum())
    return opt, never, Kd, unmapped, nan_cells, skipped


def build_setting(opt, Kd, thr):
    S = opt.shape[1]
    ycat = np.full_like(opt, -1)
    maps, Kc = [], np.zeros(S, int)
    for s in range(S):
        ok = opt[:, s] >= 0
        m = collapse_map(np.bincount(opt[ok, s], minlength=int(Kd[s])), thr)
        maps.append(m)
        Kc[s] = m.max() + 1
        ycat[ok, s] = m[opt[ok, s]]
    if np.any(Kc < 2):
        raise ValueError("collapse left a screen with one category: " + str(np.where(Kc < 2)[0]))
    return maps, Kc, ycat


def build_z(dfp, church=False):
    by = dfp["birthyr"].to_numpy(float)
    ok = np.isfinite(by)
    q1, q2 = np.quantile(by[ok], [1 / 3, 2 / 3], method="linear")
    age = np.where(~ok, 0, np.where(by <= q1, 1, np.where(by <= q2, 2, 3)))
    gender = dfp["gender"].to_numpy(float)
    sex = np.where(gender == 1, 1, np.where(gender == 2, 2, 0))
    educ = dfp["educ"].to_numpy(float)
    edb = np.where(np.isin(educ, [1, 2]), 1, np.where(np.isin(educ, [3, 4]), 2, np.where(np.isin(educ, [5, 6]), 3, 0)))
    fam = dfp["faminc"].to_numpy(float)
    fok = np.isin(fam, np.arange(1, 17))
    f1, f2 = np.quantile(fam[fok], [1 / 3, 2 / 3], method="linear")
    inc = np.where(~fok, 0, np.where(fam <= f1, 1, np.where(fam <= f2, 2, 3)))
    cols = [age == 2, age == 3]
    if np.any(age == 0):
        cols.append(age == 0)
    cols.append(sex == 2)
    if np.any(sex == 0):
        cols.append(sex == 0)
    cols += [edb == 2, edb == 3, edb == 0, inc == 2, inc == 3, inc == 0]
    Z = [np.asarray(c, float) for c in cols]
    Z.append(dfp["IQ"].to_numpy(float))
    Z.append(dfp["CRT"].to_numpy(float))
    if church:
        ch = dfp["pew_churatd_pdl"].to_numpy(float)
        levels = np.unique(ch[np.isfinite(ch)])
        for lv in levels[1:]:
            Z.append((ch == lv).astype(float))
    bands = dict(age=age, sex=sex, educ=edb, income=inc)
    return np.column_stack(Z), bands


def make_X(blocks, tr, te):
    blocks = [b for b in blocks if b is not None and b.shape[1] > 0]
    M = np.column_stack(blocks).astype(float).copy()
    nanc = np.isnan(M)
    extra = []
    for j in range(M.shape[1]):
        if nanc[:, j].any():
            extra.append(nanc[:, j].astype(float))
            base = M[tr, j][~nanc[tr, j]]
            M[nanc[:, j], j] = base.mean() if base.size else 0.0
    if extra:
        M = np.column_stack([M] + extra)
    mu = M[tr].mean(axis=0)
    sd = M[tr].std(axis=0)
    keep = sd > 1e-12
    Zs = (M[:, keep] - mu[keep]) / sd[keep]
    return Zs[tr], Zs[te]


def compute_C(opt, never, Kd, partA, orient, kindv):
    """Plan 5: c1 to c5 from part-A screens on the uncollapsed p scale; C- drops c5."""
    miss = opt < 0
    p = np.where(miss, np.nan, opt / (Kd[None, :] - 1.0))
    TD = partA & np.isin(kindv, ["T", "D"])
    OR = partA & np.isin(orient, ["plus", "minus"])
    PL = partA & (orient == "plus")
    MI = partA & (orient == "minus")
    with warnings.catch_warnings(), np.errstate(invalid="ignore", divide="ignore"):
        warnings.simplefilter("ignore", category=RuntimeWarning)
        obs_td = (~miss[:, TD]).sum(axis=1)
        nev_td = (never[:, TD] & ~miss[:, TD]).sum(axis=1)
        c1 = np.where(obs_td > 0, nev_td / np.maximum(obs_td, 1), 0.0)
        c1m = (obs_td == 0).astype(float)
        pOR = p[:, OR]
        edge = (np.abs(pOR) < 1e-9) | (np.abs(pOR - 1.0) < 1e-9)
        c2 = edge.sum(axis=1) / (~np.isnan(pOR)).sum(axis=1)
        pA = p[:, partA]
        mid = (pA >= 1 / 3 - 1e-12) & (pA <= 2 / 3 + 1e-12)
        c3 = mid.sum(axis=1) / (~np.isnan(pA)).sum(axis=1)
        med = np.nanmedian(pA, axis=1)
        c4 = 1.0 - np.nanmean(np.abs(pA - med[:, None]), axis=1)
        mp = np.nanmean(p[:, PL], axis=1) if PL.any() else np.full(len(p), np.nan)
        mm = np.nanmean(p[:, MI], axis=1) if MI.any() else np.full(len(p), np.nan)
        c5 = np.nanmean(np.column_stack([mp, mm]), axis=1)
    c2, c3, c4, c5 = [np.where(np.isfinite(c), c, np.nan) for c in (c2, c3, c4, c5)]
    return np.column_stack([c1, c2, c3, c4, c5, c1m]), np.column_stack([c1, c2, c3, c4, c1m])


def make_data(opt, never, Kd, maps, Kc, ycat, zraw, meta):
    orient = np.asarray(meta["orient"])
    kindv = np.asarray(meta["kind"])
    fam = np.asarray(meta["fam"])
    d = dict(opt=opt, never=never, Kd=Kd, maps=maps, Kc=Kc, ycat=ycat, zraw=zraw, meta=meta, C={}, Cm={})
    for f in FAMILIES:
        C, Cm = compute_C(opt, never, Kd, fam != f, orient, kindv)
        d["C"][f], d["Cm"][f] = C, Cm
    d["C_all"], d["Cm_all"] = compute_C(opt, never, Kd, np.ones(len(fam), bool), orient, kindv)
    return d


def subset_data(data, idx):
    d = dict(data)
    for k in ("ycat", "opt", "never", "zraw"):
        d[k] = data[k][idx]
    d["C"] = {f: v[idx] for f, v in data["C"].items()}
    d["Cm"] = {f: v[idx] for f, v in data["Cm"].items()}
    return d


def assign_folds(units, band, rng, kfolds):
    """Plan 8.1: within each education stratum (1-2, 3-4, 5-6, missing) a permutation of the
    stratum's ids in ascending caseid order, concatenated, fold = position mod K."""
    fold = {}
    seq = []
    for b in (1, 2, 3, 0):
        ids = np.array([u for u in units if band[u] == b], dtype=np.int64)
        if len(ids):
            seq.extend(rng.permutation(ids).tolist())
    for pos, u in enumerate(seq):
        fold[u] = pos % kfolds
    return fold


def gen_heldout(label, data, models, folds, repeats, foldinfo, rows=None, w=None, pen_b=PEN_B,
                thetaA=False, kfolds=K_FOLDS):
    meta = data["meta"]
    fam = np.asarray(meta["fam"])
    orient = np.asarray(meta["orient"])
    N = data["ycat"].shape[0]
    rows = np.ones(N, bool) if rows is None else rows
    for r in repeats:
        for k in range(kfolds):
            tr = np.where(rows & (folds[r] != k))[0]
            te = np.where(rows & (folds[r] == k))[0]
            if len(te) == 0 or len(tr) == 0:
                continue
            Yf, Kf, fmaps = fold_merge(data["ycat"], data["Kc"], tr)
            for fi, f in enumerate(FAMILIES):
                fam_idx = np.where(fam == f)[0]
                minus_idx = fam_idx[orient[fam_idx] == "minus"]
                foldinfo[(label, r, k, fi)] = dict(te=te, fmaps=fmaps, Kf=Kf)
                for model, cmode, need_marg in models:
                    blocks = [data["zraw"]]
                    if cmode == "ZC":
                        blocks.append(data["C"][f])
                    elif cmode == "ZCm":
                        blocks.append(data["Cm"][f])
                    Xtr, Xte = make_X(blocks, tr, te)
                    pay = dict(task="heldout", model=model, meta=meta, Ytr=Yf[tr], Xtr=Xtr,
                               wtr=None if w is None else w[tr], K=Kf, Yte=Yf[te], Xte=Xte,
                               fam_idx=fam_idx, minus_idx=minus_idx, pen_b=pen_b,
                               need_marg=need_marg, thetaA=thetaA,
                               unit=ho_unit(label, model + "|" + cmode, r, k, fi))
                    yield (label, model + "|" + cmode, r, k, fi), pay


def collect(out, foldinfo, label, mk, N, R):
    L = np.full((R, len(FAMILIES), N), np.nan)
    Lm = np.full((R, len(FAMILIES), N), np.nan)
    nfail = 0
    nfit = 0
    for key, res in out.items():
        if not (isinstance(key, tuple) and len(key) == 5 and key[0] == label and key[1] == mk):
            continue
        _, _, r, k, fi = key
        nfit += 1
        if not res["conv"]:
            nfail += 1
            continue
        te = foldinfo[(label, r, k, fi)]["te"]
        with np.errstate(invalid="ignore", divide="ignore"):
            L[r, fi, te] = np.where(res["n"] > 0, res["joint"] / np.maximum(res["n"], 1), np.nan)
            if "jm" in res:
                Lm[r, fi, te] = np.where(res["nm"] > 0, res["jm"] / np.maximum(res["nm"], 1), np.nan)
    return dict(L=L, Lm=Lm, nfail=nfail, nfit=nfit)


NONFINITE = {"n": 0}


def contrast(A, B, minus=False):
    """Per-person per-family gains averaged over repeats (plan 8.2); non-finite gains are
    counted and dropped from both models' cells (assumption rule 1)."""
    d = (A["Lm"] - B["Lm"]) if minus else (A["L"] - B["L"])
    bad = np.isinf(d)
    NONFINITE["n"] += int(bad.sum())
    d[bad] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        G = np.nanmean(d, axis=0).T
    return G, d


def agg_gain(G, fams, w=None):
    vals = []
    for f in fams:
        col = G[:, f]
        ok = np.isfinite(col)
        if not ok.any():
            continue
        ww = np.ones(ok.sum()) if w is None else w[ok]
        vals.append(float(np.sum(ww * col[ok]) / np.sum(ww)))
    return float(np.mean(vals)) if vals else np.nan


def boot_agg(G, fams, counts, w=None):
    per = []
    for f in fams:
        col = G[:, f]
        ok = np.isfinite(col)
        if not ok.any():
            continue
        ww = np.ones(len(col)) if w is None else w
        num = counts @ np.where(ok, ww * np.nan_to_num(col), 0.0)
        den = counts @ np.where(ok, ww, 0.0)
        with np.errstate(invalid="ignore", divide="ignore"):
            per.append(num / den)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        return np.nanmean(np.column_stack(per), axis=1)


def ci90(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    lo, hi = np.quantile(x, [0.05, 0.95], method="linear")
    return float(lo), float(hi)


def person_gains(G, fams):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        return np.nanmean(G[:, fams], axis=1)


def test_mean_zero(g):
    """Assumption rule 2: t-test if |skew| <= 1 and excess kurtosis <= 5, else sign-flip test."""
    g = np.asarray(g, float)
    g = g[np.isfinite(g)]
    sk = float(stats.skew(g, bias=False))
    ku = float(stats.kurtosis(g, bias=False))
    use_t = abs(sk) <= 1.0 and ku <= 5.0
    if use_t:
        p = float(stats.ttest_1samp(g, 0.0).pvalue)
    else:
        rng = np.random.default_rng(SEED_PERM)
        flips = rng.choice(np.array([-1.0, 1.0]), size=(N_PERM, len(g)))
        perm = np.abs(flips @ g / len(g))
        p = float((1 + np.sum(perm >= abs(g.mean()) - 1e-12)) / (N_PERM + 1))
    return p, int(use_t), sk, ku


def os_ci(n, q=0.95, cov=0.90):
    """Order-statistic CI ranks for the q-quantile (plan 6 step 5). Returns (l, u or None, coverage)."""
    F = lambda k: float(stats.binom.cdf(k, n, q))
    best = None
    for l in range(1, n + 1):
        for u in range(l + 1, n + 1):
            c = F(u - 1) - F(l - 1)
            if c >= cov:
                if best is None or (u - l) < (best[1] - best[0]) or ((u - l) == (best[1] - best[0]) and l > best[0]):
                    best = (l, u, c)
                break
    if best is not None:
        return best
    ls = [l for l in range(1, n + 1) if 1.0 - F(l - 1) >= cov]
    l = max(ls) if ls else 1
    return (l, None, 1.0 - F(l - 1))


def marg_rows(out, foldinfo, label, mk, data, R):
    """Per held-out cell: collapsed log-probabilities (calibration), cumulative pairs (ECE),
    discrete CRPS on the p scale and the row-level log score (plan 8.2, 8.5)."""
    Kmax = int(max(data["Kc"]))
    reps = [dict(lp=[], obs=[], pid=[], crps=[], rls=[], ep=[], ei=[], epid=[]) for _ in range(R)]
    for key, res in out.items():
        if not (isinstance(key, tuple) and len(key) == 5 and key[0] == label and key[1] == mk) or not res["conv"]:
            continue
        _, _, r, k, fi = key
        fo = foldinfo[(label, r, k, fi)]
        te, fmaps = fo["te"], fo["fmaps"]
        for s, P in res["marg"].items():
            y = data["ycat"][te, s]
            ok = y >= 0
            if not ok.any():
                continue
            yf = fmaps[s][y[ok]]
            Pk = P[ok]
            o = data["opt"][te[ok], s]
            nK = P.shape[1]
            comp = fmaps[s][data["maps"][s]]
            rows_c = np.bincount(comp, minlength=nK).astype(float)
            Kd_s = int(data["Kd"][s])
            Fopt = np.cumsum(Pk[:, comp] / rows_c[comp][None, :], axis=1)
            ind = (o[:, None] <= np.arange(Kd_s)[None, :]).astype(float)
            crps = ((Fopt[:, :Kd_s - 1] - ind[:, :Kd_s - 1]) ** 2).sum(axis=1) / (Kd_s - 1)
            pobs = Pk[np.arange(len(yf)), yf]
            lp = np.full((len(yf), Kmax), -np.inf)
            lp[:, :nK] = np.log(Pk)
            cum = np.cumsum(Pk, axis=1)[:, :nK - 1]
            ind2 = (yf[:, None] <= np.arange(nK - 1)[None, :]).astype(float)
            d = reps[r]
            d["lp"].append(lp)
            d["obs"].append(yf)
            d["pid"].append(te[ok])
            d["crps"].append(crps)
            d["rls"].append(np.log(pobs) - np.log(rows_c[yf]))
            d["ep"].append(cum.ravel())
            d["ei"].append(ind2.ravel())
            d["epid"].append(np.repeat(te[ok], nK - 1))
    for d in reps:
        for k in d:
            d[k] = np.concatenate(d[k]) if d[k] else np.zeros(0)
        d["order"] = np.argsort(d["ep"], kind="mergesort")
    return reps


def calib_slope(lp, obs, wrow):
    lpo = lp[np.arange(len(obs)), obs]

    def nll(s):
        zz = s * lp
        m = zz.max(axis=1)
        lse = m + np.log(np.exp(zz - m[:, None]).sum(axis=1))
        return -float(np.sum(wrow * (s * lpo - lse)))

    return float(optimize.minimize_scalar(nll, bounds=(0.05, 5.0), method="bounded", options=dict(xatol=1e-6)).x)


def ece_w(d, wts):
    p, y, ww = d["ep"][d["order"]], d["ei"][d["order"]], wts[d["order"]]
    W = ww.sum()
    cw = np.cumsum(ww)
    b = np.minimum(np.floor(10.0 * (cw - 0.5 * ww) / W).astype(int), 9)
    sp = np.bincount(b, weights=ww * p, minlength=10)
    sy = np.bincount(b, weights=ww * y, minlength=10)
    return float(np.abs(sp - sy).sum() / W)


def corr_ratio(x, band):
    m = (band > 0) & np.isfinite(x)
    x, b = x[m], band[m]
    gm = x.mean()
    sst = float(((x - gm) ** 2).sum())
    ssb = float(sum((b == k).sum() * (x[b == k].mean() - gm) ** 2 for k in np.unique(b)))
    return float(np.sqrt(ssb / sst))


def rotation_width(Lam, orient):
    E, R = Lam[:, 0], Lam[:, 1]
    angs = np.linspace(-90.0, 90.0, 3601)
    ok = np.zeros(len(angs), bool)
    for j, a in enumerate(angs):
        t = np.deg2rad(a)
        E2 = np.cos(t) * E + np.sin(t) * R
        R2 = -np.sin(t) * E + np.cos(t) * R
        ok[j] = np.all(R2 >= 0) and np.all(E2[orient == "plus"] >= 0) and np.all(E2[orient == "minus"] <= 0)
    j0 = 1800
    if not ok[j0]:
        return 0.0
    lo = j0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    hi = j0
    while hi < len(angs) - 1 and ok[hi + 1]:
        hi += 1
    return float(angs[hi] - angs[lo])


def r4_block(name, band, nb, g, res):
    """Plan 12: per-band mean R1 gain with within-band bootstrap CI, Cochran Q (assumption 3)."""
    means, ses, ns, boots, skews, members = [], [], [], [], [], []
    for b in range(1, nb + 1):
        m = (band == b) & np.isfinite(g)
        gb = g[m]
        n = len(gb)
        rng = np.random.default_rng(SEED_BOOT)
        bm = gb[rng.integers(0, n, size=(B_BOOT, n))].mean(axis=1)
        lo, hi = ci90(bm)
        res[f"r4_{name}_b{b}_gain"] = float(gb.mean())
        res[f"r4_{name}_b{b}_ci_low"] = lo
        res[f"r4_{name}_b{b}_ci_high"] = hi
        res[f"r4_{name}_b{b}_n"] = float(n)
        means.append(gb.mean())
        ses.append(bm.std(ddof=1))
        ns.append(n)
        boots.append(bm)
        skews.append(float(stats.skew(gb, bias=False)))
        members.append(np.where(m)[0])
    w = 1.0 / np.array(ses) ** 2
    mv = np.array(means)
    Q = float(np.sum(w * (mv - np.sum(w * mv) / w.sum()) ** 2))
    use_chi2 = all(n >= 30 for n in ns) and all(abs(s) <= 1.0 for s in skews)
    if use_chi2:
        p = float(stats.chi2.sf(Q, nb - 1))
    else:
        idx = np.concatenate(members)
        lab = np.concatenate([np.full(len(mm), j) for j, mm in enumerate(members)])
        gv = g[idx]
        rng = np.random.default_rng(SEED_PERM)
        cnt = np.bincount(lab, minlength=nb)
        count = 0
        for _ in range(N_PERM):
            pl = rng.permutation(lab)
            pm = np.bincount(pl, weights=gv, minlength=nb) / cnt
            Qp = np.sum(w * (pm - np.sum(w * pm) / w.sum()) ** 2)
            count += Qp >= Q - 1e-12
        p = float((1 + count) / (N_PERM + 1))
    homog = 1
    for i in range(nb):
        for j in range(i + 1, nb):
            lo, hi = ci90(boots[i] - boots[j])
            if lo < -DELTA or hi > DELTA:
                homog = 0
    res[f"r4_{name}_Q"] = Q
    res[f"r4_{name}_chi2_used"] = float(use_chi2)
    res[f"r4_{name}_homog_within_delta"] = float(homog)
    return p


# ---------------------------------------------------------------- main
def required_keys():
    """Every key number of the plan, under the plan's names."""
    required = ["n_pilot", "n_units_analysed", "n_screens_used", "n_missing_outcome_cells", "n_fold_fits_nonconverged",
                "n_screened_out_rq", "null_r1_gain_mean", "null_r1_gain_q95", "null_r1_gain_q95_ci_low",
                "null_r1_gain_q95_ci_high", "r1_gain_mean", "r1_gain_ci_low", "r1_gain_ci_high", "r1_gain_repeat_sd",
                "r1_p", "r1_n_units", "r1_gain_person_sd", "r1_gain_person_q10", "r1_gain_person_q50",
                "r1_gain_person_q90", "r1_share_positive", "r1_gain_noTD", "r1_gain_noTD_ci_low", "r1_gain_noTD_ci_high",
                "r1_refit_width_ratio", "r1_refit_width_ratio_q05", "r1_refit_width_ratio_q95",
                "logscore_row_k0", "logscore_row_k1", "logscore_row_uniform", "crps_k0", "crps_k1",
                "calib_slope_k1", "calib_slope_k1_ci_low", "calib_slope_k1_ci_high", "calib_slope_k0",
                "calib_slope_k0_ci_low", "calib_slope_k0_ci_high", "ece_k1", "ece_k0", "ece_diff", "ece_diff_ci_low",
                "ece_diff_ci_high", "logscore_person_k1_sd", "logscore_person_k1_q10", "logscore_person_k1_q90",
                "kstep_12_gain", "kstep_12_ci_low", "kstep_12_ci_high", "kstep_23_gain", "kstep_23_ci_low",
                "kstep_23_ci_high", "k_star", "rho_L", "rho_L_ci_low", "rho_L_ci_high", "rho_L_prof_ci_low",
                "rho_L_prof_ci_high", "rho_L_boundary_share", "rho_L_n_dropped", "fplus_low_loading_share",
                "rho_L_svd", "rho_L_svd_ci_low", "rho_L_svd_ci_high", "rho_L_svd_prof_ci_low", "rho_L_svd_prof_ci_high",
                "rho_L_svd_boundary_share", "rho_L_noP", "rho_L_noP_ci_low", "rho_L_noP_ci_high",
                "rho_L_noP_boundary_share", "rho_L_noWTP", "rho_L_noWTP_ci_low", "rho_L_noWTP_ci_high",
                "rho_L_noWTP_boundary_share", "fplus_loading_mean", "fplus_loading_mean_ci_low",
                "fplus_loading_mean_ci_high", "fminus_loading_mean", "fminus_loading_mean_ci_low",
                "fminus_loading_mean_ci_high", "r_V", "r_V_ci_low", "r_V_ci_high", "r_V_n_units",
                "er_rotation_width_deg", "r2_p_bh_g_e", "r2_p_bh_g_r", "r2_p_bh_g_minus", "r2_p_bh_rho",
                "r2_p_bh_r_V", "grp_eta_educ", "grp_eta_age", "grp_eta_sex", "grp_eta_income"]
    for f in FAMILIES:
        required += [f"r1_gain_fam_{f}", f"r1_gain_fam_{f}_ci_low", f"r1_gain_fam_{f}_ci_high", f"r1_p_fam_{f}_bh"]
    for nm in ("g_e", "g_r", "g_minus", "g_e_svd", "g_r_svd", "g_minus_svd", "r2b_A", "r2b_B",
               "r1_gain_weighted", "r1_gain_rq", "g_e_weighted", "g_e_rq", "r1_gain_thetaA", "r1_gain_church",
               "r1_gain_ridge1", "r1_gain_ridge5", "r1_gain_collapse10", "r1_gain_Dalt"):
        required += [nm, nm + "_ci_low", nm + "_ci_high"]
    for arm in ("l08", "l04"):
        for t in ("m03", "0", "p03"):
            required += [f"recov_{arm}_bias_{t}", f"recov_{arm}_cover_{t}"]
        required += [f"recov_{arm}_rho0_est_q05", f"recov_{arm}_rho0_est_q95"]
    for arm in ("noP_l04", "noWTP_l04"):
        for t in ("m03", "0"):
            required += [f"recov_{arm}_bias_{t}", f"recov_{arm}_cover_{t}"]
    for nm, nb in (("educ", 3), ("age", 3), ("sex", 2), ("income", 3)):
        required += [f"r4_{nm}_Q", f"r4_{nm}_p_holm"]
        for b in range(1, nb + 1):
            required += [f"r4_{nm}_b{b}_{x}" for x in ("gain", "ci_low", "ci_high", "n")]
    return required


def project_cpu_h(t1, tL, P, refit_k, drop_c, n_null):
    """Projected CPU hours (plan 17 timing rule). t1: 1+Z+C fit, tL: model L fit, k = 3 fits 6 x tL."""
    n1 = (9 + 4 + 4 + 2 + 2 + 2 + 2 + (0 if drop_c else 4)) * 175 + n_null * 70 + BF_REFIT * 7 * refit_k * 2 + 10
    n2 = (5 + 2 + 2) * 175 + 12 + 4 * BB_LBOOT + 40 + (600 + 400) * (1 + P)
    n3 = 175
    return (n1 * t1 + n2 * tL + n3 * 6.0 * tL) / 3600.0


def main():
    t_wall = time.time()
    log("labQ-q04 stage 5 analysis, exploratory. Plan analysis/plan.md (revision 1).")
    res = {}

    # ---- 2. data integrity
    vocab = pd.read_csv(VOCAB_PATH, dtype=str, keep_default_na=False)
    vocab_labels = vocab["label"].tolist()
    df = pd.read_csv(TABLE_PATH, sep="\t", low_memory=False)
    header = [str(c) for c in df.columns]
    needed = COV_COLS + [s[0] for s in SCREENS]
    integrity_check(header, vocab_labels, needed)
    for c in needed:
        df[c] = pd.to_numeric(df[c], errors="raise")
    df = df.copy()   # de-fragment (PerformanceWarning in attempt 1)

    # ---- 3. units and pilot (plan 1)
    cid = df["caseid"].to_numpy(dtype=float)
    if not np.all(np.isfinite(cid)):
        raise ValueError("caseid has missing values")
    cid_int = np.round(cid).astype(np.int64)
    if len(np.unique(cid_int)) != len(cid_int):
        raise ValueError("caseid is not unique: one row per person expected")
    order = sorted(cid_int.tolist(), key=lambda c: hashlib.sha256((str(c) + PILOT_SALT).encode("utf-8")).hexdigest())
    if len(order) < PILOT_N:
        raise ValueError(f"only {len(order)} exploration persons mounted, pilot needs {PILOT_N}")
    pilot_ids = np.sort(np.array(order[:PILOT_N], dtype=np.int64))
    df["_cid"] = cid_int
    dfp = df[df["_cid"].isin(pilot_ids)].sort_values("_cid").reset_index(drop=True)
    N = len(dfp)
    log(f"mounted exploration persons: {len(df)}; pilot persons: {N}; pilot id-list sha256: "
        + hashlib.sha256(",".join(str(c) for c in pilot_ids).encode()).hexdigest())
    res["n_pilot"] = float(N)
    weight = dfp["weight"].to_numpy(float)
    if not np.all(np.isfinite(weight)) or np.any(weight <= 0):
        raise ValueError("weight has missing or non-positive values in the pilot")
    w_norm = weight / weight.mean()
    zraw, bands = build_z(dfp)
    zraw_church, _ = build_z(dfp, church=True)
    for nm, b in bands.items():
        log(f"pilot n per {nm} band:", {int(k): int((b == k).sum()) for k in np.unique(b)})
    all_idx = np.arange(N)
    Xz_pilot = make_X([zraw], all_idx, all_idx)[0]

    # ---- outcome coding with the Gate 1 mapping rule (plan 3.1); data only, before any fit
    opt26, never26, Kd26, unmapped, nan_cells, skipped = code_outcomes(dfp)
    log("unmapped values per screen:", dict(zip([s[0] for s in SCREENS], unmapped.tolist())))
    keep = unmapped == 0
    kept = [SCREENS[s] for s in range(len(SCREENS)) if keep[s]]
    for f in FAMILIES:
        if not any(s[1] == f for s in kept):
            raise RuntimeError(f"family {f} lost all screens in the mapping rule; returns to the critic")
    for grp in ("plus", "minus"):
        if not any(s[2] == grp for s in kept):
            raise RuntimeError(f"group {grp} lost all screens; returns to the critic")
    res["n_screens_used"] = float(keep.sum())
    res["n_missing_outcome_cells"] = float(nan_cells.sum() + skipped.sum())
    opt, never, Kd = opt26[:, keep], never26[:, keep], Kd26[keep]
    S = opt.shape[1]
    meta = dict(fam=[s[1] for s in kept], orient=[s[2] for s in kept], names=[s[0] for s in kept],
                kind=[s[3] for s in kept])
    fam_arr = np.asarray(meta["fam"])
    orient_arr = np.asarray(meta["orient"])
    res["n_units_analysed"] = float(np.sum((opt >= 0).any(axis=1)))
    log(f"screens kept {S}, persons analysed {int(res['n_units_analysed'])}")

    maps, Kc, ycat = build_setting(opt, Kd, COLLAPSE_MIN)
    log("collapsed categories per screen:", Kc.tolist())
    main_d = make_data(opt, never, Kd, maps, Kc, ycat, zraw, meta)
    church_d = dict(main_d)
    church_d["zraw"] = zraw_church
    maps10, Kc10, ycat10 = build_setting(opt, Kd, COLLAPSE_MIN_ROBUST)
    c10_d = make_data(opt, never, Kd, maps10, Kc10, ycat10, zraw, meta)
    optA, neverA, KdA, _, _, _ = code_outcomes(dfp, d_alt=True)
    optA, neverA, KdA = optA[:, keep], neverA[:, keep], KdA[keep]
    mapsA, KcA, ycatA = build_setting(optA, KdA, COLLAPSE_MIN)
    dalt_d = make_data(optA, neverA, KdA, mapsA, KcA, ycatA, zraw, meta)
    res["logscore_row_uniform"] = float(np.mean(np.broadcast_to(-np.log(Kd)[None, :], opt.shape)[opt >= 0]))

    # response-quality screen-out (plan 15)
    p_or = np.where(opt >= 0, opt / (Kd[None, :] - 1.0), np.nan)[:, np.isin(orient_arr, ["plus", "minus"])]
    rq_drop = np.zeros(N, bool)
    for i in range(N):
        v = p_or[i][np.isfinite(p_or[i])]
        if len(v):
            rq_drop[i] = bool(np.all((np.abs(v) < 1e-9) | (np.abs(v - 1) < 1e-9)) or len(np.unique(np.round(v, 2))) == 1)
    res["n_screened_out_rq"] = float(rq_drop.sum())

    # ---- checks before the long work (D-024): unit counts, result names, checkpoint helper, figure labels
    log(f"units: pilot {N}, analysed {int(res['n_units_analysed'])}, screens {S}, rq screened out {int(rq_drop.sum())}")
    if N != PILOT_N:
        raise ValueError(f"pilot has {N} persons, plan needs {PILOT_N}")
    if B_BOOT % CAL_BLOCK:
        raise ValueError("B_BOOT must be a multiple of CAL_BLOCK")
    if not callable(getattr(factoryplot, "unit", None)):
        raise RuntimeError("factoryplot.unit is not available; checkpoints cannot be written")
    req_names = required_keys()
    bad_names = [k for k in req_names if not NAME_RE.fullmatch(k)]
    if bad_names or len(set(req_names)) != len(req_names):
        raise ValueError(f"result names invalid or repeated: {bad_names}")
    with open(os.path.join(OUT_DIR, "result_names_dryrun.json"), "w") as fh:
        json.dump({k: 0.0 for k in req_names}, fh, indent=1, sort_keys=True)
    fig_labels = ["Per-person gain (nats per held-out screen)", "Number of persons", "Held-out family",
                  "Mean gain (nats per held-out screen)", "corr(F+, F-)", "Number of bootstrap replicates",
                  "WTA mean p residual on Z", "WTP mean p residual on Z"]
    for lb in fig_labels:
        if lb not in vocab_labels:
            log(f"warning: figure label not in vocabulary, its figure will be skipped: {lb!r}")

    global RUNNER
    runner = Runner()
    RUNNER = runner
    hard_deadline = t_wall + SANDBOX_WALL_S - WALL_MARGIN_S

    meta_design = dict(fam=[s[1] for s in SCREENS], orient=[s[2] for s in SCREENS],
                       names=[s[0] for s in SCREENS], kind=[s[3] for s in SCREENS])
    Kd_design = np.array([J - 1 if k == "std" else (J if k == "T" else J + 1) for (_, _, _, k, J) in SCREENS])

    # ---- timing run (plan 17), simulated data only
    q_t = Xz_pilot.shape[1] + 6
    t_tim0 = time.time()
    try:
        tim = runner.run(((("timing", m, j), dict(task="timing", model=m, meta=meta_design, Kd=Kd_design, n=160,
                                                   q=q_t, idx=j + (0 if m == "k1" else 100)))
                          for m in ("k1", "L") for j in range(10)),
                         deadline=min(hard_deadline, t_tim0 + TIMING_WALL_S))
    except BudgetStop as err:
        raise BudgetStop(f"Timing run (20 simulated fits, n = 160) did not finish within {TIMING_WALL_S:.0f} s wall "
                         f"on {runner.nw} workers. Stopped before any real fit; returns to the lab head.",
                         dict(stage="timing", workers=runner.nw, **err.info)) from None
    tim_wall = time.time() - t_tim0
    t1 = float(np.mean([v["cpu"] for k, v in tim.items() if k[1] == "k1"]))
    tL = float(np.mean([v["cpu"] for k, v in tim.items() if k[1] == "L"]))
    # effective parallelism measured on the timing batch (CPU seconds per wall second)
    par_eff = max(1.0, float(sum(v["cpu"] for v in tim.values())) / max(tim_wall, 1e-6))
    P_grid, refit_k, drop_c, n_null = len(PROFILE_GRID), K_FOLDS, False, N_NULL
    proj = project_cpu_h(t1, tL, P_grid, refit_k, drop_c, n_null)
    cuts = dict(a=0, b=0, c=0, d=0)
    log(f"timing: 1+Z+C {t1:.1f} CPU s, model L {tL:.1f} CPU s; projected {proj:.1f} CPU h")
    if proj > CPU_H_LIMIT:
        P_grid, cuts["a"] = len(PROFILE_GRID_CUT), 1
        proj = project_cpu_h(t1, tL, P_grid, refit_k, drop_c, n_null)
    if proj > CPU_H_LIMIT:
        refit_k, cuts["b"] = 3, 1
        proj = project_cpu_h(t1, tL, P_grid, refit_k, drop_c, n_null)
    if proj > CPU_H_LIMIT:
        drop_c, cuts["c"] = True, 1
        proj = project_cpu_h(t1, tL, P_grid, refit_k, drop_c, n_null)
    if proj > CPU_H_LIMIT:
        n_null, cuts["d"] = 25, 1
        proj = project_cpu_h(t1, tL, P_grid, refit_k, drop_c, n_null)
    log(f"timing cuts {cuts}; projected after cuts {proj:.1f} CPU h")
    res.update({"timing_t1_cpu_s": t1, "timing_tL_cpu_s": tL, "timing_projected_cpu_h": proj,
                "timing_cut_a": float(cuts["a"]), "timing_cut_b": float(cuts["b"]),
                "timing_cut_c": float(cuts["c"]), "timing_cut_d": float(cuts["d"])})
    if proj > CPU_H_LIMIT:
        # end state fixed before any real fit (lab head m4): stop and return to the lab head
        raise BudgetStop(f"Projected cost {proj:.1f} CPU h exceeds {CPU_H_LIMIT} after cuts (a) to (d). "
                         "Stopped before any real fit; returns to the lab head.",
                         dict(stage="cpu_limit", timing_t1_cpu_s=t1, timing_tL_cpu_s=tL, projected_cpu_h=proj,
                              cuts=cuts, workers=runner.nw, parallelism_effective=par_eff))
    # sandbox wall gate (fix round 1): same end state as m4, applied to the sandbox wall budget.
    # The plan's cut order is not extended; if the planned run does not fit, nothing real is fitted.
    proj_wall_s = proj * 3600.0 / par_eff
    remaining_s = hard_deadline - time.time()
    log(f"timing batch wall {tim_wall:.1f} s, effective parallelism {par_eff:.2f}; projected wall "
        f"{proj_wall_s:.0f} s against {remaining_s:.0f} s left of the {SANDBOX_WALL_S:.0f} s sandbox budget")
    if proj_wall_s > remaining_s:
        raise BudgetStop(f"Projected wall time {proj_wall_s:.0f} s ({proj:.2f} CPU h at effective parallelism "
                         f"{par_eff:.2f}) exceeds the {remaining_s:.0f} s left in the sandbox budget. "
                         "Stopped before any real fit; returns to the lab head.",
                         dict(stage="wall_budget", timing_t1_cpu_s=t1, timing_tL_cpu_s=tL, projected_cpu_h=proj,
                              projected_wall_s=proj_wall_s, remaining_wall_s=remaining_s, cuts=cuts,
                              workers=runner.nw, parallelism_effective=par_eff, timing_wall_s=tim_wall))
    runner.deadline = hard_deadline
    rec_grid = PROFILE_GRID if P_grid == len(PROFILE_GRID) else PROFILE_GRID_CUT

    # ---- code check (plan 7): k = 0, no penalty, one screen against statsmodels OrderedModel
    # (one short fit, run before the long recovery loop so that a failure costs minutes)
    y0 = ycat[:, 0]
    okc = y0 >= 0
    spec_cc = dict(D=0, codes=np.zeros((1, 0), int), corr=False, groups=[([0], "none")], rho_fixed=None)
    eng_cc = Engine(spec_cc, y0[okc][:, None], Xz_pilot[okc], None, [Kc[0]], pen_b=None, pen_l=None)
    r_cc = _optimize(eng_cc, eng_cc.start(SEED_STARTS[0]), tight=True)
    om_cc = OrderedModel(y0[okc], Xz_pilot[okc], distr="logit").fit(method="bfgs", maxiter=20000, disp=False, gtol=1e-9)
    res["code_check_llf_diff"] = float(abs(r_cc["pl"] - om_cc.llf))
    log(f"code check: own {r_cc['pl']:.6f}, OrderedModel {om_cc.llf:.6f}")
    if res["code_check_llf_diff"] > 1e-4:
        raise RuntimeError(f"code check failed: log-likelihood difference {res['code_check_llf_diff']:.2e} > 1e-4")

    # checkpoint round trip on a typical task result (fails here, not after hours)
    probe = dict(conv=True, n=np.array([1, 0]), joint=np.array([-1.5, np.nan]), marg={3: np.ones((2, 2))},
                 st=dict(thr=[np.array([0.1, 0.2])], rho=-0.25, Lam=np.zeros((1, 0))), lsum=dict(boundary=False))
    back = unpack(pack(probe))
    if not (back["conv"] and np.isnan(back["joint"][1]) and back["marg"][3].shape == (2, 2)
            and back["st"]["Lam"].shape == (1, 0) and back["st"]["rho"] == -0.25 and not back["lsum"]["boundary"]):
        raise RuntimeError("checkpoint pack/unpack round trip failed")

    # ---- recovery checks (plan 9.4), simulated data only
    def gen_recov():
        arms = [("l08", "L", 0.8, SEED_RECOV_L08, (-0.3, 0.0, 0.3)),
                ("l04", "L", 0.4, SEED_RECOV_L04, (-0.3, 0.0, 0.3)),
                ("noP_l04", "LnoP", 0.4, SEED_RECOV_NOP, (-0.3, 0.0)),
                ("noWTP_l04", "LnoWTP", 0.4, SEED_RECOV_NOWTP, (-0.3, 0.0))]
        for arm, model, load, seed, rhos in arms:
            for ri, rho in enumerate(rhos):
                tag = {-0.3: "m03", 0.0: "0", 0.3: "p03"}[rho]
                for j in range(N_RECOV):
                    yield (("recov", arm, rho, j),
                           dict(task="recov", model=model, meta=meta_design, Kd=Kd_design, n=PILOT_N, load=load,
                                rho=rho, seed=seed, idx=ri * N_RECOV + j, grid=rec_grid,
                                unit=f"recov_{arm}_{tag}_P{len(rec_grid)}_{j:03d}"))
    rec = runner.run(gen_recov())
    recov_pass = {}
    for arm, rhos in (("l08", (-0.3, 0.0, 0.3)), ("l04", (-0.3, 0.0, 0.3)),
                      ("noP_l04", (-0.3, 0.0)), ("noWTP_l04", (-0.3, 0.0))):
        ok_all = True
        for rho in rhos:
            rr = [v for k, v in rec.items() if k[1] == arm and k[2] == rho and v["conv"]]
            if not rr:
                raise RuntimeError(f"recovery arm {arm} rho {rho}: no converged set")
            est = np.array([v["rho"] for v in rr])
            cover = float(np.mean([v["lo"] <= rho <= v["hi"] for v in rr]))
            bias = float(est.mean() - rho)
            tag = {-0.3: "m03", 0.0: "0", 0.3: "p03"}[rho]
            res[f"recov_{arm}_bias_{tag}"] = bias
            res[f"recov_{arm}_cover_{tag}"] = cover
            res[f"recov_{arm}_n_used_{tag}"] = float(len(rr))
            if rho == 0.0 and arm in ("l08", "l04"):
                res[f"recov_{arm}_rho0_est_q05"] = float(np.quantile(est, 0.05, method="linear"))
                res[f"recov_{arm}_rho0_est_q95"] = float(np.quantile(est, 0.95, method="linear"))
            ok_all = ok_all and abs(bias) <= 0.1 and cover >= 0.80
        recov_pass[arm] = ok_all
    res["recov_L_pass"] = float(recov_pass["l08"] and recov_pass["l04"])
    res["recov_noP_pass"] = float(recov_pass["noP_l04"])
    res["recov_noWTP_pass"] = float(recov_pass["noWTP_l04"])
    log("recovery pass:", recov_pass)

    # ---- folds (plan 8.1)
    folds = np.zeros((N_REPEATS, N), int)
    for r in range(N_REPEATS):
        fd = assign_folds(list(range(N)), bands["educ"], np.random.default_rng(SEED_FOLDS + r), K_FOLDS)
        folds[r] = [fd[i] for i in range(N)]

    # ---- full-pilot fits: null generating model, model L family, E + R, 1 + Z + C
    X_zc_pilot = make_X([zraw, main_d["C_all"]], all_idx, all_idx)[0]
    full_specs = [("M0Z", "k0", Xz_pilot, False), ("L", "L", Xz_pilot, False), ("L_svd", "L_svd", Xz_pilot, False),
                  ("LnoP", "LnoP", Xz_pilot, False), ("LnoWTP", "LnoWTP", Xz_pilot, False),
                  ("ER", "ER", Xz_pilot, False), ("K1ZC", "k1", X_zc_pilot, True)]
    full = runner.run(((("full", nm), dict(task="full", model=md, meta=meta, Y=ycat, X=X, K=Kc, seeds=SEED_STARTS, eap=eap,
                                           unit=f"full_{nm}"))
                       for nm, md, X, eap in full_specs))
    for nm, _, _, _ in full_specs:
        res[f"fullfit_conv_{nm}"] = float(full[("full", nm)]["conv"])

    # ---- 4. null model first (plan 6): simulate from 0 + Z with specific factors, run R1 pipeline
    spec_null = build_spec("k0", meta)
    st_null = full[("full", "M0Z")]["st"]
    st_null_sim = dict(st_null)
    null_ss = np.random.SeedSequence(SEED_NULL).spawn(N_NULL)   # child j for null set j (same children under cut d)
    miss_mask = ycat < 0
    R1PAIR = [("k0", "ZC", False), ("k1", "ZC", False)]
    null_data = []
    for j in range(n_null):
        rng_null = np.random.default_rng(null_ss[j])
        Ys = simulate_y(spec_null, st_null_sim, Xz_pilot, Kc, rng_null, miss=miss_mask)
        opt_s = np.full_like(opt, -1)
        for s in range(S):
            for c in range(Kc[s]):
                members = np.where(maps[s] == c)[0]
                cells = np.where(Ys[:, s] == c)[0]
                if len(cells):
                    opt_s[cells, s] = members[rng_null.integers(0, len(members), len(cells))]
        kindv = np.asarray(meta["kind"])
        never_s = (opt_s == (Kd[None, :] - 1)) & np.isin(kindv, ["T", "D"])[None, :] & (opt_s >= 0)
        null_data.append(make_data(opt_s, never_s, Kd, maps, Kc, Ys, zraw, meta))
    null_fi = {}

    def gen_null():
        for j, dj in enumerate(null_data):
            yield from gen_heldout(f"null{j}", dj, R1PAIR, folds, [0], null_fi)
    null_out = runner.run(gen_null())
    null_gains = []
    for j in range(n_null):
        a = collect(null_out, null_fi, f"null{j}", "k1|ZC", N, 1)
        b = collect(null_out, null_fi, f"null{j}", "k0|ZC", N, 1)
        G, _ = contrast(a, b)
        null_gains.append(agg_gain(G, range(7)))
    null_gains = np.array(null_gains)
    if not np.all(np.isfinite(null_gains)):
        raise RuntimeError("non-finite null gain")
    res["null_r1_gain_mean"] = float(null_gains.mean())
    res["null_r1_gain_q95"] = float(np.quantile(null_gains, 0.95, method="linear"))
    l_r, u_r, cov_r = os_ci(n_null)
    srt = np.sort(null_gains)
    res["null_r1_gain_q95_ci_low"] = float(srt[l_r - 1])
    res["null_r1_gain_q95_ci_high"] = float(srt[u_r - 1]) if u_r is not None else SENTINEL_INF
    res["null_q95_ci_high_infinite"] = float(u_r is None)
    res["null_q95_ci_rank_l"] = float(l_r)
    res["null_q95_ci_rank_u"] = float(u_r) if u_r is not None else SENTINEL_INF
    res["null_q95_ci_coverage"] = float(cov_r)
    res["null_n_sets"] = float(n_null)
    log("null gains:", res["null_r1_gain_mean"], res["null_r1_gain_q95"])

    # ---- model L bootstrap and profile inputs (plan 9.1)
    lb_ss = np.random.SeedSequence(SEED_LBOOT).spawn(BB_LBOOT)   # child b for resample b, shared by the 4 variants
    lb_idx = np.array([np.random.default_rng(lb_ss[b]).integers(0, N, size=N) for b in range(BB_LBOOT)])
    L_VARIANTS = ["L", "L_svd", "LnoP", "LnoWTP"]

    def gen_lboot():
        for v in L_VARIANTS:
            for b in range(BB_LBOOT):
                idx = lb_idx[b]
                Yb, Kb, _ = fold_merge(ycat[idx], Kc, np.arange(N))
                yield (("lboot", v, b), dict(task="lboot", model=v, meta=meta, Y=Yb, X=Xz_pilot[idx], K=Kb,
                                              warm=full[("full", v)]["st"], unit=f"lboot_{v}_{b:04d}"))
        for v in ("L", "L_svd"):
            for j, rg in enumerate(PROFILE_GRID):
                yield (("lprof", v, j), dict(task="lprof", model=v, meta=meta, Y=ycat, X=Xz_pilot, K=Kc,
                                              rho=float(rg), warm=full[("full", v)]["st"],
                                              unit=f"lprof_{v}_P{len(PROFILE_GRID)}_{j:02d}"))

    # ---- held-out runs: primary and sensitivities (plan 8, 21)
    PRIMARY = [("k0", "ZC", True), ("k1", "ZC", True), ("k2", "ZC", False), ("k3", "ZC", False),
               ("ER", "Z", False), ("R", "Z", False), ("E", "Z", False), ("EpR", "Z", False),
               ("ER_svd", "Z", False), ("R_svd", "Z", False), ("E_svd", "Z", False), ("EpR_svd", "Z", False),
               ("RP", "ZCm", False), ("k0", "ZCm", False), ("k1", "ZCm", False)]
    SIX = [("k0", "ZC", False), ("k1", "ZC", False), ("ER", "Z", False), ("R", "Z", False),
           ("E", "Z", False), ("EpR", "Z", False)]
    reps = list(range(N_REPEATS))
    fi_all = {}

    def gen_main():
        yield from gen_lboot()
        yield from gen_heldout("main", main_d, PRIMARY, folds, reps, fi_all)
        yield from gen_heldout("w", main_d, SIX, folds, reps, fi_all, w=w_norm)
        yield from gen_heldout("rq", main_d, SIX, folds, reps, fi_all, rows=~rq_drop)
        yield from gen_heldout("thA", main_d, [("k1", "ZC", False)], folds, reps, fi_all, thetaA=True)
        yield from gen_heldout("church", church_d, R1PAIR, folds, reps, fi_all)
        yield from gen_heldout("ridge5", main_d, R1PAIR, folds, reps, fi_all, pen_b=5.0)
        yield from gen_heldout("dalt", dalt_d, R1PAIR, folds, reps, fi_all)
        if not drop_c:
            yield from gen_heldout("ridge1", main_d, R1PAIR, folds, reps, fi_all, pen_b=1.0)
            yield from gen_heldout("c10", c10_d, R1PAIR, folds, reps, fi_all)

    out = runner.run(gen_main())
    log(f"main run done after {(time.time() - t_wall) / 3600:.2f} wall hours")

    def store(label, mk):
        return collect(out, fi_all, label, mk, N, N_REPEATS)

    st_main = {m + "|" + c: store("main", m + "|" + c) for m, c, _ in PRIMARY}
    res["n_fold_fits_nonconverged"] = float(sum(v["nfail"] for v in st_main.values()))

    rng_b = np.random.default_rng(SEED_BOOT)
    boot_idx = rng_b.integers(0, N, size=(B_BOOT, N))
    counts = np.zeros((B_BOOT, N))
    for b in range(B_BOOT):
        counts[b] = np.bincount(boot_idx[b], minlength=N)
    ALL = list(range(7))

    def gain(name, A, B, fams=ALL, w=None, minus=False):
        G, d = contrast(A, B, minus=minus)
        pt = agg_gain(G, fams, w)
        bt = boot_agg(G, fams, counts if w is None else counts, w)
        lo, hi = ci90(bt)
        res[name] = pt
        res[name + "_ci_low"] = lo
        res[name + "_ci_high"] = hi
        return G, d

    # ---- 6. R1 (plan 10)
    G1, d1 = gain("r1_gain_mean", st_main["k1|ZC"], st_main["k0|ZC"])
    res["r1_gain_ci_low"] = res.pop("r1_gain_mean_ci_low")
    res["r1_gain_ci_high"] = res.pop("r1_gain_mean_ci_high")
    res["r1_gain_repeat_sd"] = float(np.std([agg_gain(d1[r].T, ALL) for r in range(N_REPEATS)], ddof=1))
    g_i = person_gains(G1, ALL)
    gf = g_i[np.isfinite(g_i)]
    res["r1_n_units"] = float(len(gf))
    p, ut, sk, ku = test_mean_zero(gf)
    res.update({"r1_p": p, "r1_ttest_used": float(ut), "r1_skew": sk, "r1_kurt": ku})
    res["r1_gain_person_sd"] = float(np.std(gf, ddof=1))
    for qn, qv in (("q10", 0.10), ("q50", 0.50), ("q90", 0.90)):
        res[f"r1_gain_person_{qn}"] = float(np.quantile(gf, qv, method="linear"))
    res["r1_share_positive"] = float(np.mean(gf > 0))
    fam_p = []
    for fi, f in enumerate(FAMILIES):
        res[f"r1_gain_fam_{f}"] = agg_gain(G1, [fi])
        res[f"r1_gain_fam_{f}_ci_low"], res[f"r1_gain_fam_{f}_ci_high"] = ci90(boot_agg(G1, [fi], counts))
        pf, utf, _, _ = test_mean_zero(G1[:, fi])
        res[f"r1_fam_{f}_ttest_used"] = float(utf)
        fam_p.append(pf)
    for f, pb in zip(FAMILIES, multipletests(fam_p, alpha=0.05, method="fdr_bh")[1]):
        res[f"r1_p_fam_{f}_bh"] = float(pb)
    noTD = [FAMILIES.index(f) for f in ("U", "P", "V", "M", "X")]
    res["r1_gain_noTD"] = agg_gain(G1, noTD)
    res["r1_gain_noTD_ci_low"], res["r1_gain_noTD_ci_high"] = ci90(boot_agg(G1, noTD, counts))
    res["h1n_equiv"] = float(res["r1_gain_ci_low"] >= -DELTA and res["r1_gain_ci_high"] <= DELTA)
    res["n_families_heldout"] = 7.0

    # benchmarks, calibration and spread (plan 8.2, 8.5)
    mr = {m: marg_rows(out, fi_all, "main", m + "|ZC", main_d, N_REPEATS) for m in ("k0", "k1")}
    for m in ("k0", "k1"):
        R = mr[m]
        res[f"logscore_row_{m}"] = float(np.mean([d["rls"].mean() for d in R]))
        res[f"crps_{m}"] = float(np.mean([d["crps"].mean() for d in R]))
        res[f"calib_slope_{m}"] = float(np.mean([calib_slope(d["lp"], d["obs"], np.ones(len(d["obs"]))) for d in R]))
        res[f"ece_{m}"] = float(np.mean([ece_w(d, np.ones(len(d["ep"]))) for d in R]))
    sb = {"k0": np.zeros(B_BOOT), "k1": np.zeros(B_BOOT)}
    eb = {"k0": np.zeros(B_BOOT), "k1": np.zeros(B_BOOT)}

    def cal_block(m, blk):
        v = np.zeros(2 * CAL_BLOCK)
        for j in range(CAL_BLOCK):
            cb_ = counts[blk * CAL_BLOCK + j]
            v[j] = np.mean([calib_slope(d["lp"], d["obs"], cb_[d["pid"]]) for d in mr[m]])
            v[CAL_BLOCK + j] = np.mean([ece_w(d, cb_[d["epid"]]) for d in mr[m]])
        return v

    for blk in range(B_BOOT // CAL_BLOCK):
        if time.time() > hard_deadline:
            raise BudgetStop(f"wall deadline reached in the calibration bootstrap at block {blk}",
                             dict(stage="calib_boot", block=blk))
        for m in ("k0", "k1"):
            v = np.asarray(factoryplot.unit(f"calboot_{m}_n{CAL_BLOCK}_{blk:03d}",
                                            lambda m=m, blk=blk: cal_block(m, blk)), dtype=float).ravel()
            sb[m][blk * CAL_BLOCK:(blk + 1) * CAL_BLOCK] = v[:CAL_BLOCK]
            eb[m][blk * CAL_BLOCK:(blk + 1) * CAL_BLOCK] = v[CAL_BLOCK:]
    for m in ("k0", "k1"):
        res[f"calib_slope_{m}_ci_low"], res[f"calib_slope_{m}_ci_high"] = ci90(sb[m])
    res["ece_diff"] = res["ece_k1"] - res["ece_k0"]
    res["ece_diff_ci_low"], res["ece_diff_ci_high"] = ci90(eb["k1"] - eb["k0"])
    res["h4_equiv"] = float(res["calib_slope_k1_ci_low"] >= 0.9 and res["calib_slope_k1_ci_high"] <= 1.1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        lper = np.nanmean(np.nanmean(st_main["k1|ZC"]["L"], axis=0), axis=0)
    lper = lper[np.isfinite(lper)]
    res["logscore_person_k1_sd"] = float(np.std(lper, ddof=1))
    res["logscore_person_k1_q10"] = float(np.quantile(lper, 0.10, method="linear"))
    res["logscore_person_k1_q90"] = float(np.quantile(lper, 0.90, method="linear"))

    # k* (fixed sequence, card stopping rule)
    gain("kstep_12_gain", st_main["k2|ZC"], st_main["k1|ZC"])
    res["kstep_12_ci_low"] = res.pop("kstep_12_gain_ci_low")
    res["kstep_12_ci_high"] = res.pop("kstep_12_gain_ci_high")
    gain("kstep_23_gain", st_main["k3|ZC"], st_main["k2|ZC"])
    res["kstep_23_ci_low"] = res.pop("kstep_23_gain_ci_low")
    res["kstep_23_ci_high"] = res.pop("kstep_23_gain_ci_high")
    steps = [(res["r1_gain_ci_low"], res["r1_gain_ci_high"]), (res["kstep_12_ci_low"], res["kstep_12_ci_high"]),
             (res["kstep_23_ci_low"], res["kstep_23_ci_high"])]
    k_star, h5 = 3, 0
    for j, (lo, hi) in enumerate(steps):
        if lo > DELTA:
            continue
        if lo >= -DELTA and hi <= DELTA:
            k_star, h5 = j, 1
        elif hi < -DELTA:
            k_star = j
        else:
            k_star = -1
        break
    res["k_star"] = float(k_star)
    res["h5_equiv"] = float(h5)

    # ---- R2 (plan 9.5): G_E, G_R, G_minus and S-VD repeats
    PV = [FAMILIES.index("P"), FAMILIES.index("V")]
    r2_tests = {}
    for suf in ("", "_svd"):
        GE, _ = gain("g_e" + suf, st_main["ER" + suf + "|Z"], st_main["R" + suf + "|Z"])
        GR, _ = gain("g_r" + suf, st_main["ER" + suf + "|Z"], st_main["E" + suf + "|Z"])
        GM, _ = gain("g_minus" + suf, st_main["ER" + suf + "|Z"], st_main["EpR" + suf + "|Z"], fams=PV, minus=True)
        if suf == "":
            r2_tests["g_e"] = test_mean_zero(person_gains(GE, ALL))
            r2_tests["g_r"] = test_mean_zero(person_gains(GR, ALL))
            r2_tests["g_minus"] = test_mean_zero(person_gains(GM, PV))
    for k_, v_ in r2_tests.items():
        res[f"{k_}_ttest_used"] = float(v_[1])

    # R2b (plan 9.6)
    gain("r2b_A", st_main["RP|ZCm"], st_main["k0|ZCm"])
    gain("r2b_B", st_main["k1|ZCm"], st_main["RP|ZCm"])

    # ---- model L, F1 and F2 (plan 9.1)
    lb_res = {v: [out[("lboot", v, b)] for b in range(BB_LBOOT)] for v in L_VARIANTS}
    name_of = {"L": "rho_L", "L_svd": "rho_L_svd", "LnoP": "rho_L_noP", "LnoWTP": "rho_L_noWTP"}
    rho_boot = {}
    for v in L_VARIANTS:
        nm = name_of[v]
        fl = full[("full", v)]
        res[nm] = float(fl["st"]["rho"])
        conv = [r for r in lb_res[v] if r["conv"]]
        n_drop = BB_LBOOT - len(conv)
        rb = np.array([r["rho"] for r in conv])
        rho_boot[v] = rb
        res[nm + "_ci_low"], res[nm + "_ci_high"] = ci90(rb)
        res[nm + "_boundary_share"] = float((sum(r["boundary"] for r in conv) + n_drop) / BB_LBOOT)
        res[nm + "_n_dropped"] = float(n_drop)
        res[nm + "_mle_abs_gt_099"] = float(abs(res[nm]) > 0.99)
        if v == "L":
            res["rho_L_n_dropped"] = float(n_drop)
            res["rho_L_n_boot_used"] = float(len(conv))
            res["fplus_low_loading_share"] = float(sum(r["fp_low"] for r in conv) / BB_LBOOT)
            res["fplus_loading_mean"] = float(fl["lsum"]["fp_mean"])
            res["fminus_loading_mean"] = float(fl["lsum"]["fm_mean"])
            res["fplus_loading_mean_ci_low"], res["fplus_loading_mean_ci_high"] = ci90([r["fp_mean"] for r in conv])
            res["fminus_loading_mean_ci_low"], res["fminus_loading_mean_ci_high"] = ci90([r["fm_mean"] for r in conv])
        if v in ("L", "L_svd"):
            pls = [out[("lprof", v, j)]["pl"] for j in range(len(PROFILE_GRID))]
            lo, hi = profile_ci(fl["st"]["rho"], fl["pl"], PROFILE_GRID, pls)
            res[nm + "_prof_ci_low"], res[nm + "_prof_ci_high"] = lo, hi
            bl, bh = res[nm + "_ci_low"], res[nm + "_ci_high"]
            res[nm + "_boot_prof_agree"] = float((bh < 0 and hi < 0) or (bl > 0 and lo > 0))
    res.pop("rho_L_svd_n_dropped", None)
    res["er_rotation_width_deg"] = rotation_width(full[("full", "ER")]["st"]["Lam"], orient_arr)
    rL = res["rho_L"]
    share_other = float(np.mean(rho_boot["L"] > 0)) if rL < 0 else float(np.mean(rho_boot["L"] < 0))
    p_rho = min(1.0, 2.0 * share_other)

    # ---- r_V same-construct contrast (plan 9.3)
    pall = np.where(opt >= 0, opt / (Kd[None, :] - 1.0), np.nan)
    names = meta["names"]
    wta_c = [j for j, n in enumerate(names) if n.startswith("WTA")]
    wtp_c = [j for j, n in enumerate(names) if n.startswith("WTP")]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        mwta = np.nanmean(pall[:, wta_c], axis=1)
        mwtp = np.nanmean(pall[:, wtp_c], axis=1)
    inV = np.isfinite(mwta) & np.isfinite(mwtp)
    res["r_V_n_units"] = float(inV.sum())
    Zd = sm.add_constant(Xz_pilot, has_constant="add")
    ea = sm.OLS(mwta[inV], Zd[inV]).fit().resid
    ep = sm.OLS(mwtp[inV], Zd[inV]).fit().resid
    ska, skp = float(stats.skew(ea, bias=False)), float(stats.skew(ep, bias=False))
    use_pearson = abs(ska) <= 1.0 and abs(skp) <= 1.0
    res.update({"r_V_resid_skew_wta": ska, "r_V_resid_skew_wtp": skp, "r_V_pearson_used": float(use_pearson)})

    def corr_fn(a, b):
        return float(np.corrcoef(a, b)[0, 1]) if use_pearson else float(stats.spearmanr(a, b)[0])

    res["r_V"] = corr_fn(ea, ep)
    rvb = np.zeros(B_BOOT)
    for b in range(B_BOOT):
        ids = boot_idx[b][inV[boot_idx[b]]]
        Zb = Zd[ids]
        ra = mwta[ids] - Zb @ np.linalg.lstsq(Zb, mwta[ids], rcond=None)[0]
        rp = mwtp[ids] - Zb @ np.linalg.lstsq(Zb, mwtp[ids], rcond=None)[0]
        rvb[b] = corr_fn(ra, rp)
    res["r_V_ci_low"], res["r_V_ci_high"] = ci90(rvb)
    rvf = rvb[np.isfinite(rvb)]
    p_rv = min(1.0, 2.0 * float(np.mean(rvf > 0) if res["r_V"] < 0 else np.mean(rvf < 0)))
    bh = multipletests([r2_tests["g_e"][0], r2_tests["g_r"][0], r2_tests["g_minus"][0], p_rho, p_rv],
                       alpha=0.05, method="fdr_bh")[1]
    for nm, pv in zip(("g_e", "g_r", "g_minus", "rho", "r_V"), bh):
        res[f"r2_p_bh_{nm}"] = float(pv)

    # ---- 8. group mandate (plan 12)
    eap1 = full[("full", "K1ZC")]["eap"][:, 0]
    for nm in ("educ", "age", "sex", "income"):
        res[f"grp_eta_{nm}"] = corr_ratio(eap1, bands[nm])
    for j, c in enumerate(("c1", "c2", "c3", "c4", "c5")):
        cc = main_d["C_all"][:, j]
        ok_ = np.isfinite(cc)
        res[f"r2c_corr_{c}"] = float(np.corrcoef(eap1[ok_], cc[ok_])[0, 1]) if np.std(cc[ok_]) > 0 else 0.0
    r4p = []
    for nm, nb in (("educ", 3), ("age", 3), ("sex", 2), ("income", 3)):
        r4p.append(r4_block(nm, bands[nm], nb, g_i, res))
    for nm, ph in zip(("educ", "age", "sex", "income"), multipletests(r4p, alpha=0.10, method="holm")[1]):
        res[f"r4_{nm}_p_holm"] = float(ph)
    res["h6_equiv"] = float(all(res[f"r4_{nm}_homog_within_delta"] == 1.0 for nm in ("educ", "age", "sex", "income")))

    # ---- 9. robustness (plan 21)
    for lab in ("w", "rq"):
        sw = {m + "|" + c: store(lab, m + "|" + c) for m, c, _ in SIX}
        wv = w_norm if lab == "w" else None
        tag = "weighted" if lab == "w" else "rq"
        gain(f"r1_gain_{tag}", sw["k1|ZC"], sw["k0|ZC"], w=wv)
        gain(f"g_e_{tag}", sw["ER|Z"], sw["R|Z"], w=wv)
        gain(f"g_r_{tag}", sw["ER|Z"], sw["E|Z"], w=wv)
        gain(f"g_minus_{tag}", sw["ER|Z"], sw["EpR|Z"], fams=PV, w=wv, minus=True)
    gain("r1_gain_thetaA", store("thA", "k1|ZC"), st_main["k0|ZC"])
    gain("r1_gain_church", store("church", "k1|ZC"), store("church", "k0|ZC"))
    gain("r1_gain_ridge5", store("ridge5", "k1|ZC"), store("ridge5", "k0|ZC"))
    gain("r1_gain_Dalt", store("dalt", "k1|ZC"), store("dalt", "k0|ZC"))
    if not drop_c:
        gain("r1_gain_ridge1", store("ridge1", "k1|ZC"), store("ridge1", "k0|ZC"))
        gain("r1_gain_collapse10", store("c10", "k1|ZC"), store("c10", "k0|ZC"))
    else:
        for nm in ("r1_gain_ridge1", "r1_gain_collapse10"):
            for sfx in ("", "_ci_low", "_ci_high"):
                res[nm + sfx] = SENTINEL_CUT
    res["robust_items_9_10_dropped"] = float(drop_c)

    # refit check (plan 8.4, F3, descriptive)
    ref_ss = np.random.SeedSequence(SEED_REFIT).spawn(BF_REFIT + 1)   # child b: replicate b; child Bf: width resampling
    ref_sets = []
    for b in range(BF_REFIT):
        rng_rb = np.random.default_rng(ref_ss[b])
        idx = rng_rb.integers(0, N, N)
        fd = assign_folds(np.unique(idx).tolist(), bands["educ"], rng_rb, refit_k)
        ref_sets.append((idx, np.array([fd[i] for i in idx])[None, :]))
    ref_fi = {}
    ref_lab = [f"refit{b}K{refit_k}" for b in range(BF_REFIT)]

    def gen_ref():
        for b, (idx, fo) in enumerate(ref_sets):
            yield from gen_heldout(ref_lab[b], subset_data(main_d, idx), R1PAIR, fo, [0], ref_fi, kfolds=refit_k)
    ref_out = runner.run(gen_ref())
    ref_g = np.array([agg_gain(contrast(collect(ref_out, ref_fi, ref_lab[b], "k1|ZC", N, 1),
                                        collect(ref_out, ref_fi, ref_lab[b], "k0|ZC", N, 1))[0], ALL)
                      for b in range(BF_REFIT)])
    rng_ref = np.random.default_rng(ref_ss[BF_REFIT])
    ref_g = ref_g[np.isfinite(ref_g)]
    width0 = res["r1_gain_ci_high"] - res["r1_gain_ci_low"]
    lo, hi = ci90(ref_g)
    res["r1_refit_width_ratio"] = float((hi - lo) / width0)
    ratios = []
    for _ in range(1000):
        rs = ref_g[rng_ref.integers(0, len(ref_g), len(ref_g))]
        a_, b_ = ci90(rs)
        ratios.append((b_ - a_) / width0)
    res["r1_refit_width_ratio_q05"], res["r1_refit_width_ratio_q95"] = ci90(ratios)
    res["refit_folds_k"] = float(refit_k)
    res["n_nonfinite_gains"] = float(NONFINITE["n"])

    # ---- 11. results: every key number of the plan must be present and finite
    required = required_keys()
    missing = [k for k in required if k not in res]
    if missing:
        raise RuntimeError("key numbers not computed: " + ", ".join(missing))
    bad = [k for k, v in res.items() if not np.isfinite(v)]
    if bad:
        raise RuntimeError("non-finite numbers: " + ", ".join(bad))
    numbers = {k: float(v) for k, v in res.items()}
    with open(os.path.join(OUT_DIR, "numbers_backup.json"), "w") as fh:
        json.dump(numbers, fh, indent=1, sort_keys=True)

    # ---- 10. figures (labels from vocabulary.csv); a figure failure must not lose the numbers
    figs = [
        ("r1_gain_hist", "hist", gf, None, ("Per-person gain (nats per held-out screen)", "Number of persons"),
         "r1_n_units", "R1 per-person gain, 1 + Z + C over 0 + Z + C"),
        ("r1_family_bars", "bar", list(FAMILIES), [res[f"r1_gain_fam_{f}"] for f in FAMILIES],
         ("Held-out family", "Mean gain (nats per held-out screen)"), "n_families_heldout", "R1 gain per held-out family"),
        ("rho_L_bootstrap", "hist", rho_boot["L"], None, ("corr(F+, F-)", "Number of bootstrap replicates"),
         "rho_L_n_boot_used", "Model L rho, refit bootstrap replicates"),
        ("r_V_scatter", "scatter", ea, ep, ("WTA mean p residual on Z", "WTP mean p residual on Z"),
         "r_V_n_units", "WTA against WTP, residuals on Z"),
    ]
    for name, kind, x, y, labels, nkey, title in figs:
        if not all(lb in vocab_labels for lb in labels):
            log(f"figure {name} skipped: label not in vocabulary {labels}")
            continue
        try:
            factoryplot.figure(name, kind, x, y=y, labels=labels, n_inferential=nkey, title=title)
        except Exception as err:
            log(f"figure {name} failed: {err!r}")

    factoryplot.results(numbers)
    log(f"done after {(time.time() - t_wall) / 3600:.2f} wall hours; {len(numbers)} numbers written")


if __name__ == "__main__":
    try:
        main()
    except BudgetStop as err:
        info = dict(err.info)
        info["message"] = str(err)
        try:
            with open(os.path.join(OUT_DIR, "budget_stop.json"), "w") as fh:
                json.dump(info, fh, indent=1, sort_keys=True, default=str)
        except Exception:
            pass
        import sys
        print("BudgetStop: " + str(err), file=sys.stderr, flush=True)
        print("BudgetStop info: " + json.dumps(info, sort_keys=True, default=str), file=sys.stderr, flush=True)
        if RUNNER is not None:
            RUNNER.terminate()
        os._exit(3)
