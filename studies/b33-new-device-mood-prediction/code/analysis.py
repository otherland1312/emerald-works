#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B33 analysis script (stage 5, exploratory; nothing here is confirmatory).

Task:      analysis_script, project labB-b33, card B33 rev 3, run r20261114103403-81feef;
           fix round 1 in run r20261114105520-5d3490 (rating-scale contingency, plan 2.2)
Date:      2026-11-14
Fix round 1: the first run stopped because more than 1% of otherwise valid first plays have
           non-integer ratings. Plan section 2.2 fixes what then happens ("non-integer ratings
           switch scoring to a normal censored at 0 and 100. Nothing else changes"), so the script
           now applies that contingency instead of stopping (see the rating-scale check block).
Role:      analyst (statistician); implements the frozen plan analysis/plan.md revision 2
Inputs:    /data/gbe-risk-happiness/subjData.tsv (exploration part, unit column id)
           /job/vocabulary.csv
Outputs:   /out/results.json (factoryplot.results), /out/*.png (factoryplot.figure),
           /out/width_ratios.csv, /out/calibration_verdicts.csv
Checkpoints: /ckpt via factoryplot.unit (parse, fits, synthetic checks, scoring,
           fixed-prior bootstrap, R2-R4, each of the 400 refit replicates)
Seeds (plan): PIT draws default_rng(20261114); derangement default_rng(4242);
           device-cluster bootstrap default_rng(33) (fresh per block);
           refit replicate b default_rng(100000 + b).
Seed (script choice, the plan names none): synthetic checks default_rng(20261115).

The script is long-running. Units are checkpointed; if the sandbox time budget
(FACTORY_SANDBOX_S) runs short, the script stops with a clear message before the
next unit, and a rerun continues from /ckpt. Results are written only when all
400 refit replicates exist (n_refits = 400).

Fix round 2 (run r20261114112723-f2bf35): the previous run stopped on the time budget at refit
60 of 400 (about 29 s per refit, serial). The runner does not resume a run that stops on the
budget, so all work must fit in one sandbox run. Changes, none of which changes an estimand,
a seed, a draw count or a decision rule:
  (a) the R = 400 refit replicates run in parallel worker processes (fork), one replicate per
      task, each seeded only by its own index b as before; results are stored per replicate
      in /ckpt by the main process; worker count from CPU affinity, cgroup CPU quota and
      available memory; BLAS threads are set to 1 so the workers do not oversubscribe;
  (b) the permuted-partner posterior Hperm reuses H's posterior pieces indexed by the
      derangement (the same numbers that a separate core() call on permuted statistics gives);
  (c) core/predict/estep/mstep/n_predict use 1/den once and einsum contractions instead of
      large broadcast temporaries (same algebra, floating-point order only).

Fix round 3 (run r20261114113541-e3d4bf): the run failed with "unit name used twice in one
run: 'refit_0014_v1'". The old probe stored_unit() called factoryplot.unit(name, raise) for
every refit name to see what was in /ckpt; factoryplot registers the name even when compute
raises, so the later store of the same name failed. The probe is gone. The script now calls
factoryplot.unit exactly once per refit name: names that a read-only listing of /ckpt hints
as stored are fetched (or computed serially if the hint is wrong); all other names are
computed in the workers and stored once. No estimand, seed, draw count or rule changed.

REVISE round 1 (run r20261114121653-da5ef5, after critic r20261114121409-fd9343 and lab head
r20261114121621-e4eb79). No planned number, estimand, seed, draw count (B = 2000, R = 400) or
decision rule changed. Every number added below is descriptive, uses the main fit, and needs no refit.
  Stage 5 deviation (recorded on the lab head's instruction): the rating-scale block uses a 1% rule
  that the plan does not contain: if more than 1% of otherwise valid first plays have a non-integer
  rating, the plan 2.2 contingency applies (keep the plays, score with a normal censored at 0 and
  100); at or below 1% those plays are excluded under plan 1.2. Reason: plan 2.2 triggers on any
  non-integer rating; the threshold was set from the rating format only, before any model fit; at
  the observed 55.0% non-integer share it changes nothing (the contingency applies under any
  threshold below 55%).
  Lab head ruling on the sample reading: plan.md:62 ("non-integer ratings switch scoring to a normal
  censored at 0 and 100. Nothing else changes") governs over the general validity rule at
  plan.md:28, so the primary reading keeps plays with non-integer ratings (28,384 valid devices).
  The owner may overrule this reading.
  Added descriptive numbers (no correction, not primary, not in F1):
    chk_fmt_*        non-integer play share and counts per designVersion group;
    rob_fmt_*        h1 gain and I share by play format (all integer vs any non-integer), pooled and
                     per designVersion group, censored-normal scoring, fixed-prior CIs (B = 2000,
                     fresh default_rng(33) per cell, resampling within the cell);
    rob_intpmf_*     integer-only sensitivity: integer test devices scored with the planned
                     interval-censored integer pmf, main fit (no refit on integer-only devices);
    rob_pitx_*       exploratory deviation: pooled PIT summaries of H (k = 1..11) and P (k = 0..11)
                     excluding ratings that equal the cursor start (conditions on the outcome, so
                     uniformity is not the reference; descriptive only).
"""

import os

# BLAS threads: set before numpy is imported (fix round 2). The matrices are 5x5, so BLAS
# threading gives nothing here, and single-threaded BLAS keeps the forked refit workers safe.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import sys
import csv
import json
import time
import math
import re
import hashlib
import warnings
import multiprocessing
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED

import numpy as np
from scipy import stats
from scipy.special import ndtr, logsumexp

import factoryplot

warnings.filterwarnings("ignore", category=RuntimeWarning)

T0 = time.time()
if "FACTORY_SANDBOX_S" not in os.environ:
    raise RuntimeError("FACTORY_SANDBOX_S is not set; the script needs the sandbox time budget")
BUDGET = float(os.environ["FACTORY_SANDBOX_S"])

# ----------------------------------------------------------------------------
# Constants fixed by the plan
# ----------------------------------------------------------------------------
DATASET = "gbe-risk-happiness"
TABLE = f"/data/{DATASET}/subjData.tsv"
VOCAB = "/job/vocabulary.csv"

GAMMAS = np.array([0.05, 0.20, 0.35, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95])
SIGMAS = np.exp(np.linspace(np.log(2.0), np.log(40.0), 12))
NG = 9
NS = 12
B_BOOT = 2000
R_REFIT = 400
SEED_BOOT = 33
SEED_PIT = 20261114
SEED_PERM = 4242
SEED_REFIT_BASE = 100000
SEED_SYNTH = 20261115  # script choice; plan section 4.3 names no seed
N_FIT_MAX = 6000
EM_MAX_MAIN = 60
EM_MAX_REFIT = 15
EM_TOL = 1e-5
LOG2PI = math.log(2.0 * math.pi)
FLOOR = 1e-12
DIAG5 = [100.0, 1.0, 1.0, 1.0, 100.0]
START_GIS = [None, 1, 7]  # profile start, gamma 0.20, gamma 0.90
ITYPE_R = {"I": [0], "IT": [0, 4], "ITR": [0, 3, 4]}

PLAN_COLS = ["id", "data", "dataHdr", "timesPlayed", "designVersion", "nPlays", "age"]
HDR_EXPECT = {0: "nTrial", 2: "certainValue", 3: "winValue", 4: "loseValue",
              6: "choseRisky", 7: "outcome", 9: "happiness", 10: "startValue"}

NEXT_MODELS = ["P", "H", "N1", "N3", "N10", "I", "IT", "ITR", "Hperm", "Ppos", "C"]
FT_MODELS = ["H", "N3", "I", "IT", "ITR"]
PIT_MODELS = ["P", "H", "I", "IT", "ITR", "N3", "C"]
CAL_T = np.array([0.90, 0.50, 0.05, 0.05, 0.25, 0.25] + [0.10] * 10)
CAL_B = np.array([0.025, 0.05, 0.015, 0.015, 0.03, 0.03] + [0.02] * 10)
K1 = list(range(1, 12))
K10 = list(range(1, 11))
_k = np.arange(1, 12, dtype=float)
SLOPE11 = (_k - _k.mean()) / np.sum((_k - _k.mean()) ** 2)
_k = np.arange(1, 11, dtype=float)
SLOPE10 = (_k - _k.mean()) / np.sum((_k - _k.mean()) ** 2)

CNT_KEYS = ["rows", "excl_play", "excl_tie", "len_mismatch", "structure_bad", "shape_bad",
            "first_12finite", "first_30finite", "first_otherfinite", "nonint", "out_of_range",
            "trial1_missing", "events_nonfinite", "choice_bad", "trialcol_mismatch",
            "cursor_nonfinite", "nan_null", "nan_str", "nan_bare", "plays_total", "plays_not12"]
REC_W = 192  # 191 record fields plus the integer-rating flag (column 191)
SCALE_CONT = False  # set after parsing (plan section 2.2 stage 5 contingency)


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ----------------------------------------------------------------------------
# Checkpoint helpers
# ----------------------------------------------------------------------------
def pack(arr):
    a = np.asarray(arr, dtype=float)
    return np.concatenate([[float(a.ndim)], np.asarray(a.shape, dtype=float), a.ravel()])


def unpack(v):
    v = np.asarray(v, dtype=float).ravel()
    nd = int(v[0])
    shape = tuple(int(x) for x in v[1:1 + nd])
    return v[1 + nd:].reshape(shape)


UNIT_EST = {}


def guard(name, est):
    el = time.time() - T0
    if el > 60.0 and el + est > 0.9 * BUDGET:
        msg = (f"TIME BUDGET: stopping before unit '{name}' (elapsed {el:.0f}s, estimate {est:.0f}s, "
               f"budget {BUDGET:.0f}s). Finished units are stored in /ckpt; rerun the script to continue.")
        print(msg, flush=True)
        raise SystemExit(msg)


def run_unit(name, kind, fn, default_est):
    guard(name, UNIT_EST.get(kind, default_est))
    t = time.time()
    v = factoryplot.unit(name, lambda: pack(fn()))
    dt = time.time() - t
    if dt > 2.0:
        UNIT_EST[kind] = max(UNIT_EST.get(kind, 0.0), dt)
    return unpack(v)


# ----------------------------------------------------------------------------
# Step 2: data integrity (vocabulary mapping) and parsing
# ----------------------------------------------------------------------------
def read_vocab():
    labels = []
    with open(VOCAB, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            labels.append(row["label"])
    return labels


def map_columns(header):
    vocab = read_vocab()
    ci = {}
    for c in PLAN_COLS:
        if c not in vocab:
            raise RuntimeError(f"DATA INTEGRITY: plan column '{c}' is not a label in vocabulary.csv")
        exact = [h for h in header if h == c]
        variants = [h for h in header if h != c and h.strip().lower() == c.lower()]
        print(f"column check: expected '{c}' -> found exact {exact}, variants {variants}", flush=True)
        if len(exact) != 1 or variants:
            raise RuntimeError(f"DATA INTEGRITY: expected exactly one exact header '{c}', "
                               f"found exact={exact}, variants={variants}; header={header}")
        ci[c] = header.index(c)
    return ci


def json_depth(o):
    d = 0
    while isinstance(o, list):
        if len(o) == 0:
            return d + 1
        o = o[0]
        d += 1
    return d


def fixnan(s):
    return s.replace('"NaN"', "NaN").replace("null", "NaN")


def flat_strings(o):
    out = []
    if isinstance(o, list):
        for e in o:
            out.extend(flat_strings(e))
    else:
        out.append(o)
    return out


def parse_table():
    csv.field_size_limit(sys.maxsize)
    C = {k: 0 for k in CNT_KEYS}
    recs = []
    hdr_ok = None
    with open(TABLE, "r", newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh, delimiter="\t")
        header = next(rd)
        ci = map_columns(header)
        seen = set()
        for row in rd:
            if not row:
                continue
            if len(row) != len(header):
                raise RuntimeError(f"DATA INTEGRITY: a row has {len(row)} fields, header has {len(header)}")
            C["rows"] += 1
            uid = int(float(row[ci["id"]]))
            if uid in seen:
                raise RuntimeError(f"DATA INTEGRITY: duplicate id {uid}; the unit is not one row per id")
            seen.add(uid)
            htxt = row[ci["dataHdr"]]
            if htxt != hdr_ok:
                h = flat_strings(json.loads(htxt))
                bad = [(i + 1, lab, h[i] if i < len(h) else None) for i, lab in HDR_EXPECT.items()
                       if i >= len(h) or h[i] != lab]
                if len(h) != 15 or bad:
                    raise RuntimeError(f"DATA INTEGRITY: dataHdr order differs from plan section 1.1: "
                                       f"expected {HDR_EXPECT} (0-based), found {h}")
                hdr_ok = htxt
            txt = row[ci["data"]]
            n_str = txt.count('"NaN"')
            C["nan_null"] += txt.count("null")
            C["nan_str"] += n_str
            C["nan_bare"] += txt.count("NaN") - n_str
            d = json.loads(fixnan(txt))
            dep = json_depth(d)
            if dep == 2:
                plays = [d]
            elif dep == 3:
                plays = d
            else:
                C["structure_bad"] += 1
                C["excl_play"] += 1
                continue
            tp = np.atleast_1d(np.asarray(json.loads(fixnan(row[ci["timesPlayed"]])), dtype=float)).ravel()
            dv = np.atleast_1d(np.asarray(json.loads(fixnan(row[ci["designVersion"]])), dtype=float)).ravel()
            age = float(row[ci["age"]])
            npl = float(row[ci["nPlays"]])
            for pl in plays:
                C["plays_total"] += 1
                try:
                    a = np.asarray(pl, dtype=float)
                except (ValueError, TypeError):
                    C["plays_not12"] += 1
                    continue
                if a.ndim != 2 or a.shape[1] < 10 or int(np.isfinite(a[:, 9]).sum()) != 12:
                    C["plays_not12"] += 1
            if len(tp) != len(plays) or len(dv) != len(plays) or not np.all(np.isfinite(tp)):
                C["len_mismatch"] += 1
                C["excl_play"] += 1
                continue
            tmin = float(tp.min())
            fi = np.flatnonzero(tp == tmin)
            if len(fi) > 1:
                C["excl_tie"] += 1
                continue
            try:
                M = np.asarray(plays[int(fi[0])], dtype=float)
            except (ValueError, TypeError):
                M = np.zeros((0, 0))
            if M.shape != (30, 15):
                C["shape_bad"] += 1
                C["excl_play"] += 1
                continue
            r = M[:, 9]
            fin = np.isfinite(r)
            nf = int(fin.sum())
            if nf == 12:
                C["first_12finite"] += 1
            elif nf == 30:
                C["first_30finite"] += 1
            else:
                C["first_otherfinite"] += 1
            if nf != 12:
                C["excl_play"] += 1
                continue
            rv = r[fin]
            isint = bool(np.all(rv == np.round(rv)))
            if np.any((rv < 0) | (rv > 100)):
                C["out_of_range"] += 1
                C["excl_play"] += 1
                continue
            if not fin[0]:
                C["trial1_missing"] += 1
                C["excl_play"] += 1
                continue
            if not isint:
                C["nonint"] += 1
            ridx = np.flatnonzero(fin)
            tl = int(ridx[-1])
            ev = M[:tl + 1][:, [2, 3, 4, 6, 7]]
            if not np.all(np.isfinite(ev)):
                C["events_nonfinite"] += 1
            if not np.all(np.isin(M[:tl + 1, 6], [0.0, 1.0])):
                C["choice_bad"] += 1
            if np.any(M[:, 0] != np.arange(1, 31)):
                C["trialcol_mismatch"] += 1
            cur = M[ridx, 10]
            if not np.all(np.isfinite(cur)):
                C["cursor_nonfinite"] += 1
            rec = np.concatenate([[uid, tmin, dv[int(fi[0])], age, npl],
                                  M[:, 2], M[:, 3], M[:, 4], M[:, 6], M[:, 7],
                                  ridx + 1.0, rv, cur, [1.0 if isint else 0.0]])
            recs.append(rec)
    hdr = np.zeros(REC_W)
    for i, k in enumerate(CNT_KEYS):
        hdr[i] = C[k]
    if not recs:
        return hdr[None, :]
    return np.vstack([hdr[None, :], np.asarray(recs)])


# ----------------------------------------------------------------------------
# Model machinery (closed-form Gaussian algebra on the gamma x sigma grid)
# ----------------------------------------------------------------------------
def safe_log(p):
    return np.log(np.maximum(np.asarray(p, dtype=float), 1e-300))


def make_model(gis, R, Fx, mu, Sig, bF, lpg, lps, sig):
    R = [int(r) for r in R]
    return {"gis": [int(g) for g in gis], "R": R, "F": [int(f) for f in Fx],
            "mu": np.array(mu, dtype=float).reshape(-1),
            "Sig": np.array(Sig, dtype=float).reshape(len(R), len(R)),
            "bF": np.array(bF, dtype=float).reshape(-1),
            "lpg": np.array(lpg, dtype=float).reshape(-1),
            "lps": np.array(lps, dtype=float).reshape(-1),
            "sig": np.array(sig, dtype=float).reshape(-1)}


def model_vec(m, ll, iters):
    return np.concatenate([[ll, iters], m["mu"], m["Sig"].ravel(), m["bF"], m["lpg"], m["lps"]])


def vec_model(v, gis, R, Fx, sig):
    v = np.asarray(v, dtype=float).ravel()
    dR, dF, G = len(R), len(Fx), len(gis)
    o = 2
    mu = v[o:o + dR]; o += dR
    Sig = v[o:o + dR * dR].reshape(dR, dR); o += dR * dR
    bF = v[o:o + dF]; o += dF
    lpg = v[o:o + G]; o += G
    lps = v[o:o + len(sig)]
    return make_model(gis, R, Fx, mu, Sig, bF, lpg, lps, sig), float(v[0]), float(v[1])


def chol(S):
    d = S.shape[0]
    jit = 1e-10 * max(float(np.trace(S)) / d, 1e-12)
    return np.linalg.cholesky(S + jit * np.eye(d))


def normlw(lj):
    return lj - logsumexp(lj, axis=(1, 2), keepdims=True)


def core(m, XtX, Xty, yty, kk):
    """Posterior pieces for every device and (gamma, sigma) grid point given cumulative stats."""
    R, Fx = m["R"], m["F"]
    mu, bF = m["mu"], m["bF"]
    s2 = m["sig"] ** 2
    XR = XtX[:, :, R, :]
    XRR = XR[:, :, :, R]
    XRy = Xty[:, :, R]
    if Fx:
        XRF = XR[:, :, :, Fx]
        XFF = XtX[:, :, Fx, :][:, :, :, Fx]
        XFy = Xty[:, :, Fx]
        XRyt = XRy - XRF @ bF
        yyt = yty[:, None] - 2.0 * (XFy @ bF) + np.einsum("ngab,a,b->ng", XFF, bF, bF)
    else:
        XRyt = XRy
        yyt = np.broadcast_to(yty[:, None], XRy.shape[:2])
    XRr = XRyt - XRR @ mu
    rr = yyt - 2.0 * (XRyt @ mu) + np.einsum("ngab,a,b->ng", XRR, mu, mu)
    Lc = chol(m["Sig"])
    M = Lc.T @ XRR @ Lc
    M = 0.5 * (M + np.swapaxes(M, -1, -2))
    lam, Q = np.linalg.eigh(M)
    lam = np.maximum(lam, 0.0)
    LQ = Lc @ Q
    q = np.einsum("ngac,nga->ngc", LQ, XRr)
    s2b = s2[None, None, :, None]
    iden = 1.0 / (s2b + lam[:, :, None, :])
    # sum_c q_c^2 / (s2 * den_c) = (1/s2) * sum_c q_c^2 / den_c
    quad = (rr[:, :, None] - np.einsum("ngsc,ngc->ngs", iden, q * q)) / s2[None, None, :]
    logdet = kk * np.log(s2)[None, None, :] + np.sum(np.log1p(lam[:, :, None, :] / s2b), axis=-1)
    lj = -0.5 * (kk * LOG2PI + logdet + quad) + m["lpg"][None, :, None] + m["lps"][None, None, :]
    return {"lj": lj, "LQ": LQ, "lam": lam, "q": q, "iden": iden}


def perm_core(c, perm):
    """Posterior pieces of the deranged partner: row i holds the pieces of device perm[i].
    Equal to core() on the permuted sufficient statistics (all pieces are per device)."""
    return {key: c[key][perm] for key in ("lj", "LQ", "lam", "q", "iden")}


def predict(m, c, xt):
    """Predictive mean and SD per grid component for target design rows xt (n, G, F)."""
    R, Fx = m["R"], m["F"]
    s2 = m["sig"] ** 2
    xR = xt[:, :, R]
    base = xR @ m["mu"]
    if Fx:
        base = base + xt[:, :, Fx] @ m["bF"]
    p = np.einsum("ngac,nga->ngc", c["LQ"], xR)
    mean = base[:, :, None] + np.einsum("ngsc,ngc->ngs", c["iden"], p * c["q"])
    var = s2[None, None, :] * np.einsum("ngsc,ngc->ngs", c["iden"], p * p) + s2[None, None, :]
    return mean, np.sqrt(var)


def mix_score(lw, mean, sd, yint, blo, bhi):
    """Interval-censored (normal mixture) pmf on 0..100: log score, F(y-1), pmf(y)."""
    n = yint.shape[0]
    lw = lw.reshape(n, -1)
    mean = mean.reshape(n, -1)
    sd = sd.reshape(n, -1)
    w = np.exp(lw)
    zl = (blo[:, None] - mean) / sd
    zh = (bhi[:, None] - mean) / sd
    e0 = (yint == 0)[:, None]
    e1 = (yint == 100)[:, None]
    m_int = np.where(zl > 0, ndtr(-zl) - ndtr(-zh), ndtr(zh) - ndtr(zl))
    mass = np.where(e0, ndtr(zh), np.where(e1, ndtr(-zl), m_int))
    Fl = np.where(e0, 0.0, ndtr(zl))
    pmf = np.sum(w * mass, axis=1)
    flo = np.sum(w * Fl, axis=1)
    return np.log(np.maximum(pmf, FLOOR)), flo, pmf


def cont_score(lw, mean, sd, yv, e0, e1, logjac):
    """Plan 2.2 stage 5 contingency: normal (mixture) censored at 0 and 100.
    Log score: log density for 0 < y < 100 (plus log Jacobian for a transformed scale),
    log F(0) for y at 0, log(1 - F(100)) for y at 100. Floored at 1e-12 before the log.
    Returns (log score, F(y-), atom mass at y) so that the randomised PIT is
    u = F(y-) + V * atom, which equals F(y) for interior ratings."""
    n = yv.shape[0]
    lw = lw.reshape(n, -1)
    mean = mean.reshape(n, -1)
    sd = sd.reshape(n, -1)
    w = np.exp(lw)
    z = (yv[:, None] - mean) / sd
    ld = logsumexp(lw - 0.5 * z * z - np.log(sd), axis=1) - 0.5 * LOG2PI + logjac
    Fy = np.sum(w * ndtr(z), axis=1)
    Sy = np.sum(w * ndtr(-z), axis=1)
    ls = np.where(e0, np.log(np.maximum(Fy, FLOOR)),
                  np.where(e1, np.log(np.maximum(Sy, FLOOR)), np.maximum(ld, math.log(FLOOR))))
    flo = np.where(e0, 0.0, Fy)
    wid = np.where(e0, Fy, np.where(e1, Sy, 0.0))
    return ls, flo, wid


def scr(lw, mean, sd, spec):
    """Dispatch to the planned integer pmf ('i') or the plan 2.2 contingency ('c')."""
    if spec[0] == "c":
        return cont_score(lw, mean, sd, spec[1], spec[2], spec[3], spec[4])
    return mix_score(lw, mean, sd, spec[1], spec[2], spec[3])


def score_y(lw, mean, sd, y):
    """Score ratings y on the rating scale in use (integer pmf or censored normal)."""
    if SCALE_CONT:
        return cont_score(lw, mean, sd, y, y <= 0.0, y >= 100.0, np.zeros(len(y)))
    return mix_score(lw, mean, sd, y, y - 0.5, y + 0.5)


def sim_obs(z):
    """Synthetic ratings on the scale in use: rounded and clipped (integer) or censored (continuous)."""
    if SCALE_CONT:
        return np.clip(z, 0.0, 100.0)
    return np.clip(np.floor(z + 0.5), 0, 100)


def c_cont(Ctab, k, y):
    """Climatology C under the continuous contingency: atoms at exactly 0 and 100 plus
    101 interior bins [b-0.5, b+0.5) cut to (0, 100), uniform density inside a bin."""
    q, cq = Ctab
    q = q[k]
    cq = cq[k]
    e0 = y <= 0.0
    e1 = y >= 100.0
    b = np.clip(np.floor(y + 0.5), 0, 100).astype(int)
    cell = np.where(e0, 0, np.where(e1, 102, b + 1))
    lower = np.where(b == 0, 0.0, b - 0.5)
    width = np.where((b == 0) | (b == 100), 0.5, 1.0)
    pc = q[cell]
    before = cq[cell] - pc
    atom = e0 | e1
    ls = np.where(atom, np.log(np.maximum(pc, FLOOR)), np.log(np.maximum(pc / width, FLOOR)))
    flo = np.where(atom, before, before + pc * np.clip((y - lower) / width, 0.0, 1.0))
    wid = np.where(atom, pc, 0.0)
    return ls, flo, wid


def estep(m, XtX, Xty, yty, kk, cw, need=True):
    c = core(m, XtX, Xty, yty, kk)
    lse = logsumexp(c["lj"], axis=(1, 2))
    ll = float(np.sum(cw * lse) / np.sum(cw))
    if not need:
        return ll, None
    w = np.exp(c["lj"] - lse[:, None, None])
    a = c["q"][:, :, None, :] * c["iden"]
    mp = m["mu"] + np.einsum("ngac,ngsc->ngsa", c["LQ"], a)
    return ll, {"w": w, "mp": mp, "LQ": c["LQ"], "iden": c["iden"]}


def mstep(m, s, XtX, Xty, cw):
    R, Fx = m["R"], m["F"]
    d = len(R)
    s2 = m["sig"] ** 2
    W = s["w"] * (cw / np.sum(cw))[:, None, None]
    pig = W.sum(axis=(0, 2))
    pis = W.sum(axis=(0, 1))
    mp = s["mp"]
    mu = np.einsum("ngs,ngsa->a", W, mp)
    dm = (mp - mu).reshape(-1, d)
    Wf = W.reshape(-1)
    SigM = (dm * Wf[:, None]).T @ dm
    Dg = np.einsum("ngs,ngsc->ngc", W * s2[None, None, :], s["iden"])
    SigV = np.einsum("ngac,ngc,ngbc->ab", s["LQ"], Dg, s["LQ"], optimize=True)
    Sig = SigM + SigV
    Sig = 0.5 * (Sig + Sig.T)
    bF = m["bF"]
    if Fx:
        XFF = XtX[:, :, Fx, :][:, :, :, Fx]
        XFy = Xty[:, :, Fx]
        XFR = XtX[:, :, Fx, :][:, :, :, R]
        Wn = W / s2[None, None, :]
        lhs = np.einsum("ngs,ngab->ab", Wn, XFF, optimize=True)
        rhs = (np.einsum("ngs,nga->a", Wn, XFy, optimize=True)
               - np.einsum("ngs,ngab,ngsb->a", Wn, XFR, mp, optimize=True))
        bF = np.linalg.solve(lhs, rhs)
    return make_model(m["gis"], R, Fx, mu, Sig, bF, safe_log(pig), safe_log(pis), m["sig"])


def em_fit(m, XtX, Xty, yty, kk, cw, max_iter):
    ll_prev = None
    iters = 0
    for _ in range(max_iter):
        ll, s = estep(m, XtX, Xty, yty, kk, cw, True)
        if ll_prev is not None and abs(ll - ll_prev) < EM_TOL:
            break
        m = mstep(m, s, XtX, Xty, cw)
        iters += 1
        ll_prev = ll
    llf, _ = estep(m, XtX, Xty, yty, kk, cw, False)
    return m, llf, iters


def ols_all(XtX, Xty, yty):
    betas, rss = [], []
    for gi in range(XtX.shape[1]):
        A = XtX[:, gi].sum(0)
        bv = Xty[:, gi].sum(0)
        be = np.linalg.solve(A, bv)
        betas.append(be)
        rss.append(float(yty.sum() - 2.0 * be @ bv + be @ A @ be))
    return betas, rss


def p_start(XtX, Xty, yty, sig, start_gi, diag):
    betas, rss = ols_all(XtX, Xty, yty)
    prof = int(np.argmin(rss))
    gi = prof if start_gi is None else start_gi
    F = XtX.shape[-1]
    m = make_model(range(NG), range(F), [], betas[gi], np.diag(diag), [],
                   np.log(np.full(NG, 1.0 / NG)), np.log(np.full(len(sig), 1.0 / len(sig))), sig)
    return m, prof


def itype_start(M, gi, XtX, Xty, yty, sig):
    R = ITYPE_R[M]
    Fx = [f for f in range(5) if f not in R]
    A = XtX[:, gi].sum(0)
    bv = Xty[:, gi].sum(0)
    be = np.linalg.solve(A, bv)
    return make_model([gi], R, Fx, be[R], np.diag(np.array(DIAG5)[R]), be[Fx], [0.0],
                      np.log(np.full(len(sig), 1.0 / len(sig))), sig)


def n_prior(Pm):
    pig = np.exp(Pm["lpg"]); pig = pig / pig.sum()
    pis = np.exp(Pm["lps"]); pis = pis / pis.sum()
    lg = np.log(GAMMAS) - np.log1p(-GAMMAS)
    ls = np.log(Pm["sig"])
    mg = float(np.sum(pig * lg)); sg = math.sqrt(max(float(np.sum(pig * (lg - mg) ** 2)), 1e-24))
    ms = float(np.sum(pis * ls)); ss = math.sqrt(max(float(np.sum(pis * (ls - ms) ** 2)), 1e-24))
    return {"lg": lg, "ls": ls, "mg": mg, "sg": sg, "ms": ms, "ss": ss}


def n_predict(Pm, XtX, Xty, yty, kk, targets, cs, pri):
    """MAP plug-in N(c): ridge mode of beta at every grid point, MAP over the grid, one normal."""
    mu = Pm["mu"]
    sig = Pm["sig"]
    s2 = sig ** 2
    sdb = np.sqrt(np.diag(Pm["Sig"]))
    L1 = np.diag(sdb)
    Xr = Xty - XtX @ mu
    rr = yty[:, None] - 2.0 * (Xty @ mu) + np.einsum("ngab,a,b->ng", XtX, mu, mu)
    M1 = L1 @ XtX @ L1
    M1 = 0.5 * (M1 + np.swapaxes(M1, -1, -2))
    lam1, Q = np.linalg.eigh(M1)
    lam1 = np.maximum(lam1, 0.0)
    LQ1 = L1 @ Q
    q1 = np.einsum("ngac,nga->ngc", LQ1, Xr)
    p1s = [np.einsum("ngac,nga->ngc", LQ1, xt) for xt in targets]
    bases = [xt @ mu for xt in targets]
    n = XtX.shape[0]
    ar = np.arange(n)
    out = {}
    for c in cs:
        lam = c * c * lam1
        q = c * q1
        iden = 1.0 / (s2[None, None, :, None] + lam[:, :, None, :])
        qq = q * q
        # a = q / den:  sum(a*q) = sum(qq/den), sum(a*a*lam) = sum(qq*lam/den^2), sum(a*a) = sum(qq/den^2)
        s_aq = np.einsum("ngsc,ngc->ngs", iden, qq)
        iden2 = iden * iden
        s_aal = np.einsum("ngsc,ngc->ngs", iden2, qq * lam)
        s_aa = np.einsum("ngsc,ngc->ngs", iden2, qq)
        del iden2
        sse = rr[:, :, None] - 2.0 * s_aq + s_aal
        lpg = -0.5 * ((pri["lg"] - pri["mg"]) / (c * pri["sg"])) ** 2
        lps = -0.5 * ((pri["ls"] - pri["ms"]) / (c * pri["ss"])) ** 2
        obj = (-kk * np.log(sig)[None, None, :] - sse / (2.0 * s2[None, None, :])
               - 0.5 * s_aa + lpg[None, :, None] + lps[None, None, :])
        j = np.argmax(obj.reshape(n, -1), axis=1)
        gi = j // len(sig)
        si = j % len(sig)
        a_sel = q[ar, gi] * iden[ar, gi, si]
        res = []
        for p1, base in zip(p1s, bases):
            mean = base[ar, gi] + c * np.sum(p1[ar, gi] * a_sel, axis=-1)
            res.append((mean, sig[si]))
        out[c] = res
    return out


def score_all(X, ys, yi, mods, want, Npri=None, dpos=None, Ctab=None, perm=None, Vp=None, bfun=None,
              tfun=None, scale_cont=None):
    """Score both curves for the wanted models on the devices in X (n, G, 12, F).
    ys: values used for the posterior updates (model scale); yi: ratings used for scoring.
    bfun: bin bounds on the model scale (integer scale); tfun: (model value, log Jacobian)
    on the model scale (continuous contingency)."""
    n, G, _, F = X.shape
    L = {M: np.full((n, 12), np.nan) for M in want}
    LF = {M: np.full((n, 11), np.nan) for M in want}
    U = {M: np.full((n, 12), np.nan) for M in want}
    XtX = np.zeros((n, G, F, F))
    Xty = np.zeros((n, G, F))
    yty = np.zeros(n)
    Pm = mods["P"]
    c0 = core(Pm, XtX, Xty, yty, 0)
    lw0 = normlw(c0["lj"])
    yint = np.rint(yi).astype(int)
    # scale_cont=None: the scale in use; False: force the planned integer pmf (descriptive sensitivity)
    sc_cont = SCALE_CONT if scale_cont is None else bool(scale_cont)

    def bnd(col):
        yc = yi[:, col]
        if sc_cont:
            if tfun is None:
                return ("c", yc, yc <= 0.0, yc >= 100.0, np.zeros(n))
            zv, lj = tfun(yc)
            return ("c", zv, np.zeros(n, dtype=bool), np.zeros(n, dtype=bool), lj)
        if bfun is None:
            return ("i", yc, yc - 0.5, yc + 0.5)
        lo_, hi_ = bfun(yc)
        return ("i", yc, lo_, hi_)

    def put(M, k, res):
        L[M][:, k] = res[0]
        if Vp is not None:
            U[M][:, k] = np.clip(res[1] + Vp[:, k] * res[2], 0.0, 1.0)

    T11 = bnd(11)
    Ns = [c for c in (1, 3, 10) if f"N{c}" in want]
    z1 = np.zeros((n, 1))
    for k in range(12):
        Tk = bnd(k)
        xn = X[:, :, k, :]
        xf = X[:, :, 11, :]
        if "P" in want or "Ppos" in want:
            mP, sP = predict(Pm, c0, xn)
            if "P" in want:
                put("P", k, scr(lw0, mP, sP, Tk))
            if "Ppos" in want:
                L["Ppos"][:, k] = scr(lw0, mP + dpos[k], sP, Tk)[0]
        if "C" in want:
            if SCALE_CONT:
                put("C", k, c_cont(Ctab, k, yi[:, k]))
            else:
                Cpmf, Ccdf = Ctab
                pm = Cpmf[k, yint[:, k]]
                put("C", k, (np.log(np.maximum(pm, FLOOR)), Ccdf[k, yint[:, k]] - pm, pm))
        if "H" in want or "Hperm" in want:
            cH = core(Pm, XtX, Xty, yty, k)
            if "H" in want:
                lwH = normlw(cH["lj"])
                mH, sH = predict(Pm, cH, xn)
                put("H", k, scr(lwH, mH, sH, Tk))
                if k <= 10:
                    mF, sF = predict(Pm, cH, xf)
                    LF["H"][:, k] = scr(lwH, mF, sF, T11)[0]
            if "Hperm" in want:
                # partner's posterior (partner's ratings with partner's own events), own predictive rows
                cQ = perm_core(cH, perm)
                mQ, sQ = predict(Pm, cQ, xn)
                L["Hperm"][:, k] = scr(normlw(cQ["lj"]), mQ, sQ, Tk)[0]
                del cQ
            del cH
        for M in ("I", "IT", "ITR"):
            if M in want:
                m = mods[M]
                g = m["gis"]
                cI = core(m, XtX[:, g], Xty[:, g], yty, k)
                lwI = normlw(cI["lj"])
                mI, sI = predict(m, cI, xn[:, g])
                put(M, k, scr(lwI, mI, sI, Tk))
                if k <= 10:
                    mF, sF = predict(m, cI, xf[:, g])
                    LF[M][:, k] = scr(lwI, mF, sF, T11)[0]
        if Ns:
            tg = [xn] + ([xf] if k <= 10 else [])
            res = n_predict(Pm, XtX, Xty, yty, k, tg, Ns, Npri)
            for c in Ns:
                mean, sd = res[c][0]
                put(f"N{c}", k, scr(z1, mean[:, None], sd[:, None], Tk))
                if k <= 10:
                    mean, sd = res[c][1]
                    LF[f"N{c}"][:, k] = scr(z1, mean[:, None], sd[:, None], T11)[0]
        XtX += xn[:, :, :, None] * xn[:, :, None, :]
        Xty += xn * ys[:, k][:, None, None]
        yty += ys[:, k] ** 2
    return L, LF, U


def fit_stats(X, y):
    return (np.einsum("ngrf,ngrh->ngfh", X, X), np.einsum("ngrf,nr->ngf", X, y), np.sum(y ** 2, axis=1))


def pos_offsets(Pm, X, y, cw):
    pig = np.exp(Pm["lpg"]); pig = pig / pig.sum()
    pm = np.einsum("g,ngrf,f->nr", pig, X, Pm["mu"])
    return np.sum(cw[:, None] * (y - pm), axis=0) / np.sum(cw)


# ----------------------------------------------------------------------------
# Calibration indicators and bootstrap statistics
# ----------------------------------------------------------------------------
def cal_ind(u):
    b = np.minimum(np.floor(u * 10.0), 9.0)
    cols = [(u >= 0.05) & (u <= 0.95), (u >= 0.25) & (u <= 0.75), u < 0.05, u > 0.95, u < 0.25, u > 0.75]
    cols += [b == j for j in range(10)]
    return np.stack(cols, axis=1).astype(float)


DIFFS = [("HP", "H", "P"), ("N1P", "N1", "P"), ("N3P", "N3", "P"), ("N10P", "N10", "P"),
         ("IP", "I", "P"), ("ITP", "IT", "P"), ("ITRP", "ITR", "P"), ("HN3", "H", "N3"),
         ("HIT", "H", "IT"), ("ITRIT", "ITR", "IT"), ("HpermP", "Hperm", "P"),
         ("HpermPpos", "Hperm", "Ppos"), ("HpermC", "Hperm", "C"), ("CP", "C", "P"), ("PposP", "Ppos", "P")]
FDIFFS = [("HP", "H"), ("N3P", "N3"), ("IP", "I"), ("ITP", "IT"), ("ITRP", "ITR")]


def build_Z(L, LF, U):
    cols, names = [], []
    for k in range(12):
        cols.append(L["P"][:, k]); names.append(f"L_P_{k}")
    for nm, a, b in DIFFS:
        for k in range(12):
            cols.append(L[a][:, k] - L[b][:, k]); names.append(f"d_{nm}_{k}")
    for nm, a in FDIFFS:
        for k in range(11):
            cols.append(LF[a][:, k] - L["P"][:, 11]); names.append(f"f_{nm}_{k}")
    parts = [np.stack(cols, axis=1)]
    for M in PIT_MODELS:
        for k in range(12):
            parts.append(cal_ind(U[M][:, k]))
            names += [f"cal_{M}_{k}_{j}" for j in range(16)]
    return np.concatenate(parts, axis=1), names


def _getter(Bm, ix):
    return lambda nm: Bm[:, ix[nm]]


def derive_main(Bm, ix):
    g = _getter(Bm, ix)
    o = {}
    hp = np.stack([g(f"d_HP_{k}") for k in K1], axis=1)
    for j, k in enumerate(K1):
        o[f"h1_gain_k{k}"] = hp[:, j]
    o["h1_gain_pooled"] = hp.mean(axis=1)
    o["h2_gain_slope"] = hp @ SLOPE11
    for c in (1, 3, 10):
        for k in range(12):
            o[f"n{c}p_k{k}"] = g(f"d_N{c}P_{k}")
    o["h3_np0_gain"] = g("d_N3P_0")
    o["h4_hn_gain_k1to5"] = np.mean([g(f"d_HN3_{k}") for k in range(1, 6)], axis=0)
    o["h7_hit_gain_pooled"] = np.mean([g(f"d_HIT_{k}") for k in K1], axis=0)
    o["h8_itr_gain_pooled"] = np.mean([g(f"d_ITRIT_{k}") for k in K1], axis=0)
    sH = hp.sum(axis=1)
    for nm, key in (("share_I_pooled", "IP"), ("share_IT_pooled", "ITP"), ("share_ITR_pooled", "ITRP")):
        o[nm] = np.sum([g(f"d_{key}_{k}") for k in K1], axis=0) / sH
    for k in K1:
        o[f"shareI_k{k}"] = g(f"d_IP_{k}") / g(f"d_HP_{k}")
    ft = np.stack([g(f"f_HP_{k}") for k in K10], axis=1)
    for j, k in enumerate(K10):
        o[f"ft_h_gain_k{k}"] = ft[:, j]
    o["ft_h_gain_pooled"] = ft.mean(axis=1)
    o["ft_h_slope"] = ft @ SLOPE10
    o["ft_n3_gain_k0"] = g("f_N3P_0")
    for nm, key in (("ft_n3", "N3P"), ("ft_i", "IP"), ("ft_it", "ITP"), ("ft_itr", "ITRP")):
        o[f"{nm}_gain_pooled"] = np.mean([g(f"f_{key}_{k}") for k in K10], axis=0)
    o["null_perm_gain_pooled"] = np.mean([g(f"d_HpermP_{k}") for k in K1], axis=0)
    o["null_perm_minus_ppos_pooled"] = np.mean([g(f"d_HpermPpos_{k}") for k in K1], axis=0)
    o["null_perm_minus_c_pooled"] = np.mean([g(f"d_HpermC_{k}") for k in K1], axis=0)
    o["clim_minus_p_pooled"] = np.mean([g(f"d_CP_{k}") for k in K1], axis=0)
    o["ppos_minus_p_pooled"] = np.mean([g(f"d_PposP_{k}") for k in K1], axis=0)
    for k in range(12):
        o[f"p_logscore_k{k}"] = g(f"L_P_{k}")
    o["p_ft_logscore"] = g("L_P_11")
    for M in PIT_MODELS:
        for k in range(12):
            for j in range(16):
                o[f"cal_{M}_{k}_{j}"] = g(f"cal_{M}_{k}_{j}")
    o["h5_H_cov90_pooled"] = np.mean([g(f"cal_H_{k}_0") for k in K1], axis=0)
    o["rob_r7_P_cov90_pooled_k0to11"] = np.mean([g(f"cal_P_{k}_0") for k in range(12)], axis=0)
    o["rob_r7_P_cov90_pooled_k1to11"] = np.mean([g(f"cal_P_{k}_0") for k in K1], axis=0)
    return o


def derive_group(Bm, ix):
    g = _getter(Bm, ix)
    hp = np.stack([g(f"d_HP_{k}") for k in K1], axis=1)
    o = {"h1_gain_pooled": hp.mean(axis=1),
         "share_I_pooled": np.sum([g(f"d_IP_{k}") for k in K1], axis=0) / hp.sum(axis=1)}
    for M in PIT_MODELS:
        for k in range(12):
            for j in range(16):
                o[f"cal_{M}_{k}_{j}"] = g(f"cal_{M}_{k}_{j}")
    return o


def derive_calH(Bm, ix):
    g = _getter(Bm, ix)
    o = {}
    for k in range(12):
        for j in range(16):
            o[f"cal_H_{k}_{j}"] = g(f"cal_H_{k}_{j}")
    return o


def derive_r9(Bm, ix):
    g = _getter(Bm, ix)
    hp = np.stack([g(f"d_HP_{k}") for k in K1], axis=1)
    return {"h1_gain_pooled": hp.mean(axis=1),
            "share_I_pooled": np.sum([g(f"d_IP_{k}") for k in K1], axis=0) / hp.sum(axis=1)}


def is_prop(nm):
    return nm.startswith("cal_") or nm in ("h5_H_cov90_pooled", "rob_r7_P_cov90_pooled_k0to11",
                                           "rob_r7_P_cov90_pooled_k1to11")


def boot_block(Zb, derive, ix, B, seed, chunk=200):
    rng = np.random.default_rng(seed)
    nb = Zb.shape[0]
    out = []
    for start in range(0, B, chunk):
        cb = min(chunk, B - start)
        W = np.empty((cb, nb))
        for r in range(cb):
            W[r] = np.bincount(rng.integers(0, nb, nb), minlength=nb)
        d = derive((W @ Zb) / nb, ix)
        out.append(np.stack([np.asarray(v, dtype=float) for v in d.values()], axis=1))
    return np.concatenate(out, axis=0)


def point_block(Zb, derive, ix):
    d = derive(Zb.mean(axis=0)[None, :], ix)
    return list(d.keys()), np.array([float(v[0]) for v in d.values()])


def verdict_from(lo, hi):
    inside = (lo >= CAL_T - CAL_B) & (hi <= CAL_T + CAL_B)
    outside = (hi < CAL_T - CAL_B) | (lo > CAL_T + CAL_B)
    if np.all(inside):
        return 1
    if np.any(outside):
        return -1
    return 0


def boot_p(sc):
    sc = sc[np.isfinite(sc)]
    if len(sc) == 0:
        return float("nan")
    p = 2.0 * min(np.mean(sc <= 0), np.mean(sc >= 0))
    return float(min(1.0, max(p, 1.0 / B_BOOT)))


def bh(pvals):
    p = np.asarray(pvals, dtype=float)
    adj = np.full(len(p), np.nan)
    ok = np.flatnonzero(np.isfinite(p))
    m = len(ok)
    if m == 0:
        return adj
    order = ok[np.argsort(p[ok], kind="mergesort")]
    cur = 1.0
    for rank in range(m - 1, -1, -1):
        i = order[rank]
        cur = min(cur, p[i] * m / (rank + 1))
        adj[i] = cur
    return adj


# ============================================================================
# MAIN
# ============================================================================
log(f"B33 analysis, budget {BUDGET:.0f}s")

# ---------------- Step 2: integrity check and parse ----------------
with open(TABLE, "r", newline="", encoding="utf-8") as _fh:
    _hdr = next(csv.reader(_fh, delimiter="\t"))
map_columns(_hdr)  # prints expected vs found, raises on any mismatch

PARSED = run_unit("parse_v2", "parse", parse_table, 900.0)
CNT = {k: int(PARSED[0, i]) for i, k in enumerate(CNT_KEYS)}
RECS_ALL = PARSED[1:]
log("parse counters:", CNT)

if CNT["first_30finite"] > CNT["first_12finite"]:
    raise RuntimeError("DATA INTEGRITY: more first plays have 30 finite ratings than 12; missing ratings may be "
                       "encoded as 0. Plan section 1.1: the plan returns to the lab head.")

# ---------------- Stage 5 rating-scale check (plan section 2.2 contingency) ----------------
# Fixed rule, decided before any model is fitted and from the rating format only:
# - if at most 1% of otherwise valid first plays have a non-integer rating, the scale is the
#   planned integer 0..100 scale; those plays are excluded as plan section 1.2 says;
# - otherwise the plan 2.2 contingency applies: all otherwise valid plays are kept and scoring
#   switches to a normal censored at 0 and 100. Nothing else changes.
# - a 0..1 scale (all ratings <= 1) is not covered by the plan (sigma grid and cursor start are in
#   0..100 rating points), so the script stops for the lab head.
if RECS_ALL.shape[0] == 0:
    raise RuntimeError("DATA INTEGRITY: no valid first plays")
ISINT = RECS_ALL[:, 191] == 1.0
_yall = RECS_ALL[:, 167:179]
_n_stored = int(RECS_ALL.shape[0])
_n_nonint = int(np.sum(~ISINT))
if _n_nonint != CNT["nonint"]:
    raise RuntimeError(f"BUG: non-integer count mismatch {_n_nonint} vs {CNT['nonint']}")
_share_nonint = _n_nonint / _n_stored
_frac = np.abs(_yall - np.round(_yall))
SCALE_CHK = {
    "chk_rating_share_nonint_plays": float(_share_nonint),
    "chk_rating_share_nonint_ratings": float(np.mean(_frac > 0)),
    "chk_rating_min": float(np.min(_yall)),
    "chk_rating_max": float(np.max(_yall)),
    "chk_rating_n_plays_checked": float(_n_stored),
}
SCALE_CONT = bool(_share_nonint > 0.01)
log(f"rating-scale check: {SCALE_CHK}; scale = {'continuous (plan 2.2 contingency)' if SCALE_CONT else 'integer'}")
if SCALE_CONT and SCALE_CHK["chk_rating_max"] <= 1.0:
    raise RuntimeError(f"DATA INTEGRITY: ratings lie in 0..1, not 0..100 ({SCALE_CHK}). Plan section 2.2 covers "
                       f"non-integer ratings on 0..100 only (sigma grid and cursor start are in 0..100 points); "
                       f"a rescaling is not in the plan and needs the lab head.")
if SCALE_CONT:
    RECS = RECS_ALL
    n_nonint_dropped = 0
else:
    RECS = RECS_ALL[ISINT]
    n_nonint_dropped = _n_nonint
    CNT["excl_play"] += n_nonint_dropped
SCALE_CHK["chk_rating_scale_continuous"] = 1.0 if SCALE_CONT else 0.0
SCALE_CHK["chk_rating_n_nonint_dropped"] = float(n_nonint_dropped)
INTFLAG_RAW = RECS[:, 191].copy()  # 1 if all 12 ratings of the kept first play are integers
RECS = RECS[:, :191]

# Task-event checks on the kept plays only (trials up to the last rating)
_tl = RECS[:, 166].astype(int)
_upto = np.arange(1, 31)[None, :] <= _tl[:, None]
_ev_bad = np.zeros(RECS.shape[0], dtype=bool)
for _a in (5, 35, 65, 95, 125):
    _ev_bad |= np.any(_upto & ~np.isfinite(RECS[:, _a:_a + 30]), axis=1)
_ch_bad = np.any(_upto & ~np.isin(RECS[:, 95:125], [0.0, 1.0]), axis=1)
SCALE_CHK["chk_kept_events_nonfinite"] = float(np.sum(_ev_bad))
SCALE_CHK["chk_kept_choice_bad"] = float(np.sum(_ch_bad))
if np.any(_ev_bad) or np.any(_ch_bad):
    raise RuntimeError(f"DATA INTEGRITY: valid first plays with non-finite task events ({int(np.sum(_ev_bad))}) "
                       f"or choice codes outside 0/1 ({int(np.sum(_ch_bad))}); the mood model cannot be computed "
                       f"as planned.")
if RECS.shape[0] == 0:
    raise RuntimeError("DATA INTEGRITY: no valid first plays")

order = np.argsort(RECS[:, 0], kind="mergesort")
RECS = RECS[order]
INTF = INTFLAG_RAW[order] == 1.0
IDS = RECS[:, 0].astype(np.int64)
TP = RECS[:, 1]
DV = RECS[:, 2]
AGE = RECS[:, 3]
SAFE = RECS[:, 5:35]
WIN = RECS[:, 35:65]
LOSS = RECS[:, 65:95]
CHOICE = RECS[:, 95:125]
OUTC = RECS[:, 125:155]
POS = RECS[:, 155:167].astype(int)
Y = RECS[:, 167:179]
CUR = RECS[:, 179:191]
n_valid = len(IDS)
if not np.all(np.isin(DV, [1, 2, 3, 4, 5])):
    raise RuntimeError(f"DATA INTEGRITY: first-play designVersion outside 1..5: {np.unique(DV)}")
if not np.all(POS[:, 0] == 1):
    raise RuntimeError("DATA INTEGRITY: first rating not on trial 1")

n_units_explore = CNT["rows"]
n_excluded_play = CNT["excl_play"]
n_excluded_tie = CNT["excl_tie"]
assert n_units_explore - n_excluded_play - n_excluded_tie == n_valid
log(f"units {n_units_explore}, valid {n_valid}, excluded play {n_excluded_play}, tie {n_excluded_tie}")

# ---------------- Step 3: units, split ----------------
def h01(prefix, uid):
    return int(hashlib.sha256((prefix + str(int(uid))).encode("utf-8")).hexdigest()[:8], 16) / 2 ** 32


is_train = np.array([h01("b33-inner-v1:", u) < 0.5 for u in IDS])
TR = np.flatnonzero(is_train)
TE = np.flatnonzero(~is_train)
fit_hash = np.array([hashlib.sha256(("b33-fit-v1:" + str(int(IDS[i]))).encode("utf-8")).hexdigest() for i in TR])
n_train = len(TR)
n_train_fit = min(N_FIT_MAX, n_train)
FIT = np.sort(TR[np.argsort(fit_hash, kind="mergesort")[:n_train_fit]])
n_test = len(TE)
dv_te = DV[TE]
T_dv12 = np.flatnonzero(np.isin(dv_te, [1, 2]))
T_dv35 = np.flatnonzero(np.isin(dv_te, [3, 4, 5]))
n_test_dv12 = len(T_dv12)
n_test_dv35 = len(T_dv35)
n_test_tp1 = int(np.sum(TP[TE] == 1))
n_first_tp_gt1 = int(np.sum(TP > 1))
n_valid_age_1to6 = int(np.sum((AGE >= 1) & (AGE <= 6)))
log(f"train {n_train}, fit {n_train_fit}, test {n_test} (dv12 {n_test_dv12}, dv35 {n_test_dv35}, tp1 {n_test_tp1})")

s_reward = float(np.nanstd(SAFE[TR]))
log(f"s_reward {s_reward}")


def build_X(sel, gis, cursor=False):
    n = len(sel)
    s = SAFE[sel] / s_reward
    ch = CHOICE[sel]
    evr = (WIN[sel] + LOSS[sel]) / 2.0
    CR = np.where(ch == 0, s, 0.0)
    EV = np.where(ch == 1, evr / s_reward, 0.0)
    RPE = np.where(ch == 1, (OUTC[sel] - evr) / s_reward, 0.0)
    V = np.stack([CR, EV, RPE], axis=-1)
    pos0 = POS[sel] - 1
    F = 6 if cursor else 5
    X = np.zeros((n, len(gis), 12, F))
    X[..., 0] = 1.0
    X[..., 4] = ((POS[sel] - 1) / 29.0)[:, None, :]
    ar = np.arange(n)[:, None]
    for a, gi in enumerate(gis):
        gm = GAMMAS[gi]
        S = np.zeros((n, 3))
        Ssum = np.zeros((n, 30, 3))
        for t in range(30):
            S = gm * S + V[:, t]
            Ssum[:, t] = S
        Sr = Ssum[ar, pos0]
        Sr[pos0 == 0] = 0.0
        X[:, a, :, 1:4] = Sr
    if cursor:
        X[..., 5] = ((CUR[sel] - 50.0) / 25.0)[:, None, :]
    return X


ALLG = list(range(NG))
FIT_X = build_X(FIT, ALLG)
FIT_Y = Y[FIT]
FS = fit_stats(FIT_X, FIT_Y)
TEST_X = build_X(TE, ALLG)
TEST_Y = Y[TE]
ONES_FIT = np.ones(n_train_fit)

# Climatology C (all valid train devices, +0.5 smoothing)
if SCALE_CONT:
    # 103 cells: atom at exactly 0, 101 interior bins [b-0.5, b+0.5) cut to (0, 100), atom at exactly 100
    Ccounts = np.zeros((12, 103))
    for r in range(12):
        _yc = Y[TR, r]
        _b = np.clip(np.floor(_yc + 0.5), 0, 100).astype(int)
        _cell = np.where(_yc <= 0.0, 0, np.where(_yc >= 100.0, 102, _b + 1))
        Ccounts[r] = np.bincount(_cell, minlength=103)
else:
    Ccounts = np.zeros((12, 101))
    for r in range(12):
        Ccounts[r] = np.bincount(Y[TR, r].astype(int), minlength=101)
Cpmf = (Ccounts + 0.5) / np.sum(Ccounts + 0.5, axis=1, keepdims=True)
Ccdf = np.cumsum(Cpmf, axis=1)
CTAB = (Cpmf, Ccdf)

# PIT draws, sorted (id, k) order of test devices
VPIT = np.random.default_rng(SEED_PIT).random((n_test, 12))

# Derangement within designVersion group
_rp = np.random.default_rng(SEED_PERM)
PERM = np.arange(n_test)
for grp in (T_dv12, T_dv35):
    mg_ = len(grp)
    if mg_ < 2:
        raise RuntimeError("a designVersion group has fewer than 2 test devices; no derangement possible")
    while True:
        pp = _rp.permutation(mg_)
        if not np.any(pp == np.arange(mg_)):
            break
    PERM[grp] = grp[pp]

# Stage 5 descriptive checks (rating scale, cursor start, heaping)
atc_all = (Y == CUR) & np.isfinite(CUR)
chk = {}
for v in range(1, 6):
    sel = DV == v
    chk[f"chk_n_ratings_dv{v}"] = float(np.sum(sel) * 12)
    chk[f"chk_n_at_cursor_dv{v}"] = float(np.sum(atc_all[sel]))
_s12 = np.isin(DV, [1, 2])
_y12 = Y[_s12]
_n50 = np.sum(_y12 == 50); _n49 = np.sum(_y12 == 49); _n51 = np.sum(_y12 == 51)
chk["chk_heap50_ratio_dv12"] = float(_n50 / (0.5 * (_n49 + _n51))) if (_n49 + _n51) > 0 else float("nan")
_s35 = np.isin(DV, [3, 4, 5])
_y35 = Y[_s35]; _c35 = CUR[_s35]
_na = np.sum(_y35 == _c35); _nm = np.sum(_y35 == _c35 - 1); _np1 = np.sum(_y35 == _c35 + 1)
chk["chk_heapstart_ratio_dv35"] = float(_na / (0.5 * (_nm + _np1))) if (_nm + _np1) > 0 else float("nan")
chk["chk_share_at_start_dv35"] = float(_na / _y35.size) if _y35.size else float("nan")
chk["chk_share_at_start_m1_dv35"] = float(_nm / _y35.size) if _y35.size else float("nan")
chk["chk_share_at_start_p1_dv35"] = float(_np1 / _y35.size) if _y35.size else float("nan")
log("stage 5 checks:", chk)

# R5 on test devices
Yte = TEST_Y
Cte = CUR[TE]
atc_te = (Yte == Cte) & np.isfinite(Cte)
rob_share_end_ratings = float(np.mean((Yte == 0) | (Yte == 100)))
rob_share_at_cursor_dv12 = float(np.mean(atc_te[T_dv12]))
rob_share_at_cursor_dv35 = float(np.mean(atc_te[T_dv35]))
h5_approx_flag = int(max(rob_share_end_ratings, rob_share_at_cursor_dv12, rob_share_at_cursor_dv35) > 0.05)

# ---------------- Dry check of result names ----------------
PLAN_NAMES = (
    ["n_units_explore", "n_valid_explore", "n_excluded_play", "n_excluded_tie", "n_first_tp_gt1",
     "n_valid_age_1to6", "n_train", "n_train_fit", "n_test", "n_test_dv12", "n_test_dv35", "n_test_tp1",
     "n_refits", "s_reward", "em_gamma_start", "em_start_maxdiff_ll", "em_start_maxdiff_h1",
     "null_perm_gain_pooled", "null_perm_gain_ci_low", "null_perm_gain_ci_high",
     "null_perm_minus_ppos_pooled", "null_perm_minus_ppos_ci_low", "null_perm_minus_ppos_ci_high",
     "null_perm_minus_c_pooled", "null_perm_minus_c_ci_low", "null_perm_minus_c_ci_high",
     "clim_minus_p_pooled", "ppos_minus_p_pooled", "h1_gain_pooled", "h1_gain_ci_low", "h1_gain_ci_high",
     "h1_p", "h1_p_adj", "falsification_stat", "width_ratio_h1", "width_ratio_h2", "width_ratio_ft",
     "width_ratio_h3", "width_ratio_h4", "width_ratio_h7", "width_ratio_h8", "width_ratio_share_I",
     "width_ratio_share_IT"]
    + [f"h1_gain_k{k}{s}" for k in K1 for s in ("", "_ci_low", "_ci_high")]
    + [f"p_logscore_k{k}" for k in range(12)] + ["p_ft_logscore"]
    + [f"ft_h_gain_k{k}{s}" for k in K10 for s in ("", "_ci_low", "_ci_high")]
    + ["ft_h_gain_pooled", "ft_h_gain_ci_low", "ft_h_gain_ci_high", "ft_h_slope", "ft_h_slope_ci_low",
       "ft_h_slope_ci_high", "ft_n3_gain_k0", "ft_n3_gain_pooled", "ft_n3_gain_ci_low", "ft_n3_gain_ci_high",
       "ft_i_gain_pooled", "ft_i_gain_ci_low", "ft_i_gain_ci_high", "ft_it_gain_pooled", "ft_it_gain_ci_low",
       "ft_it_gain_ci_high", "ft_itr_gain_pooled", "ft_itr_gain_ci_low", "ft_itr_gain_ci_high", "n_k_ft_agree",
       "h1_gain_dv12", "h1_gain_dv12_ci_low", "h1_gain_dv12_ci_high", "h1_gain_dv35", "h1_gain_dv35_ci_low",
       "h1_gain_dv35_ci_high", "h1_het_Q", "h1_het_p", "share_I_dv12", "share_I_dv35", "shareI_het_p",
       "h2_gain_slope", "h2_slope_ci_low", "h2_slope_ci_high", "h2_p", "h2_p_adj", "h3_np0_gain",
       "h3_np0_ci_low", "h3_np0_ci_high", "h3_p", "h3_p_adj", "n3_k0_cov90", "n3_k0_cov90_ci_low",
       "n3_k0_cov90_ci_high", "n3_k0_cov50", "n3_k0_pit_bin1", "n3_k0_pit_bin10", "n3_k0_verdict",
       "p_k0_verdict", "h4_hn_gain_k1to5", "h4_hn_ci_low", "h4_hn_ci_high", "h4_p", "h4_p_adj",
       "n3_crossover_k", "n1_crossover_k", "n10_crossover_k", "h5_H_holds_count", "h5_H_fails_count",
       "h5_H_verdict_all", "h5_H_verdict_dv12", "h5_H_verdict_dv35", "h5_approx_flag", "h5_H_cov90_pooled",
       "h5_H_cov90_maxdev", "h6_P_holds_count", "h6_P_verdict_all", "cond_H_all_hold", "cond_H_fail_cells",
       "h_dev_cov90_low_share", "h_dev_cov90_low_expected", "gain_dev_q10", "gain_dev_median", "gain_dev_q90",
       "gain_dev_pos_share", "share_I_pooled", "share_I_ci_low", "share_I_ci_high", "share_IT_pooled",
       "share_IT_ci_low", "share_IT_ci_high", "share_ITR_pooled", "share_ITR_ci_low", "share_ITR_ci_high",
       "n_k_hp_excl0", "n_k_share_I_above08", "h7_hit_gain_pooled", "h7_hit_gain_ci_low",
       "h7_hit_gain_ci_high", "h7_p", "h7_p_adj", "h8_itr_gain_pooled", "h8_itr_gain_ci_low",
       "h8_itr_gain_ci_high", "h8_p", "h8_p_adj", "rob_tp1_gain_pooled", "rob_dv35_only_gain_pooled",
       "rob_logitnormal_gain_pooled", "rob_cursor_gain_pooled", "rob_share_end_ratings",
       "rob_share_at_cursor_dv12", "rob_share_at_cursor_dv35", "n_r9_excl_dv12", "n_r9_excl_dv35",
       "rob_r9_gain_dv12", "rob_r9_gain_dv12_ci_low", "rob_r9_gain_dv12_ci_high", "rob_r9_gain_dv35",
       "rob_r9_gain_dv35_ci_low", "rob_r9_gain_dv35_ci_high", "rob_r9_share_I_dv12", "rob_r9_share_I_dv35",
       "rob_r9_rel_shrink_dv12", "rob_r9_rel_shrink_dv35", "rob_r9_label"])
_name_re = re.compile(r"^[A-Za-z0-9_.]+$")
if len(set(PLAN_NAMES)) != len(PLAN_NAMES) or not all(_name_re.match(nm) for nm in PLAN_NAMES):
    raise RuntimeError("result name list has duplicates or invalid characters")
log(f"dry name check ok: {len(PLAN_NAMES)} plan names")

# ---------------- Fits: P (three starts), I, I+T, I+T+RPE ----------------
P_STARTS = []
for j, sg in enumerate(START_GIS):
    def _fitP(sg=sg):
        m0, prof = p_start(FS[0], FS[1], FS[2], SIGMAS, sg, DIAG5)
        m, ll, it = em_fit(m0, FS[0], FS[1], FS[2], 12, ONES_FIT, EM_MAX_MAIN)
        return np.concatenate([[prof], model_vec(m, ll, it)])
    v = run_unit(f"fitP_start{j}_v1", "emP", _fitP, 400.0)
    m, ll, it = vec_model(v[1:], ALLG, range(5), [], SIGMAS)
    P_STARTS.append((m, ll, it, int(v[0])))
    log(f"P start {j}: ll {ll:.6f}, iterations {it}")
em_gamma_start = float(GAMMAS[P_STARTS[0][3]])
best_j = 0
for j in (1, 2):
    if P_STARTS[j][1] > P_STARTS[best_j][1]:
        best_j = j
PMAIN = P_STARTS[best_j][0]
em_start_maxdiff_ll = float(max(s[1] for s in P_STARTS) - min(s[1] for s in P_STARTS))
log(f"main P fit from start {best_j}; mu {PMAIN['mu']}")

ITYPE_ALL = {}
ITYPE_MAIN = {}
for M in ("I", "IT", "ITR"):
    fits = []
    for gi in range(NG):
        def _fitI(M=M, gi=gi):
            m0 = itype_start(M, gi, FS[0], FS[1], FS[2], SIGMAS)
            m, ll, it = em_fit(m0, FS[0][:, [gi]], FS[1][:, [gi]], FS[2], 12, ONES_FIT, EM_MAX_MAIN)
            return model_vec(m, ll, it)
        v = run_unit(f"fit{M}_g{gi}_v1", "emI", _fitI, 120.0)
        R_ = ITYPE_R[M]
        m, ll, it = vec_model(v, [gi], R_, [f for f in range(5) if f not in R_], SIGMAS)
        fits.append((m, ll))
    ITYPE_ALL[M] = fits
    bi = 0
    for gi in range(1, NG):
        if fits[gi][1] > fits[bi][1]:
            bi = gi
    ITYPE_MAIN[M] = fits[bi][0]
    log(f"{M}: profiled gamma {GAMMAS[bi]}")

DPOS = pos_offsets(PMAIN, FIT_X, FIT_Y, ONES_FIT)
NPRI = n_prior(PMAIN)

# ---------------- Synthetic checks (plan 4.3), before real scoring ----------------
def synth_verdict(u):
    ind = cal_ind(u)
    reps = boot_block(ind, lambda Bm, ix: {f"c{j}": Bm[:, j] for j in range(16)}, None, B_BOOT, SEED_BOOT)
    lo = np.percentile(reps, 2.5, axis=0)
    hi = np.percentile(reps, 97.5, axis=0)
    return verdict_from(lo, hi)


def synthetic_checks():
    rng = np.random.default_rng(SEED_SYNTH)
    n = n_test
    Pm = PMAIN
    pig = np.exp(Pm["lpg"]); pig = pig / pig.sum()
    pis = np.exp(Pm["lps"]); pis = pis / pis.sum()
    gi = rng.choice(NG, size=n, p=pig)
    si = rng.choice(NS, size=n, p=pis)
    beta = rng.multivariate_normal(Pm["mu"], Pm["Sig"], size=n)
    z = np.einsum("nrf,nf->nr", TEST_X[np.arange(n), gi], beta) + SIGMAS[si][:, None] * rng.standard_normal((n, 12))
    ys = sim_obs(z)
    Vs = rng.random(n)
    zero = (np.zeros((n, NG, 5, 5)), np.zeros((n, NG, 5)), np.zeros(n))
    c0 = core(Pm, *zero, 0)
    lw0 = normlw(c0["lj"])
    m0, s0 = predict(Pm, c0, TEST_X[:, :, 0])
    y0 = ys[:, 0]
    lgP, flo, pmf = score_y(lw0, m0, s0, y0)
    v_true = synth_verdict(np.clip(flo + Vs * pmf, 0, 1))
    _, flo2, pmf2 = score_y(lw0, m0 + 0.5 * s0, s0, y0)
    v_shift = synth_verdict(np.clip(flo2 + Vs * pmf2, 0, 1))
    _, flo3, pmf3 = score_y(lw0, m0, 0.7 * s0, y0)
    v_sd = synth_verdict(np.clip(flo3 + Vs * pmf3, 0, 1))
    nres = n_predict(Pm, *zero, 0, [TEST_X[:, :, 0]], (3,), n_prior(Pm))
    mean, sd = nres[3][0]
    lgN = score_y(np.zeros((n, 1)), mean[:, None], sd[:, None], y0)[0]
    n3p0 = float(np.mean(lgN - lgP))
    Ls, LFs, _ = score_all(TEST_X, ys, ys, {"P": Pm}, {"P", "H"})
    ft0 = float(np.max(np.abs(LFs["H"][:, 0] - Ls["P"][:, 11])))
    # I share check: devices differ only in intercept and noise
    g0 = int(np.argmax(pig))

    def sim_I(Xa):
        m_ = Xa.shape[0]
        b = np.tile(Pm["mu"], (m_, 1))
        b[:, 0] = rng.normal(Pm["mu"][0], math.sqrt(Pm["Sig"][0, 0]), m_)
        s_ = SIGMAS[rng.choice(NS, size=m_, p=pis)]
        zz = np.einsum("nrf,nf->nr", Xa[:, g0], b) + s_[:, None] * rng.standard_normal((m_, 12))
        return sim_obs(zz)

    ytr = sim_I(FIT_X)
    yte = sim_I(TEST_X)
    FSs = fit_stats(FIT_X, ytr)
    Ps0, _ = p_start(FSs[0], FSs[1], FSs[2], SIGMAS, None, DIAG5)
    Ps, _, _ = em_fit(Ps0, FSs[0], FSs[1], FSs[2], 12, ONES_FIT, EM_MAX_MAIN)
    best = None
    for gj in range(NG):
        mI0 = itype_start("I", gj, FSs[0], FSs[1], FSs[2], SIGMAS)
        mI, llI, _ = em_fit(mI0, FSs[0][:, [gj]], FSs[1][:, [gj]], FSs[2], 12, ONES_FIT, EM_MAX_MAIN)
        if best is None or llI > best[1]:
            best = (mI, llI)
    Lsh, _, _ = score_all(TEST_X, yte, yte, {"P": Ps, "I": best[0]}, {"P", "H", "I"})
    num = sum(np.mean(Lsh["I"][:, k] - Lsh["P"][:, k]) for k in K1)
    dnm = sum(np.mean(Lsh["H"][:, k] - Lsh["P"][:, k]) for k in K1)
    share = float(num / dnm) if dnm != 0 else float("nan")
    return np.array([v_true, v_shift, v_sd, n3p0, ft0, share])


SYN = run_unit("synthetic_v1", "synth", synthetic_checks, 900.0)
syn_names = ["synth_true_verdict", "synth_shift_verdict", "synth_sd07_verdict", "synth_n3p_k0",
             "synth_ft0_maxabs", "synth_share_I"]
SYND = dict(zip(syn_names, [float(x) for x in SYN]))
log("synthetic checks:", SYND)
_syn_ok = (SYND["synth_true_verdict"] == 1 and SYND["synth_shift_verdict"] == -1
           and SYND["synth_sd07_verdict"] == -1 and SYND["synth_n3p_k0"] < 0
           and SYND["synth_ft0_maxabs"] < 1e-9 and 0.9 <= SYND["synth_share_I"] <= 1.1)
if not _syn_ok:
    raise RuntimeError(f"SYNTHETIC CHECK FAILED (plan 4.3: any miss stops the script before real scoring): {SYND}")

# ---------------- Main scoring ----------------
MODS_MAIN = {"P": PMAIN, "I": ITYPE_MAIN["I"], "IT": ITYPE_MAIN["IT"], "ITR": ITYPE_MAIN["ITR"]}
WANT_ALL = set(NEXT_MODELS) | set(FT_MODELS) | set(PIT_MODELS)


def score_pack(mods, Npri, dpos):
    L, LF, U = score_all(TEST_X, TEST_Y, TEST_Y, mods, WANT_ALL, Npri=Npri, dpos=dpos, Ctab=CTAB,
                         perm=PERM, Vp=VPIT)
    cols = [L[M] for M in NEXT_MODELS] + [LF[M] for M in FT_MODELS] + [U[M] for M in PIT_MODELS]
    return np.concatenate(cols, axis=1)


def unpack_scores(S):
    L, LF, U = {}, {}, {}
    o = 0
    for M in NEXT_MODELS:
        L[M] = S[:, o:o + 12]; o += 12
    for M in FT_MODELS:
        LF[M] = S[:, o:o + 11]; o += 11
    for M in PIT_MODELS:
        U[M] = S[:, o:o + 12]; o += 12
    return L, LF, U


SMAIN = run_unit("score_main_v1", "score", lambda: score_pack(MODS_MAIN, NPRI, DPOS), 900.0)
L0, LF0, U0 = unpack_scores(SMAIN)
Z0, ZN = build_Z(L0, LF0, U0)
ZIX = {nm: i for i, nm in enumerate(ZN)}
log(f"scored {n_test} test devices; Z has {Z0.shape[1]} columns")

# h1 under each EM start (R8)
H1_STARTS = []
for j in range(3):
    def _h1s(j=j):
        Ls, _, _ = score_all(TEST_X, TEST_Y, TEST_Y, {"P": P_STARTS[j][0]}, {"P", "H"})
        return np.array([np.mean([np.mean(Ls["H"][:, k] - Ls["P"][:, k]) for k in K1])])
    H1_STARTS.append(float(run_unit(f"h1_start{j}_v1", "h1s", _h1s, 300.0).ravel()[0]))
em_start_maxdiff_h1 = float(max(H1_STARTS) - min(H1_STARTS))
log(f"h1 by start {H1_STARTS}")

# ---------------- Strata ----------------
y1_tr = Y[TR, 0]
S1_cut = np.quantile(y1_tr, [1.0 / 3.0, 2.0 / 3.0])
y1_te = TEST_Y[:, 0]
S1_lab = np.where(y1_te <= S1_cut[0], 0, np.where(y1_te <= S1_cut[1], 1, 2))


def sigma_post6(Im, sel):
    X1 = build_X(sel, Im["gis"])
    y = Y[sel]
    XtX = np.einsum("ngrf,ngrh->ngfh", X1[:, :, :6], X1[:, :, :6])
    Xty = np.einsum("ngrf,nr->ngf", X1[:, :, :6], y[:, :6])
    yty = np.sum(y[:, :6] ** 2, axis=1)
    c = core(Im, XtX, Xty, yty, 6)
    w = np.exp(normlw(c["lj"]))
    return np.sum(w * Im["sig"][None, None, :], axis=(1, 2))


S3_tr = sigma_post6(ITYPE_MAIN["I"], TR)
S3_cut = np.quantile(S3_tr, [1.0 / 3.0, 2.0 / 3.0])
S3_te = sigma_post6(ITYPE_MAIN["I"], TE)
S3_lab = np.where(S3_te <= S3_cut[0], 0, np.where(S3_te <= S3_cut[1], 1, 2))

COLS_ALL = np.arange(len(ZN))
COLS_CALH = np.array([ZIX[nm] for nm in ZN if nm.startswith("cal_H_")])
COLS_R9 = np.array([ZIX[f"d_HP_{k}"] for k in range(12)] + [ZIX[f"d_IP_{k}"] for k in range(12)])
BLOCKS = [("all", np.arange(n_test), derive_main, COLS_ALL),
          ("dv12", T_dv12, derive_group, COLS_ALL),
          ("dv35", T_dv35, derive_group, COLS_ALL)]
for t in range(3):
    BLOCKS.append((f"S1t{t + 1}", np.flatnonzero(S1_lab == t), derive_calH, COLS_CALH))
for t in range(3):
    BLOCKS.append((f"S3t{t + 1}", np.flatnonzero(S3_lab == t), derive_calH, COLS_CALH))
for b_ in BLOCKS:
    log(f"block {b_[0]}: n = {len(b_[1])}")
    if len(b_[1]) < 2:
        raise RuntimeError(f"block {b_[0]} has fewer than 2 devices; bootstrap impossible")
BIX = {b_[0]: {ZN[c]: j for j, c in enumerate(b_[3])} for b_ in BLOCKS}

LAYOUT = []
HAT_parts = []
for name, idx, der, cols in BLOCKS:
    nms, hat = point_block(Z0[idx][:, cols], der, BIX[name])
    LAYOUT.append((name, nms))
    HAT_parts.append(hat)
HAT = np.concatenate(HAT_parts)
POSN = {}
_o = 0
for name, nms in LAYOUT:
    for nm in nms:
        POSN[(name, nm)] = _o
        _o += 1
D_TOT = _o
PROP = np.array([is_prop(nm) for name, nms in LAYOUT for nm in nms])
log(f"{D_TOT} bootstrap statistics over {len(BLOCKS)} blocks")


# ---------------- Fixed-prior bootstrap ----------------
def fixed_boot():
    parts = []
    for name, idx, der, cols in BLOCKS:
        parts.append(boot_block(Z0[idx][:, cols], der, BIX[name], B_BOOT, SEED_BOOT))
    return np.concatenate(parts, axis=1)


FIXB = run_unit("boot_fixed_v1", "boot", fixed_boot, 900.0)
if FIXB.shape != (B_BOOT, D_TOT):
    raise RuntimeError(f"fixed bootstrap shape {FIXB.shape}, expected {(B_BOOT, D_TOT)}")


# ---------------- Robustness R2, R3, R4 (point estimates) ----------------
def gain_hp(L):
    return float(np.mean([np.mean(L["H"][:, k] - L["P"][:, k]) for k in K1]))


def r2_run():
    trd = TR[np.isin(DV[TR], [3, 4, 5])]
    hsh = np.array([hashlib.sha256(("b33-fit-v1:" + str(int(IDS[i]))).encode("utf-8")).hexdigest() for i in trd])
    fsel = np.sort(trd[np.argsort(hsh, kind="mergesort")[:min(N_FIT_MAX, len(trd))]])
    Xf = build_X(fsel, ALLG)
    F2 = fit_stats(Xf, Y[fsel])
    m0, _ = p_start(F2[0], F2[1], F2[2], SIGMAS, None, DIAG5)
    m, ll, it = em_fit(m0, F2[0], F2[1], F2[2], 12, np.ones(len(fsel)), EM_MAX_MAIN)
    sub = TE[T_dv35]
    L, _, _ = score_all(build_X(sub, ALLG), Y[sub], Y[sub], {"P": m}, {"P", "H"})
    return np.array([gain_hp(L), len(fsel)])


NSV = 12 * n_test


def sv_logit(v):
    pz = (np.asarray(v, dtype=float) / 100.0 * (NSV - 1) + 0.5) / NSV
    return np.log(pz) - np.log1p(-pz)


def r3_run():
    zf = sv_logit(FIT_Y)
    rho = float(np.std(zf) / np.std(FIT_Y))
    sig3 = SIGMAS * rho
    F3 = fit_stats(FIT_X, zf)
    m0, _ = p_start(F3[0], F3[1], F3[2], sig3, None, np.array(DIAG5) * rho ** 2)
    m, ll, it = em_fit(m0, F3[0], F3[1], F3[2], 12, ONES_FIT, EM_MAX_MAIN)
    bf = lambda yc: (sv_logit(np.maximum(yc - 0.5, 0.0)), sv_logit(np.minimum(yc + 0.5, 100.0)))

    def tf(yc):
        # continuous contingency: logit-normal density of the squeezed rating, with log Jacobian
        pz = (np.asarray(yc, dtype=float) / 100.0 * (NSV - 1) + 0.5) / NSV
        return (np.log(pz) - np.log1p(-pz),
                math.log((NSV - 1) / (100.0 * NSV)) - np.log(pz) - np.log1p(-pz))

    L, _, _ = score_all(TEST_X, sv_logit(TEST_Y), TEST_Y, {"P": m}, {"P", "H"}, bfun=bf, tfun=tf)
    return np.array([gain_hp(L), rho])


def r4_run():
    Xf = build_X(FIT, ALLG, cursor=True)
    F4 = fit_stats(Xf, FIT_Y)
    m0, _ = p_start(F4[0], F4[1], F4[2], SIGMAS, None, DIAG5 + [1.0])
    m, ll, it = em_fit(m0, F4[0], F4[1], F4[2], 12, ONES_FIT, EM_MAX_MAIN)
    L, _, _ = score_all(build_X(TE, ALLG, cursor=True), TEST_Y, TEST_Y, {"P": m}, {"P", "H"})
    return np.array([gain_hp(L)])


R2 = run_unit("r2_dv35_v1", "rob", r2_run, 600.0)
rob_dv35_only_gain_pooled = float(R2[0])
R3 = run_unit("r3_logitnormal_v1", "rob", r3_run, 600.0)
rob_logitnormal_gain_pooled = float(R3[0])
_cur_ok = np.all(np.isfinite(CUR[FIT])) and np.all(np.isfinite(CUR[TE]))
if _cur_ok:
    rob_cursor_gain_pooled = float(run_unit("r4_cursor_v1", "rob", r4_run, 600.0).ravel()[0])
else:
    log("R4 not estimable: non-finite cursor start values in fit or test devices")
    rob_cursor_gain_pooled = float("nan")
log(f"R2 {rob_dv35_only_gain_pooled} (fit n {R2[1]}), R3 {rob_logitnormal_gain_pooled} (rho {R3[1]}), "
    f"R4 {rob_cursor_gain_pooled}")

# Integer-only descriptive sensitivity (REVISE round 1): integer test devices, main fit P,
# scored with the planned interval-censored integer pmf. Per-device H - P log-score differences.
TEI = np.flatnonzero(INTF[TE])  # positions within the test arrays


def intpmf_run():
    if len(TEI) == 0:
        return np.zeros((0, 12))
    sub = TE[TEI]
    L, _, _ = score_all(build_X(sub, ALLG), Y[sub], Y[sub], {"P": PMAIN}, {"P", "H"}, scale_cont=False)
    return L["H"] - L["P"]


D_INTPMF = run_unit("intpmf_score_v1", "rob", intpmf_run, 300.0).reshape(-1, 12)
log(f"integer-only integer-pmf scoring: {D_INTPMF.shape[0]} test devices")


# ---------------- Refit replicates (width-ratio standard, R = 400) ----------------
SUB_BLOCKS = [(name, idx) for name, idx, der, cols in BLOCKS if name != "all"]


def refit_one(b):
    rng = np.random.default_rng(SEED_REFIT_BASE + b)
    cw = np.bincount(rng.integers(0, n_train_fit, n_train_fit), minlength=n_train_fit).astype(float)
    wt = np.bincount(rng.integers(0, n_test, n_test), minlength=n_test).astype(float)
    wsub = {}
    for name, idx in SUB_BLOCKS:
        wfull = np.zeros(n_test)
        wfull[idx] = np.bincount(rng.integers(0, len(idx), len(idx)), minlength=len(idx))
        wsub[name] = wfull
    Pb, _, _ = em_fit(PMAIN, FS[0], FS[1], FS[2], 12, cw, EM_MAX_REFIT)
    mods = {"P": Pb}
    for M in ("I", "IT", "ITR"):
        best = None
        for gi in range(NG):
            mI, llI, _ = em_fit(ITYPE_ALL[M][gi][0], FS[0][:, [gi]], FS[1][:, [gi]], FS[2], 12, cw, EM_MAX_REFIT)
            if best is None or llI > best[1]:
                best = (mI, llI)
        mods[M] = best[0]
    dpos = pos_offsets(Pb, FIT_X, FIT_Y, cw)
    S = score_pack(mods, n_prior(Pb), dpos)
    L, LF, U = unpack_scores(S)
    Z, _ = build_Z(L, LF, U)
    out = []
    for name, idx, der, cols in BLOCKS:
        w = wt if name == "all" else wsub[name]
        Bm = ((w @ Z) / np.sum(w))[cols][None, :]
        d = der(Bm, BIX[name])
        out.append(np.array([float(v[0]) for v in d.values()]))
    return np.concatenate(out)


def refit_task(b):
    """Worker task: one refit replicate, seeded only by b (as in the serial version)."""
    t = time.time()
    v = refit_one(b)
    return b, v, time.time() - t


def refit_name(b):
    return f"refit_{b:04d}_v1"


def ckpt_entry_names():
    """Read-only listing of file and folder names under /ckpt (fix round 3).

    factoryplot.unit registers a name on every call, even when compute() raises, so the
    script must call it exactly once per refit name. This listing is only a hint for which
    replicates were already stored: a wrong hint costs time, never a wrong number, because
    the single factoryplot.unit call per name returns the stored value if one exists and
    computes (or takes the worker's value) otherwise."""
    names = set()
    try:
        for _root, dirs, files in os.walk("/ckpt"):
            names.update(dirs)
            names.update(files)
    except OSError:
        pass
    return names


def ckpt_hint(name, entries):
    return any(name in e for e in entries)


def _read(path):
    try:
        with open(path, "r") as fh:
            return fh.read().strip()
    except OSError:
        return None


def plan_workers():
    try:
        ncpu = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        ncpu = os.cpu_count() or 1
    quota = _read("/sys/fs/cgroup/cpu.max")
    if quota:
        parts = quota.split()
        if len(parts) == 2 and parts[0] != "max":
            try:
                ncpu = min(ncpu, max(1, int(math.floor(float(parts[0]) / float(parts[1]) + 1e-9))))
            except ValueError:
                pass
    avail = None
    mi = _read("/proc/meminfo")
    if mi:
        for line in mi.splitlines():
            if line.startswith("MemAvailable:"):
                avail = float(line.split()[1]) * 1024.0
    mmax = _read("/sys/fs/cgroup/memory.max")
    mcur = _read("/sys/fs/cgroup/memory.current")
    if mmax and mmax != "max" and mcur:
        try:
            left = float(mmax) - float(mcur)
            avail = left if avail is None else min(avail, left)
        except ValueError:
            pass
    per_worker = 0.3e9 + 60e3 * n_test  # rough peak bytes of one refit worker
    nw = ncpu if avail is None else min(ncpu, int(0.75 * avail // per_worker))
    return max(1, nw), ncpu, avail, per_worker


REFD = {}
missing_b = []
_CK = ckpt_entry_names()
for b in range(1, R_REFIT + 1):
    if ckpt_hint(refit_name(b), _CK):
        # one unit call for this name: returns the stored value, or computes it serially
        # (seeded only by b) if the hint was wrong
        v = unpack(factoryplot.unit(refit_name(b), lambda b=b: pack(refit_one(b))))
        if v.shape != (D_TOT,):
            raise RuntimeError(f"stored refit {b} has shape {v.shape}, expected {(D_TOT,)}")
        REFD[b] = v
    else:
        missing_b.append(b)
log(f"refit replicates in /ckpt: {len(REFD)}; to compute: {len(missing_b)}")

FINAL_RESERVE = 180.0  # seconds kept for widening, decisions, R9 and format bootstraps, figures, results
REFIT_EST = {"dt": 0.0}


def _store_refit(b, v):
    v = np.asarray(v, dtype=float)
    if v.shape != (D_TOT,):
        raise RuntimeError(f"refit {b} returned shape {v.shape}, expected {(D_TOT,)}")
    REFD[b] = unpack(factoryplot.unit(refit_name(b), lambda v=v: pack(v)))
    if len(REFD) % 10 == 0:
        log(f"refit replicates done: {len(REFD)}")


def _time_left_for(est):
    return (time.time() - T0) + est < 0.9 * BUDGET - FINAL_RESERVE


if missing_b:
    NW, NCPU, AVAIL, PERW = plan_workers()
    log(f"refit workers {NW} (cpus {NCPU}, available memory "
        f"{'unknown' if AVAIL is None else f'{AVAIL / 1e9:.2f} GB'}, about {PERW / 1e9:.2f} GB per worker)")
    queue = list(missing_b)
    if NW == 1:
        while queue and _time_left_for(REFIT_EST["dt"] * 1.2 if REFIT_EST["dt"] > 0 else 60.0):
            b = queue.pop(0)
            _, v, dt = refit_task(b)
            REFIT_EST["dt"] = max(REFIT_EST["dt"], dt)
            _store_refit(b, v)
    else:
        ctx = multiprocessing.get_context("fork")
        with ProcessPoolExecutor(max_workers=NW, mp_context=ctx) as ex:
            pending = set()
            # first wave: assume a pessimistic 120 s per replicate until one has finished
            while queue and len(pending) < NW and _time_left_for(120.0):
                pending.add(ex.submit(refit_task, queue.pop(0)))
            while pending:
                done, pending = wait(pending, return_when=FIRST_COMPLETED)
                for f in done:
                    b, v, dt = f.result()
                    REFIT_EST["dt"] = max(REFIT_EST["dt"], dt)
                    _store_refit(b, v)
                while queue and len(pending) < NW and _time_left_for(REFIT_EST["dt"] * 1.2):
                    pending.add(ex.submit(refit_task, queue.pop(0)))
    missing_b = [b for b in range(1, R_REFIT + 1) if b not in REFD]
    if missing_b:
        msg = (f"TIME BUDGET: {len(REFD)} of {R_REFIT} refit replicates done (slowest replicate "
               f"{REFIT_EST['dt']:.0f}s, workers {NW}, cpus {NCPU}, elapsed {time.time() - T0:.0f}s, budget "
               f"{BUDGET:.0f}s). The plan fixes R = {R_REFIT}, so no result is written. Finished replicates "
               f"are stored in /ckpt; a rerun of this unchanged script continues from there.")
        print(msg, flush=True)
        raise SystemExit(msg)

REFS = [REFD[b] for b in range(1, R_REFIT + 1)]
n_refits = len(REFS)
if n_refits != R_REFIT:
    raise RuntimeError(f"n_refits {n_refits} != {R_REFIT}; widening must not run")
REF = np.stack(REFS, axis=0)

guard("final_assembly", 60.0)

# ---------------- Widening ----------------
FIX = FIXB.copy()
FIX[~np.isfinite(FIX)] = np.nan
REF[~np.isfinite(REF)] = np.nan
sd_f = np.nanstd(FIX, axis=0, ddof=1)
sd_r = np.nanstd(REF, axis=0, ddof=1)
RATIO = np.where(sd_f > 0, sd_r / sd_f, np.nan)
FAC = np.where(np.isfinite(RATIO), np.maximum(1.0, RATIO), 1.0)
HATf = np.where(np.isfinite(HAT), HAT, np.nan)
SC = HATf[None, :] + FAC[None, :] * (FIX - HATf[None, :])
SC[:, PROP] = np.clip(SC[:, PROP], 0.0, 1.0)
LOHI = np.nanpercentile(SC, [2.5, 97.5], axis=0)
LO, HI = LOHI[0], LOHI[1]
_fin = np.isfinite(SC)
_nf = np.maximum(_fin.sum(axis=0), 1)
_le = ((SC <= 0) & _fin).sum(axis=0) / _nf
_ge = ((SC >= 0) & _fin).sum(axis=0) / _nf
PV = np.minimum(1.0, np.maximum(2.0 * np.minimum(_le, _ge), 1.0 / B_BOOT))

with open("/out/width_ratios.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["block", "statistic", "estimate", "sd_fixed", "sd_refit", "width_ratio", "ci_low", "ci_high", "p"])
    for (name, nm), j in POSN.items():
        wr.writerow([name, nm, repr(float(HAT[j])), repr(float(sd_f[j])), repr(float(sd_r[j])),
                     repr(float(RATIO[j])), repr(float(LO[j])), repr(float(HI[j])), repr(float(PV[j]))])


def S_(block, nm):
    j = POSN[(block, nm)]
    return float(HAT[j]), float(LO[j]), float(HI[j]), float(PV[j]), float(RATIO[j])


def scaled(block, nm):
    return SC[:, POSN[(block, nm)]]


RES = {}

# ---------------- Null model first ----------------
for key, nm in (("null_perm_gain", "null_perm_gain_pooled"), ("null_perm_minus_ppos", "null_perm_minus_ppos_pooled"),
                ("null_perm_minus_c", "null_perm_minus_c_pooled")):
    h, lo, hi, p, ra = S_("all", nm)
    RES[nm] = h
    RES[f"{key}_ci_low"] = lo
    RES[f"{key}_ci_high"] = hi
RES["clim_minus_p_pooled"] = S_("all", "clim_minus_p_pooled")[0]
RES["ppos_minus_p_pooled"] = S_("all", "ppos_minus_p_pooled")[0]
if RES["null_perm_minus_ppos_ci_high"] <= 0:
    null_label = "population misfit (position)"
elif RES["null_perm_minus_ppos_ci_low"] > 0 and RES["null_perm_minus_c_ci_low"] > 0:
    null_label = "leakage suspected"
else:
    null_label = "unresolved"
log(f"null: perm gain {RES['null_perm_gain_pooled']} CI [{RES['null_perm_gain_ci_low']}, "
    f"{RES['null_perm_gain_ci_high']}]; follow-up label if triggered: {null_label}")
if RES["null_perm_gain_ci_low"] > 0:
    msg = (f"STOP RULE (plan section 4): null_perm_gain_ci_low = {RES['null_perm_gain_ci_low']} > 0. "
           f"Label 'leakage or population misfit'; follow-up label '{null_label}'. No gain result is reported; "
           f"the run returns to the lab head. Null numbers: "
           + json.dumps({k: v for k, v in RES.items()}))
    print(msg, flush=True)
    raise RuntimeError(msg)

# ---------------- Counts and fits ----------------
RES.update({"n_units_explore": n_units_explore, "n_valid_explore": n_valid, "n_excluded_play": n_excluded_play,
            "n_excluded_tie": n_excluded_tie, "n_first_tp_gt1": n_first_tp_gt1,
            "n_valid_age_1to6": n_valid_age_1to6, "n_train": n_train, "n_train_fit": n_train_fit,
            "n_test": n_test, "n_test_dv12": n_test_dv12, "n_test_dv35": n_test_dv35, "n_test_tp1": n_test_tp1,
            "n_refits": n_refits, "s_reward": s_reward, "em_gamma_start": em_gamma_start,
            "em_start_maxdiff_ll": em_start_maxdiff_ll, "em_start_maxdiff_h1": em_start_maxdiff_h1})

# ---------------- H1 and per-k curve ----------------
h, lo, hi, p, ra = S_("all", "h1_gain_pooled")
RES.update({"h1_gain_pooled": h, "h1_gain_ci_low": lo, "h1_gain_ci_high": hi, "h1_p": p,
            "falsification_stat": hi, "width_ratio_h1": ra})
h1_ci_has0 = (lo <= 0 <= hi)
f2_p = []
for k in K1:
    h, lo, hi, p, ra = S_("all", f"h1_gain_k{k}")
    RES[f"h1_gain_k{k}"] = h
    RES[f"h1_gain_k{k}_ci_low"] = lo
    RES[f"h1_gain_k{k}_ci_high"] = hi
    f2_p.append(p)
f2_adj = bh(f2_p)
for i, k in enumerate(K1):
    RES[f"f2_p_k{k}"] = f2_p[i]
    RES[f"f2_p_adj_k{k}"] = float(f2_adj[i])
for k in range(12):
    RES[f"p_logscore_k{k}"] = S_("all", f"p_logscore_k{k}")[0]
RES["p_ft_logscore"] = S_("all", "p_ft_logscore")[0]

# H2 slope
h, lo, hi, p, ra = S_("all", "h2_gain_slope")
RES.update({"h2_gain_slope": h, "h2_slope_ci_low": lo, "h2_slope_ci_high": hi, "h2_p": p, "width_ratio_h2": ra})


def slope_checks(nm, prefix):
    sc = scaled("all", nm)
    finshare = float(np.mean(np.isfinite(sc)))
    scf = sc[np.isfinite(sc)]
    sk = float(stats.skew(scf)) if len(scf) > 2 else float("nan")
    se = float(np.std(scf, ddof=1)) if len(scf) > 1 else float("nan")
    z = S_("all", nm)[0] / se if se and se > 0 else float("nan")
    zp = float(2.0 * stats.norm.sf(abs(z))) if np.isfinite(z) else float("nan")
    ok = int(np.isfinite(sk) and abs(sk) <= 1.0 and finshare >= 0.99)
    RES[f"{prefix}_skew"] = sk
    RES[f"{prefix}_finite_share"] = finshare
    RES[f"{prefix}_assump_ok"] = ok
    RES[f"{prefix}_z_p"] = zp


slope_checks("h2_gain_slope", "chk_h2_slope")

# Fixed-target curve
for k in K10:
    h, lo, hi, p, ra = S_("all", f"ft_h_gain_k{k}")
    RES[f"ft_h_gain_k{k}"] = h
    RES[f"ft_h_gain_k{k}_ci_low"] = lo
    RES[f"ft_h_gain_k{k}_ci_high"] = hi
h, lo, hi, p, ra = S_("all", "ft_h_gain_pooled")
RES.update({"ft_h_gain_pooled": h, "ft_h_gain_ci_low": lo, "ft_h_gain_ci_high": hi})
h, lo, hi, p, ra = S_("all", "ft_h_slope")
RES.update({"ft_h_slope": h, "ft_h_slope_ci_low": lo, "ft_h_slope_ci_high": hi, "width_ratio_ft": ra})
slope_checks("ft_h_slope", "chk_ft_slope")
RES["ft_n3_gain_k0"] = S_("all", "ft_n3_gain_k0")[0]
for nm in ("ft_n3", "ft_i", "ft_it", "ft_itr"):
    h, lo, hi, p, ra = S_("all", f"{nm}_gain_pooled")
    RES[f"{nm}_gain_pooled"] = h
    RES[f"{nm}_gain_ci_low"] = lo
    RES[f"{nm}_gain_ci_high"] = hi
RES["n_k_ft_agree"] = int(sum(1 for k in K10 if RES[f"h1_gain_k{k}_ci_low"] > 0 and RES[f"ft_h_gain_k{k}_ci_low"] > 0))

# H3
h, lo, hi, p, ra = S_("all", "h3_np0_gain")
RES.update({"h3_np0_gain": h, "h3_np0_ci_low": lo, "h3_np0_ci_high": hi, "h3_p": p, "width_ratio_h3": ra})
h, lo, hi, p, ra = S_("all", "cal_N3_0_0")
RES.update({"n3_k0_cov90": h, "n3_k0_cov90_ci_low": lo, "n3_k0_cov90_ci_high": hi})
RES["n3_k0_cov50"] = S_("all", "cal_N3_0_1")[0]
RES["n3_k0_pit_bin1"] = S_("all", "cal_N3_0_6")[0]
RES["n3_k0_pit_bin10"] = S_("all", "cal_N3_0_15")[0]


def verdict(block, M, k):
    lo = np.array([LO[POSN[(block, f"cal_{M}_{k}_{j}")]] for j in range(16)])
    hi = np.array([HI[POSN[(block, f"cal_{M}_{k}_{j}")]] for j in range(16)])
    return verdict_from(lo, hi)


RES["n3_k0_verdict"] = verdict("all", "N3", 0)
RES["p_k0_verdict"] = verdict("all", "P", 0)

# H4
h, lo, hi, p, ra = S_("all", "h4_hn_gain_k1to5")
RES.update({"h4_hn_gain_k1to5": h, "h4_hn_ci_low": lo, "h4_hn_ci_high": hi, "h4_p": p, "width_ratio_h4": ra})


def crossover(c):
    los = {k: S_("all", f"n{c}p_k{k}")[1] for k in K1}
    for k in K1:
        if all(los[kk] > 0 for kk in range(k, 12)):
            return k
    return 99


RES["n3_crossover_k"] = crossover(3)
RES["n1_crossover_k"] = crossover(1)
RES["n10_crossover_k"] = crossover(10)

# H5, H6 calibration
vH = [verdict("all", "H", k) for k in K1]
RES["h5_H_holds_count"] = int(sum(1 for v in vH if v == 1))
RES["h5_H_fails_count"] = int(sum(1 for v in vH if v == -1))
RES["h5_H_verdict_all"] = 1 if all(v == 1 for v in vH) else (-1 if any(v == -1 for v in vH) else 0)
for gname in ("dv12", "dv35"):
    vg = [verdict(gname, "H", k) for k in K1]
    RES[f"h5_H_verdict_{gname}"] = 1 if all(v == 1 for v in vg) else (-1 if any(v == -1 for v in vg) else 0)
RES["h5_approx_flag"] = h5_approx_flag
RES["h5_H_cov90_pooled"] = S_("all", "h5_H_cov90_pooled")[0]
RES["h5_H_cov90_maxdev"] = float(max(abs(S_("all", f"cal_H_{k}_0")[0] - 0.90) for k in K1))
vP = [verdict("all", "P", k) for k in range(12)]
RES["h6_P_holds_count"] = int(sum(1 for v in vP if v == 1))
RES["h6_P_verdict_all"] = 1 if all(v == 1 for v in vP) else (-1 if any(v == -1 for v in vP) else 0)

# Conditional calibration
cells = []
small = False
for t in range(1, 4):
    if len(BLOCKS[2 + t][1]) < 20:
        small = True
    cells += [verdict(f"S1t{t}", "H", k) for k in K1]
for gname, gidx in (("dv12", T_dv12), ("dv35", T_dv35)):
    if len(gidx) < 20:
        small = True
    cells += [verdict(gname, "H", k) for k in range(12)]
for t in range(1, 4):
    if len(BLOCKS[5 + t][1]) < 20:
        small = True
    cells += [verdict(f"S3t{t}", "H", k) for k in range(6, 12)]
RES["cond_H_all_hold"] = float("nan") if small else int(all(v == 1 for v in cells))
RES["cond_H_fail_cells"] = float("nan") if small else int(sum(1 for v in cells if v == -1))

with open("/out/calibration_verdicts.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["block", "model", "k", "verdict"])
    for name, idx, der, cols in BLOCKS:
        models = PIT_MODELS if der in (derive_main, derive_group) else ["H"]
        for M in models:
            for k in range(12):
                wr.writerow([name, M, k, verdict(name, M, k)])

# Spread across individuals
inH = np.stack([cal_ind(U0["H"][:, k])[:, 0] for k in K1], axis=1)
RES["h_dev_cov90_low_share"] = float(np.mean(inH.sum(axis=1) <= 7))
RES["h_dev_cov90_low_expected"] = float(stats.binom.cdf(7, 11, 0.9))
dev_gain = np.mean(np.stack([L0["H"][:, k] - L0["P"][:, k] for k in K1], axis=1), axis=1)
RES["gain_dev_q10"] = float(np.quantile(dev_gain, 0.10))
RES["gain_dev_median"] = float(np.quantile(dev_gain, 0.50))
RES["gain_dev_q90"] = float(np.quantile(dev_gain, 0.90))
RES["gain_dev_pos_share"] = float(np.mean(dev_gain > 0))

# Shares (not estimable if the h1 CI includes 0)
for nm, key, wkey in (("share_I_pooled", "share_I", "width_ratio_share_I"),
                      ("share_IT_pooled", "share_IT", "width_ratio_share_IT"),
                      ("share_ITR_pooled", "share_ITR", None)):
    h, lo, hi, p, ra = S_("all", nm)
    if h1_ci_has0:
        h = lo = hi = float("nan")
    RES[nm] = h
    RES[f"{key}_ci_low"] = lo
    RES[f"{key}_ci_high"] = hi
    if wkey:
        RES[wkey] = ra
excl0 = [k for k in K1 if RES[f"h1_gain_k{k}_ci_low"] > 0 or RES[f"h1_gain_k{k}_ci_high"] < 0]
RES["n_k_hp_excl0"] = len(excl0)
RES["n_k_share_I_above08"] = int(sum(1 for k in excl0 if S_("all", f"shareI_k{k}")[1] > 0.8))

# H7, H8
h, lo, hi, p, ra = S_("all", "h7_hit_gain_pooled")
RES.update({"h7_hit_gain_pooled": h, "h7_hit_gain_ci_low": lo, "h7_hit_gain_ci_high": hi, "h7_p": p,
            "width_ratio_h7": ra})
h, lo, hi, p, ra = S_("all", "h8_itr_gain_pooled")
RES.update({"h8_itr_gain_pooled": h, "h8_itr_gain_ci_low": lo, "h8_itr_gain_ci_high": hi, "h8_p": p,
            "width_ratio_h8": ra})

# F1 correction
f1 = ["h1_p", "h2_p", "h3_p", "h4_p", "h7_p", "h8_p"]
f1_adj = bh([RES[nm] for nm in f1])
for nm, a in zip(f1, f1_adj):
    RES[nm + "_adj"] = float(a)

# ---------------- Group mandate and heterogeneity ----------------
for gname in ("dv12", "dv35"):
    h, lo, hi, p, ra = S_(gname, "h1_gain_pooled")
    RES[f"h1_gain_{gname}"] = h
    RES[f"h1_gain_{gname}_ci_low"] = lo
    RES[f"h1_gain_{gname}_ci_high"] = hi
    sh, slo, shi, sp, sra = S_(gname, "share_I_pooled")
    RES[f"share_I_{gname}"] = float("nan") if (lo <= 0 <= hi) else sh


def het_test(nm, prefix, ests):
    reps = [scaled(g, nm) for g in ("dv12", "dv35")]
    sks, fins, ses = [], [], []
    for r in reps:
        rf = r[np.isfinite(r)]
        fins.append(float(np.mean(np.isfinite(r))))
        sks.append(float(stats.skew(rf)) if len(rf) > 2 else float("nan"))
        ses.append(float(np.std(rf, ddof=1)) if len(rf) > 1 else float("nan"))
    e = np.array(ests)
    se = np.array(ses)
    w = 1.0 / se ** 2
    pooled = np.sum(w * e) / np.sum(w)
    Q = float(np.sum(w * (e - pooled) ** 2))
    ok = all(np.isfinite(s) and abs(s) <= 1.0 for s in sks) and all(f >= 0.99 for f in fins)
    if ok:
        p = float(stats.chi2.sf(Q, 1))
    else:
        p = boot_p(reps[1] - reps[0])
    RES[f"{prefix}_skew_dv12"] = sks[0]
    RES[f"{prefix}_skew_dv35"] = sks[1]
    RES[f"{prefix}_finite_min"] = min(fins)
    RES[f"{prefix}_fallback"] = 0 if ok else 1
    return Q, p


Q1, p1 = het_test("h1_gain_pooled", "chk_h1_het", [RES["h1_gain_dv12"], RES["h1_gain_dv35"]])
RES["h1_het_Q"] = Q1
RES["h1_het_p"] = p1
if np.isfinite(RES["share_I_dv12"]) and np.isfinite(RES["share_I_dv35"]):
    Qs, ps = het_test("share_I_pooled", "chk_shareI_het", [RES["share_I_dv12"], RES["share_I_dv35"]])
    RES["chk_shareI_het_Q"] = Qs
    RES["shareI_het_p"] = ps
else:
    RES["shareI_het_p"] = float("nan")
f3 = bh([RES["h1_het_p"], RES["shareI_het_p"]])
RES["h1_het_p_adj"] = float(f3[0])
RES["shareI_het_p_adj"] = float(f3[1])

# ---------------- Robustness ----------------
tp1 = np.flatnonzero(TP[TE] == 1)
RES["rob_tp1_gain_pooled"] = float(np.mean([np.mean(L0["H"][tp1, k] - L0["P"][tp1, k]) for k in K1])) \
    if len(tp1) >= 20 else float("nan")
RES["rob_dv35_only_gain_pooled"] = rob_dv35_only_gain_pooled
RES["rob_logitnormal_gain_pooled"] = rob_logitnormal_gain_pooled
RES["rob_cursor_gain_pooled"] = rob_cursor_gain_pooled
RES["rob_share_end_ratings"] = rob_share_end_ratings
RES["rob_share_at_cursor_dv12"] = rob_share_at_cursor_dv12
RES["rob_share_at_cursor_dv35"] = rob_share_at_cursor_dv35
RES["rob_r7_P_cov90_pooled_k0to11"] = S_("all", "rob_r7_P_cov90_pooled_k0to11")[0]
RES["rob_r7_P_cov90_pooled_k1to11"] = S_("all", "rob_r7_P_cov90_pooled_k1to11")[0]

# R9 cursor anchoring (main fit, fixed-prior CIs, resampling within the group's R9 devices)
atc_n = atc_te.sum(axis=1)
r9n = {}
for gname, gidx in (("dv12", T_dv12), ("dv35", T_dv35)):
    keep = gidx[atc_n[gidx] <= 1]
    RES[f"n_r9_excl_{gname}"] = int(len(gidx) - len(keep))
    r9n[gname] = len(keep)
    if len(keep) < 20:
        for s_ in ("", "_ci_low", "_ci_high"):
            RES[f"rob_r9_gain_{gname}{s_}"] = float("nan")
        RES[f"rob_r9_share_I_{gname}"] = float("nan")
        continue
    ixr = {ZN[c]: j for j, c in enumerate(COLS_R9)}
    Zr = Z0[keep][:, COLS_R9]
    nms, hat = point_block(Zr, derive_r9, ixr)
    reps = boot_block(Zr, derive_r9, ixr, B_BOOT, SEED_BOOT)
    gl, gh = np.nanpercentile(reps[:, 0], [2.5, 97.5])
    RES[f"rob_r9_gain_{gname}"] = float(hat[0])
    RES[f"rob_r9_gain_{gname}_ci_low"] = float(gl)
    RES[f"rob_r9_gain_{gname}_ci_high"] = float(gh)
    RES[f"rob_r9_share_I_{gname}"] = float("nan") if (gl <= 0 <= gh) else float(hat[1])
    RES[f"chk_r9_n_{gname}"] = len(keep)
for gname in ("dv12", "dv35"):
    hg = RES[f"h1_gain_{gname}"]
    rg = RES[f"rob_r9_gain_{gname}"]
    RES[f"rob_r9_rel_shrink_{gname}"] = float(1.0 - rg / hg) if (hg > 0 and np.isfinite(rg)) else float("nan")
s12 = RES["rob_r9_rel_shrink_dv12"]
s35 = RES["rob_r9_rel_shrink_dv35"]
g12 = RES["h1_gain_dv12"]
g35 = RES["h1_gain_dv35"]
if r9n["dv12"] < 20 or r9n["dv35"] < 20 or (g12 <= 0 and g35 <= 0):
    r9_label = -9
else:
    ca = g12 > 0
    cb = g12 >= 2.0 * max(g35, 0.0)
    cc = np.isfinite(s12) and s12 >= 0.5
    cd = (not np.isfinite(s35)) or (np.isfinite(s12) and s12 - s35 >= 0.25)
    if ca and cb and cc and cd:
        r9_label = 1
    elif (np.isfinite(s12) and s12 >= 0.5) or (np.isfinite(s35) and s35 >= 0.5):
        r9_label = 2
    else:
        r9_label = 0
RES["rob_r9_label"] = r9_label
log(f"R9 label {r9_label} (code 1 reads 'consistent with cursor anchoring')")

# ---------------- REVISE round 1: rating-format descriptives (no refit, no correction) ----------------
_v12 = np.isin(DV, [1, 2])
_v35 = np.isin(DV, [3, 4, 5])
RES["chk_fmt_share_nonint_dv12"] = float(np.mean(~INTF[_v12])) if np.any(_v12) else float("nan")
RES["chk_fmt_share_nonint_dv35"] = float(np.mean(~INTF[_v35])) if np.any(_v35) else float("nan")
INTF_TE = INTF[TE]
RES["chk_fmt_share_nonint_test_dv12"] = float(np.mean(~INTF_TE[T_dv12])) if len(T_dv12) else float("nan")
RES["chk_fmt_share_nonint_test_dv35"] = float(np.mean(~INTF_TE[T_dv35])) if len(T_dv35) else float("nan")

FMT_GROUPS = {"pooled": np.arange(n_test), "dv12": T_dv12, "dv35": T_dv35}
_ixr9 = {ZN[c]: j for j, c in enumerate(COLS_R9)}
for fmt, fmask in (("int", INTF_TE), ("nonint", ~INTF_TE)):
    for grp, gidx in FMT_GROUPS.items():
        rows = gidx[fmask[gidx]]
        RES[f"chk_fmt_n_{fmt}_{grp}"] = int(len(rows))
        if len(rows) < 20:
            for s_ in ("", "_ci_low", "_ci_high"):
                RES[f"rob_fmt_{fmt}_gain_{grp}{s_}"] = float("nan")
            RES[f"rob_fmt_{fmt}_share_I_{grp}"] = float("nan")
            continue
        Zr = Z0[rows][:, COLS_R9]
        _, hat = point_block(Zr, derive_r9, _ixr9)
        reps = boot_block(Zr, derive_r9, _ixr9, B_BOOT, SEED_BOOT)
        gl, gh = np.nanpercentile(reps[:, 0], [2.5, 97.5])
        RES[f"rob_fmt_{fmt}_gain_{grp}"] = float(hat[0])
        RES[f"rob_fmt_{fmt}_gain_{grp}_ci_low"] = float(gl)
        RES[f"rob_fmt_{fmt}_gain_{grp}_ci_high"] = float(gh)
        RES[f"rob_fmt_{fmt}_share_I_{grp}"] = float("nan") if (gl <= 0 <= gh) else float(hat[1])


def derive_dhp(Bm, ix):
    return {"gain": Bm[:, 1:12].mean(axis=1)}


_dv_tei = DV[TE][TEI]
INT_GROUPS = {"pooled": np.arange(len(TEI)), "dv12": np.flatnonzero(np.isin(_dv_tei, [1, 2])),
              "dv35": np.flatnonzero(np.isin(_dv_tei, [3, 4, 5]))}
for grp, rows in INT_GROUPS.items():
    if len(rows) < 20:
        for s_ in ("", "_ci_low", "_ci_high"):
            RES[f"rob_intpmf_int_gain_{grp}{s_}"] = float("nan")
        continue
    Zr = D_INTPMF[rows]
    _, hat = point_block(Zr, derive_dhp, None)
    reps = boot_block(Zr, derive_dhp, None, B_BOOT, SEED_BOOT)
    gl, gh = np.nanpercentile(reps[:, 0], [2.5, 97.5])
    RES[f"rob_intpmf_int_gain_{grp}"] = float(hat[0])
    RES[f"rob_intpmf_int_gain_{grp}_ci_low"] = float(gl)
    RES[f"rob_intpmf_int_gain_{grp}_ci_high"] = float(gh)

# Exploratory deviation (lab head optional item): PIT summaries excluding ratings at the cursor start
for M, ks in (("H", K1), ("P", list(range(12)))):
    uu = np.concatenate([U0[M][~atc_te[:, k], k] for k in ks])
    uu = uu[np.isfinite(uu)]
    RES[f"chk_pitx_n_{M}"] = int(len(uu))
    if len(uu) == 0:
        ind_m = np.full(16, np.nan)
    else:
        ind_m = cal_ind(uu).mean(axis=0)
    for j, nm in enumerate(["cov90", "cov50", "lt05", "gt95", "lt25", "gt75"]):
        RES[f"rob_pitx_{M}_{nm}"] = float(ind_m[j])
    for j in range(10):
        RES[f"rob_pitx_{M}_bin{j + 1}"] = float(ind_m[6 + j])
log("format split and integer-only sensitivity done")

# Stage 5 checks, synthetic checks, parse counters
RES.update(chk)
RES.update(SCALE_CHK)
RES.update(SYND)
for k in CNT_KEYS:
    RES[f"chk_cnt_{k}"] = CNT[k]
RES["chk_null_label_code"] = {"population misfit (position)": 1, "leakage suspected": 2, "unresolved": 0}[null_label]
for j in range(3):
    RES[f"chk_em_start{j}_ll"] = P_STARTS[j][1]
    RES[f"chk_em_start{j}_h1"] = H1_STARTS[j]
RES["chk_em_best_start"] = best_j
RES["chk_r2_n_fit"] = float(R2[1])
RES["chk_r3_rho"] = float(R3[1])

# ---------------- Figures (per-device values, n = n_test) ----------------
factoryplot.figure("f6_device_gain_hist", "hist", [float(x) for x in dev_gain],
                   labels=("Per-device mean gain (nats)", "Devices"), n_inferential="n_test",
                   title="Per-device mean gain of H over P, k = 1..11 (test devices)")
factoryplot.figure("f4_pit_n3_k0", "hist", [float(x) for x in U0["N3"][:, 0]],
                   labels=("PIT bin", "Devices"), n_inferential="n_test",
                   title="Randomised PIT of N(3) at k = 0")
factoryplot.figure("f4_pit_p_k0", "hist", [float(x) for x in U0["P"][:, 0]],
                   labels=("PIT bin", "Devices"), n_inferential="n_test",
                   title="Randomised PIT of P at k = 0")
factoryplot.figure("f4_pit_h_k1", "hist", [float(x) for x in U0["H"][:, 1]],
                   labels=("PIT bin", "Devices"), n_inferential="n_test",
                   title="Randomised PIT of H at k = 1")

# ---------------- Results ----------------
missing = [nm for nm in PLAN_NAMES if nm not in RES]
if missing:
    raise RuntimeError(f"BUG: plan numbers not computed: {missing}")
OUT = {}
for nm, v in RES.items():
    if not _name_re.match(nm):
        raise RuntimeError(f"invalid result name {nm}")
    fv = float(v)
    OUT[nm] = fv if math.isfinite(fv) else None
for nm in PLAN_NAMES:
    if OUT[nm] is None:
        log(f"not estimable: {nm}")
log("primary h1_gain_pooled =", OUT["h1_gain_pooled"], "CI", OUT["h1_gain_ci_low"], OUT["h1_gain_ci_high"])
factoryplot.results(OUT)
log("done")
