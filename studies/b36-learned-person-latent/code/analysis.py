"""
B36 analysis script, stage 5, exploratory phase.

Task: labB-b36, card B36, frozen plan analysis/plan.md (revision 2, run r20261116232939-e7a132,
      critic ACCEPT run r20261116233538-edf017).
Date: 2026-11-16. Role: analyst (analysis_script). Nothing here is a confirmatory result.

Inputs (read-only): /data/gbe/subjData.tsv (exploration part only), /job/vocabulary.csv
Outputs: /out/results.json (factoryplot.results), /out/<figure>.png (factoryplot.figure),
         /out/masked_table_sha256.txt (stage 5 blinding item), /out/gates.json (gate values,
         written before any stop rule can fire).
Checkpoints: /ckpt through factoryplot.unit only. Units are training blocks of 10 epochs, probe
         fits, synthetic calibration and Q mixture scoring.

Seeds (all from the plan; one place, used everywhere):
  training           numpy SeedSequence(36036), child (run index, block) per training run
  bootstrap          numpy default_rng(22024), one resample count matrix per id set, B = 2000
  PIT stream         numpy default_rng(22024), a separate generator reserved for PIT draws
  J-perm derangement numpy default_rng(36099)
  Q mixture sets     numpy default_rng(36098)
  S2syn              calibration 36201, level d1 36202, level d2 36203
  S0 / S1syn draws   36204 / 36205 (the plan names no seed for these two draws; fixed here)

Long work runs in units. If the wall budget (env FACTORY_SANDBOX_S) is nearly used, the script
exits with code 75 (EX_TEMPFAIL) and the message "TIME BUDGET" on stdout and stderr, and writes
/out/progress.json; a rerun continues from /ckpt with identical numbers, because every unit is
seeded from its own fixed index. Fix round 1 (2026-11-17): the earlier exit code 3 was read by the
runner as a DataError with an empty error tail, because the message went to stdout only.

Round after owner decision D-271 option (a), 2026-11-22 (run r20261122135903-475ae5). P, H, the trial
variables and the bin rule now follow B22 exactly, read from notes/ref-b22/ (b22-plan.md sections 2 to 4,
b22-main.py.txt): rating_scaled from the scale ends over all exploration plays; bin width r by the B22 item 5
rule; bin [y - r/2, y + r/2] with an end bin wherever an edge reaches 0 or 1 (b22-main.py.txt comp_score);
T_trial = trials before rating j / 30 with rating 1 at 0 trials; gamma grid 0.05..0.95 (19 points, compute
level 0, as B22's reported run); fixed part = pooled OLS on [1, kernels, T, designVersion and deviceType
dummies] per gamma; Sigma_R(g) by B22's method of moments; sigma grid of 20 log-spaced values between the 2.5th
and 97.5th percentile of per-id residual SD at gamma_star (lower end at least r/2); joint EM over the 380
(g, s) components, tolerance 1e-6, cap 5000 (as B22's run); log pi floored at 1e-300. P = H's prior
predictive. B22's R1 replaces the earlier last-rating default. Estimands, gates, seeds, decision rules and
result names are unchanged. Every unit name except the first-play parse carries the suffix "__b22m", so no
checkpoint from the earlier P and H can be reused by mistake. The 380-component predictives are never stored
whole: every H or P quantity is accumulated per gamma value in one streaming pass (h_stream).

Round after critic REVISE 1 and lab head run r20261204204740-57fc6d (2026-12-04). No estimand, seed, gate, decision
rule, unit name or key-number computation changes. Added outputs only:
- /out/dump_*.npy per-target arrays on primary held-out ids (log scores of J per seed and 5-seed mean, C per seed,
  H, P, F, JF per seed and mean, CF per seed and mean, R; PIT inputs Fl, Fu for J and H and the PIT uniforms;
  ids, design stratum, device code, rater flag, rating_scaled, hurdle class) and /out/dump_manifest.json with
  the sha256 of every file and the recipe for the shared bootstrap matrix (finding 2).
- Sensitivity numbers sens_seed_* (seed-specific gains, min, max, SD) and sens_seedincl_* (bootstrap variance plus
  seed variance / 5) for h2, h3, h4, h5, h9 (finding 3). They never replace the primary numbers.
- /out/result_notes.json: masked-table sha256 next to explore_sha256, EM and rank-deficiency notes, number counts,
  S2syn oracle gaps reached as multiples of delta, p values that underflow to 0, the explore/confirm duplicate tally
  status, and the canonical profile_key formatting (lab head finding 1, unchanged code).
"""
import os
import sys
import json
import time
import hashlib
import re

import numpy as np
import pandas as pd
from scipy import stats, optimize, special
from statsmodels.stats.multitest import multipletests

import factoryplot

T0 = time.time()
_budget_env = os.environ.get("FACTORY_SANDBOX_S")
if _budget_env is None or _budget_env.strip() == "":
    raise RuntimeError("environment variable FACTORY_SANDBOX_S is not set; the script needs the wall budget")
BUDGET = float(_budget_env)
# Margin before the budget: the larger single units (probe fits, training blocks, the 380-component
# streaming passes and the S2syn amplitude calibration) must finish inside it. At most 450 s, at most
# 30 percent of the budget.
MARGIN = min(450.0, 0.3 * BUDGET)
EXIT_TIME_BUDGET = 75     # EX_TEMPFAIL: resumable stop. Not 3, which the runner reads as DataError.
UNITS_NEW = []            # units computed in this sandbox run (progress record only)
DATA = "/data/gbe/subjData.tsv"
VOCAB = "/job/vocabulary.csv"
OUT = "/out"

SEED_TRAIN = 36036
SEED_BOOT = 22024
SEED_PIT = 22024
SEED_PERM = 36099
SEED_QSET = 36098
SEED_S2CAL = 36201
SEED_S2D1 = 36202
SEED_S2D2 = 36203
SEED_S0 = 36204
SEED_S1SYN = 36205

B_BOOT = 2000
DELTA = 0.02
ANCHOR = 0.618
ANCHOR_LO = 0.604
ANCHOR_HI = 0.631
ANCHOR_N = 10159
MIN_STRATUM = 200

np.seterr(all="ignore")

CKPT_NAN = -1.2345e300   # NaN code inside /ckpt units only
RES = {}          # every number passed to factoryplot.results
USED_UNITS = set()


def log(*a):
    # progress goes to stderr too, so the runner's error tail shows where a run stopped
    msg = " ".join(str(x) for x in ("[%7.1fs]" % (time.time() - T0),) + a)
    print(msg)
    sys.stdout.flush()
    print(msg, file=sys.stderr)
    sys.stderr.flush()


def time_budget_stop(name):
    msg = ("TIME BUDGET (not a data error): %.0f s of %.0f s wall budget used before unit %s. "
           "%d units were finished and stored in /ckpt in this run (%d unit names reached so far). "
           "The plan's work does not fit one sandbox run; rerun the same script unchanged to continue "
           "from /ckpt with identical numbers." % (time.time() - T0, BUDGET, name, len(UNITS_NEW),
                                                    len(USED_UNITS)))
    try:
        with open(os.path.join(OUT, "progress.json"), "w") as f:
            json.dump({"status": "time_budget", "next_unit": name, "units_new_this_run": UNITS_NEW,
                       "units_reached": len(USED_UNITS), "elapsed_s": time.time() - T0,
                       "budget_s": BUDGET}, f, indent=1)
    except Exception:
        pass
    print(msg)
    sys.stdout.flush()
    print(msg, file=sys.stderr)
    sys.stderr.flush()
    sys.exit(EXIT_TIME_BUDGET)


UNIT_KEEP = {"parsed_first_play_v1"}   # compute unchanged since the earlier rounds
UNIT_SUFFIX = "__b22m"                  # every other unit depends on the B22-matched P, H, r or bin rule


def unit(name, fn):
    """factoryplot.unit with a wall-budget guard inside compute (no side effects)."""
    if name not in UNIT_KEEP:
        name = name + UNIT_SUFFIX
    if name in USED_UNITS:
        raise RuntimeError("unit name used twice: " + name)
    USED_UNITS.add(name)

    def guarded():
        if time.time() - T0 > BUDGET - MARGIN:
            time_budget_stop(name)
        a = np.asarray(fn(), dtype=float)
        UNITS_NEW.append(name)
        return np.where(np.isnan(a), CKPT_NAN, a)      # checkpoint storage only, never a result
    a = np.asarray(factoryplot.unit(name, guarded), dtype=float)
    return np.where(a == CKPT_NAN, np.nan, a)


def put(name, value):
    if not re.fullmatch(r"[A-Za-z0-9_.]+", name):
        raise RuntimeError("bad result name " + name)
    if name in RES:
        raise RuntimeError("result name written twice: " + name)
    if value is None:
        RES[name] = None
        return
    v = float(value)
    if np.isinf(v):
        raise RuntimeError("infinite value for " + name)
    RES[name] = None if np.isnan(v) else v


def write_gates(extra):
    with open(os.path.join(OUT, "gates.json"), "w") as f:
        json.dump({k: (None if (v is None or (isinstance(v, float) and np.isnan(v))) else v)
                   for k, v in extra.items()}, f, indent=1)


def stop(label, extra):
    write_gates(extra)
    raise RuntimeError("STOP RULE (plan): " + label + ". Return to the lab head. Gate values in /out/gates.json")


def hfrac(salt, s):
    return int(hashlib.sha256((salt + s).encode()).hexdigest(), 16) / 16 ** 64


# ----------------------------------------------------------------------------------------------
# 2. Data integrity check: every column the plan names, mapped through the vocabulary
# ----------------------------------------------------------------------------------------------
log("start: wall budget %.0f s from FACTORY_SANDBOX_S, stop margin %.0f s" % (BUDGET, MARGIN))
log("data integrity check")
vocab = pd.read_csv(VOCAB)
vocab_labels = set(vocab["label"].astype(str))
NEEDED = ["id", "data", "dataHdr", "timesPlayed", "designVersion", "deviceType", "age", "isFemale",
          "education", "location", "nativeLanguage", "lifeSatisfaction"]
header = list(pd.read_csv(DATA, sep="\t", nrows=0).columns)
for name in NEEDED:
    if name not in vocab_labels:
        raise RuntimeError("data integrity: column %r not in vocabulary.csv" % name)
    exact = [h for h in header if h == name]
    near = [h for h in header if h != name and h.strip().lower() == name.lower()]
    print("  expected %-18s found exact %s near %s" % (name, exact, near))
    if len(exact) != 1 or near:
        raise RuntimeError("data integrity: expected exactly one exact column %r, found exact=%s near=%s"
                           % (name, exact, near))

tab = pd.read_csv(DATA, sep="\t", dtype=str, keep_default_na=False, usecols=NEEDED)
n_rows = len(tab)
log("rows in exploration table:", n_rows)


def jparse(s):
    if s is None:
        return None
    s = str(s).strip()
    if s in ("", "nan", "NaN", "None", "null", "NA"):
        return None
    try:
        return json.loads(s)
    except Exception:
        try:
            return float(s)
        except Exception:
            return s


# dataHdr assertion (plan 2.2): columns 3, 4, 5, 7, 8, 10, 11 (1-based)
HDR_EXPECT = {2: "certainValue", 3: "winValue", 4: "loseValue", 6: "choseRisky", 7: "outcome",
              9: "happiness", 10: "startValue"}
hdr_levels = tab["dataHdr"].unique()
for lv in hdr_levels:
    h = jparse(lv)
    h = [str(x) for x in (h if isinstance(h, list) else [h])]
    for i, nm in HDR_EXPECT.items():
        if len(h) <= i or h[i] != nm:
            raise RuntimeError("data integrity: dataHdr column %d expected %r, found %r" %
                               (i + 1, nm, h[i] if len(h) > i else None))
print("  dataHdr levels:", len(hdr_levels), "all carry the planned column meanings")

NCOL = 7   # per trial: safe, gamble a, gamble b, choice, outcome, cursor start, rating


def parse_all():
    rows = np.full((n_rows, 4 + 30 * NCOL), np.nan)
    for r in range(n_rows):
        obj = jparse(tab["data"].iat[r])
        tp = jparse(tab["timesPlayed"].iat[r])
        dvv = jparse(tab["designVersion"].iat[r])
        plays = []
        if isinstance(obj, list) and len(obj) > 0 and isinstance(obj[0], list):
            if len(obj[0]) > 0 and isinstance(obj[0][0], list):
                plays = obj
            else:
                plays = [obj]
        tpl = tp if isinstance(tp, list) else [tp]
        first = None
        for i, t in enumerate(tpl):
            try:
                if t is not None and float(t) == 1.0:
                    first = i
                    break
            except Exception:
                pass
        if first is None or first >= len(plays):
            rows[r, 0] = 0
            continue
        dl = dvv if isinstance(dvv, list) else [dvv]
        try:
            dv = float(dl[first] if first < len(dl) else dl[0])
        except Exception:
            dv = np.nan
        try:
            m = np.array(plays[first], dtype=float)
        except Exception:
            rows[r, 0] = 0
            continue
        rows[r, 0] = 1
        rows[r, 3] = dv
        if m.ndim != 2 or m.shape[1] < 11:
            rows[r, 1] = 0
            continue
        rows[r, 1] = m.shape[0]
        rows[r, 2] = np.sum(~np.isnan(m[:, 9]))
        if m.shape[0] == 30:
            sel = m[:, [2, 3, 4, 6, 7, 10, 9]]
            rows[r, 4:] = sel.reshape(-1)
    return rows.reshape(-1)


raw = np.asarray(unit("parsed_first_play_v1", parse_all), dtype=float).reshape(n_rows, 4 + 30 * NCOL)
log("parsed first plays")


def r_rule(vals):
    """B22 plan section 2 item 5 (b22-main.py.txt r_rule): most common positive step between sorted
    distinct values rounded to 6 decimals, at least 1e-4."""
    u = np.unique(np.round(vals, 6))
    steps = np.round(np.diff(u), 6)
    steps = steps[steps > 0]
    if steps.size == 0:
        raise RuntimeError("r rule: fewer than two distinct rating values")
    us, cnt = np.unique(steps, return_counts=True)
    return max(float(us[np.argmax(cnt)]), 1e-4), int(u.size)


def scale_all():
    """B22 plan section 2 items 4 and 5: scale ends = min and max rating over all exploration plays
    (every play, every id), and r from the rating_scaled values of those plays."""
    hv = []
    for r in range(n_rows):
        obj = jparse(tab["data"].iat[r])
        if not (isinstance(obj, list) and len(obj) > 0 and isinstance(obj[0], list)):
            continue
        mats = obj if (len(obj[0]) > 0 and isinstance(obj[0][0], list)) else [obj]
        for mm in mats:
            try:
                a = np.array(mm, dtype=float)
            except Exception:
                continue
            if a.ndim == 2 and a.shape[1] >= 11:
                v = a[:, 9]
                hv.append(v[np.isfinite(v)])
    hv = np.concatenate(hv)
    smin, smax = float(hv.min()), float(hv.max())
    if not smax > smin:
        raise RuntimeError("data integrity: rating scale has a single value")
    rr, nd = r_rule((hv - smin) / (smax - smin))
    return [smin, smax, rr, nd, len(hv)]


SMIN, SMAX, R_B22, _nd, _nv = [float(x) for x in np.asarray(unit("rating_scale_allplays", scale_all))]
put("check_rating_scale_min", SMIN)
put("check_rating_scale_max", SMAX)
put("check_r_b22rule", R_B22)
put("check_n_distinct_rating_scaled", _nd)
log("rating scale over all exploration plays: min %g max %g, r = %g" % (SMIN, SMAX, R_B22))
RHALF = R_B22 / 2.0

ids_all = np.array([int(float(x)) for x in tab["id"]])
dev_all = np.array([str(jparse(x)) if jparse(x) is not None else "" for x in tab["deviceType"]])
has_first = raw[:, 0] == 1
n_trows = raw[:, 1]
n_rat = raw[:, 2]
dv_all = raw[:, 3]
trial = raw[:, 4:].reshape(n_rows, 30, NCOL)
rat_all = trial[:, :, 6]

# stage 5 data checks: ratings per first play by designVersion, rating 1 before trial 1
for v in range(1, 6):
    s = has_first & (n_trows == 30) & (dv_all == v)
    put("check_n_firstplay30_dv%d" % v, s.sum())
    put("check_share_12ratings_dv%d" % v, np.mean(n_rat[s] == 12) if s.sum() > 0 else np.nan)
put("check_share_incomplete_firstplay", np.mean(~(has_first & (n_trows == 30))))
with np.errstate(invalid="ignore"):
    in_range = np.all((np.isnan(rat_all)) | ((rat_all >= 0) & (rat_all <= 100)), axis=1)
dv_ok = np.isin(dv_all, [1, 2, 3, 4, 5])
incl = has_first & (n_trows == 30) & (n_rat == 12) & in_range & dv_ok & (dev_all != "")
put("n_ids_explore", n_rows)
put("n_ids_excluded", np.sum(~incl))
log("included ids:", incl.sum(), "excluded:", (~incl).sum())

# choice coding assertion (plan 2.2): 1 = gambled, 0 = safe; asserted against dataHdr above
ch_inc = trial[incl, :, 3]
vals = np.unique(ch_inc[~np.isnan(ch_inc)])
if not np.all(np.isin(vals, [0.0, 1.0])):
    raise RuntimeError("data integrity: choseRisky (column 7) takes values %s, expected only 0 and 1" % vals)
put("check_n_nan_choice", np.sum(np.isnan(ch_inc)))
first_row_rated = ~np.isnan(rat_all[incl, 0])
put("check_share_rating1_row1", np.mean(first_row_rated))
print("  choice values:", vals, " share of included plays rated at row 1:", np.mean(first_row_rated))

# ----------------------------------------------------------------------------------------------
# 3. Units and derived variables (one first play per id; ids are the units)
# ----------------------------------------------------------------------------------------------
I = np.where(incl)[0]
N = len(I)
ID = ids_all[I]
DV = dv_all[I].astype(int)
DEV = dev_all[I]
DEV_LEVELS = sorted(set(DEV))
DEVC = np.array([DEV_LEVELS.index(x) for x in DEV])
TR = trial[I]                                    # (N,30,7)
safe = TR[:, :, 0] / 100.0
ga = TR[:, :, 1] / 100.0
gb = TR[:, :, 2] / 100.0
ch = np.nan_to_num(TR[:, :, 3], nan=-1.0)       # NaN choice: no event (see deviations)
outc = np.nan_to_num(TR[:, :, 4], nan=0.0) / 100.0
CURS = TR[:, :, 5]
RAT = TR[:, :, 6]
CR = np.where(ch == 0, np.nan_to_num(safe), 0.0)
EVt = np.where(ch == 1, np.nan_to_num((ga + gb) / 2.0), 0.0)
RPE = np.where(ch == 1, outc - EVt, 0.0)
RR = np.zeros((N, 12), dtype=int)               # row (0-based) of rating j
for i in range(N):
    RR[i] = np.where(~np.isnan(RAT[i]))[0]
YRAW = np.take_along_axis(RAT, RR, axis=1)


def yscale(raw_):
    """rating_scaled (B22 plan section 2 item 4): (rating - scale_min) / (scale_max - scale_min)."""
    return (raw_ - SMIN) / (SMAX - SMIN)


Y = yscale(YRAW)
# trials completed before rating j (b22-main.py.txt prep_compute: tj = [0, cumsum(trial rows)[row of rating j]]);
# rating 1 has 0 trials before it whatever its row; all 30 rows are trial rows under the inclusion rule
CC = RR + 1
CC[:, 0] = 0
TPOS = (RR + 1) / 30.0                           # network situation input (plan 3.2), unchanged
TH = CC / 30.0                                   # H's T_trial (B22 plan section 2 item 8)
CSR = np.take_along_axis(CURS, RR, axis=1)       # cursor start of each rating, points
CS = yscale(CSR)
RNONINT = np.any(np.abs(YRAW - np.round(YRAW)) > 1e-9, axis=1).astype(int)
STRAT = np.where(DV <= 2, 0, 1)                  # 0 dv12, 1 dv345


def classes(yraw, csr):
    y = yscale(yraw)
    c = np.full(yraw.shape, 3)
    cs_hit = np.abs(yraw - csr) < 0.5
    c = np.where(cs_hit, 2, c)
    c = np.where(y >= 0.995, 1, c)
    c = np.where(y <= 0.005, 0, c)
    return c


CLS = classes(YRAW, CSR)
COV = np.zeros((N, 5 + len(DEV_LEVELS)))
COV[np.arange(N), DV - 1] = 1.0
COV[np.arange(N), 5 + DEVC] = 1.0
CELL = DV * 100 + DEVC                           # designVersion x deviceType cell

# network trial inputs (raw; normalised per split from fit ids)
XT_RAW = np.stack([np.nan_to_num(safe), np.nan_to_num(ga), np.nan_to_num(gb), np.where(ch == 1, 1.0, 0.0),
                   outc, CR, EVt, RPE, np.broadcast_to((np.arange(30) + 1) / 30.0, (N, 30))], axis=2)

# masked derived table (column 10 masked) and its hash (plan 2.3)
masked = np.concatenate([ID[:, None].astype(float), TR[:, :, :6].reshape(N, -1)], axis=1)
mhash = hashlib.sha256(np.ascontiguousarray(masked).tobytes()).hexdigest()
with open(os.path.join(OUT, "masked_table_sha256.txt"), "w") as f:
    f.write("masked derived table (exploration ids, included first plays, data column 10 removed)\n")
    f.write("sha256 %s\nexplore_sha256 5a855ade5910e6ce03aeaf34e71191434ee056b009cab7a0096b16fb54e41967\n" % mhash)
log("masked table sha256", mhash)

# profile key (plan 2.4)
PROF_FIELDS = ["age", "isFemale", "education", "location", "nativeLanguage", "lifeSatisfaction", "deviceType"]
prof_all = []
for r in range(n_rows):
    parts = []
    for fld in PROF_FIELDS:
        v = jparse(tab[fld].iat[r])
        parts.append("NA" if v is None else repr(v))
    prof_all.append("|".join(parts))
PROF = np.array(prof_all)[I]
AGE = np.array([jparse(x) if jparse(x) is not None else np.nan for x in tab["age"]], dtype=float)[I]
FEM = np.array([jparse(x) if jparse(x) is not None else np.nan for x in tab["isFemale"]], dtype=float)[I]

# splits
f_dev = np.array([hfrac("b22-dev-v1:", str(x)) for x in ID])
f_val = np.array([hfrac("b36-val-v1:", str(x)) for x in ID])
f_prof = np.array([hfrac("b36-prof-v1:", p) for p in PROF])
TRAIN = np.where(f_dev < 0.6)[0]
HELD = np.where(f_dev >= 0.6)[0]
FIT = TRAIN[f_val[TRAIN] >= 0.2]
VAL = TRAIN[f_val[TRAIN] < 0.2]
S1_TRAIN = np.where(f_prof < 0.6)[0]
S1_HELD = np.where(f_prof >= 0.6)[0]
S1_FIT = S1_TRAIN[f_val[S1_TRAIN] >= 0.2]
S1_VAL = S1_TRAIN[f_val[S1_TRAIN] < 0.2]
train_prof = set(PROF[TRAIN])
S2 = HELD[np.array([p not in train_prof for p in PROF[HELD]], dtype=bool)]
for nm, arr in [("n_ids_train", TRAIN), ("n_ids_fit", FIT), ("n_ids_val", VAL), ("n_ids_heldout", HELD),
                ("n_ids_s1_heldout", S1_HELD), ("n_ids_s2", S2)]:
    put(nm, len(arr))
    print("  %-18s %d" % (nm, len(arr)))
NH = len(HELD)
put("n_ids_dv12", np.sum(STRAT[HELD] == 0))
put("n_ids_dv345", np.sum(STRAT[HELD] == 1))
put("n_ids_rint", np.sum(RNONINT[HELD] == 0))
put("n_ids_rnonint", np.sum(RNONINT[HELD] == 1))
put("check_share_rnonint_heldout", np.mean(RNONINT[HELD]))
print("  held-out per design stratum:", RES["n_ids_dv12"], RES["n_ids_dv345"],
      " rater strata:", RES["n_ids_rint"], RES["n_ids_rnonint"])

# ----------------------------------------------------------------------------------------------
# Scoring utilities (plan 4). A predictive is a mixture (logw, mu, sd), arrays (..., C).
# ----------------------------------------------------------------------------------------------
LOG2PI = np.log(2.0 * np.pi)
FLOOR = -700.0


def log_diff_ndtr(a, b):
    """log(Phi(b) - Phi(a)) for a <= b, stable in both tails; -inf for an empty interval."""
    flip = a > 0
    a2 = np.where(flip, -b, a)
    b2 = np.where(flip, -a, b)
    la = special.log_ndtr(a2)
    lb = special.log_ndtr(b2)
    d = np.minimum(la - lb, 0.0)
    out = lb + np.log(-np.expm1(d))
    return np.where(b2 <= a2, -np.inf, out)


def bin_edges(y):
    """B22 bin rule (b22-plan.md section 4, b22-main.py.txt comp_score): [y - r/2, y + r/2] intersected with
    [0, 1], an edge at or beyond an end replaced by the censored tail. Same rule for every model."""
    lo = y - RHALF
    hi = y + RHALF
    return np.where(lo <= 0.0, -np.inf, lo), np.where(hi >= 1.0, np.inf, hi)


def single(mu, sd):
    return (np.zeros(mu.shape + (1,)), mu[..., None], sd[..., None])


def seed_mix(preds):
    mu = np.stack([p[0] for p in preds], axis=-1)
    sd = np.stack([p[1] for p in preds], axis=-1)
    return (np.full(mu.shape, -np.log(len(preds))), mu, sd)


def mix_logmass(pred, lo, hi):
    logw, mu, sd = pred
    lm = log_diff_ndtr((lo[..., None] - mu) / sd, (hi[..., None] - mu) / sd)
    return special.logsumexp(logw + lm, axis=-1)


def score_bin(pred, y):
    lo, hi = bin_edges(y)
    return np.maximum(mix_logmass(pred, lo, hi), FLOOR)


def mix_cdf(pred, x):
    logw, mu, sd = pred
    return np.sum(np.exp(logw) * special.ndtr((x[..., None] - mu) / sd), axis=-1)


def mix_logpdf(pred, y):
    logw, mu, sd = pred
    lp = -0.5 * ((y[..., None] - mu) / sd) ** 2 - np.log(sd) - 0.5 * LOG2PI
    return special.logsumexp(logw + lp, axis=-1)


def score_b33(pred, y):
    """Secondary rule: normal censored at 0 and 1 (0 and 100 points), density inside."""
    full = np.full(y.shape, 0.0)
    s_lo = mix_logmass(pred, np.full(y.shape, -np.inf), full)
    s_hi = mix_logmass(pred, full + 1.0, np.full(y.shape, np.inf))
    s_in = mix_logpdf(pred, y)
    return np.maximum(np.where(y <= 0.0, s_lo, np.where(y >= 1.0, s_hi, s_in)), FLOOR)


def interior_terms(pred, y, cs):
    """Log masses of the regions lo, hi, cs and interior, and of the target bin inside the interior."""
    csn = np.where(np.isnan(cs), -1.0, cs)
    ninf = np.full(y.shape, -np.inf)
    pinf = np.full(y.shape, np.inf)
    e_lo = np.full(y.shape, 0.005)
    e_hi = np.full(y.shape, 0.995)
    p1hi = np.clip(csn - 0.005, 0.005, 0.995)
    p2lo = np.clip(csn + 0.005, 0.005, 0.995)
    l_lo = mix_logmass(pred, ninf, e_lo)
    l_hi = mix_logmass(pred, e_hi, pinf)
    l_cs = np.where(np.isnan(cs), -np.inf, mix_logmass(pred, csn - 0.005, csn + 0.005))
    l_int = np.logaddexp(mix_logmass(pred, e_lo, p1hi), mix_logmass(pred, p2lo, e_hi))
    blo = y - 0.005
    bhi = y + 0.005
    l_bin = np.logaddexp(mix_logmass(pred, np.maximum(blo, 0.005), np.minimum(bhi, p1hi)),
                         mix_logmass(pred, np.maximum(blo, p2lo), np.minimum(bhi, 0.995)))
    return {"lo": l_lo, "hi": l_hi, "cs": l_cs, "int": l_int, "bin_int": l_bin, "p1hi": p1hi, "p2lo": p2lo}


def region_logmass(it, cls):
    """Log mass a model puts on the region of the target's class (decomposition, plan 3.3)."""
    return np.where(cls == 0, it["lo"], np.where(cls == 1, it["hi"], np.where(cls == 2, it["cs"], it["int"])))


def score_hurdle(cp, it, cls):
    lp = np.log(np.take_along_axis(cp, cls[..., None], axis=-1)[..., 0])
    s = np.where(cls == 3, lp + it["bin_int"] - it["int"], lp)
    return np.maximum(s, FLOOR)


def hurdle_cdf(cp, pred, it, x, cs):
    csn = np.where(np.isnan(cs), -1.0, cs)
    c_lo = cp[..., 0] * (x >= 0.005)
    c_hi = cp[..., 1] * np.isposinf(x)
    c_cs = np.where(np.isnan(cs), 0.0, cp[..., 2] * np.clip((x - (csn - 0.005)) / 0.01, 0.0, 1.0))
    e_lo = np.full(x.shape, 0.005)
    m1 = mix_logmass(pred, e_lo, np.minimum(x, it["p1hi"]))
    m2 = mix_logmass(pred, it["p2lo"], np.minimum(x, 0.995))
    c_int = cp[..., 3] * np.exp(np.logaddexp(m1, m2) - it["int"])
    return np.clip(c_lo + c_hi + c_cs + np.nan_to_num(c_int), 0.0, 1.0)


def hurdle_edges(y, cls, cs):
    lo, hi = bin_edges(y)
    lo = np.where(cls == 2, cs - 0.005, lo)
    hi = np.where(cls == 2, cs + 0.005, hi)
    return lo, hi


# ----------------------------------------------------------------------------------------------
# Closed-form models: P, H exactly as B22 (b22-plan.md section 3, b22-main.py.txt fit_H, score_hfam),
# F, R1 (B22's pooled last-rating baseline)
# ----------------------------------------------------------------------------------------------
G_GRID = np.round(np.arange(1, 20) * 0.05, 2)   # B22 gamma grid, 19 points (compute level 0, b22-report.md:33)
NG = len(G_GRID)
NS = 20                                        # B22 sigma grid size (level 0)
NC = NG * NS
EM_TOL = 1e-6                                  # B22 plan section 3 stopping rule
EM_MAXIT = 5000                                # B22's run (b22-main.py.txt EM_MAXIT, chk_em_cap 5000)
_KS_CACHE = {}


def kernel_sums(g):
    """kernel_X_j = sum over trials t completed before rating j of g^(t_j - t) X_t (B22 kern)."""
    key = float(g)
    if key in _KS_CACHE:
        return _KS_CACHE[key]
    out = np.zeros((N, 12, 3))
    for q, arr in enumerate([CR, EVt, RPE]):
        S = np.zeros((N, 31))
        for t in range(30):
            S[:, t + 1] = g * S[:, t] + arr[:, t]
        out[:, :, q] = np.take_along_axis(S, CC, axis=1)
    _KS_CACHE[key] = out
    return out


def zmat(g, idx):
    """H's random-effect design [1, kernel_CR, kernel_EV, kernel_RPE, T_trial] (B22 Zfull)."""
    return np.concatenate([np.ones((len(idx), 12, 1)), kernel_sums(g)[idx], TH[idx][:, :, None]], axis=2)


def build_cov(tr):
    """B22 build_C: designVersion dummies (reference 3 if present among training ids, else the smallest level)
    and deviceType dummies (levels with at least 1 percent of training ids, rest 'other'; reference the most
    common class). Returns the N x p dummy matrix."""
    pres = sorted(set(DV[tr].tolist()))
    ref = 3 if 3 in pres else pres[0]
    dl = [l for l in pres if l != ref]
    lv, cnt = np.unique(DEV[tr], return_counts=True)
    keep = lv[cnt >= 0.01 * len(tr)]
    devc = np.where(np.isin(DEV, keep), DEV, "__other__").astype(str)
    lv2, cnt2 = np.unique(devc[tr], return_counts=True)
    order = sorted(zip(lv2.tolist(), cnt2.tolist()), key=lambda t: (-t[1], t[0]))
    refd = order[0][0]
    dvl = [l for l in sorted(lv2.tolist()) if l != refd]
    cols = [(DV == l).astype(float) for l in dl] + [(devc == l).astype(float) for l in dvl]
    return np.stack(cols, 1) if cols else np.zeros((N, 0))


def mom(resid, Z):
    """B22 mom: method-of-moments between-id covariance of per-id OLS estimates; rank-deficient ids skipped."""
    n, Jn, d = Z.shape
    rank = np.linalg.matrix_rank(Z)
    ok = rank == d
    Zo = Z[ok]
    ro = resid[ok]
    ZtZ = np.einsum("nji,njk->nik", Zo, Zo)
    Ztr = np.einsum("nji,nj->ni", Zo, ro)
    beta = np.linalg.solve(ZtZ, Ztr[..., None])[..., 0]
    fit = np.einsum("nji,ni->nj", Zo, beta)
    rss = ((ro - fit) ** 2).sum(1)
    sig2 = rss / (Jn - d)
    inv = np.linalg.inv(ZtZ)
    Sig = np.atleast_2d(np.cov(beta, rowvar=False, ddof=1)) - (sig2[:, None, None] * inv).mean(0)
    w, v = np.linalg.eigh(Sig)
    w = np.maximum(w, 1e-8)
    Sig = (v * w) @ v.T
    sd = np.full(n, np.nan)
    sd[ok] = np.sqrt(sig2)
    return Sig, int((~ok).sum()), sd


def kf_run(Z, f, y, mu0, V0, s2, capture=()):
    """B22 kfilter (store, same design for update and prediction), vectorised over ids and sigma values.
    pm, pv (n,S,12): predictive of rating j given ratings < j; L (n,S,12): cumulative Gaussian log likelihood
    of ratings < j; cum (n,S): of all 12; caps[j] = (mu, V) before the update with rating j."""
    n, Jn, d = Z.shape
    S = s2.shape[0]
    mu = np.broadcast_to(mu0, (n, S, d)).copy()
    V = np.broadcast_to(V0, (n, S, d, d)).copy()
    cum = np.zeros((n, S))
    pm = np.empty((n, S, Jn))
    pv = np.empty((n, S, Jn))
    L = np.empty((n, S, Jn))
    caps = {}
    for j in range(Jn):
        if j in capture:
            caps[j] = (mu.copy(), V.copy())
        z = Z[:, j, :]
        Vz = np.einsum("nsij,nj->nsi", V, z)
        L[:, :, j] = cum
        pm[:, :, j] = f[:, j, None] + np.einsum("nsi,ni->ns", mu, z)
        v = np.einsum("nsi,ni->ns", Vz, z) + s2[None, :]
        pv[:, :, j] = v
        e = y[:, j, None] - pm[:, :, j]
        cum = cum - 0.5 * (LOG2PI + np.log(v) + e * e / v)
        if j < Jn - 1:
            Gk = Vz / v[..., None]
            mu = mu + Gk * e[..., None]
            V = V - Gk[..., :, None] * Vz[..., None, :]
    return pm, pv, L, cum, caps


def kf_cum(Z, f, y, mu0, V0, s2):
    """Marginal log likelihood of all 12 ratings per (id, sigma) (B22 kfilter, store=False)."""
    n, Jn, d = Z.shape
    S = s2.shape[0]
    mu = np.broadcast_to(mu0, (n, S, d)).copy()
    V = np.broadcast_to(V0, (n, S, d, d)).copy()
    cum = np.zeros((n, S))
    for j in range(Jn):
        zu = Z[:, j, :]
        Vzu = np.einsum("nsij,nj->nsi", V, zu)
        mu_u = f[:, j, None] + np.einsum("nsi,ni->ns", mu, zu)
        var_u = np.einsum("nsi,ni->ns", Vzu, zu) + s2[None, :]
        e = y[:, j, None] - mu_u
        cum = cum - 0.5 * (LOG2PI + np.log(var_u) + e * e / var_u)
        if j < Jn - 1:
            Gk = Vzu / var_u[..., None]
            mu = mu + Gk * e[..., None]
            V = V - Gk[..., :, None] * Vzu[..., None, :]
    return cum


def em(LL, tol=EM_TOL, maxit=EM_MAXIT):
    """B22 em: mixture-weight EM, uniform start; stop when the total log-likelihood change is below tol or
    at maxit iterations."""
    n, Cn = LL.shape
    mx = LL.max(1, keepdims=True)
    E = np.exp(LL - mx)
    smx = float(mx.sum())
    pi = np.full(Cn, 1.0 / Cn)
    prev = None
    it = 0
    dlast = 1e300
    conv = False
    for it in range(maxit):
        den = np.maximum(E @ pi, 1e-300)
        tot = float(np.log(den).sum()) + smx
        if prev is not None:
            dlast = abs(tot - prev)
            if dlast < tol:
                conv = True
                break
        prev = tot
        pi = pi * (E.T @ (1.0 / den)) / n
    return pi, float(it), float(dlast), float(conv)


def h_fit(tr, Yd, name):
    """B22 fit_H (extra 'none') on training ids tr: m_g by pooled OLS with covariates, Sigma_R(g) by the
    method of moments, sigma grid at gamma_star, joint EM over the 380 (g, s) components. One unit."""
    C = build_cov(tr)
    p = C.shape[1]

    def comp():
        y = Yd[tr]
        n = len(tr)
        Ct = C[tr]
        CB = np.broadcast_to(Ct[:, None, :], (n, 12, p))
        coefs = np.zeros((NG, 5 + p))
        rss = np.zeros(NG)
        Sig = np.zeros((NG, 5, 5))
        nrd = np.zeros(NG)
        sds = []
        for gi, g in enumerate(G_GRID):
            Z = zmat(g, tr)
            Xd = np.concatenate([Z, CB], 2).reshape(n * 12, 5 + p)
            c = np.linalg.lstsq(Xd, y.ravel(), rcond=None)[0]
            e = y.ravel() - Xd @ c
            rss[gi] = e @ e
            coefs[gi] = c
            Sig[gi], nrd[gi], sd = mom(y - (Ct @ c[5:5 + p])[:, None], Z)
            sds.append(sd)
        gs = int(np.argmin(rss))
        sd = sds[gs]
        sd = sd[np.isfinite(sd)]
        lo = max(float(np.percentile(sd, 2.5)), RHALF)
        hi = float(np.percentile(sd, 97.5))
        if not hi > lo:
            raise RuntimeError("sigma grid: 97.5th percentile %r not above lower end %r" % (hi, lo))
        Sg = np.geomspace(lo, hi, NS)
        LL = np.zeros((n, NC))
        for gi, g in enumerate(G_GRID):
            Z = zmat(g, tr)
            f = np.repeat((Ct @ coefs[gi, 5:5 + p])[:, None], 12, 1)
            LL[:, gi * NS:(gi + 1) * NS] = kf_cum(Z, f, y, coefs[gi, :5], Sig[gi], Sg ** 2)
        pi, it, dl, cv = em(LL)
        return np.concatenate([coefs.ravel(), Sig.ravel(), Sg, pi, [gs, nrd[gs], it, dl, cv], rss])

    v = np.asarray(unit("hfit_" + name, comp), dtype=float)
    o = 0
    hp = {"C": C, "p": p}
    hp["coef"] = v[o:o + NG * (5 + p)].reshape(NG, 5 + p)
    o += NG * (5 + p)
    hp["Sig"] = v[o:o + NG * 25].reshape(NG, 5, 5)
    o += NG * 25
    hp["S"] = v[o:o + NS]
    o += NS
    hp["pi"] = v[o:o + NC]
    o += NC
    hp["gstar"], hp["n_rankdef"], hp["em_iter"], hp["em_dlast"], hp["em_conv"] = v[o:o + 5]
    o += 5
    hp["rss"] = v[o:o + NG]
    hp["gstar"] = int(hp["gstar"])
    hp["lpi"] = np.log(np.maximum(hp["pi"], 1e-300)).reshape(NG, NS)    # B22 floor
    pig = hp["pi"].reshape(NG, NS).sum(1)
    hp["g_pop_i"] = int(np.argmax(pig))     # plan 3.2: H's fitted population forgetting value
    return hp


def lmass_union(ivs, mu, sd):
    """Per-component log mass of a union of disjoint intervals; ivs list of (lo, hi) shaped like mu[..., 0]."""
    out = None
    for lo, hi in ivs:
        lm = log_diff_ndtr((lo[..., None] - mu) / sd, (hi[..., None] - mu) / sd)
        out = lm if out is None else np.logaddexp(out, lm)
    return out


def _acc(store, key, val):
    store[key] = val if key not in store else np.logaddexp(store[key], val)


def h_stream(hp, idx, Yd, reqH=None, reqP=None, pdf=False, stale_iv=None, p9=False, oracle_amp=None):
    """One streaming pass over the 19 gamma values of H (b22-main.py.txt score_hfam: H weights pi(g,s) times
    the marginal likelihood of ratings < j; P = H's prior predictive with weights pi). Each request is a name
    mapped to a list of (lo, hi) arrays (n, 12); the result is the log mixture mass of their union.
    pdf: H's log mixture density at the target. stale_iv: H-stale (posterior after ratings 1 to 6) on
    targets 8 to 12, intervals (n, 5). p9: posterior mean baseline (b0 plus covariate part) after 5 and 11
    ratings and posterior mean noise SD after 11. oracle_amp: the S2syn oracle instead of H (reqH only)."""
    reqH = reqH or {}
    reqP = reqP or {}
    y = Yd[idx]
    n = len(idx)
    p = hp["p"]
    C = hp["C"][idx]
    s2 = hp["S"] ** 2
    lpi = hp["lpi"]
    num = {}
    denH = None
    denS = None
    p9w = {5: [], 11: []}
    p9v = {5: [], 11: []}
    p9n = []
    if oracle_amp is not None:
        return oracle_stream(hp, idx, Yd, oracle_amp, reqH)
    cap = (6,) if stale_iv is not None else ()
    if p9:
        cap = cap + (5, 11)
    for gi, g in enumerate(G_GRID):
        Z = zmat(g, idx)
        fc = C @ hp["coef"][gi, 5:5 + p]
        f = np.repeat(fc[:, None], 12, 1)
        m0 = hp["coef"][gi, :5]
        V0 = hp["Sig"][gi]
        lpg = lpi[gi]
        if reqH or pdf or stale_iv is not None or p9:
            pm, pv, L, _, caps = kf_run(Z, f, y, m0, V0, s2, cap)
            mu = pm.transpose(0, 2, 1)
            sd = np.sqrt(pv).transpose(0, 2, 1)
            lw = lpg[None, None, :] + L.transpose(0, 2, 1)          # (n, 12, S)
            lse = special.logsumexp(lw, axis=-1)
            denH = lse if denH is None else np.logaddexp(denH, lse)
            for nm, ivs in reqH.items():
                _acc(num, "H:" + nm, special.logsumexp(lw + lmass_union(ivs, mu, sd), axis=-1))
            if pdf:
                lp = -0.5 * ((y[..., None] - mu) / sd) ** 2 - np.log(sd) - 0.5 * LOG2PI
                _acc(num, "H:pdf", special.logsumexp(lw + lp, axis=-1))
            if stale_iv is not None:
                mu6, V6 = caps[6]
                Zs = Z[:, 7:12, :]
                muS = f[:, 7:12, None] + np.einsum("nka,nsa->nks", Zs, mu6)
                vS = np.einsum("nka,nsab,nkb->nks", Zs, V6, Zs) + s2[None, None, :]
                lw6 = np.broadcast_to((lpg[None, :] + L[:, :, 6])[:, None, :], muS.shape)
                lse6 = special.logsumexp(lw6, axis=-1)
                denS = lse6 if denS is None else np.logaddexp(denS, lse6)
                _acc(num, "S:bin", special.logsumexp(lw6 + lmass_union([stale_iv], muS, np.sqrt(vS)), axis=-1))
            if p9:
                for kq in (5, 11):
                    p9w[kq].append(lpg[None, :] + L[:, :, kq])
                    p9v[kq].append(caps[kq][0][:, :, 0] + fc[:, None])
                p9n.append(np.broadcast_to(hp["S"][None, :], (n, NS)))
            del pm, pv, L, mu, sd, lw
        if reqP:
            muP = f + np.einsum("nja,a->nj", Z, m0)
            qP = np.einsum("nja,ab,njb->nj", Z, V0, Z)
            muPs = np.broadcast_to(muP[..., None], (n, 12, NS))
            sdP = np.sqrt(qP[..., None] + s2[None, None, :])
            lwP = np.broadcast_to(lpg[None, None, :], (n, 12, NS))
            for nm, ivs in reqP.items():
                _acc(num, "P:" + nm, special.logsumexp(lwP + lmass_union(ivs, muPs, sdP), axis=-1))
    out = {}
    lP = special.logsumexp(lpi.ravel())
    for k, v in num.items():
        if k.startswith("H:"):
            out[k] = v - denH
        elif k.startswith("P:"):
            out[k] = v - lP
        else:
            out[k] = v - denS
    if p9:
        for kq in (5, 11):
            W = np.concatenate(p9w[kq], axis=1)
            W = np.exp(W - special.logsumexp(W, axis=1, keepdims=True))
            out["p9_int%d" % kq] = (W * np.concatenate(p9v[kq], axis=1)).sum(1)
            if kq == 11:
                out["p9_noise"] = (W * np.concatenate(p9n, axis=1)).sum(1)
    return out


def oracle_stream(hp, idx, Yd, a, req):
    """True S2syn model: H's population plus the two-regime Markov offset (+a or -a), forward filtering over
    the regime with one Gaussian per regime and component at each rating; same requests as h_stream."""
    y = Yd[idx]
    rr = RR[idx]
    n = len(idx)
    p = hp["p"]
    C = hp["C"][idx]
    s2 = hp["S"] ** 2
    lpi = hp["lpi"]
    off = (a, -a)
    num = {}
    den = None
    for gi, g in enumerate(G_GRID):
        Z = zmat(g, idx)
        fc = C @ hp["coef"][gi, 5:5 + p]
        m0 = hp["coef"][gi, :5]
        V0 = hp["Sig"][gi]
        m = [np.broadcast_to(m0, (n, NS, 5)).copy() for _ in range(2)]
        P = [np.broadcast_to(V0, (n, NS, 5, 5)).copy() for _ in range(2)]
        lw = [np.full((n, NS), np.log(0.5)) for _ in range(2)]
        MU = [np.zeros((n, 12, NS)) for _ in range(2)]
        SD = [np.zeros((n, 12, NS)) for _ in range(2)]
        LW = [np.zeros((n, 12, NS)) for _ in range(2)]
        for j in range(12):
            if j > 0:
                gap = rr[:, j] - rr[:, j - 1]
                lq = np.log(0.5 + 0.5 * (0.8 ** gap))[:, None]
                lq1 = np.log(0.5 - 0.5 * (0.8 ** gap))[:, None]
                nm_, nP, nl = [], [], []
                for s in (0, 1):
                    o = 1 - s
                    a1 = lw[s] + lq
                    a2 = lw[o] + lq1
                    ln = np.logaddexp(a1, a2)
                    w1 = np.exp(a1 - ln)[..., None]
                    w2 = np.exp(a2 - ln)[..., None]
                    mm = w1 * m[s] + w2 * m[o]
                    d1 = m[s] - mm
                    d2 = m[o] - mm
                    PP = (w1[..., None] * (P[s] + d1[..., :, None] * d1[..., None, :]) +
                          w2[..., None] * (P[o] + d2[..., :, None] * d2[..., None, :]))
                    nm_.append(mm)
                    nP.append(PP)
                    nl.append(ln)
                m, P, lw = nm_, nP, nl
            x = Z[:, j, :]
            for s in (0, 1):
                Px = np.einsum("nsab,nb->nsa", P[s], x)
                v = np.einsum("nsa,na->ns", Px, x) + s2[None, :]
                mu = fc[:, None] + np.einsum("nsa,na->ns", m[s], x) + off[s]
                LW[s][:, j, :] = lpi[gi][None, :] + lw[s]
                MU[s][:, j, :] = mu
                SD[s][:, j, :] = np.sqrt(v)
                r = y[:, j, None] - mu
                lw[s] = lw[s] - 0.5 * (LOG2PI + np.log(v) + r * r / v)
                K = Px / v[..., None]
                m[s] = m[s] + K * r[..., None]
                P[s] = P[s] - K[..., :, None] * Px[..., None, :]
        for s in (0, 1):
            lse = special.logsumexp(LW[s], axis=-1)
            den = lse if den is None else np.logaddexp(den, lse)
            for nm, ivs in req.items():
                _acc(num, "H:" + nm, special.logsumexp(LW[s] + lmass_union(ivs, MU[s], SD[s]), axis=-1))
    return {k: v - den for k, v in num.items()}


def bin_req(y):
    lo, hi = bin_edges(y)
    return [(lo, hi)]


def interior_req(y, cs, pre=""):
    """Intervals behind interior_terms (plan 4): lo, hi, cs, interior and target bin inside the interior."""
    csn = np.where(np.isnan(cs), -1.0, cs)
    ninf = np.full(y.shape, -np.inf)
    pinf = np.full(y.shape, np.inf)
    e_lo = np.full(y.shape, 0.005)
    e_hi = np.full(y.shape, 0.995)
    p1hi = np.clip(csn - 0.005, 0.005, 0.995)
    p2lo = np.clip(csn + 0.005, 0.005, 0.995)
    blo = y - 0.005
    bhi = y + 0.005
    return {pre + "lo": [(ninf, e_lo)], pre + "hi": [(e_hi, pinf)], pre + "cs": [(csn - 0.005, csn + 0.005)],
            pre + "int": [(e_lo, p1hi), (p2lo, e_hi)],
            pre + "bin_int": [(np.maximum(blo, 0.005), np.minimum(bhi, p1hi)),
                              (np.maximum(blo, p2lo), np.minimum(bhi, 0.995))]}


def interior_from(res, cs, pre="H:"):
    csn = np.where(np.isnan(cs), -1.0, cs)
    return {"lo": res[pre + "lo"], "hi": res[pre + "hi"],
            "cs": np.where(np.isnan(cs), -np.inf, res[pre + "cs"]),
            "int": res[pre + "int"], "bin_int": res[pre + "bin_int"],
            "p1hi": np.clip(csn - 0.005, 0.005, 0.995), "p2lo": np.clip(csn + 0.005, 0.005, 0.995)}


def stream_unit(name, fn, n, keys):
    """Checkpointed streaming pass; every output is (n, 12) unless named in keys with another shape."""
    spec = [(k, sh) for k, sh in keys]

    def comp():
        d = fn()
        return np.concatenate([np.maximum(np.asarray(d[k], float), -1e300).ravel() for k, _ in spec])
    v = np.asarray(unit(name, comp), dtype=float)
    out = {}
    o = 0
    for k, sh in spec:
        sz = int(np.prod(sh))
        out[k] = v[o:o + sz].reshape(sh)
        o += sz
    return out


def r1_fit_score(hp, tr, idx, Yd):
    """B22 R1: pooled OLS on training ids of y on [1, L_prev, T_trial, kernels(gamma_star), covariates],
    ratings 2 to 12, normal residual with pooled SD; log bin score for ratings 2 to 12 (NaN at k = 0)."""
    p = hp["p"]
    g = G_GRID[hp["gstar"]]

    def design(ii, Yv):
        n = len(ii)
        Lp = np.zeros((n, 12))
        Lp[:, 1:] = Yv[:, :-1]
        Xr = np.concatenate([np.ones((n, 12, 1)), Lp[..., None], TH[ii][..., None], kernel_sums(g)[ii],
                             np.broadcast_to(hp["C"][ii][:, None, :], (n, 12, p))], 2)
        return Xr[:, 1:, :]
    Xt = design(tr, Yd[tr]).reshape(-1, 6 + p)
    yt = Yd[tr][:, 1:].ravel()
    c1 = np.linalg.lstsq(Xt, yt, rcond=None)[0]
    er = yt - Xt @ c1
    sd = float(np.sqrt(er @ er / (len(yt) - (6 + p))))
    pm = design(idx, Yd[idx]) @ c1
    out = np.full((len(idx), 12), np.nan)
    out[:, 1:] = score_bin(single(pm, np.full(pm.shape, sd)), Yd[idx][:, 1:])
    return out, sd


def f_fit(tr, cls):
    fa = {}
    for st in (0, 1):
        m = tr[STRAT[tr] == st]
        cnt = np.stack([(cls[m] == c).sum(1) for c in range(4)], axis=1).astype(float)

        def nll(la, cnt=cnt):
            a = np.exp(la)
            A = a.sum()
            v = special.gammaln(A) - special.gammaln(12 + A) + (special.gammaln(cnt + a) - special.gammaln(a)).sum(1)
            ga_ = special.digamma(A) - special.digamma(12 + A) + special.digamma(cnt + a) - special.digamma(a)
            return -v.sum(), -(ga_.sum(0)) * a
        res = optimize.minimize(nll, np.zeros(4), jac=True, method="L-BFGS-B")
        fa[st] = np.exp(res.x)
    return fa


def f_classprob(fa, idx, cls):
    a = np.stack([fa[int(s)] for s in STRAT[idx]], axis=0)                 # (n,4)
    oh = np.stack([(cls[idx] == c) for c in range(4)], axis=2).astype(float)  # (n,12,4)
    cnt = np.concatenate([np.zeros((len(idx), 1, 4)), np.cumsum(oh, axis=1)[:, :11, :]], axis=1)
    k = np.arange(12)[None, :, None]
    return (a[:, None, :] + cnt) / (a.sum(1)[:, None, None] + k)


# ----------------------------------------------------------------------------------------------
# Networks J, C, R, J-ssl, J-var (plan 3.2, card section 5), numpy float64, hand-written gradients
# ----------------------------------------------------------------------------------------------
RATES = np.array([0.0, 0.5, 0.8, 0.95])
NU = 32
NB = 4 * NU
RVEC = np.repeat(RATES, NU)
NCOV = COV.shape[1]
NIN = XT_RAW.shape[2]
PAIRS = [(k, h) for k in range(1, 12) for h in (1, 2, 3) if k + h <= 12]
PK = np.array([p[0] for p in PAIRS])
PH = np.array([p[1] for p in PAIRS])
ENC_KEYS = ["W1", "b1", "W2", "b2", "Wz", "bz"]
PRED_KEYS = ["Wp1", "bp1", "Wp2", "bp2"]
KEYS = ENC_KEYS + PRED_KEYS
VAR_EPS = 1e-4


def shapes(d, dout):
    return {"W1": (NIN, NU), "b1": (NU,), "W2": (2 + NB, NU), "b2": (NU,), "Wz": (2 * NB + NCOV, d), "bz": (d,),
            "Wp1": (d + NU + 3, 64), "bp1": (64,), "Wp2": (64, dout), "bp2": (dout,)}


def init_params(d, dout, rng):
    p = {}
    for k in KEYS:
        s = shapes(d, dout)[k]
        if len(s) == 2:
            lim = np.sqrt(6.0 / (s[0] + s[1]))
            p[k] = rng.uniform(-lim, lim, s)
        else:
            p[k] = np.zeros(s)
    return p


def flat(p, keys=KEYS):
    return np.concatenate([p[k].ravel() for k in keys])


def unflat(v, d, dout, keys=KEYS):
    p, o = {}, 0
    sh = shapes(d, dout)
    for k in keys:
        n = int(np.prod(sh[k]))
        p[k] = np.array(v[o:o + n]).reshape(sh[k])
        o += n
    return p, o


def kernels(c):
    t = np.arange(30)
    ex = c[:, :, None] - 1 - t[None, None, :]
    Ks = []
    for r in RATES:
        if r == 0.0:
            Ks.append((ex == 0).astype(float))
        else:
            Ks.append(np.where(ex >= 0, (1.0 - r) * r ** np.maximum(ex, 0), 0.0))
    return Ks


def summ_matrix(c, kk, hh):
    b = c.shape[0]
    ce = np.concatenate([np.zeros((b, 1), dtype=int), c], axis=1)
    lo = ce[:, kk]
    hi = ce[:, kk + hh]
    t = np.arange(30)
    A = ((t[None, None, :] >= lo[:, :, None]) & (t[None, None, :] < hi[:, :, None])).astype(float)
    return A / np.maximum(hi - lo, 1)[:, :, None]


def make_batch(DS, idx, kk=PK, hh=PH, with_A=True):
    B = {"XT": DS["XT"][idx], "Ks": kernels(CC[idx]), "Y": DS["Y"][idx], "cov": COV[idx], "kk": kk, "hh": hh}
    if with_A:
        B["A"] = summ_matrix(CC[idx], kk, hh)
    return B


def enc_forward(p, B):
    E = np.tanh(B["XT"] @ p["W1"] + p["b1"])
    S1 = np.concatenate([np.einsum("bjt,btu->bju", K, E) for K in B["Ks"]], axis=2)
    b = E.shape[0]
    pos = np.broadcast_to((np.arange(1, 13) / 12.0)[None, :, None], (b, 12, 1))
    in2 = np.concatenate([B["Y"][:, :, None], pos, S1], axis=2)
    U = np.tanh(in2 @ p["W2"] + p["b2"])
    Ut = np.tile(U, (1, 1, 4))
    M = np.zeros((b, 13, NB))
    for j in range(1, 13):
        M[:, j] = RVEC * M[:, j - 1] + (1.0 - RVEC) * Ut[:, j - 1]
    S1f = np.concatenate([np.zeros((b, 1, NB)), S1], axis=1)
    covb = np.broadcast_to(B["cov"][:, None, :], (b, 13, NCOV))
    Zin = np.concatenate([S1f, M, covb], axis=2)
    Z = np.tanh(Zin @ p["Wz"] + p["bz"])
    return Z, (E, S1, in2, U, Zin, Z)


def enc_backward(p, B, cache, dZ, dE_extra):
    E, S1, in2, U, Zin, Z = cache
    b = E.shape[0]
    g = {}
    dZp = dZ * (1.0 - Z ** 2)
    g["Wz"] = np.einsum("bki,bkd->id", Zin, dZp)
    g["bz"] = dZp.sum((0, 1))
    dZin = dZp @ p["Wz"].T
    dS1 = dZin[:, 1:, :NB].copy()
    dM = dZin[:, :, NB:2 * NB]
    gM = np.zeros((b, NB))
    dUt = np.zeros((b, 12, NB))
    for j in range(12, 0, -1):
        gM = gM + dM[:, j]
        dUt[:, j - 1] = (1.0 - RVEC) * gM
        gM = RVEC * gM
    dU = dUt.reshape(b, 12, 4, NU).sum(2)
    dUp = dU * (1.0 - U ** 2)
    g["W2"] = np.einsum("bji,bju->iu", in2, dUp)
    g["b2"] = dUp.sum((0, 1))
    din2 = dUp @ p["W2"].T
    dS1 = dS1 + din2[:, :, 2:]
    dE = dE_extra.copy()
    for ri, K in enumerate(B["Ks"]):
        dE += np.einsum("bjt,bju->btu", K, dS1[:, :, ri * NU:(ri + 1) * NU])
    dEp = dE * (1.0 - E ** 2)
    g["W1"] = np.einsum("bti,btu->iu", B["XT"], dEp)
    g["b1"] = dEp.sum((0, 1))
    return g


def pred_forward(p, Z, E, A, kk, hh):
    b = Z.shape[0]
    P = len(kk)
    summ = np.einsum("bpt,btu->bpu", A, E)
    oh = np.zeros((P, 3))
    oh[np.arange(P), hh - 1] = 1.0
    a = np.concatenate([Z[:, kk, :], summ, np.broadcast_to(oh[None], (b, P, 3))], axis=2)
    Hd = np.tanh(a @ p["Wp1"] + p["bp1"])
    out = Hd @ p["Wp2"] + p["bp2"]
    return out, (a, Hd)


def pred_backward(p, cache, dout, A, kk, d, nz):
    a, Hd = cache
    g = {}
    g["Wp2"] = np.einsum("bph,bpo->ho", Hd, dout)
    g["bp2"] = dout.sum((0, 1))
    dHp = (dout @ p["Wp2"].T) * (1.0 - Hd ** 2)
    g["Wp1"] = np.einsum("bpi,bph->ih", a, dHp)
    g["bp1"] = dHp.sum((0, 1))
    da = dHp @ p["Wp1"].T
    dZ = np.zeros((a.shape[0], nz, d))
    for k in np.unique(kk):
        dZ[:, k] += da[:, kk == k, :d].sum(1)
    dE = np.einsum("bpt,bpu->btu", A, da[:, :, d:d + NU])
    return g, dZ, dE


def cn_logp_grad(mu, ls, lo, hi):
    sd = np.exp(ls)
    za = (lo - mu) / sd
    zb = (hi - mu) / sd
    L = np.maximum(log_diff_ndtr(za, zb), FLOOR)
    lpa = -0.5 * za ** 2 - 0.5 * LOG2PI
    lpb = -0.5 * zb ** 2 - 0.5 * LOG2PI
    ga_ = np.minimum(np.exp(lpa - L), 1e8)
    gb_ = np.minimum(np.exp(lpb - L), 1e8)
    dmu = (ga_ - gb_) / sd
    zag = np.where(np.isfinite(za), za * ga_, 0.0)
    zbg = np.where(np.isfinite(zb), zb * gb_, 0.0)
    dls = -(zbg - zag)
    return L, dmu, dls


def var_term(Z):
    """VICReg-style variance hinge on z_1..z_12 (J-var only), weight applied by the caller."""
    b, _, d = Z.shape
    Zs = Z[:, 1:13].reshape(-1, d)
    n = Zs.shape[0]
    mean = Zs.mean(0)
    var = ((Zs - mean) ** 2).mean(0)
    std = np.sqrt(var + VAR_EPS)
    Lv = np.mean(np.maximum(0.0, 1.0 - std))
    coef = np.where(std < 1.0, -1.0 / d / (2.0 * std), 0.0)
    dZs = coef[None, :] * 2.0 * (Zs - mean) / n
    dZ = np.zeros_like(Z)
    dZ[:, 1:13] = dZs.reshape(b, 12, d)
    return Lv, dZ


def loss_J(p, pema, B, d, var_w=0.0):
    Z, cE = enc_forward(p, B)
    out, cP = pred_forward(p, Z, cE[0], B["A"], B["kk"], B["hh"])
    Zt, _ = enc_forward(pema, B)
    T = Zt[:, B["kk"] + B["hh"], :]
    no = np.sqrt((out ** 2).sum(2, keepdims=True) + 1e-12)
    nt = np.sqrt((T ** 2).sum(2, keepdims=True) + 1e-12)
    ph = out / no
    th = T / nt
    bP = out.shape[0] * out.shape[1]
    L = ((ph - th) ** 2).sum(2).mean()
    dph = 2.0 * (ph - th) / bP
    dout = dph / no - out * (out * dph).sum(2, keepdims=True) / no ** 3
    gP, dZ, dE = pred_backward(p, cP, dout, B["A"], B["kk"], d, 13)
    if var_w > 0:
        Lv, dZv = var_term(Z)
        L = L + var_w * Lv
        dZ = dZ + var_w * dZv
    gE = enc_backward(p, B, cE, dZ, dE)
    gE.update(gP)
    return L, gE


def loss_C(p, B, d):
    Z, cE = enc_forward(p, B)
    out, cP = pred_forward(p, Z, cE[0], B["A"], B["kk"], B["hh"])
    y = B["Y"][:, B["kk"] + B["hh"] - 1]
    lo, hi = bin_edges(y)
    ls = out[..., 1]
    lsc = np.clip(ls, -7.0, 3.0)
    Lg, dmu, dls = cn_logp_grad(out[..., 0], lsc, lo, hi)
    dls = dls * (ls == lsc)
    bP = y.size
    dout = np.stack([-dmu / bP, -dls / bP], axis=2)
    gP, dZ, dE = pred_backward(p, cP, dout, B["A"], B["kk"], d, 13)
    gE = enc_backward(p, B, cE, dZ, dE)
    gE.update(gP)
    return -Lg.mean(), gE


def encode(p, DS, idx, chunk=1024):
    out = []
    for s in range(0, len(idx), chunk):
        B = make_batch(DS, idx[s:s + chunk], with_A=False)
        out.append(enc_forward(p, B)[0])
    return np.concatenate(out, axis=0)


def head_h1(p, DS, idx, chunk=1024):
    """Predictor output for (k, h = 1), k = 0..11: secondary readout input and C's own head."""
    kk = np.arange(12)
    hh = np.ones(12, dtype=int)
    out = []
    for s in range(0, len(idx), chunk):
        B = make_batch(DS, idx[s:s + chunk], kk, hh)
        Z, cE = enc_forward(p, B)
        out.append(pred_forward(p, Z, cE[0], B["A"], kk, hh)[0])
    return np.concatenate(out, axis=0)


# probe (plan 3.2): mean = a0 + a z + (B z + c) s ; log SD = d0 + e z ; L2 1e-3 ; L-BFGS on fit ids
def probe_parts(th, d):
    a0 = th[0]
    a = th[1:1 + d]
    Bm = th[1 + d:1 + 5 * d].reshape(d, 4)
    c = th[1 + 5 * d:5 + 5 * d]
    d0 = th[5 + 5 * d]
    e = th[6 + 5 * d:6 + 6 * d]
    return a0, a, Bm, c, d0, e


def probe_mu_ls(th, z, s):
    d = z.shape[-1]
    a0, a, Bm, c, d0, e = probe_parts(th, d)
    mu = a0 + z @ a + ((z @ Bm + c) * s).sum(-1)
    ls = np.clip(d0 + z @ e, -7.0, 3.0)
    return mu, ls


def probe_fit(z, s, y):
    d = z.shape[-1]
    zf = z.reshape(-1, d)
    sf = s.reshape(-1, 4)
    yf = y.reshape(-1)
    lo, hi = bin_edges(yf)
    nt = len(yf)

    def f(th):
        a0, a, Bm, c, d0, e = probe_parts(th, d)
        mu = a0 + zf @ a + ((zf @ Bm + c) * sf).sum(-1)
        ls = d0 + zf @ e
        lsc = np.clip(ls, -7.0, 3.0)
        L, dmu, dls = cn_logp_grad(mu, lsc, lo, hi)
        dls = dls * (ls == lsc)
        gmu = -dmu / nt
        gls = -dls / nt
        g = np.concatenate([[gmu.sum()], zf.T @ gmu, (zf.T @ (gmu[:, None] * sf)).ravel(),
                            (gmu[:, None] * sf).sum(0), [gls.sum()], zf.T @ gls])
        return -L.mean() + 1e-3 * th @ th, g + 2e-3 * th
    th0 = np.zeros(6 + 6 * d)
    th0[0] = yf.mean()
    th0[5 + 5 * d] = np.log(yf.std() + 1e-6)
    res = optimize.minimize(f, th0, jac=True, method="L-BFGS-B", options={"maxiter": 1000})
    return res.x


def probe_score(th, z, s, y):
    mu, ls = probe_mu_ls(th, z, s)
    return score_bin(single(mu, np.exp(ls)), y)


# ----------------------------------------------------------------------------------------------
# Training (plan 3.6): Adam 1e-3, weight decay 1e-4, batch 256, <= 300 epochs, check every 10,
# stop after 3 checks without a 0.001 nats gain, keep the best checkpoint. One unit per 10 epochs.
# ----------------------------------------------------------------------------------------------
MODEL_CODE = {"J": 0, "C": 1, "Jssl": 2, "Jvar": 3}
SPLIT_CODE = {"prim": 0, "s1": 1, "s0": 2, "s1syn": 3, "s2d1": 4, "s2d2": 5}
DCODE = {4: 0, 8: 1, 16: 2}
D_GRID = [4, 8, 16]
NEG = -1e300


def make_ds(name, Yd, fit, val, hp):
    xr = XT_RAW[fit].reshape(-1, NIN)
    mu = xr.mean(0)
    sd = xr.std(0)
    sd[sd < 1e-9] = 1.0
    gi = hp["g_pop_i"]
    return {"name": name, "XT": (XT_RAW - mu) / sd, "Y": Yd, "fit": fit, "val": val,
            "s": np.concatenate([kernel_sums(G_GRID[gi]), TPOS[:, :, None]], axis=2)}


def val_probe(theta, DS, d, dout):
    p, _ = unflat(theta, d, dout)
    zf = encode(p, DS, DS["fit"])[:, :12]
    th = probe_fit(zf, DS["s"][DS["fit"]], DS["Y"][DS["fit"]])
    zv = encode(p, DS, DS["val"])[:, :12]
    sc = probe_score(th, zv, DS["s"][DS["val"]], DS["Y"][DS["val"]])
    return float(sc[:, 1:].mean(1).mean())


def val_jepa(theta, pe, DS, d, var_w):
    p, _ = unflat(theta, d, d)
    q, _ = unflat(pe, d, d)
    tot, n = 0.0, 0
    for s in range(0, len(DS["val"]), 1024):
        B = make_batch(DS, DS["val"][s:s + 1024])
        L, _ = loss_J(p, q, B, d, var_w)
        tot += L * B["Y"].shape[0]
        n += B["Y"].shape[0]
    return tot / n


def run_index(model, split, d, seed):
    return ((MODEL_CODE[model] * 6 + SPLIT_CODE[split]) * 3 + DCODE[d]) * 5 + seed


def rng_for(ridx, *k):
    return np.random.default_rng(np.random.SeedSequence(SEED_TRAIN, spawn_key=(ridx,) + tuple(k)))


def initial(model, split, d, seed):
    dout = 2 if model == "C" else d
    return init_params(d, dout, rng_for(run_index(model, split, d, seed), 0))


def train(DS, model, d, seed, var_w=0.0):
    """model in J, C, Jssl; var_w > 0 gives J-var. Returns dict with best params and probe."""
    split = DS["name"]
    mlabel = "Jvar" if var_w > 0 else model
    ridx = run_index(mlabel, split, d, seed)
    tag = "tr_%s_%s_d%d_s%d" % (mlabel, split, d, seed)
    dout = 2 if model == "C" else d
    p0 = init_params(d, dout, rng_for(ridx, 0))
    th0 = flat(p0)
    npar = len(th0)
    nfit = len(DS["fit"])
    stot = 300 * int(np.ceil(nfit / 256))
    sv = np.concatenate([th0, np.zeros(npar), np.zeros(npar), th0, th0, [0.0, NEG, NEG, 0.0, 0.0, 0.0]])

    def block(sv, b):
        sv = np.array(sv, dtype=float)
        if len(sv) == npar + 6:          # compact state of a stopped run: [best, tail]
            return sv
        theta = sv[:npar].copy()
        m = sv[npar:2 * npar].copy()
        v = sv[2 * npar:3 * npar].copy()
        pe = sv[3 * npar:4 * npar].copy()
        best = sv[4 * npar:5 * npar].copy()
        step, bestsc, refsc, nbad, stopped, epoch = sv[5 * npar:]
        if stopped:
            return sv
        rng = rng_for(ridx, b + 1)
        for _ in range(10):
            perm = rng.permutation(DS["fit"])
            for st in range(0, nfit, 256):
                B = make_batch(DS, perm[st:st + 256])
                pdict, _ = unflat(theta, d, dout)
                if model == "C":
                    L, g = loss_C(pdict, B, d)
                else:
                    L, g = loss_J(pdict, unflat(pe, d, dout)[0], B, d, var_w)
                gv = flat(g) + 1e-4 * theta
                step += 1
                m = 0.9 * m + 0.1 * gv
                v = 0.999 * v + 0.001 * gv * gv
                mh = m / (1 - 0.9 ** step)
                vh = v / (1 - 0.999 ** step)
                theta = theta - 1e-3 * mh / (np.sqrt(vh) + 1e-8)
                if model != "C":
                    tau = 0.999 - 0.009 * (np.cos(np.pi * min(step, stot) / stot) + 1.0) / 2.0
                    pe = tau * pe + (1.0 - tau) * theta
        epoch += 10
        if model == "Jssl":
            score = -val_jepa(theta, pe, DS, d, var_w)
        else:
            score = val_probe(theta, DS, d, dout)
        if score > bestsc:
            bestsc = score
            best = theta.copy()
        if score >= refsc + 0.001:
            refsc = score
            nbad = 0
        else:
            nbad += 1
        if nbad >= 3 or epoch >= 300:
            stopped = 1.0
        log("  %s block %d epoch %d score %.5f best %.5f" % (tag, b, epoch, score, bestsc))
        tail = [step, bestsc, refsc, nbad, stopped, epoch]
        if stopped:
            return np.concatenate([best, tail])
        return np.concatenate([theta, m, v, pe, best, tail])

    for b in range(30):
        sv = np.asarray(unit("%s_blk%02d" % (tag, b), lambda sv=sv, b=b: block(sv, b)), dtype=float)
    if len(sv) == npar + 6:
        best, tail = sv[:npar], sv[npar:]
    else:
        best, tail = sv[4 * npar:5 * npar], sv[5 * npar:]
    pb, _ = unflat(best, d, dout)

    def fitprobe():
        zf = encode(pb, DS, DS["fit"])[:, :12]
        return probe_fit(zf, DS["s"][DS["fit"]], DS["Y"][DS["fit"]])
    th = np.asarray(unit(tag + "_probe", fitprobe), dtype=float)
    return {"p": pb, "th": th, "score": float(tail[1]), "d": d, "epochs": float(tail[5]), "tag": tag}


def probe_for(p, DS, tag):
    def fitprobe():
        zf = encode(p, DS, DS["fit"])[:, :12]
        return probe_fit(zf, DS["s"][DS["fit"]], DS["Y"][DS["fit"]])
    return np.asarray(unit(tag, fitprobe), dtype=float)


def select_d(scores):
    best = max(scores.values())
    return min(d for d in D_GRID if scores[d] >= best - 0.002)


def collapse_stats(p, DS):
    z = encode(p, DS, DS["val"])[:, 11, :]
    sdm = float(z.std(0, ddof=1).mean())
    zc = z - z.mean(0)
    sv_ = np.linalg.svd(zc, compute_uv=False)
    pr = sv_ / sv_.sum()
    pr = pr[pr > 0]
    return sdm, float(np.exp(-(pr * np.log(pr)).sum()))


# ----------------------------------------------------------------------------------------------
# Statistics helpers (plan 4, 10)
# ----------------------------------------------------------------------------------------------
def count_matrix(n, seed=SEED_BOOT):
    rng = np.random.default_rng(seed)
    W = np.zeros((B_BOOT, n))
    for b in range(B_BOOT):
        W[b] = np.bincount(rng.integers(0, n, n), minlength=n)
    return W


def bmean(W, g, cols=None):
    if cols is None:
        return (W @ g) / W.sum(1)
    Wc = W[:, cols]
    den = Wc.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Wc @ g) / den, np.nan)


def pct(b):
    b = np.asarray(b, dtype=float)
    if np.all(np.isnan(b)):
        return np.nan, np.nan
    return float(np.nanpercentile(b, 2.5)), float(np.nanpercentile(b, 97.5))


def reading(lo, hi):
    if np.isnan(lo) or np.isnan(hi):
        return np.nan
    if lo > DELTA:
        return 2
    if lo > 0 and hi >= DELTA:
        return 1
    if lo > -DELTA and hi < DELTA:
        return 0
    if hi < 0 and lo <= -DELTA:
        return -2
    return -1


def mean_test(name, g, W):
    """Assumption rule then t test, or bootstrap-t fallback on the shared resample matrix."""
    n = len(g)
    sk = float(stats.skew(g, bias=False))
    ku = float(stats.kurtosis(g, fisher=True, bias=False))
    put("%s_skew" % name, sk)
    put("%s_kurt" % name, ku)
    if abs(sk) <= 2 and ku <= 7:
        p = float(stats.ttest_1samp(g, 0.0).pvalue)
        used = 0
    else:
        m_b = bmean(W, g)
        m2_b = bmean(W, g * g)
        sd_b = np.sqrt(np.maximum(m2_b - m_b ** 2, 0) * n / (n - 1))
        t_b = (m_b - g.mean()) / (sd_b / np.sqrt(n))
        t_obs = g.mean() / (g.std(ddof=1) / np.sqrt(n))
        p = float((1 + np.sum(np.abs(t_b) >= abs(t_obs))) / (B_BOOT + 1))
        used = 1
    put("test_used_%s" % name, used)
    return p


def maxt_crit(W, dk):
    """Simultaneous 95 percent max-t band over k from the shared bootstrap; dk (n, K)."""
    m = dk.mean(0)
    mb = (W @ dk) / W.sum(1)[:, None]
    se = mb.std(0, ddof=1)
    return float(np.percentile(np.max(np.abs(mb - m) / se, axis=1), 95))


def per_id(d, ks=slice(1, 12)):
    return d[:, ks].mean(1)


def cond_mean(d, mask):
    """Per-id mean of d over targets where mask holds; NaN for ids without such a target."""
    cnt = mask.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, (d * mask).sum(1) / np.maximum(cnt, 1), np.nan)


def boot_subset_stats(W, g):
    """Mean and percentile CI over ids with a finite value (subset bootstrap on the shared matrix)."""
    ok = np.where(np.isfinite(g))[0]
    if len(ok) == 0:
        return np.nan, np.nan, np.nan, np.nan, 0
    b = bmean(W, g[ok], ok)
    lo, hi = pct(b)
    return float(g[ok].mean()), lo, hi, float(np.nanstd(b, ddof=1)), len(ok)


# ----------------------------------------------------------------------------------------------
# Gate 1: code checks on synthetic data (gradient check, causality check)
# ----------------------------------------------------------------------------------------------
log("gate 1: code checks")
hp_prim = h_fit(TRAIN, Y, "prim")
fa_prim = f_fit(TRAIN, CLS)
DS_prim = make_ds("prim", Y, FIT, VAL, hp_prim)
G_POP = G_GRID[hp_prim["g_pop_i"]]
put("check_g_pop", G_POP)
put("check_gamma_star", G_GRID[hp_prim["gstar"]])
put("check_sigma_grid_lo", hp_prim["S"][0])
put("check_sigma_grid_hi", hp_prim["S"][-1])
put("check_n_cov_cols", hp_prim["p"])
put("check_n_ids_rankdef", hp_prim["n_rankdef"])
put("check_em_iter", hp_prim["em_iter"])
put("check_em_dlast", hp_prim["em_dlast"])
put("check_em_conv", hp_prim["em_conv"])
print("  H population forgetting value:", G_POP, " gamma_star:", G_GRID[hp_prim["gstar"]],
      " sigma grid %.5f to %.5f" % (hp_prim["S"][0], hp_prim["S"][-1]), " pi max:", hp_prim["pi"].max(),
      " EM iterations %d, last change %.3g" % (hp_prim["em_iter"], hp_prim["em_dlast"]))


def gradcheck():
    rng = np.random.default_rng([SEED_TRAIN, 1])
    idx = rng.choice(FIT, 4, replace=False)
    Ysyn = np.round(rng.uniform(0, 100, size=(N, 12))) / 100.0
    DSg = {"XT": DS_prim["XT"], "Y": Ysyn}
    B = make_batch(DSg, idx)
    d = 4
    worst = 0.0
    for model in ("J", "C"):
        dout = 2 if model == "C" else d
        p = init_params(d, dout, rng)
        q = {k: p[k] + 0.05 * rng.standard_normal(p[k].shape) for k in KEYS}

        def lossv(pp):
            return loss_C(pp, B, d)[0] if model == "C" else loss_J(pp, q, B, d, 1.0)[0]
        _, g = loss_C(p, B, d) if model == "C" else loss_J(p, q, B, d, 1.0)
        for k in KEYS:
            flatk = p[k].ravel()
            ent = np.arange(flatk.size) if flatk.size <= 200 else rng.choice(flatk.size, 200, replace=False)
            num = np.zeros(len(ent))
            for ii, e in enumerate(ent):
                orig = flatk[e]
                pp = {kk: p[kk].copy() for kk in KEYS}
                pp[k].ravel()[e] = orig + 1e-6
                lp_ = lossv(pp)
                pp[k].ravel()[e] = orig - 1e-6
                lm_ = lossv(pp)
                num[ii] = (lp_ - lm_) / 2e-6
            an = g[k].ravel()[ent]
            rel = np.linalg.norm(num - an) / max(np.linalg.norm(num) + np.linalg.norm(an), 1e-15)
            print("  gradcheck %s %-4s rel %.2e" % (model, k, rel))
            worst = max(worst, rel)
    return worst


def causality():
    rng = np.random.default_rng([SEED_TRAIN, 2])
    idx = rng.choice(FIT, 16, replace=False)
    p = init_params(8, 8, rng)
    DSc = {"XT": DS_prim["XT"], "Y": Y.copy()}
    Ysyn = np.round(rng.uniform(0, 100, size=(N, 12))) / 100.0
    DSc["Y"] = Ysyn
    Z0 = enc_forward(p, make_batch(DSc, idx, with_A=False))[0]
    ok = 1.0
    for k in range(12):
        Y2 = Ysyn.copy()
        Y2[idx, k:] = rng.uniform(0, 1, size=(16, 12 - k))
        Z2 = enc_forward(p, make_batch({"XT": DS_prim["XT"], "Y": Y2}, idx, with_A=False))[0]
        if not np.array_equal(Z0[:, :k + 1], Z2[:, :k + 1]):
            ok = 0.0
    return ok


gc_worst = float(np.asarray(unit("gate_gradcheck", gradcheck)).ravel()[0])
caus_ok = float(np.asarray(unit("gate_causality", causality)).ravel()[0])
put("check_gradcheck_max_rel", gc_worst)
put("check_causality_ok", caus_ok)
if not gc_worst < 1e-5:
    stop("gradient check failed (max relative error %.3e)" % gc_worst, {"check_gradcheck_max_rel": gc_worst})
if caus_ok != 1.0:
    stop("causality check failed", {"check_causality_ok": caus_ok})

# dry check of every result name before the long loops (names only, no values)
log("dry check of result names")
_dry = ["h2_gain_JH", "h2_gain_JH_ci_low", "h2_gain_JH_ci_high", "falsification_stat"]
for _n in _dry:
    if not re.fullmatch(r"[A-Za-z0-9_.]+", _n):
        raise RuntimeError("bad result name " + _n)

# ----------------------------------------------------------------------------------------------
# Gate 2 done above (P, H, F fitted on primary training ids). Network training on fit/val ids.
# ----------------------------------------------------------------------------------------------
log("training J and C on primary fit ids, selection on validation ids")
grid_J = {d: train(DS_prim, "J", d, 0) for d in D_GRID}
sel_d_J = select_d({d: grid_J[d]["score"] for d in D_GRID})
collapse_sd, collapse_er = collapse_stats(grid_J[sel_d_J]["p"], DS_prim)
collapse_fired = 1 if (collapse_sd < 0.01 or collapse_er < 2) else 0
JVAR = 1.0 if collapse_fired else 0.0
JLABEL = "Jvar" if collapse_fired else "J"
if collapse_fired:
    log("collapse guard fired: J-var replaces J (labelled)")
    J_runs = [train(DS_prim, "J", sel_d_J, s, var_w=1.0) for s in range(5)]
else:
    J_runs = [grid_J[sel_d_J]] + [train(DS_prim, "J", sel_d_J, s) for s in range(1, 5)]
grid_C = {d: train(DS_prim, "C", d, 0) for d in D_GRID}
sel_d_C = select_d({d: grid_C[d]["score"] for d in D_GRID})
C_runs = [grid_C[sel_d_C]] + [train(DS_prim, "C", sel_d_C, s) for s in range(1, 5)]
Jssl_runs = [train(DS_prim, "Jssl", 8, s) for s in range(5)]
p_R = init_params(sel_d_J, sel_d_J, rng_for(run_index(JLABEL, "prim", sel_d_J, 0), 0))
th_R = probe_for(p_R, DS_prim, "probe_R_prim")
put("sel_d_J", sel_d_J)
put("sel_d_C", sel_d_C)
put("collapse_J_sd", collapse_sd)
put("collapse_J_effrank", collapse_er)
put("collapse_fired", collapse_fired)
for d in D_GRID:
    put("check_val_score_J_d%d" % d, grid_J[d]["score"])
    put("check_val_score_C_d%d" % d, grid_C[d]["score"])
put("check_epochs_J_s0", J_runs[0]["epochs"])


def net_preds(runs, DS, ids):
    out = []
    for r in runs:
        z = encode(r["p"], DS, ids)
        mu, ls = probe_mu_ls(r["th"], z[:, :12], DS["s"][ids])
        out.append((mu, np.exp(ls), z))
    return out


def seed_scores(preds, y):
    return [score_bin(single(mu, sd), y) for mu, sd, _ in preds]


def hurdle_scores(preds, cp, y, cs, cls):
    return [score_hurdle(cp, interior_terms(single(mu, sd), y, cs), cls) for mu, sd, _ in preds]


W_H = count_matrix(NH)


def gain_ci(d_tk, W=W_H, ks=slice(1, 12)):
    g = per_id(d_tk, ks)
    b = bmean(W, g)
    lo, hi = pct(b)
    return float(g.mean()), lo, hi, g, b


# ----------------------------------------------------------------------------------------------
# Gate 3: synthetic scenarios S0, S1syn, S2syn (plan 6.2). Inputs real, ratings simulated.
# ----------------------------------------------------------------------------------------------
def sim_draws(hp, rng, per_rating):
    pi = hp["pi"] / hp["pi"].sum()
    if per_rating:
        cells = rng.choice(NC, size=(N, 12), p=pi)
        ew = rng.standard_normal((N, 12, 5))
    else:
        cells = rng.choice(NC, size=N, p=pi)
        ew = rng.standard_normal((N, 5))
    ey = rng.standard_normal((N, 12))
    s0 = rng.choice(np.array([-1.0, 1.0]), size=N)
    flips = rng.uniform(size=(N, 30)) < 0.1
    flips[:, 0] = False
    reg = s0[:, None] * np.where(np.cumsum(flips, axis=1) % 2 == 1, -1.0, 1.0)
    sgn = np.take_along_axis(reg, RR, axis=1)
    base = np.zeros((N, 12))
    allid = np.arange(N)
    for gi in range(NG):
        Lg = np.linalg.cholesky(hp["Sig"][gi])
        m0 = hp["coef"][gi, :5]
        fc = hp["C"] @ hp["coef"][gi, 5:5 + hp["p"]]
        X = zmat(G_GRID[gi], allid)
        for si in range(NS):
            c = gi * NS + si
            if per_rating:
                ii, jj = np.where(cells == c)
                w = m0[None, :] + ew[ii, jj] @ Lg.T
                base[ii, jj] = fc[ii] + (X[ii, jj] * w).sum(1) + hp["S"][si] * ey[ii, jj]
            else:
                ii = np.where(cells == c)[0]
                w = m0[None, :] + ew[ii] @ Lg.T
                base[ii] = fc[ii, None] + np.einsum("nja,na->nj", X[ii], w) + hp["S"][si] * ey[ii]
    return base, sgn


def finalize(base, sgn, a):
    """Simulated rating_scaled to the nearest integer slider point, clipped to the scale (plan 6.2)."""
    return np.clip(np.round(SMIN + (SMAX - SMIN) * (base + a * sgn)), SMIN, SMAX)


def score_HPF(hp, idx, Yd, cs, name, oracle_amp=None, withP=True):
    """Checkpointed streaming pass: H (or the oracle) bin log score and interior terms, P bin log score."""
    y = Yd[idx]
    n = len(idx)
    reqH = {"bin": bin_req(y)}
    reqH.update(interior_req(y, cs))
    reqP = {"bin": bin_req(y)} if (withP and oracle_amp is None) else None
    keys = [("H:" + k, (n, 12)) for k in reqH]
    if reqP:
        keys.append(("P:bin", (n, 12)))
    r = stream_unit(name, lambda: h_stream(hp, idx, Yd, reqH, reqP, oracle_amp=oracle_amp), n, keys)
    out = {"H": np.maximum(r["H:bin"], FLOOR), "it": interior_from(r, cs)}
    if reqP:
        out["P"] = np.maximum(r["P:bin"], FLOOR)
    return out


def synth_run(name, Yraw_s, seeds, d_fixed, with_C, oracle_amp=None):
    Ys = yscale(Yraw_s)
    cls_s = classes(Yraw_s, CSR)
    hp = h_fit(TRAIN, Ys, name)
    fa = f_fit(TRAIN, cls_s)
    DS = make_ds(name, Ys, FIT, VAL, hp)
    yH = Ys[HELD]
    csH = CS[HELD]
    clH = cls_s[HELD]
    out = {}
    sc = score_HPF(hp, HELD, Ys, csH, "hscore_%s_held" % name)
    out["H"] = sc["H"]
    out["P"] = sc["P"]
    cp = f_classprob(fa, HELD, cls_s)
    out["F"] = score_hurdle(cp, sc["it"], clH)
    del sc
    if d_fixed is None:
        gJ = {d: train(DS, "J", d, 0, var_w=JVAR) for d in D_GRID}
        dJ = select_d({d: gJ[d]["score"] for d in D_GRID})
        runs = [gJ[dJ]] + [train(DS, "J", dJ, s, var_w=JVAR) for s in seeds[1:]]
    else:
        runs = [train(DS, "J", d_fixed, s, var_w=JVAR) for s in seeds]
    pj = net_preds(runs, DS, HELD)
    out["J"] = np.mean(seed_scores(pj, yH), axis=0)
    out["JF"] = np.mean(hurdle_scores(pj, cp, yH, csH, clH), axis=0)
    if with_C:
        gC = {d: train(DS, "C", d, 0) for d in D_GRID}
        dC = select_d({d: gC[d]["score"] for d in D_GRID})
        crun = [gC[dC]] + [train(DS, "C", dC, s) for s in seeds[1:]]
        pc = net_preds(crun, DS, HELD)
        out["C"] = np.mean(seed_scores(pc, yH), axis=0)
        out["CF"] = np.mean(hurdle_scores(pc, cp, yH, csH, clH), axis=0)
    if oracle_amp is not None:
        so = score_HPF(hp_prim, HELD, Ys, csH, "oscore_%s_held" % name, oracle_amp=oracle_amp)
        out["O"] = so["H"]
        out["OF"] = score_hurdle(cp, so["it"], clH)
    return out


log("synthetic S0 (ratings from P)")
b0, _ = sim_draws(hp_prim, np.random.default_rng(SEED_S0), per_rating=True)
s0 = synth_run("s0", finalize(b0, np.zeros_like(b0), 0.0), [0, 1, 2], sel_d_J, False)
m_, lo_, hi_, _, _ = gain_ci(s0["J"] - s0["P"])
put("s0_gain_JP", m_)
put("s0_gain_JP_ci_low", lo_)
put("s0_gain_JP_ci_high", hi_)
put("s0_gain_JH", gain_ci(s0["J"] - s0["H"])[0])
if lo_ > 0 and hi_ > 0.005:
    stop("S0: J beats the true generating model P", {"s0_gain_JP_ci_low": lo_, "s0_gain_JP_ci_high": hi_})
del s0, b0

log("synthetic S1syn (ratings from H)")
b1, _ = sim_draws(hp_prim, np.random.default_rng(SEED_S1SYN), per_rating=False)
s1s = synth_run("s1syn", finalize(b1, np.zeros_like(b1), 0.0), [0, 1, 2], sel_d_J, False)
put("s1syn_gain_JH", gain_ci(s1s["J"] - s1s["H"])[0])
del s1s, b1

log("synthetic S2syn calibration of the regime amplitude")


def calibrate(target):
    rng = np.random.default_rng(SEED_S2CAL)
    cal = np.sort(rng.choice(TRAIN, 2000, replace=False))
    base, sgn = sim_draws(hp_prim, rng, per_rating=False)

    def gap(a):
        Yr = yscale(finalize(base, sgn, a))
        rq = {"bin": bin_req(Yr[cal])}
        sH = np.maximum(h_stream(hp_prim, cal, Yr, rq)["H:bin"], FLOOR)
        sO = np.maximum(oracle_stream(hp_prim, cal, Yr, a, rq)["H:bin"], FLOOR)
        return float(per_id(sO - sH).mean())
    a = optimize.brentq(lambda a: gap(a) - target, 0.0, 0.5, xtol=1e-5)
    return [a, gap(a)]


# Fix round 5: the S2syn results are held in S2SYN. They were held in "S2" before, which overwrote and then
# deleted the S2 drop-duplicates id array (section 3), and that raised NameError at the S2 rescoring step.
S2SYN = {}
for lev, target, seed in (("d1", 0.02, SEED_S2D1), ("d2", 0.04, SEED_S2D2)):
    a_, gcal = [float(x) for x in np.asarray(unit("s2syn_amp_%s" % lev, lambda t=target: calibrate(t)))]
    put("s2syn_amp_%s" % lev, a_)
    put("check_s2syn_calgap_%s" % lev, gcal)
    log("S2syn level %s amplitude %.5f" % (lev, a_))
    bs, sg = sim_draws(hp_prim, np.random.default_rng(seed), per_rating=False)
    S2SYN[lev] = synth_run("s2" + lev, finalize(bs, sg, a_), [0, 1, 2], None, True, oracle_amp=a_)
    del bs, sg

for lev in ("d1", "d2"):
    sc = S2SYN[lev]
    og = gain_ci(sc["O"] - sc["H"])[0]
    put("s2syn_oracle_gap_%s" % lev, og)
    ogf = gain_ci(sc["OF"] - sc["F"])[0]
    put("s2syn_oracle_gap_OFF_%s" % lev, ogf)
    put("check_s2syn_oracle_gap_over_delta_%s" % lev, og / DELTA)     # gap reached, in units of delta
    for pair, A, Bm, gapv in (("JH", "J", "H", og), ("CH", "C", "H", og), ("JFF", "JF", "F", ogf),
                              ("CFF", "CF", "F", ogf)):
        m_, lo_, hi_, _, _ = gain_ci(sc[A] - sc[Bm])
        rd = reading(lo_, hi_)
        share = m_ / gapv if gapv > 0 else np.nan
        rec = 1 if (gapv > 0 and rd in (1, 2) and share >= 0.5) else 0
        put("s2syn_gain_%s_%s" % (pair, lev), m_)
        put("s2syn_gain_%s_%s_ci_low" % (pair, lev), lo_)
        put("s2syn_gain_%s_%s_ci_high" % (pair, lev), hi_)
        put("s2syn_reading_%s_%s" % (pair, lev), rd)
        put("s2syn_recovered_share_%s_%s" % (pair, lev), share)
        put("s2syn_recovered_%s_%s" % (pair, lev), rec)
del S2SYN

# ----------------------------------------------------------------------------------------------
# Gate 4: anchor on real held-out data (H over P), before any J, C, R, F, JF or CF number
# ----------------------------------------------------------------------------------------------
log("gate 4: anchor")
yH = Y[HELD]
csH = CS[HELD]
clH = CLS[HELD]
_lo, _hi = bin_edges(yH)
_ninf = np.full(yH.shape, -np.inf)
_pinf = np.full(yH.shape, np.inf)
reqH_main = {"bin": [(_lo, _hi)], "cdf_lo": [(_ninf, _lo)], "cdf_hi": [(_ninf, _hi)],
             "end": [(_ninf, np.full(yH.shape, 0.005)), (np.full(yH.shape, 0.995), _pinf)],
             "b33lo": [(_ninf, np.zeros(yH.shape))], "b33hi": [(np.ones(yH.shape), _pinf)]}
reqH_main.update(interior_req(yH, csH))
_slo, _shi = bin_edges(yH[:, 7:12])
keys_main = [("H:" + k, (NH, 12)) for k in reqH_main] + [("H:pdf", (NH, 12)), ("P:bin", (NH, 12)),
                                                         ("S:bin", (NH, 5)), ("p9_int5", (NH,)),
                                                         ("p9_int11", (NH,)), ("p9_noise", (NH,))]
HM = stream_unit("hscore_prim_held",
                 lambda: h_stream(hp_prim, HELD, Y, reqH_main, {"bin": [(_lo, _hi)]}, pdf=True,
                                  stale_iv=(_slo, _shi), p9=True), NH, keys_main)
sH = np.maximum(HM["H:bin"], FLOOR)
sP = np.maximum(HM["P:bin"], FLOOR)
an_m, an_lo, an_hi, _, _ = gain_ci(sH - sP)
put("anchor_HP_gain", an_m)
put("anchor_HP_gain_ci_low", an_lo)
put("anchor_HP_gain_ci_high", an_hi)
sec_ok = 1 if (abs(an_lo - ANCHOR_LO) <= 0.003 and abs(an_hi - ANCHOR_HI) <= 0.003) else 0
put("anchor_secondary_ok", sec_ok)
gates = {"n_ids_heldout": NH, "anchor_HP_gain": an_m, "anchor_HP_gain_ci_low": an_lo,
         "anchor_HP_gain_ci_high": an_hi, "anchor_secondary_ok": sec_ok, "n_ids_excluded": RES["n_ids_excluded"],
         "s0_gain_JP_ci_low": RES["s0_gain_JP_ci_low"], "s0_gain_JP_ci_high": RES["s0_gain_JP_ci_high"]}
print("  anchor H over P %.5f (CI %.5f to %.5f), n held-out %d; B22 value 0.618 (CI 0.604 to 0.631), 10,159 ids"
      % (an_m, an_lo, an_hi, NH))
if NH != ANCHOR_N or abs(an_m - ANCHOR) > 0.003:
    stop("anchor gate failed (n_ids_heldout %d vs 10159, anchor_HP_gain %.5f vs 0.618 within 0.003)"
         % (NH, an_m), gates)
write_gates(gates)

# ----------------------------------------------------------------------------------------------
# Gate 5: null model J-perm against the mixture Q (plan 3.4, 7)
# ----------------------------------------------------------------------------------------------
log("gate 5: null model")
pJ = net_preds(J_runs, DS_prim, HELD)
pJ_fit = [encode(r["p"], DS_prim, FIT) for r in J_runs]
sJ_seeds = seed_scores(pJ, yH)
sJ = np.mean(sJ_seeds, axis=0)


def group_cells(idx, min_size):
    """Merge designVersion x deviceType cells below min_size with the neighbour of the same
    designVersion in deviceType name order. Returns a group key per id in idx."""
    key = np.zeros(len(idx), dtype=int)
    for v in range(1, 6):
        sizes = [(dc, int(np.sum((DV[idx] == v) & (DEVC[idx] == dc)))) for dc in range(len(DEV_LEVELS))]
        sizes = [(dc, s) for dc, s in sizes if s > 0]
        groups, cur, cs_ = [], [], 0
        for dc, s in sizes:
            cur.append(dc)
            cs_ += s
            if cs_ >= min_size:
                groups.append(cur)
                cur, cs_ = [], 0
        if cur:
            if groups:
                groups[-1] = groups[-1] + cur
            else:
                groups.append(cur)
        for gnum, gl in enumerate(groups):
            for dc in gl:
                key[(DV[idx] == v) & (DEVC[idx] == dc)] = v * 100 + gnum
    return key


# J-perm partners: derangement of held-out ids within merged cells, rng 36099
pkey = group_cells(HELD, 2)
rng_perm = np.random.default_rng(SEED_PERM)
partner = np.arange(NH)
n_selfpartner = 0
for gk in np.unique(pkey):
    pos = np.where(pkey == gk)[0]
    if len(pos) < 2:
        n_selfpartner += len(pos)
        continue
    while True:
        pr = rng_perm.permutation(len(pos))
        if not np.any(pr == np.arange(len(pos))):
            break
    partner[pos] = pos[pr]
put("check_n_selfpartner", n_selfpartner)

# Q mixture sets over fit ids (cells with < 20 fit ids merged), rng 36098; Q-loo sets over held-out ids
fkey = group_cells(FIT, 20)
cell_of_fit = {}
for gk in np.unique(fkey):
    cell_of_fit[gk] = np.where(fkey == gk)[0]


def held_group(i):
    """Fit group of held-out position i: the fit group containing its own cell."""
    v, dc = DV[HELD[i]], DEVC[HELD[i]]
    m = np.where((DV[FIT] == v) & (DEVC[FIT] == dc))[0]
    if len(m) > 0:
        return int(fkey[m[0]])
    m = np.where(DV[FIT] == v)[0]
    return int(fkey[m[0]]) if len(m) > 0 else -1


hgrp = np.array([held_group(i) for i in range(NH)])
rng_q = np.random.default_rng(SEED_QSET)
QSET = {}
for gk in sorted(cell_of_fit):
    pos = cell_of_fit[gk]
    QSET[gk] = pos if len(pos) <= 500 else np.sort(rng_q.choice(pos, 500, replace=False))
QSET[-1] = np.arange(len(FIT)) if len(FIT) <= 500 else np.sort(rng_q.choice(len(FIT), 500, replace=False))
LSET = {}
for gk in sorted(set(hgrp)):
    pos = np.where(hgrp == gk)[0]
    LSET[gk] = pos if len(pos) <= 501 else np.sort(rng_q.choice(pos, 501, replace=False))


def q_logscore(th, zsrc, s_t, y_t, self_pos=None, tgt_pos=None):
    """log of the mean bin probability over source latents; zsrc (m,12,d), s_t (n,12,4)."""
    d = zsrc.shape[-1]
    a0, a, Bm, c, d0, e = probe_parts(th, d)
    n = s_t.shape[0]
    out = np.zeros((n, 12))
    lo, hi = bin_edges(y_t)
    for k in range(12):
        zk = zsrc[:, k, :]
        alpha = a0 + zk @ a
        beta = zk @ Bm + c
        sd = np.exp(np.clip(d0 + zk @ e, -7.0, 3.0))
        mu = alpha[None, :] + s_t[:, k, :] @ beta.T
        lm = log_diff_ndtr((lo[:, k, None] - mu) / sd[None, :], (hi[:, k, None] - mu) / sd[None, :])
        cnt = np.full(n, zsrc.shape[0], dtype=float)
        if self_pos is not None:
            msk = self_pos[None, :] == tgt_pos[:, None]
            drop_last = (~msk.any(1)) & (zsrc.shape[0] == 501)
            msk[drop_last, -1] = True
            lm = np.where(msk, -np.inf, lm)
            cnt = (~msk).sum(1).astype(float)
        out[:, k] = special.logsumexp(lm, axis=1) - np.log(cnt)
    return np.maximum(out, FLOOR)


def q_unit(si, loo):
    def comp():
        th = J_runs[si]["th"]
        res = np.zeros((NH, 12))
        for gk in sorted(set(hgrp)):
            pos = np.where(hgrp == gk)[0]
            for st in range(0, len(pos), 2000):
                pp = pos[st:st + 2000]
                if loo:
                    src = LSET[gk]
                    zsrc = pJ[si][2][src, :12]
                    res[pp] = q_logscore(th, zsrc, DS_prim["s"][HELD[pp]], yH[pp], src, pp)
                else:
                    zsrc = pJ_fit[si][QSET[gk], :12]
                    res[pp] = q_logscore(th, zsrc, DS_prim["s"][HELD[pp]], yH[pp])
        return res.ravel()
    return np.asarray(unit("q_%s_s%d" % ("loo" if loo else "mix", si), comp), dtype=float).reshape(NH, 12)


sQ = np.mean([q_unit(si, False) for si in range(5)], axis=0)
sQloo = np.mean([q_unit(si, True) for si in range(5)], axis=0)
sJperm_seeds = []
sQplug_seeds = []
for si in range(5):
    th = J_runs[si]["th"]
    zp = pJ[si][2][partner, :12]
    sJperm_seeds.append(probe_score(th, zp, DS_prim["s"][HELD], yH))
    zplug = np.zeros((NH, 12, zp.shape[-1]))
    for gk in sorted(set(hgrp)):
        pos = np.where(hgrp == gk)[0]
        src = cell_of_fit.get(gk, np.arange(len(FIT)))
        zplug[pos] = pJ_fit[si][src, :12].mean(0)[None]
    sQplug_seeds.append(probe_score(th, zplug, DS_prim["s"][HELD], yH))
sJperm = np.mean(sJperm_seeds, axis=0)
sQplug = np.mean(sQplug_seeds, axis=0)

m_, lo_, hi_, _, _ = gain_ci(sJperm - sQ)
put("null_gain_JpermQ", m_)
put("null_gain_JpermQ_ci_low", lo_)
put("check_null_gain_JpermQ_ci_high", hi_)
mq, loq, hiq, _, _ = gain_ci(sJperm - sQloo)
put("null_gain_JpermQloo", mq)
put("null_gain_JpermQloo_ci_low", loq)
put("null_gain_JpermQloo_ci_high", hiq)
m2_, lo2_, _, _, _ = gain_ci(sJ - sJperm)
put("null_gain_JJperm", m2_)
put("null_gain_JJperm_ci_low", lo2_)
put("null_gain_JpermP", gain_ci(sJperm - sP)[0])
put("ref_gain_QP", gain_ci(sQ - sP)[0])
put("ref_gain_QplugP", gain_ci(sQplug - sP)[0])
if lo_ > 0:
    gates.update({"null_gain_JpermQ": m_, "null_gain_JpermQ_ci_low": lo_, "null_gain_JpermQloo": mq,
                  "null_gain_JpermQloo_ci_low": loq,
                  "label": "leakage or population misfit; population misfit, not leakage, if Q-loo CI low <= 0"})
    stop("null model: J-perm beats Q (leakage or population misfit)", gates)

# ----------------------------------------------------------------------------------------------
# 6. Main tests on primary held-out ids
# ----------------------------------------------------------------------------------------------
log("main tests")
pC = net_preds(C_runs, DS_prim, HELD)
sC_seeds = seed_scores(pC, yH)
sC = np.mean(sC_seeds, axis=0)
zR = encode(p_R, DS_prim, HELD)
sR = probe_score(th_R, zR[:, :12], DS_prim["s"][HELD], yH)
cpH = f_classprob(fa_prim, HELD, CLS)
itH = interior_from(HM, csH)
sF = score_hurdle(cpH, itH, clH)
itJ_seeds = [interior_terms(single(mu, sd), yH, csH) for mu, sd, _ in pJ]
sJF_seeds = [score_hurdle(cpH, it, clH) for it in itJ_seeds]
sJF = np.mean(sJF_seeds, axis=0)
sCF_seeds = hurdle_scores(pC, cpH, yH, csH, clH)
sCF = np.mean(sCF_seeds, axis=0)

CONTR = {"h1": (sJ - sP, "JP"), "h2": (sJ - sH, "JH"), "h3": (sJ - sC, "JC"), "h4": (sC - sH, "CH"),
         "h5": (sJF - sF, "JFF"), "h7": (sJ - sR, "JR"), "h9": (sCF - sF, "CFF")}
pvals = {}
G = {}
for h, (dd, lab) in CONTR.items():
    m_, lo_, hi_, g, b = gain_ci(dd)
    G[lab] = (g, b)
    put("%s_gain_%s" % (h, lab), m_)
    put("%s_gain_%s_ci_low" % (h, lab), lo_)
    put("%s_gain_%s_ci_high" % (h, lab), hi_)
    pvals[h] = mean_test(h, g, W_H)
    put("%s_p_raw" % h, pvals[h])
    if h in ("h2", "h3", "h4", "h5", "h9"):
        put("%s_reading" % h, reading(lo_, hi_))
# H6: per-id OLS slope of d_ik(J over H) on k, k = 1..11
kk_ = np.arange(1, 12, dtype=float)
dJH = (sJ - sH)[:, 1:12]
slope = ((kk_ - kk_.mean()) * (dJH - dJH.mean(1, keepdims=True))).sum(1) / ((kk_ - kk_.mean()) ** 2).sum()
b_sl = bmean(W_H, slope)
lo_, hi_ = pct(b_sl)
put("h6_slope_JH", slope.mean())
put("h6_slope_JH_ci_low", lo_)
put("h6_slope_JH_ci_high", hi_)
pvals["h6"] = mean_test("h6", slope, W_H)
put("h6_p_raw", pvals["h6"])
famA = ["h1", "h2", "h3", "h4", "h5", "h6", "h7", "h9"]
padj = multipletests([pvals[h] for h in famA], alpha=0.05, method="fdr_bh")[1]
for h, pa in zip(famA, padj):
    put("%s_p_adj" % h, pa)

h2lo, h2hi = RES["h2_gain_JH_ci_low"], RES["h2_gain_JH_ci_high"]
put("h2_band_crit", maxt_crit(W_H, dJH))
put("h2_near_boundary", 1 if any(abs(e - t) <= 0.01 for e in (h2lo, h2hi) for t in (-DELTA, 0.0, DELTA)) else 0)
put("falsification_stat", h2hi)
put("check_h2e_equivalent", 1 if (h2lo > -DELTA and h2hi < DELTA) else 0)
put("check_h3e_equivalent", 1 if (RES["h3_gain_JC_ci_low"] > -DELTA and RES["h3_gain_JC_ci_high"] < DELTA) else 0)
put("rob_band_crit_JC", maxt_crit(W_H, (sJ - sC)[:, 1:12]))
put("rob_band_crit_JFF", maxt_crit(W_H, (sJF - sF)[:, 1:12]))

m_, lo_, hi_, _, _ = gain_ci(sJ - sF)
put("desc_gain_JF", m_)
put("desc_gain_JF_ci_low", lo_)
put("desc_gain_JF_ci_high", hi_)
m_, lo_, hi_, _, _ = gain_ci(sF - sH)
put("fmt_gain_FH", m_)
put("fmt_gain_FH_ci_low", lo_)
put("fmt_gain_FH_ci_high", hi_)

# calibration (plan 4): randomised PIT from a reserved default_rng(22024) stream, k = 1..11
log("calibration")
rng_pit = np.random.default_rng(SEED_PIT)
Vp = rng_pit.uniform(size=(NH, 11))
y11 = yH[:, 1:12]
lo11, hi11 = bin_edges(y11)


def sub11(pred):
    return tuple(a[:, 1:12] for a in pred)


def pit_stats(Fl, Fu, label, full):
    u = Fl + Vp * (Fu - Fl)
    in90 = ((u >= 0.05) & (u <= 0.95)).astype(float)
    in50 = ((u >= 0.25) & (u <= 0.75)).astype(float)
    bins = np.minimum((u * 10).astype(int), 9)
    cnt = np.stack([(bins == q).sum(1) for q in range(10)], axis=1).astype(float)
    den = W_H.sum(1) * 11.0
    c90b = (W_H @ in90.sum(1)) / den
    c50b = (W_H @ in50.sum(1)) / den
    shb = (W_H @ cnt) / den[:, None]
    mdb = np.max(np.abs(shb - 0.1), axis=1)
    md = float(np.max(np.abs(cnt.sum(0) / (NH * 11.0) - 0.1)))
    res = {"cov90": in90.mean(), "cov50": in50.mean(), "c90": pct(c90b), "c50": pct(c50b), "md": md,
           "md_ci": pct(mdb), "perid90": in90.mean(1)}
    return res


predJmix = seed_mix([(mu, sd) for mu, sd, _ in pJ])
pj11 = sub11(predJmix)
FlJ = np.where(np.isneginf(lo11), 0.0, mix_cdf(pj11, np.where(np.isneginf(lo11), 0.0, lo11)))
FuJ = np.where(np.isposinf(hi11), 1.0, mix_cdf(pj11, np.where(np.isposinf(hi11), 1.0, hi11)))
FlH = np.where(np.isneginf(lo11), 0.0, np.exp(HM["H:cdf_lo"][:, 1:12]))
FuH = np.where(np.isposinf(hi11), 1.0, np.exp(HM["H:cdf_hi"][:, 1:12]))
cJ = pit_stats(FlJ, FuJ, "J", True)
cH = pit_stats(FlH, FuH, "H", False)
put("cal_J_cov90", cJ["cov90"])
put("cal_J_cov90_ci_low", cJ["c90"][0])
put("cal_J_cov90_ci_high", cJ["c90"][1])
put("cal_J_cov50", cJ["cov50"])
put("cal_J_cov50_ci_low", cJ["c50"][0])
put("cal_J_cov50_ci_high", cJ["c50"][1])
put("cal_J_pit_maxdev", cJ["md"])
put("cal_J_pit_maxdev_lb", cJ["md_ci"][0])
put("cal_J_pit_maxdev_ub", cJ["md_ci"][1])
ok90 = cJ["c90"][0] >= 0.88 and cJ["c90"][1] <= 0.92
ok50 = cJ["c50"][0] >= 0.48 and cJ["c50"][1] <= 0.52
out90 = cJ["c90"][1] < 0.88 or cJ["c90"][0] > 0.92
out50 = cJ["c50"][1] < 0.48 or cJ["c50"][0] > 0.52
if ok90 and ok50 and cJ["md_ci"][1] <= 0.01:
    calr = 1
elif out90 or out50 or cJ["md_ci"][0] > 0.01:
    calr = -1
else:
    calr = 0
put("cal_J_reading", calr)
put("cal_J_cov90_sd_ratio", np.std(cJ["perid90"], ddof=1) / 0.0905)
put("cal_H_cov90", cH["cov90"])
put("cal_H_cov50", cH["cov50"])
put("cal_H_pit_maxdev_ub", cH["md_ci"][1])
# JF calibration: hurdle CDF with the 5-seed interior mixture
cp11 = cpH[:, 1:12]
cs11 = csH[:, 1:12]
cl11 = clH[:, 1:12]
itJm = interior_terms(pj11, y11, cs11)
hl, hh_ = hurdle_edges(y11, cl11, cs11)
Fl = hurdle_cdf(cp11, pj11, itJm, np.where(np.isneginf(hl), -1.0, hl), cs11) * (~np.isneginf(hl))
Fu = np.where(np.isposinf(hh_), 1.0, hurdle_cdf(cp11, pj11, itJm, hh_, cs11))
cJF = pit_stats(Fl, np.maximum(Fu, Fl), "JF", False)
put("cal_JF_cov90", cJF["cov90"])
put("cal_JF_pit_maxdev_ub", cJF["md_ci"][1])

# spread
gJH = G["JH"][0]
put("spread_JH_p10", np.percentile(gJH, 10))
put("spread_JH_p50", np.percentile(gJH, 50))
put("spread_JH_p90", np.percentile(gJH, 90))
put("share_J_above_H", np.mean(gJH > 0))
put("share_JF_above_F", np.mean(G["JFF"][0] > 0))

# end and no-move mass
endt = (y11 <= 0.005) | (y11 >= 0.995)
put("endmass_obs", endt.mean())
put("csmass_obs", np.mean(cl11 == 2))
ninf = np.full(y11.shape, -np.inf)
pinf = np.full(y11.shape, np.inf)


def endprob(pred):
    return np.exp(mix_logmass(pred, ninf, np.full(y11.shape, 0.005))) + np.exp(
        mix_logmass(pred, np.full(y11.shape, 0.995), pinf))


put("endmass_J", np.mean([endprob(single(mu[:, 1:12], sd[:, 1:12])).mean() for mu, sd, _ in pJ]))
put("endmass_H", np.exp(HM["H:end"][:, 1:12]).mean())
put("endmass_F", (cp11[..., 0] + cp11[..., 1]).mean())

# interior against end-bin targets (descriptive)
dJH11 = (sJ - sH)[:, 1:12]
for lab, msk in (("endbins", endt), ("interior", ~endt)):
    m_, lo_, hi_, _, n_ = boot_subset_stats(W_H, cond_mean(dJH11, msk))
    put("gain_JH_%s" % lab, m_)
    put("gain_JH_%s_ci_low" % lab, lo_)
    put("gain_JH_%s_ci_high" % lab, hi_)
    put("n_ids_%s" % lab, n_)

# region-mass term of J over H (lab head minor 1, descriptive): lo+hi vs cs targets, seen end-bin or not
reg_J = np.mean([region_logmass(it, clH) for it in itJ_seeds], axis=0)[:, 1:12]
reg_H = region_logmass(itH, clH)[:, 1:12]
dreg = reg_J - reg_H
seen_end = np.cumsum((yH <= 0.005) | (yH >= 0.995), axis=1)[:, :11] > 0     # among ratings 1..k, k = 1..11
seen_nonint = np.cumsum(np.abs(YRAW[HELD] - np.round(YRAW[HELD])) > 1e-9, axis=1)[:, :11] > 0
for lab, msk in (("all", np.ones_like(endt)), ("lohi", (cl11 == 0) | (cl11 == 1)), ("cs", cl11 == 2),
                 ("seenend", seen_end), ("noseenend", ~seen_end)):
    m_, lo_, hi_, _, n_ = boot_subset_stats(W_H, cond_mean(dreg, msk))
    put("desc_regmass_JH_%s" % lab, m_)
    put("desc_regmass_JH_%s_ci_low" % lab, lo_)
    put("desc_regmass_JH_%s_ci_high" % lab, hi_)
    put("desc_regmass_JH_%s_n" % lab, n_)
# seen-so-far rater indicator (lab head minor 4, descriptive)
for lab, msk in (("seen_nonint", seen_nonint), ("seen_int", ~seen_nonint)):
    m_, lo_, hi_, _, n_ = boot_subset_stats(W_H, cond_mean(dJH11, msk))
    put("desc_gain_JH_%s" % lab, m_)
    put("desc_gain_JH_%s_ci_low" % lab, lo_)
    put("desc_gain_JH_%s_ci_high" % lab, hi_)
    put("desc_gain_JH_%s_n" % lab, n_)

# strata (plan 9) and family B
pB = {}


def stratum(name_m, g, mask_pos, min_n=0):
    pos = np.where(mask_pos)[0]
    if len(pos) < min_n or len(pos) == 0:
        return np.nan, np.nan, np.nan, np.nan
    b = bmean(W_H, g[pos], pos)
    lo, hi = pct(b)
    return float(g[pos].mean()), lo, hi, float(np.nanstd(b, ddof=1))


stH = STRAT[HELD]
for lab, gg in (("JH", G["JH"][0]), ("JFF", G["JFF"][0])):
    r12 = stratum(lab, gg, stH == 0)
    r345 = stratum(lab, gg, stH == 1)
    for sl, r in (("dv12", r12), ("dv345", r345)):
        put("gain_%s_%s" % (lab, sl), r[0])
        put("gain_%s_%s_ci_low" % (lab, sl), r[1])
        put("gain_%s_%s_ci_high" % (lab, sl), r[2])
    z = (r12[0] - r345[0]) / np.sqrt(r12[3] ** 2 + r345[3] ** 2)
    put("het_dv_%s_z" % lab, z)
    pB["het_dv_%s" % lab] = 2 * stats.norm.sf(abs(z))
rnH = RNONINT[HELD]
rater_ok = (np.sum(rnH == 0) >= MIN_STRATUM) and (np.sum(rnH == 1) >= MIN_STRATUM)
if rater_ok:
    ri = stratum("JH", G["JH"][0], rnH == 0)
    rn = stratum("JH", G["JH"][0], rnH == 1)
    zr = (ri[0] - rn[0]) / np.sqrt(ri[3] ** 2 + rn[3] ** 2)
    pB["het_rater_JH"] = 2 * stats.norm.sf(abs(zr))
else:
    ri = rn = (np.nan, np.nan, np.nan, np.nan)
    zr = np.nan
for sl, r in (("rint", ri), ("rnonint", rn)):
    put("gain_JH_%s" % sl, r[0])
    put("gain_JH_%s_ci_low" % sl, r[1])
    put("gain_JH_%s_ci_high" % sl, r[2])
put("het_rater_JH_z", zr)
famB = [k for k in ("het_dv_JH", "het_dv_JFF", "het_rater_JH") if k in pB]
padjB = multipletests([pB[k] for k in famB], alpha=0.05, method="fdr_bh")[1]
for k in ("het_dv_JH", "het_dv_JFF", "het_rater_JH"):
    put("%s_p_adj" % k, padjB[famB.index(k)] if k in famB else np.nan)
put("check_familyB_size", len(famB))

# stale-z check (plan 13): targets k+1 = 8..12, i.e. k = 7..11
log("stale-z")
ks7 = slice(7, 12)
sHS = np.maximum(HM["S:bin"], FLOOR)
sJS = np.mean([probe_score(r["th"], np.repeat(pj[2][:, 6:7, :], 5, axis=1), DS_prim["s"][HELD][:, 7:12],
                           yH[:, 7:12]) for r, pj in zip(J_runs, pJ)], axis=0)
fresh = per_id(sJ - sH, ks7)
stale = (sJS - sHS).mean(1)
put("fresh_gain_JH_k7", fresh.mean())
put("stale_gain_JH", stale.mean())
chg = fresh - stale
lo_, hi_ = pct(bmean(W_H, chg))
put("stale_change_JH", chg.mean())
put("stale_change_JH_ci_low", lo_)
put("stale_change_JH_ci_high", hi_)
put("stale_loss_J", (sJ[:, 7:12] - sJS).mean(1).mean())
put("stale_loss_H", (sH[:, 7:12] - sHS).mean(1).mean())
put("state_word_allowed", 1 if lo_ > 0 else 0)

# secondary numbers
log("secondary numbers")
pS = net_preds(Jssl_runs, DS_prim, HELD)
sS = np.mean(seed_scores(pS, yH), axis=0)
m_, lo_, hi_, _, _ = gain_ci(sS - sC)
put("sec_gain_JsslC", m_)
put("sec_gain_JsslC_ci_low", lo_)
put("sec_gain_JsslC_ci_high", hi_)
put("sec_gain_JsslH", gain_ci(sS - sH)[0])
sEns = special.logsumexp(np.stack(sJ_seeds, 0), axis=0) - np.log(5)
put("sec_gain_JensH", gain_ci(sEns - sH)[0])
b33J = np.mean([score_b33(single(mu, sd), yH) for mu, sd, _ in pJ], axis=0)
b33C = np.mean([score_b33(single(mu, sd), yH) for mu, sd, _ in pC], axis=0)
b33H = np.maximum(np.where(yH <= 0.0, HM["H:b33lo"], np.where(yH >= 1.0, HM["H:b33hi"], HM["H:pdf"])), FLOOR)
put("sec_gain_JH_b33rule", gain_ci(b33J - b33H)[0])
put("sec_gain_JC_b33rule", gain_ci(b33J - b33C)[0])
put("gain_JH_k0", (sJ - sH)[:, 0].mean())
put("gain_JP_k0", (sJ - sP)[:, 0].mean())
put("seed_sd_JH", np.std([per_id(s - sH).mean() for s in sJ_seeds], ddof=1))
put("seed_sd_JFF", np.std([per_id(s - sF).mean() for s in sJF_seeds], ddof=1))

# seed sensitivity (lab head finding 3, sensitivity only; the primary numbers above are unchanged).
# Seed i of the first model is paired with seed i of the second model where both are networks (h3).
log("seed sensitivity")
SEED_PAIRS = {"h2": ("JH", sJ_seeds, [sH] * 5, sJ - sH),
              "h3": ("JC", sJ_seeds, sC_seeds, sJ - sC),
              "h4": ("CH", sC_seeds, [sH] * 5, sC - sH),
              "h5": ("JFF", sJF_seeds, [sF] * 5, sJF - sF),
              "h9": ("CFF", sCF_seeds, [sF] * 5, sCF - sF)}
for h, (lab, A_s, B_s, dmean) in SEED_PAIRS.items():
    gs = np.array([per_id(a - b).mean() for a, b in zip(A_s, B_s)])
    for si in range(5):
        put("sens_seed_%s_gain_%s_s%d" % (h, lab, si), gs[si])
    put("sens_seed_%s_gain_%s_min" % (h, lab), gs.min())
    put("sens_seed_%s_gain_%s_max" % (h, lab), gs.max())
    put("sens_seed_%s_gain_%s_sd" % (h, lab), np.std(gs, ddof=1))
    m_, _, _, _, b_ = gain_ci(dmean)
    bvar = float(np.var(b_, ddof=1))
    svar = float(np.var(gs, ddof=1))
    se = np.sqrt(bvar + svar / 5.0)
    put("sens_seedincl_%s_boot_var" % h, bvar)
    put("sens_seedincl_%s_seed_var" % h, svar)
    put("sens_seedincl_%s_se" % h, se)
    put("sens_seedincl_%s_ci_low" % h, m_ - 1.959963984540054 * se)
    put("sens_seedincl_%s_ci_high" % h, m_ + 1.959963984540054 * se)

# per-target dump on primary held-out ids (lab head finding 2), with sha256 per file
log("per-target dump")
DUMP = {"ids": ID[HELD].astype(np.int64), "design_stratum": STRAT[HELD].astype(np.int64),
        "design_version": DV[HELD].astype(np.int64), "device_code": DEVC[HELD].astype(np.int64),
        "rater_noninteger": RNONINT[HELD].astype(np.int64), "rating_scaled": yH, "hurdle_class": clH.astype(np.int64),
        "cursor_start_scaled": csH,
        "logscore_J_mean": sJ, "logscore_C_mean": sC, "logscore_H": sH, "logscore_P": sP, "logscore_F": sF,
        "logscore_JF_mean": sJF, "logscore_CF_mean": sCF, "logscore_R": sR,
        "pit_J_Fl_k1to11": FlJ, "pit_J_Fu_k1to11": FuJ, "pit_H_Fl_k1to11": FlH, "pit_H_Fu_k1to11": FuH,
        "pit_uniform_k1to11": Vp}
for si in range(5):
    DUMP["logscore_J_s%d" % si] = sJ_seeds[si]
    DUMP["logscore_C_s%d" % si] = sC_seeds[si]
    DUMP["logscore_JF_s%d" % si] = sJF_seeds[si]
    DUMP["logscore_CF_s%d" % si] = sCF_seeds[si]
DUMP_SHA = {}
for nm in sorted(DUMP):
    arr = np.ascontiguousarray(DUMP[nm])
    fn = os.path.join(OUT, "dump_%s.npy" % nm)
    np.save(fn, arr, allow_pickle=False)
    with open(fn, "rb") as f:
        DUMP_SHA["dump_%s.npy" % nm] = {"sha256": hashlib.sha256(f.read()).hexdigest(),
                                         "shape": list(arr.shape), "dtype": str(arr.dtype)}
with open(os.path.join(OUT, "dump_manifest.json"), "w") as f:
    json.dump({"files": DUMP_SHA,
               "rows": "primary held-out ids in the order of 'ids'; columns of (n, 12) arrays are k = 0..11 "
                       "(target rating k+1); k = 1..11 enter every h number; pit_* arrays are k = 1..11",
               "log_scores": "bin log score (plan 4, B22 bin rule, floor -700); network means are the plain mean "
                             "of the 5 seed log scores; JF, CF, F are hurdle scores",
               "bootstrap": "count matrix W (2000 x n): rng = numpy.random.default_rng(22024); for b in 0..1999: "
                            "W[b] = bincount(rng.integers(0, n, n), minlength=n); bootstrap mean = (W @ g) / W.sum(1); "
                            "CI = 2.5th and 97.5th percentiles; stratum means use W[:, cols]",
               "pit": "u = Fl + U * (Fu - Fl); cov90 = share of u in [0.05, 0.95]; cov50 = share in [0.25, 0.75]; "
                      "10 bins floor(10 u) capped at 9; maxdev = max |share - 0.1|",
               "tests": "assumption rule |skew| <= 2 and excess kurtosis <= 7 (bias=False) -> one-sample t, else "
                        "bootstrap-t on W; BH over h1 h2 h3 h4 h5 h6 h7 h9",
               "device_levels": DEV_LEVELS}, f, indent=1)

# P9 (descriptive): held-out R squared of OLS maps from z_k to H posterior quantities
nF = len(FIT)
HF = stream_unit("hscore_prim_fit",
                 lambda: h_stream(hp_prim, FIT, Y, {"bin": bin_req(Y[FIT])}, p9=True), nF,
                 [("H:bin", (nF, 12)), ("p9_int5", (nF,)), ("p9_int11", (nF,)), ("p9_noise", (nF,))])
i5F, i11F, nzF = HF["p9_int5"], HF["p9_int11"], HF["p9_noise"]
i5H, i11H, nzH = HM["p9_int5"], HM["p9_int11"], HM["p9_noise"]


def r2_map(zf, tf, zh, th_):
    Xf = np.column_stack([np.ones(len(zf)), zf])
    beta = np.linalg.lstsq(Xf, tf, rcond=None)[0]
    pr = np.column_stack([np.ones(len(zh)), zh]) @ beta
    return 1.0 - np.sum((th_ - pr) ** 2) / np.sum((th_ - th_.mean()) ** 2)


zJF0 = pJ_fit[0]
zJH0 = pJ[0][2]
zRF = encode(p_R, DS_prim, FIT)
put("p9_J_r2_intercept_k5", r2_map(zJF0[:, 5], i5F, zJH0[:, 5], i5H))
put("p9_J_r2_intercept_k11", r2_map(zJF0[:, 11], i11F, zJH0[:, 11], i11H))
put("p9_J_r2_noise_k11", r2_map(zJF0[:, 11], nzF, zJH0[:, 11], nzH))
put("p9_R_r2_intercept_k11", r2_map(zRF[:, 11], i11F, zR[:, 11], i11H))
put("p9_R_r2_noise_k11", r2_map(zRF[:, 11], nzF, zR[:, 11], nzH))

# robustness: R1 pooled last-rating baseline
sR1, sig_r1 = r1_fit_score(hp_prim, TRAIN, HELD, Y)
put("check_r1_sd", sig_r1)
put("rob_gain_HR1", gain_ci(np.nan_to_num(sH - sR1))[0])
put("rob_gain_R1P", gain_ci(np.nan_to_num(sR1 - sP))[0])

# robustness: secondary readout on the predicted latent g(z_k, events, h = 1), and C's own head
sG = []
for si, r in enumerate(J_runs):
    gf = head_h1(r["p"], DS_prim, FIT)
    thg = np.asarray(unit("probe_g_prim_s%d" % si, lambda gf=gf: probe_fit(gf, DS_prim["s"][FIT], Y[FIT])),
                     dtype=float)
    gh = head_h1(r["p"], DS_prim, HELD)
    sG.append(probe_score(thg, gh, DS_prim["s"][HELD], yH))
put("rob_gain_JgH", gain_ci(np.mean(sG, axis=0) - sH)[0])
sCh = []
for r in C_runs:
    o = head_h1(r["p"], DS_prim, HELD)
    sCh.append(score_bin(single(o[..., 0], np.exp(np.clip(o[..., 1], -7, 3))), yH))
put("rob_gain_CheadH", gain_ci(np.mean(sCh, axis=0) - sH)[0])

# robustness: J over H by deviceType level (>= 200 held-out ids), Cochran Q (descriptive)
devH = DEVC[HELD]
qm, qs = [], []
for li, lvl in enumerate(DEV_LEVELS):
    nm = "rob_gain_JH_dev_" + re.sub(r"[^A-Za-z0-9]", "", lvl)
    r = stratum("JH", gJH, devH == li, MIN_STRATUM)
    put(nm, r[0])
    put(nm + "_ci_low", r[1])
    put(nm + "_ci_high", r[2])
    if np.isfinite(r[0]):
        qm.append(r[0])
        qs.append(r[3])
if len(qm) >= 2:
    w_ = 1.0 / np.array(qs) ** 2
    mbar = np.sum(w_ * np.array(qm)) / w_.sum()
    Qc = float(np.sum(w_ * (np.array(qm) - mbar) ** 2))
    put("rob_dev_cochranQ", Qc)
    put("rob_dev_cochranQ_p", stats.chi2.sf(Qc, len(qm) - 1))
else:
    put("rob_dev_cochranQ", np.nan)
    put("rob_dev_cochranQ_p", np.nan)

# ----------------------------------------------------------------------------------------------
# 9. Robustness and leakage (plan 11)
# ----------------------------------------------------------------------------------------------
log("fit against held-out gap")
sHfit = np.maximum(HF["H:bin"], FLOOR)
sJfit = np.mean([probe_score(r["th"], z[:, :12], DS_prim["s"][FIT], Y[FIT]) for r, z in zip(J_runs, pJ_fit)],
                axis=0)
nF = len(FIT)
W_U = count_matrix(nF + NH)
posF = np.arange(nF)
posH = np.arange(nF, nF + NH)
gJf, gHf = per_id(sJfit), per_id(sHfit)
gJh, gHh = per_id(sJ), per_id(sH)
put("gap_fit_held_J", gJf.mean() - gJh.mean())
put("gap_fit_held_H", gHf.mean() - gHh.mean())
gd = (gJf.mean() - gJh.mean()) - (gHf.mean() - gHh.mean())
bgd = (bmean(W_U, gJf, posF) - bmean(W_U, gJh, posH)) - (bmean(W_U, gHf, posF) - bmean(W_U, gHh, posH))
lo_, hi_ = pct(bgd)
put("gap_diff_JH", gd)
put("gap_diff_JH_ci_low", lo_)
put("gap_diff_JH_ci_high", hi_)
del W_U

# S2 drop-duplicates rescoring (paired, no refit)
s2pos = np.where(np.isin(HELD, S2))[0]
DIFF = {}
for lab in ("JH", "JFF"):
    g, b = G[lab]
    if len(s2pos) > 0:
        m2 = float(g[s2pos].mean())
        b2 = bmean(W_H, g[s2pos], s2pos)
        lo_, hi_ = pct(b - b2)
        diff = float(g.mean() - m2)
    else:
        m2 = diff = lo_ = hi_ = np.nan
    if lab == "JH":
        put("s2_gain_JH", m2)
    put("diff_prim_s2_%s" % lab, diff)
    put("diff_prim_s2_%s_ci_low" % lab, lo_)
    put("diff_prim_s2_%s_ci_high" % lab, hi_)
    DIFF[("s2", lab)] = (lo_, hi_)

# S2 post-stratified to primary held-out demographics
qa = np.quantile(AGE[TRAIN], [1.0 / 3.0, 2.0 / 3.0])
tert = (AGE > qa[0]).astype(int) + (AGE > qa[1]).astype(int)
pcell = (STRAT * 1000 + DEVC * 100 + np.nan_to_num(FEM, nan=9).astype(int) * 10 + tert)[HELD]
s2cells, s2cnt = np.unique(pcell[s2pos], return_counts=True)
kept = set(s2cells[s2cnt >= 20].tolist())
pc2 = np.array([c if c in kept else -1 for c in pcell])
cells_all = sorted(set(pc2.tolist()))
gJH_all = G["JH"][0]


def s2w_est(Wrow_or_none):
    num, den = 0.0, 0.0
    for c in cells_all:
        prim_c = np.where(pc2 == c)[0]
        s2_c = s2pos[pc2[s2pos] == c]
        if len(s2_c) == 0:
            continue
        if Wrow_or_none is None:
            sh = len(prim_c) / NH
            mc = gJH_all[s2_c].mean()
        else:
            sh = Wrow_or_none[:, prim_c].sum(1) / Wrow_or_none.sum(1)
            ws = Wrow_or_none[:, s2_c]
            with np.errstate(invalid="ignore", divide="ignore"):
                mc = np.where(ws.sum(1) > 0, (ws @ gJH_all[s2_c]) / ws.sum(1), 0.0)
                sh = np.where(ws.sum(1) > 0, sh, 0.0)
        num = num + sh * mc
        den = den + sh
    with np.errstate(invalid="ignore", divide="ignore"):
        return num / den


if len(s2pos) > 0:
    put("s2w_gain_JH", s2w_est(None))
    lo_, hi_ = pct(s2w_est(W_H))
else:
    put("s2w_gain_JH", np.nan)
    lo_ = hi_ = np.nan
put("s2w_gain_JH_ci_low", lo_)
put("s2w_gain_JH_ci_high", hi_)

# S1 profile-grouped split, all models used in S1 numbers refitted
log("S1 profile-grouped split: refit P, H, F and J")
hp_s1 = h_fit(S1_TRAIN, Y, "s1")
fa_s1 = f_fit(S1_TRAIN, CLS)
DS_s1 = make_ds("s1", Y, S1_FIT, S1_VAL, hp_s1)
gJ1 = {d: train(DS_s1, "J", d, 0, var_w=JVAR) for d in D_GRID}
dJ1 = select_d({d: gJ1[d]["score"] for d in D_GRID})
J1_runs = [gJ1[dJ1]] + [train(DS_s1, "J", dJ1, s, var_w=JVAR) for s in range(1, 5)]
put("check_sel_d_J_s1", dJ1)
y1 = Y[S1_HELD]
sc1 = score_HPF(hp_s1, S1_HELD, Y, CS[S1_HELD], "hscore_s1_held")
s1H = sc1["H"]
s1P = sc1["P"]
p1J = net_preds(J1_runs, DS_s1, S1_HELD)
s1J = np.mean(seed_scores(p1J, y1), axis=0)
cp1 = f_classprob(fa_s1, S1_HELD, CLS)
s1F = score_hurdle(cp1, sc1["it"], CLS[S1_HELD])
s1JF = np.mean(hurdle_scores(p1J, cp1, y1, CS[S1_HELD], CLS[S1_HELD]), axis=0)
put("s1_gain_JH", per_id(s1J - s1H).mean())
put("check_s1_gain_JFF", per_id(s1JF - s1F).mean())
U1 = np.union1d(HELD, S1_HELD)
W_U1 = count_matrix(len(U1))
posP1 = np.searchsorted(U1, HELD)
posS1 = np.searchsorted(U1, S1_HELD)
for lab, gp, gs in (("JH", G["JH"][0], per_id(s1J - s1H)), ("JFF", G["JFF"][0], per_id(s1JF - s1F))):
    bdiff = bmean(W_U1, gp, posP1) - bmean(W_U1, gs, posS1)
    lo_, hi_ = pct(bdiff)
    put("diff_prim_s1_%s" % lab, gp.mean() - gs.mean())
    put("diff_prim_s1_%s_ci_low" % lab, lo_)
    put("diff_prim_s1_%s_ci_high" % lab, hi_)
    DIFF[("s1", lab)] = (lo_, hi_)
gPs1, gPp = per_id(s1P), per_id(sP)
put("s1_P_shift", gPs1.mean() - gPp.mean())
lo_, hi_ = pct(bmean(W_U1, gPs1, posS1) - bmean(W_U1, gPp, posP1))
put("s1_P_shift_ci_low", lo_)
put("s1_P_shift_ci_high", hi_)
del W_U1

for lab in ("JH", "JFF"):
    a1, a2 = DIFF[("s1", lab)]
    b1_, b2_ = DIFF[("s2", lab)]
    if (a1 > 0) or (b1_ > 0):
        lr = -1
    elif (a1 > -DELTA and a2 < DELTA and b1_ > -DELTA and b2_ < DELTA):
        lr = 1
    else:
        lr = 0
    put("leak_reading_%s" % lab, lr)

# ----------------------------------------------------------------------------------------------
# 10. Figure and 11. results
# ----------------------------------------------------------------------------------------------
factoryplot.figure("hist_gain_JH", "hist", gJH, labels=("Per-id mean gain J over H (nats per rating)",
                                                        "Number of ids"),
                   n_inferential="n_ids_heldout", title="B36 exploratory: per-id J over H, primary held-out ids")

PLAN_KEYS = """n_ids_explore n_ids_excluded n_ids_train n_ids_fit n_ids_val n_ids_heldout anchor_HP_gain
anchor_HP_gain_ci_low anchor_HP_gain_ci_high anchor_secondary_ok null_gain_JpermQ null_gain_JpermQ_ci_low
null_gain_JJperm null_gain_JJperm_ci_low null_gain_JpermP ref_gain_QP ref_gain_QplugP s0_gain_JP_ci_low
s0_gain_JP_ci_high s0_gain_JH s1syn_gain_JH h1_gain_JP h1_gain_JP_ci_low h1_gain_JP_ci_high h1_p_adj
h2_gain_JH h2_gain_JH_ci_low h2_gain_JH_ci_high h2_p_adj h2_band_crit h2_reading h2_near_boundary
falsification_stat h3_gain_JC h3_gain_JC_ci_low h3_gain_JC_ci_high h3_p_adj h3_reading h4_gain_CH
h4_gain_CH_ci_low h4_gain_CH_ci_high h4_p_adj h4_reading h5_gain_JFF h5_gain_JFF_ci_low h5_gain_JFF_ci_high
h5_p_adj h5_reading h9_gain_CFF h9_gain_CFF_ci_low h9_gain_CFF_ci_high h9_p_adj h9_reading desc_gain_JF
fmt_gain_FH fmt_gain_FH_ci_low fmt_gain_FH_ci_high h6_slope_JH h6_slope_JH_ci_low h6_slope_JH_ci_high h6_p_adj
h7_gain_JR h7_gain_JR_ci_low h7_gain_JR_ci_high h7_p_adj cal_J_cov90 cal_J_cov90_ci_low cal_J_cov90_ci_high
cal_J_cov50 cal_J_cov50_ci_low cal_J_cov50_ci_high cal_J_pit_maxdev cal_J_pit_maxdev_ub cal_J_pit_maxdev_lb
cal_J_reading cal_J_cov90_sd_ratio cal_H_cov90 cal_H_cov50 cal_H_pit_maxdev_ub cal_JF_cov90
cal_JF_pit_maxdev_ub spread_JH_p10 spread_JH_p50 spread_JH_p90 share_J_above_H share_JF_above_F endmass_obs
csmass_obs endmass_J endmass_H endmass_F gain_JH_endbins gain_JH_endbins_ci_low gain_JH_endbins_ci_high
n_ids_endbins gain_JH_interior gain_JH_interior_ci_low gain_JH_interior_ci_high n_ids_interior gain_JH_dv12
gain_JH_dv12_ci_low gain_JH_dv12_ci_high gain_JH_dv345 gain_JH_dv345_ci_low gain_JH_dv345_ci_high n_ids_dv12
n_ids_dv345 het_dv_JH_z het_dv_JH_p_adj gain_JFF_dv12 gain_JFF_dv12_ci_low gain_JFF_dv12_ci_high gain_JFF_dv345
gain_JFF_dv345_ci_low gain_JFF_dv345_ci_high het_dv_JFF_z het_dv_JFF_p_adj gain_JH_rint gain_JH_rint_ci_low
gain_JH_rint_ci_high gain_JH_rnonint gain_JH_rnonint_ci_low gain_JH_rnonint_ci_high n_ids_rint n_ids_rnonint
het_rater_JH_z het_rater_JH_p_adj s1_gain_JH n_ids_s1_heldout diff_prim_s1_JH diff_prim_s1_JH_ci_low
diff_prim_s1_JH_ci_high s1_P_shift s2_gain_JH n_ids_s2 diff_prim_s2_JH diff_prim_s2_JH_ci_low
diff_prim_s2_JH_ci_high diff_prim_s1_JFF diff_prim_s1_JFF_ci_low diff_prim_s1_JFF_ci_high diff_prim_s2_JFF
diff_prim_s2_JFF_ci_low diff_prim_s2_JFF_ci_high s2w_gain_JH gap_fit_held_J gap_fit_held_H gap_diff_JH
leak_reading_JH leak_reading_JFF fresh_gain_JH_k7 stale_gain_JH stale_change_JH stale_change_JH_ci_low
stale_change_JH_ci_high stale_loss_J stale_loss_H state_word_allowed sec_gain_JsslC sec_gain_JsslH
sec_gain_JensH sec_gain_JH_b33rule sec_gain_JC_b33rule gain_JH_k0 gain_JP_k0 seed_sd_JH seed_sd_JFF
collapse_J_sd collapse_J_effrank collapse_fired sel_d_J sel_d_C p9_J_r2_intercept_k5 p9_J_r2_intercept_k11
p9_J_r2_noise_k11 p9_R_r2_intercept_k11 p9_R_r2_noise_k11""".split()
for lev in ("d1", "d2"):
    PLAN_KEYS += ["s2syn_amp_" + lev, "s2syn_oracle_gap_" + lev, "s2syn_oracle_gap_OFF_" + lev]
    for pair in ("JH", "JFF"):
        PLAN_KEYS += ["s2syn_gain_%s_%s" % (pair, lev), "s2syn_gain_%s_%s_ci_low" % (pair, lev),
                      "s2syn_gain_%s_%s_ci_high" % (pair, lev), "s2syn_reading_%s_%s" % (pair, lev),
                      "s2syn_recovered_share_%s_%s" % (pair, lev), "s2syn_recovered_%s_%s" % (pair, lev)]
    for pair in ("CH", "CFF"):
        PLAN_KEYS += ["s2syn_gain_%s_%s" % (pair, lev), "s2syn_reading_%s_%s" % (pair, lev),
                      "s2syn_recovered_%s_%s" % (pair, lev)]
missing = [k for k in PLAN_KEYS if k not in RES]
if missing:
    raise RuntimeError("script bug: plan key numbers not computed: %s" % missing)
if RES["h2_gain_JH"] is None:
    raise RuntimeError("primary number h2_gain_JH is not estimable")
n_extra = len(RES) - len(PLAN_KEYS)
put("check_n_plan_keys", len(PLAN_KEYS))
put("check_n_results_total", len(RES) + 1)
zero_p = sorted(k for k, v in RES.items() if (k.endswith("_p_adj") or k.endswith("_p_raw")) and v == 0.0)
notes = {
    "explore_sha256": "5a855ade5910e6ce03aeaf34e71191434ee056b009cab7a0096b16fb54e41967",
    "masked_table_sha256": mhash,
    "masked_table": "exploration ids, included first plays, data column 10 (rating) removed; float64 bytes of "
                    "[id, 30 x 6 trial columns]",
    "profile_key": "canonical formatting (lab head, definition clarification): each cell parsed on its own from its "
                   "stored text with jparse (JSON, then float, then string), repr of the parsed value, missing = 'NA', "
                   "no column-level dtype coercion",
    "em_convergence": "check_em_conv = %g after %d iterations, last change %.3g; B22's run also stopped at the "
                      "5000-iteration cap (b22-report.md:489, per the lab head)" % (
                          hp_prim["em_conv"], int(hp_prim["em_iter"]), hp_prim["em_dlast"]),
    "rank_deficient_ids": "check_n_ids_rankdef = %d training ids have a rank-deficient per-id design at gamma_star "
                          "and are skipped in the method-of-moments Sigma_R step only (B22 mom); they stay in the "
                          "EM fit and in every score" % int(hp_prim["n_rankdef"]),
    "number_counts": "%d names passed to factoryplot.results; %d are plan key numbers (PLAN_KEYS, the plan's "
                     "number list); the rest are check, sensitivity, robustness and descriptive numbers. The "
                     "re-derivation compares plan key numbers only, and only those a re-deriver can compute"
                     % (len(RES), len(PLAN_KEYS)),
    "s2syn_levels_reached": "held-out oracle over H gap d1 = %.6f nats (%.3f delta), d2 = %.6f nats (%.3f delta); "
                            "calibration targets were 1 and 2 delta on 2000 calibration ids" % (
                                RES["s2syn_oracle_gap_d1"], RES["s2syn_oracle_gap_d1"] / DELTA,
                                RES["s2syn_oracle_gap_d2"], RES["s2syn_oracle_gap_d2"] / DELTA),
    "p_values_zero": {"names": zero_p,
                      "reading": "< 1e-300 (a t-test p value below double precision underflows to 0)"},
    "explore_confirm_duplicate_tally": "not computed: confirmation side not readable by agents, no runner tally "
                                       "provided (plan 11 assigns it to the runner)",
    "seed_sensitivity": "sens_seed_* and sens_seedincl_* are sensitivity numbers; diff_prim_s1_* is confounded by "
                        "the refit seed and by the chosen d (check_sel_d_J_s1 against sel_d_J)",
}
with open(os.path.join(OUT, "result_notes.json"), "w") as f:
    json.dump(notes, f, indent=1)
print("results: %d numbers (%d plan key numbers, %d other)" % (len(RES), len(PLAN_KEYS), n_extra + 2))
factoryplot.results(RES)
log("done")
