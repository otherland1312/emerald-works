#!/usr/bin/env python3
"""Blind re-derivation, task 1027, project labC-c39 (stage 5).

Written from analysis/plan.md, the records facts file and nothing else.
No analyst file was read. Every number starts from the raw tables under
/data/autumnbench-experiments. Routes differ from the obvious library calls
where the quantity is the same (closed-form t intervals, own exact signed-rank
distribution by dynamic programming, own Walsh-average CI, own Friedman and
repeated-measures F, own BH, manual design matrix for the mixed model).
"""
import os
import re
import io
import sys
import csv
import math
import time
import hashlib
import zipfile
import tarfile
import itertools
import traceback
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from scipy import stats

import factoryplot

T0 = time.time()
try:
    SANDBOX_S = float(os.environ.get("FACTORY_SANDBOX_S", "0") or 0)
except ValueError:
    SANDBOX_S = 0.0

ROOT = "/data/autumnbench-experiments"
SEED = 20261112
NAN = float("nan")
B_PERM = 20000
B_FLIP = 20000
VENDORS = ["anthropic", "google", "openai"]
PAIRS = {"ao": ("anthropic", "openai"), "ag": ("anthropic", "google"), "go": ("google", "openai")}
TYPES = ["mfp", "planning", "cd"]
PAPER_ENVS = {"S2KT7", "27VWC", "KFQYT", "B8AKZ", "4CKC2", "4T8TR", "QDHS3", "NTQ4Y"}
VR = "new_system_prompt_refined"
VA_PREFERRED = "new_system_prompt"
COLS = ["_file", "_record", "model", "run", "seg_a", "seg_b", "stem", "variant",
        "vendor", "problem", "content", "role"]
KEY = ["variant", "vendor", "model", "problem"]

ALL_NAMES = """act_per_asst_anthropic_va act_per_asst_openai_va act_ratio_ao_va act_total_log_ratio_ao_va
artefact_flag asst_total_log_ratio_ao_va cost_median_anthropic cost_median_google cost_median_openai
falsification_stat gap_ag_cd gap_ag_mfp gap_ag_planning gap_ag_reward gap_ag_reward_ci_high gap_ag_reward_ci_low
gap_ao_cd gap_ao_mfp gap_ao_planning gap_ao_reward gap_ao_reward_ci_high gap_ao_reward_ci_low gap_go_cd gap_go_mfp
gap_go_planning gap_go_reward gap_go_reward_ci_high gap_go_reward_ci_low gate_t_pass h1_ag_cd_ci_high h1_ag_cd_ci_low
h1_ag_cd_log_ratio h1_ag_cd_p_adj h1_ag_ci_high h1_ag_ci_low h1_ag_het_type_p h1_ag_het_variant_p h1_ag_mfp_ci_high
h1_ag_mfp_ci_low h1_ag_mfp_log_ratio h1_ag_mfp_p_adj h1_ag_p_adj h1_ag_planning_ci_high h1_ag_planning_ci_low
h1_ag_planning_log_ratio h1_ag_planning_p_adj h1_ag_va_ci_high h1_ag_va_ci_low h1_ag_va_log_ratio h1_ag_va_p_adj
h1_ag_vr_ci_high h1_ag_vr_ci_low h1_ag_vr_log_ratio h1_ag_vr_p_adj h1_ao_cd_ci_high h1_ao_cd_ci_low h1_ao_cd_log_ratio
h1_ao_cd_p_adj h1_ao_dp_median h1_ao_dp_q25 h1_ao_dp_q75 h1_ao_het_type_p h1_ao_het_variant_p h1_ao_mfp_ci_high
h1_ao_mfp_ci_low h1_ao_mfp_log_ratio h1_ao_mfp_p_adj h1_ao_planning_ci_high h1_ao_planning_ci_low
h1_ao_planning_log_ratio h1_ao_planning_p_adj h1_ao_share_pos h1_ao_va_ci_high h1_ao_va_ci_low h1_ao_va_log_ratio
h1_ao_va_p_adj h1_ao_vr_ci_high h1_ao_vr_ci_low h1_ao_vr_log_ratio h1_ao_vr_p_adj h1_ci90_high h1_ci90_low h1_ci_high
h1_ci_low h1_friedman_p h1_go_cd_ci_high h1_go_cd_ci_low h1_go_cd_log_ratio h1_go_cd_p_adj h1_go_ci_high h1_go_ci_low
h1_go_het_type_p h1_go_het_variant_p h1_go_mfp_ci_high h1_go_mfp_ci_low h1_go_mfp_log_ratio h1_go_mfp_p_adj
h1_go_p_adj h1_go_planning_ci_high h1_go_planning_ci_low h1_go_planning_log_ratio h1_go_planning_p_adj
h1_go_va_ci_high h1_go_va_ci_low h1_go_va_log_ratio h1_go_va_p_adj h1_go_vr_ci_high h1_go_vr_ci_low
h1_go_vr_log_ratio h1_go_vr_p_adj h1_het_p_adj_max h1_log_ratio_ag h1_log_ratio_ao h1_log_ratio_ao_problem_mean
h1_log_ratio_go h1_method h1_null_p_signflip h1_omnibus_perm_p h1_p h1_p_adj h1_ratio_ao h2_cd_ci_high h2_cd_ci_low
h2_cd_p_adj h2_ci_high h2_ci_low h2_log_ratio_ws h2_log_ratio_ws_cd h2_log_ratio_ws_mfp h2_log_ratio_ws_planning
h2_mfp_ci_high h2_mfp_ci_low h2_mfp_p_adj h2_p_adj h2_planning_ci_high h2_planning_ci_low h2_planning_p_adj
h3_ag_var_diff h3_ag_var_diff_ci90_high h3_ag_var_diff_ci90_low h3_ao_var_diff h3_ao_var_diff_ci90_high
h3_ao_var_diff_ci90_low h3_go_var_diff h3_go_var_diff_ci90_high h3_go_var_diff_ci90_low h4_ci90_high h4_ci90_low
h4_log_act_per_asst_ao h4_n_clusters loto_reward_anthropic_cd loto_reward_anthropic_mfp loto_reward_anthropic_planning
loto_reward_google_cd loto_reward_google_mfp loto_reward_google_planning loto_reward_openai_cd loto_reward_openai_mfp
loto_reward_openai_planning mfp_hash_ok n_cap_pileup n_censored_anthropic_va n_censored_openai_va n_env
n_gate_t_unassignable_lines n_h1_clusters n_h1_pairs n_h2_stable_types n_is_finished_parts_per_episode_max
n_join_unmatched_problems n_join_unmatched_results n_nonturn_anthropic_va n_nonturn_anthropic_vr n_nonturn_google_va
n_nonturn_google_vr n_nonturn_openai_va n_nonturn_openai_vr n_nonturn_rows n_results_files n_results_rows
n_reward_types n_traj n_traj_empty n_traj_near_zero n_truncated_cells n_units noise_floor_hw_pooled
noise_floor_hw_type noise_floor_hw_variant rep_n_pairs rep_rms_log rep_rms_log_anthropic rep_rms_log_ci_high
rep_rms_log_ci_low rep_rms_log_google rep_rms_log_openai results_one_to_many results_rows_per_env_run_max
rob_actions_json_log_ratio_ao rob_chars_log_ratio_ao rob_http_log_ratio_ao rob_log1p_ao rob_mixedlm_ao
rob_mixedlm_ao_ci_high rob_mixedlm_ao_ci_low rob_no_censored_ao rob_no_trunc_ag rob_no_trunc_go
rob_nonmfp_ao_var_diff rob_nonturn_ag rob_nonturn_ao rob_nonturn_go rob_problem_cluster_ao_ci_high
rob_problem_cluster_ao_ci_low s_median_anthropic_va s_median_anthropic_vr s_median_google_va s_median_google_vr
s_median_openai_va s_median_openai_vr s_nearzero_share_anthropic_va s_nearzero_share_anthropic_vr
s_nearzero_share_google_va s_nearzero_share_google_vr s_nearzero_share_openai_va s_nearzero_share_openai_vr
t_ci_high t_ci_low t_log_ratio_ao_tokens""".split()

# Dry write: every name exists from the start as not estimable.
R = {n: NAN for n in ALL_NAMES}


def put(name, val):
    if name not in R:
        raise KeyError(f"unknown result name {name}")
    try:
        v = float(val)
    except (TypeError, ValueError):
        v = NAN
    if not math.isfinite(v):
        v = NAN
    R[name] = v


def log(msg):
    print(f"[{time.time() - T0:7.1f}s] {msg}", flush=True)


def die(msg):
    print("INTEGRITY FAILURE: " + msg, file=sys.stderr, flush=True)
    raise SystemExit(2)


# ----------------------------------------------------------------------------
# Statistics helpers (own routes)
# ----------------------------------------------------------------------------

def signrank_pmf(n):
    """Exact null pmf of the signed-rank statistic T+ for ranks 1..n (DP)."""
    c = np.zeros(n * (n + 1) // 2 + 1)
    c[0] = 1.0
    for r in range(1, n + 1):
        nc = c.copy()
        nc[r:] += c[:-r]
        c = nc
    return c / c.sum()


def walsh(x):
    x = np.asarray(x, float)
    n = len(x)
    i, j = np.triu_indices(n)
    return np.sort((x[i] + x[j]) / 2.0)


def wilcoxon_exact_p(x):
    """Two-sided exact signed-rank p, zero_method='wilcox' (zeros dropped)."""
    x = np.asarray(x, float)
    x = x[x != 0]
    n = len(x)
    if n == 0:
        return NAN
    ranks = stats.rankdata(np.abs(x))
    tplus = float(ranks[x > 0].sum())
    pmf = signrank_pmf(n)
    k = np.arange(len(pmf))
    ple = pmf[k <= math.floor(tplus + 1e-9)].sum()
    pge = pmf[k >= math.ceil(tplus - 1e-9)].sum()
    return float(min(1.0, 2.0 * min(ple, pge)))


def walsh_ci(x, alpha):
    """Exact distribution-free CI [W(c), W(N-c+1)], c largest with P(T<=c-1)<=alpha/2."""
    x = np.asarray(x, float)
    n = len(x)
    W = walsh(x)
    N = len(W)
    cdf = np.cumsum(signrank_pmf(n))
    c = 0
    for cc in range(1, N + 1):
        if cdf[cc - 1] <= alpha / 2.0 + 1e-12:
            c = cc
        else:
            break
    if c < 1:
        return NAN, NAN
    return float(W[c - 1]), float(W[N - c])


def infer(x, fallback=True):
    """Plan section 4: t on the values unless Shapiro p<0.05 or a >3 SD outlier,
    then exact Wilcoxon + Hodges-Lehmann + exact Walsh CI. Closed-form t."""
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    n = len(x)
    out = {"n": n, "est": NAN, "lo95": NAN, "hi95": NAN, "lo90": NAN, "hi90": NAN,
           "p": NAN, "method": NAN}
    if n == 0:
        return out
    m = float(x.mean())
    if n < 2:
        out["est"] = m
        out["method"] = 0
        return out
    sd = float(x.std(ddof=1))
    fb = False
    if fallback and n >= 3 and sd > 0:
        if stats.shapiro(x).pvalue < 0.05:
            fb = True
        if np.any(np.abs(x - m) > 3.0 * sd):
            fb = True
    if not fb:
        out["method"] = 0
        out["est"] = m
        if sd > 0:
            se = sd / math.sqrt(n)
            for a, lo, hi in ((0.05, "lo95", "hi95"), (0.10, "lo90", "hi90")):
                q = stats.t.ppf(1 - a / 2.0, n - 1)
                out[lo] = m - q * se
                out[hi] = m + q * se
            out["p"] = float(2.0 * stats.t.sf(abs(m / se), n - 1))
    else:
        out["method"] = 1
        out["est"] = float(np.median(walsh(x)))
        out["lo95"], out["hi95"] = walsh_ci(x, 0.05)
        out["lo90"], out["hi90"] = walsh_ci(x, 0.10)
        out["p"] = wilcoxon_exact_p(x)
    return out


def plain_t(x):
    """Plain t (no fallback), used for score gaps and R5."""
    return infer(x, fallback=False)


def bh(ps):
    ps = np.asarray(ps, float)
    out = np.full(len(ps), NAN)
    idx = np.where(np.isfinite(ps))[0]
    m = len(idx)
    if m == 0:
        return out
    order = idx[np.argsort(ps[idx], kind="mergesort")]
    adj = ps[order] * m / np.arange(1, m + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out[order] = np.minimum(adj, 1.0)
    return out


def friedman_p(M):
    """Own Friedman chi-square with tie correction (same formula as scipy)."""
    M = np.asarray(M, float)
    n, k = M.shape
    if n < 2:
        return NAN
    Rk = np.apply_along_axis(stats.rankdata, 1, M)
    Rj = Rk.sum(axis=0)
    chi = 12.0 / (n * k * (k + 1)) * np.sum(Rj ** 2) - 3.0 * n * (k + 1)
    ties = 0.0
    for row in M:
        _, cnt = np.unique(row, return_counts=True)
        ties += np.sum(cnt ** 3 - cnt)
    c = 1.0 - ties / (n * k * (k * k - 1))
    if c <= 0:
        return NAN
    return float(stats.chi2.sf(chi / c, k - 1))


# ----------------------------------------------------------------------------
# Load records.tsv
# ----------------------------------------------------------------------------

def find_records():
    hits = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            if f == "records.tsv" or f.startswith("records.tsv."):
                hits.append(os.path.join(d, f))
    if not hits:
        die(f"no records.tsv under {ROOT}")
    exact = [h for h in hits if os.path.basename(h) == "records.tsv"]
    return sorted(exact or hits, key=len)[0]


def load_records(path):
    first = None
    for q in (csv.QUOTE_MINIMAL, csv.QUOTE_NONE):
        try:
            d = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False,
                            na_values=[], quoting=q, encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            log(f"read with quoting={q} failed: {e}")
            continue
        if len(d) == 21546:
            return d
        if first is None:
            first = d
        log(f"read with quoting={q} gave {len(d)} rows, facts say 21546")
    if first is None:
        die("records.tsv could not be parsed")
    return first


REC_PATH = find_records()
log(f"records file: {REC_PATH}")
df = load_records(REC_PATH)
missing_cols = [c for c in COLS if c not in df.columns]
if missing_cols:
    die(f"planned columns missing in records.tsv: {missing_cols}; found {list(df.columns)}")
df["content"] = df["content"].fillna("")
log(f"rows {len(df)}")

ALL_VARIANTS = sorted(df["variant"].unique())
if VR not in ALL_VARIANTS:
    die(f"variant {VR} not found; variants {ALL_VARIANTS}")
masked = [v for v in ALL_VARIANTS if v != VR and re.fullmatch(r"[A-Za-z0-9]+_[A-Za-z0-9]+_[A-Za-z0-9]+", v)]
log(f"variants {ALL_VARIANTS}; three-part (masked pattern) candidates {masked}")
if VA_PREFERRED not in masked:
    die(f"masked va folder {VA_PREFERRED} not found among {masked}")
VA = VA_PREFERRED
VARS = [VA, VR]
log(f"va = {VA}; vr = {VR}; not analysed: {[v for v in ALL_VARIANTS if v not in VARS]}")


def ctype_of(run):
    r = str(run).lower()
    hits = set()
    if "mfp" in r or "masked" in r:
        hits.add("mfp")
    if "plan" in r:
        hits.add("planning")
    if "cd" in r or "change" in r:
        hits.add("cd")
    return hits.pop() if len(hits) == 1 else None


RUN_TYPE = {r: ctype_of(r) for r in df["run"].unique()}
bad_runs = [r for r, t in RUN_TYPE.items() if t is None]
if bad_runs:
    log(f"runs matching no or several type rules (dropped, reported): {bad_runs}")
df["ctype"] = df["run"].map(RUN_TYPE)
df = df[df["ctype"].notna()].copy()
ALL_RUNS = set(df["run"].unique())


def find_env_col():
    q = []
    for c in ("seg_a", "seg_b"):
        g = df.groupby(c)["ctype"].agg(lambda s: set(s))
        if len(g) == 8 and all(set(TYPES) <= x for x in g):
            q.append(c)
    if len(q) == 1:
        return q[0]
    if len(q) == 2:
        m = [c for c in q if set(df[c].unique()) == PAPER_ENVS]
        return m[0] if len(m) == 1 else None
    return None


ENV = find_env_col()
log(f"environment column: {ENV}")
put("n_env", 8 if ENV is not None else 0)
if ENV is not None:
    put("n_env", df[ENV].nunique())

# Problem -> environment, type, run (each must be unique)
PROBLEMS = sorted(df["problem"].unique())
env_of, type_of, run_of = {}, {}, {}
for p, g in df.groupby("problem"):
    ts = g["ctype"].unique()
    rs = g["run"].unique()
    if len(ts) != 1 or len(rs) != 1:
        die(f"problem {p} maps to several types/runs {ts} {rs}")
    type_of[p] = ts[0]
    run_of[p] = rs[0]
    if ENV is not None:
        es = g[ENV].unique()
        if len(es) != 1:
            die(f"problem {p} maps to several environments {es}")
        env_of[p] = es[0]
    else:
        env_of[p] = p
ENVS = sorted(set(env_of.values()))
probs_of_type = {t: [p for p in PROBLEMS if type_of[p] == t] for t in TYPES}
log(f"problems {len(PROBLEMS)}; per type {[len(probs_of_type[t]) for t in TYPES]}")

vm = df.groupby("vendor")["model"].unique()
for m in VENDORS:
    if m not in vm.index:
        die(f"vendor {m} not in records")
    if len(vm[m]) != 1:
        die(f"vendor {m} has several models {list(vm[m])}; plan forms pairs per model, not handled here")
MODEL = {m: vm[m][0] for m in VENDORS}
log(f"models {MODEL}")

# ----------------------------------------------------------------------------
# Step rows, non-turn rule, per-trajectory S
# ----------------------------------------------------------------------------
PATS = [r"rate.?limit", r"too many requests", r"\b429\b", r"internal server error",
        r"service unavailable", r"\boverloaded", r"api.?error", r"error code",
        r"invalid_request_error", r"resource_exhausted", r"quota exceeded",
        r"request timed out", r"timeout error", r"connection error", r"retrying",
        r"retry attempt", r"traceback \(most recent call last\)"]
NT_RX = [re.compile(p, re.IGNORECASE) for p in PATS]


def is_nonturn(c):
    if c is None or str(c).strip() == "":
        return True
    c = str(c)
    if len(c) > 1000:
        return False
    return any(rx.search(c) for rx in NT_RX)


if "assistant" not in set(df["stem"]):
    die("no stem named 'assistant'; plan fallback rule not implemented in this re-derivation")
A = df[df["stem"] == "assistant"].copy()
A["is_step"] = (A["role"] == "assistant")
A["nt"] = A["is_step"] & A["content"].map(is_nonturn)
A["ch"] = np.where(A["is_step"], A["content"].str.len(), 0)
pf = A.groupby(KEY + ["_file"]).agg(S=("is_step", "sum"), NT=("nt", "sum"), C=("ch", "sum")).reset_index()
pt = pf.groupby(KEY)[["S", "NT", "C"]].mean()
nfiles = pf.groupby(KEY).size()
log(f"trajectories with >1 assistant file: {int((nfiles > 1).sum())}")
S_d = pt["S"].to_dict()
NT_d = pt["NT"].to_dict()
C_d = pt["C"].to_dict()

S, ST, CH = {}, {}, {}
for v in VARS:
    for m in VENDORS:
        for p in PROBLEMS:
            k = (v, m, MODEL[m], p)
            s = float(S_d.get(k, 0.0))
            S[(m, v, p)] = s
            ST[(m, v, p)] = s - float(NT_d.get(k, 0.0))
            CH[(m, v, p)] = float(C_d.get(k, 0.0))
GRID = list(S.keys())


def lnS(m, v, p):
    s = S[(m, v, p)]
    return math.log(s) if s > 0 else NAN


n_traj = sum(1 for k in GRID if S[k] > 0)
put("n_traj", n_traj)
put("n_traj_empty", len(GRID) - n_traj)
put("n_traj_near_zero", sum(1 for k in GRID if 0 < S[k] <= 2))
put("n_units", len({k[2] for k in GRID if S[k] > 0}))

steprows = A[A["is_step"] & A["variant"].isin(VARS)]
put("n_nonturn_rows", int(steprows["nt"].sum()))
for m in VENDORS:
    for v, tag in ((VA, "va"), (VR, "vr")):
        sel = steprows[(steprows["vendor"] == m) & (steprows["variant"] == v)]
        put(f"n_nonturn_{m}_{tag}", int(sel["nt"].sum()))
        vals = np.array([S[(m, v, p)] for p in PROBLEMS])
        ne = vals[vals > 0]
        put(f"s_median_{m}_{tag}", float(np.median(ne)) if len(ne) else NAN)
        put(f"s_nearzero_share_{m}_{tag}", float(np.mean(vals <= 2)))

# ----------------------------------------------------------------------------
# Pair machinery
# ----------------------------------------------------------------------------

def dmap_pair(val, X, Y, probs=None, variants=None):
    probs = PROBLEMS if probs is None else probs
    variants = VARS if variants is None else variants
    out = {}
    for p in probs:
        lr = [val(X, v, p) - val(Y, v, p) for v in variants]
        lr = [x for x in lr if np.isfinite(x)]
        if lr:
            out[p] = float(np.mean(lr))
    return out


def units_of(dm):
    if ENV is None:
        return np.array([dm[p] for p in sorted(dm)], float)
    g = defaultdict(list)
    for p, x in dm.items():
        g[env_of[p]].append(x)
    return np.array([np.mean(g[e]) for e in sorted(g)], float)


def emap_pair(val, X, Y, probs=None):
    probs = PROBLEMS if probs is None else probs
    out = {}
    for p in probs:
        a = val(X, VA, p) - val(Y, VA, p)
        b = val(X, VR, p) - val(Y, VR, p)
        if np.isfinite(a) and np.isfinite(b):
            out[p] = float(a - b)
    return out


# ----------------------------------------------------------------------------
# Null model first
# ----------------------------------------------------------------------------
X0, Y0 = PAIRS["ao"]
dm_ao = dmap_pair(lnS, X0, Y0)
u_ao = units_of(dm_ao)
obs = abs(u_ao.mean()) if len(u_ao) else NAN
if len(u_ao):
    if ENV is not None:
        n = len(u_ao)
        signs = np.array(list(itertools.product([1.0, -1.0], repeat=n)))
        means = signs @ u_ao / n
        put("h1_null_p_signflip", float(np.mean(np.abs(means) >= obs - 1e-12)))
    else:
        rng = np.random.default_rng(SEED)
        signs = rng.choice([-1.0, 1.0], size=(B_FLIP, len(u_ao)))
        means = signs @ u_ao / len(u_ao)
        cnt = int(np.sum(np.abs(means) >= obs - 1e-12))
        put("h1_null_p_signflip", (1 + cnt) / (1 + B_FLIP))

# Omnibus label permutation
if SANDBOX_S and time.time() - T0 > 0.8 * SANDBOX_S:
    die("sandbox time nearly used before the permutation null")
cells = [(p, v) for p in PROBLEMS for v in VARS]
L = np.array([[lnS(m, v, p) for m in VENDORS] for (p, v) in cells], float)


def omni_stat(Larr):
    with np.errstate(all="ignore"):
        cnt = np.sum(np.isfinite(Larr), axis=-2)
        sm = np.nansum(Larr, axis=-2)
        vm_ = sm / cnt
    return np.var(vm_, axis=-1)


s_obs = float(omni_stat(L))
perms = np.array(list(itertools.permutations(range(3))))
rng = np.random.default_rng(SEED)
idx = rng.integers(0, 6, size=(B_PERM, len(cells)))
Lp = L[np.arange(len(cells))[None, :, None], perms[idx]]
s_perm = omni_stat(Lp)
put("h1_omnibus_perm_p", (1 + int(np.sum(s_perm >= s_obs - 1e-12))) / (1 + B_PERM))
del Lp
log("null model done")

# Friedman omnibus
blocks = []
for p in PROBLEMS:
    row = []
    for m in VENDORS:
        vals = [lnS(m, v, p) for v in VARS]
        vals = [x for x in vals if np.isfinite(x)]
        row.append(np.mean(vals) if vals else NAN)
    if all(np.isfinite(row)):
        blocks.append(row)
put("h1_friedman_p", friedman_p(np.array(blocks)) if len(blocks) >= 2 else NAN)

# ----------------------------------------------------------------------------
# H1 pooled (F1), per type (F2), per variant (F3), heterogeneity (F4), H3
# ----------------------------------------------------------------------------
pooled = {}
for pr, (X, Y) in PAIRS.items():
    dm = dmap_pair(lnS, X, Y)
    pooled[pr] = infer(units_of(dm))
ao = pooled["ao"]
put("n_h1_pairs", len(dm_ao))
put("n_h1_clusters", len(u_ao))
put("h1_log_ratio_ao", ao["est"])
put("h1_ratio_ao", math.exp(ao["est"]) if np.isfinite(ao["est"]) else NAN)
put("h1_ci_low", ao["lo95"])
put("h1_ci_high", ao["hi95"])
put("h1_ci90_low", ao["lo90"])
put("h1_ci90_high", ao["hi90"])
put("h1_p", ao["p"])
put("h1_method", ao["method"])
put("falsification_stat", max(abs(ao["lo90"]), abs(ao["hi90"])))
adj = bh([pooled[k]["p"] for k in ("ao", "ag", "go")])
put("h1_p_adj", adj[0])
put("h1_ag_p_adj", adj[1])
put("h1_go_p_adj", adj[2])
for pr in ("ag", "go"):
    put(f"h1_log_ratio_{pr}", pooled[pr]["est"])
    put(f"h1_{pr}_ci_low", pooled[pr]["lo95"])
    put(f"h1_{pr}_ci_high", pooled[pr]["hi95"])

dvals = np.array([dm_ao[p] for p in sorted(dm_ao)], float)
if len(dvals):
    put("h1_log_ratio_ao_problem_mean", dvals.mean())
    put("h1_ao_dp_q25", np.percentile(dvals, 25))
    put("h1_ao_dp_median", np.percentile(dvals, 50))
    put("h1_ao_dp_q75", np.percentile(dvals, 75))
    put("h1_ao_share_pos", np.mean(dvals > 0))
    r5 = plain_t(dvals)
    put("rob_problem_cluster_ao_ci_low", r5["lo95"])
    put("rob_problem_cluster_ao_ci_high", r5["hi95"])

# F2 per type
f2_names, f2_p = [], []
for pr, (X, Y) in PAIRS.items():
    for t in TYPES:
        dm = dmap_pair(lnS, X, Y, probs=probs_of_type[t])
        r = infer(list(dm.values()))
        put(f"h1_{pr}_{t}_log_ratio", r["est"])
        put(f"h1_{pr}_{t}_ci_low", r["lo95"])
        put(f"h1_{pr}_{t}_ci_high", r["hi95"])
        f2_names.append(f"h1_{pr}_{t}_p_adj")
        f2_p.append(r["p"])
for nm, a in zip(f2_names, bh(f2_p)):
    put(nm, a)

# F3 per variant
f3_names, f3_p = [], []
for pr, (X, Y) in PAIRS.items():
    for v, tag in ((VA, "va"), (VR, "vr")):
        dm = dmap_pair(lnS, X, Y, variants=[v])
        r = infer(units_of(dm))
        put(f"h1_{pr}_{tag}_log_ratio", r["est"])
        put(f"h1_{pr}_{tag}_ci_low", r["lo95"])
        put(f"h1_{pr}_{tag}_ci_high", r["hi95"])
        f3_names.append(f"h1_{pr}_{tag}_p_adj")
        f3_p.append(r["p"])
for nm, a in zip(f3_names, bh(f3_p)):
    put(nm, a)


def het_type_p(dm):
    if ENV is None:
        groups = [[dm[p] for p in probs_of_type[t] if p in dm] for t in TYPES]
        if any(len(g) < 2 for g in groups):
            return NAN
        resid = np.concatenate([np.asarray(g) - np.mean(g) for g in groups])
        fail = stats.levene(*groups).pvalue < 0.05 or stats.shapiro(resid).pvalue < 0.05
        return float(stats.kruskal(*groups).pvalue if fail else stats.f_oneway(*groups).pvalue)
    mat = defaultdict(dict)
    for p, x in dm.items():
        mat[env_of[p]].setdefault(type_of[p], []).append(x)
    rows = [[np.mean(mat[e][t]) for t in TYPES] for e in sorted(mat) if all(t in mat[e] for t in TYPES)]
    M = np.array(rows, float)
    n = len(M)
    if n < 2:
        return NAN
    grand = M.mean()
    rm = M.mean(axis=1, keepdims=True)
    cm = M.mean(axis=0, keepdims=True)
    resid = M - rm - cm + grand
    fail = False
    if np.std(resid) > 0 and resid.size >= 3:
        if stats.shapiro(resid.ravel()).pvalue < 0.05:
            fail = True
    dv = [np.var(M[:, a] - M[:, b], ddof=1) for a, b in ((0, 1), (0, 2), (1, 2))]
    if min(dv) <= 0 or max(dv) / min(dv) > 4:
        fail = True
    if fail:
        return friedman_p(M)
    ss_t = n * float(((cm - grand) ** 2).sum())
    ss_e = float((resid ** 2).sum())
    df1, df2 = 2, 2 * (n - 1)
    if ss_e <= 0:
        return NAN
    F = (ss_t / df1) / (ss_e / df2)
    return float(stats.f.sf(F, df1, df2))


f4_names, f4_p = [], []
for pr, (X, Y) in PAIRS.items():
    dm = dmap_pair(lnS, X, Y)
    pt_ = het_type_p(dm)
    put(f"h1_{pr}_het_type_p", pt_)
    em = emap_pair(lnS, X, Y)
    r = infer(units_of(em))
    put(f"h1_{pr}_het_variant_p", r["p"])
    put(f"h3_{pr}_var_diff", r["est"])
    put(f"h3_{pr}_var_diff_ci90_low", r["lo90"])
    put(f"h3_{pr}_var_diff_ci90_high", r["hi90"])
    f4_names += [f"h1_{pr}_het_type_p", f"h1_{pr}_het_variant_p"]
    f4_p += [pt_, r["p"]]
f4_adj = bh(f4_p)
put("h1_het_p_adj_max", np.nanmax(f4_adj) if np.any(np.isfinite(f4_adj)) else NAN)

# R9
em = emap_pair(lnS, X0, Y0, probs=probs_of_type["planning"] + probs_of_type["cd"])
put("rob_nonmfp_ao_var_diff", infer(units_of(em))["est"])

# ----------------------------------------------------------------------------
# Truncation (rule 1.4), cap pile-up, R2, R3, R6, R10
# ----------------------------------------------------------------------------
trunc = {("google", VA)}  # rule (a): flagged in advance by the survey, per plan 1.4 and R3
for m in VENDORS:
    for v in VARS:
        vals = [S[(m, v, p)] for p in PROBLEMS]
        if np.mean([x <= 2 for x in vals]) > 0.25:
            trunc.add((m, v))
        for t in TYPES:
            if sum(1 for p in probs_of_type[t] if S[(m, v, p)] > 0) < 6:
                trunc.add((m, v))
put("n_truncated_cells", len(trunc))
log(f"truncated cells {sorted(trunc)}")


def ln_trunc(m, v, p):
    return NAN if (m, v) in trunc else lnS(m, v, p)


for pr in ("ag", "go"):
    X, Y = PAIRS[pr]
    put(f"rob_no_trunc_{pr}", infer(units_of(dmap_pair(ln_trunc, X, Y)))["est"])

cap = set()
for m in VENDORS:
    for v in VARS:
        ne = [(p, S[(m, v, p)]) for p in PROBLEMS if S[(m, v, p)] > 0]
        if not ne:
            continue
        mx = max(s for _, s in ne)
        at = [p for p, s in ne if s == mx]
        if len(at) >= 3:
            cap |= {(m, v, p) for p in at}
put("n_cap_pileup", len(cap))


def ln1p_all(m, v, p):
    return math.log(S[(m, v, p)] + 1.0)


u = units_of(dmap_pair(ln1p_all, X0, Y0))
put("rob_log1p_ao", u.mean() if len(u) else NAN)


def ln_chars(m, v, p):
    return math.log(CH[(m, v, p)]) if S[(m, v, p)] > 0 and CH[(m, v, p)] > 0 else NAN


u = units_of(dmap_pair(ln_chars, X0, Y0))
put("rob_chars_log_ratio_ao", u.mean() if len(u) else NAN)


def ln_turn(m, v, p):
    s = ST[(m, v, p)]
    return math.log(s) if s > 0 else NAN


for pr, (X, Y) in PAIRS.items():
    put(f"rob_nonturn_{pr}", infer(units_of(dmap_pair(ln_turn, X, Y)))["est"])

# ----------------------------------------------------------------------------
# R1 mixed model, manual design matrix
# ----------------------------------------------------------------------------
try:
    import statsmodels.api as sm
    rows = [(math.log(S[k]), k[0], k[1], type_of[k[2]], k[2]) for k in GRID if S[k] > 0]
    y = np.array([r[0] for r in rows])
    Xd = np.column_stack([
        np.ones(len(rows)),
        [1.0 if r[1] == "google" else 0.0 for r in rows],
        [1.0 if r[1] == "openai" else 0.0 for r in rows],
        [1.0 if r[2] == VR else 0.0 for r in rows],
        [1.0 if (r[1] == "google" and r[2] == VR) else 0.0 for r in rows],
        [1.0 if (r[1] == "openai" and r[2] == VR) else 0.0 for r in rows],
        [1.0 if r[3] == "planning" else 0.0 for r in rows],
        [1.0 if r[3] == "mfp" else 0.0 for r in rows],
    ])
    grp = np.array([r[4] for r in rows])
    fit = sm.MixedLM(y, Xd, groups=grp).fit(reml=True)
    if fit.converged:
        k = Xd.shape[1]
        fe = np.asarray(fit.fe_params)
        V = np.asarray(fit.cov_params())[:k, :k]
        Lc = np.zeros(k)
        Lc[2] = -1.0   # anthropic minus openai at va
        Lc[5] = -0.5   # half the vr interaction
        est = float(Lc @ fe)
        se = math.sqrt(float(Lc @ V @ Lc))
        z = stats.norm.ppf(0.975)
        put("rob_mixedlm_ao", est)
        put("rob_mixedlm_ao_ci_low", est - z * se)
        put("rob_mixedlm_ao_ci_high", est + z * se)
    else:
        log("MixedLM did not converge: no number")
except Exception:  # noqa: BLE001
    traceback.print_exc()

# ----------------------------------------------------------------------------
# Raw store members (results.csv, server logs, actions.json, prompt files)
# ----------------------------------------------------------------------------
WANT_RX = re.compile(r"(^|/)(results\.csv|run_[^/]+_server\.log|actions\.json|[^/]*_mfp\.txt)$")
members = []


def scan_members():
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            full = os.path.join(d, f)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            if full == REC_PATH:
                continue
            if WANT_RX.search(rel):
                with open(full, "rb") as fh:
                    members.append((rel, fh.read()))
            low = f.lower()
            try:
                if low.endswith(".zip"):
                    with zipfile.ZipFile(full) as z:
                        for nm in z.namelist():
                            if WANT_RX.search(nm):
                                members.append((rel + "!/" + nm, z.read(nm)))
                elif low.endswith((".tar", ".tar.gz", ".tgz")):
                    with tarfile.open(full) as tf:
                        for mi in tf.getmembers():
                            if mi.isfile() and WANT_RX.search(mi.name):
                                members.append((rel + "!/" + mi.name, tf.extractfile(mi).read()))
            except Exception:  # noqa: BLE001
                traceback.print_exc()


scan_members()
STORE = len(members) > 0
log(f"raw store members found: {len(members)}")


def path_groups(path):
    comps = [c for c in re.split(r"[/!]+", path) if c]

    def uniq(lst):
        s = set(lst)
        return s.pop() if len(s) == 1 else None
    var = uniq([c for c in comps if c in ALL_VARIANTS])
    ven = uniq([c for c in comps if c in VENDORS])
    mod = uniq([c for c in comps if c in set(MODEL.values())])
    if mod is None and ven is not None:
        mod = MODEL[ven]
    rr = []
    for c in comps:
        if c in ALL_RUNS:
            rr.append(c)
        mm = re.fullmatch(r"run_(.+?)(?:_server\.log)?", c)
        if mm and mm.group(1) in ALL_RUNS:
            rr.append(mm.group(1))
    return var, ven, mod, uniq(rr), comps


TRAJ_ENVS = defaultdict(set)
if ENV is not None:
    for (v, m, mo, r), g in df.groupby(["variant", "vendor", "model", "run"]):
        TRAJ_ENVS[(v, m, mo, r)] = set(g[ENV].unique())

reward_traj = {}
reward_ok = False
if STORE:
    try:
        res_files = [(p, b) for p, b in members if p.endswith("results.csv")]
        put("n_results_files", len(res_files))
        nrows = 0
        rows_env_max = 0
        n_groups = 0
        n_groups_multi = 0
        unmatched_res = 0
        match_rows = defaultdict(list)
        for pth, b in res_files:
            rd = pd.read_csv(io.BytesIO(b), dtype=str, keep_default_na=False, encoding="utf-8-sig")
            for c in ("Environment", "Reward"):
                if c not in rd.columns:
                    die(f"planned column {c} missing in {pth}; found {list(rd.columns)}")
            nrows += len(rd)
            var, ven, mod, run, _ = path_groups(pth)
            cnt = rd["Environment"].value_counts()
            if len(cnt):
                rows_env_max = max(rows_env_max, int(cnt.max()))
                n_groups += len(cnt)
                n_groups_multi += int((cnt > 1).sum())
            envs_here = TRAJ_ENVS.get((var, ven, mod, run), set())
            for e, rw in zip(rd["Environment"], rd["Reward"]):
                if None in (var, ven, mod, run) or e not in envs_here:
                    unmatched_res += 1
                else:
                    match_rows[(var, ven, mod, run, e)].append(rw)
        put("n_results_rows", nrows)
        put("results_rows_per_env_run_max", rows_env_max if res_files else NAN)
        one_to_many = 1 if (n_groups and n_groups_multi / n_groups > 0.5) else 0
        put("results_one_to_many", one_to_many if res_files else NAN)
        put("n_join_unmatched_results", unmatched_res)
        unmatched_p = 0
        for (m, v, p) in GRID:
            if S[(m, v, p)] <= 0:
                continue
            rws = match_rows.get((v, m, MODEL[m], run_of[p], env_of[p]), [])
            if len(rws) != 1:
                unmatched_p += 1
                continue
            if one_to_many == 0:
                try:
                    val = float(rws[0])
                    if math.isfinite(val):
                        reward_traj[(m, v, p)] = val
                except ValueError:
                    pass
        put("n_join_unmatched_problems", unmatched_p)
        reward_ok = bool(res_files)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()

# Reward branch
if reward_ok:
    try:
        reward_p = {m: {} for m in VENDORS}
        for m in VENDORS:
            for p in PROBLEMS:
                vals = [reward_traj[(m, v, p)] for v in VARS if (m, v, p) in reward_traj]
                if vals:
                    reward_p[m][p] = float(np.mean(vals))
        rtypes = []
        for t in TYPES:
            ok = all(sum(1 for p in probs_of_type[t] if (m, v, p) in reward_traj) >= 6
                     for m in VENDORS for v in VARS)
            if ok:
                rtypes.append(t)
        put("n_reward_types", len(rtypes))
        allr = list(reward_traj.values())
        thr = 5.0 if any(x > 1 for x in allr) else 0.05

        def loto(m, t, drop_env=None):
            vals = [reward_p[m][p] for p in PROBLEMS
                    if type_of[p] != t and p in reward_p[m] and env_of[p] != drop_env]
            return float(np.mean(vals)) if vals else NAN

        def label(t, drop_env=None):
            vals = {m: loto(m, t, drop_env) for m in VENDORS}
            if not all(np.isfinite(x) for x in vals.values()):
                return (None, None)
            lo = min(VENDORS, key=lambda m: vals[m])
            hi = max(VENDORS, key=lambda m: vals[m])
            w = lo if all(vals[o] - vals[lo] >= thr - 1e-12 for o in VENDORS if o != lo) else None
            s = hi if all(vals[hi] - vals[o] >= thr - 1e-12 for o in VENDORS if o != hi) else None
            return (w, s)

        stable = {}
        for t in rtypes:
            for m in VENDORS:
                put(f"loto_reward_{m}_{t}", loto(m, t))
            full = label(t)
            if full[0] is None or full[1] is None or ENV is None:
                continue
            if all(label(t, e) == full for e in ENVS):
                stable[t] = full
        put("n_h2_stable_types", len(stable))
        f5_names, f5_p = [], []
        for t, (w, s) in stable.items():
            dm = dmap_pair(lnS, w, s, probs=probs_of_type[t])
            r = infer(list(dm.values()))
            put(f"h2_log_ratio_ws_{t}", r["est"])
            put(f"h2_{t}_ci_low", r["lo95"])
            put(f"h2_{t}_ci_high", r["hi95"])
            f5_names.append(f"h2_{t}_p_adj")
            f5_p.append(r["p"])
        labs = set(stable.values())
        if len(stable) >= 2 and len(labs) == 1:
            w, s = labs.pop()
            probs = [p for t in stable for p in probs_of_type[t]]
            r = infer(units_of(dmap_pair(lnS, w, s, probs=probs)))
            put("h2_log_ratio_ws", r["est"])
            put("h2_ci_low", r["lo95"])
            put("h2_ci_high", r["hi95"])
            f5_names.append("h2_p_adj")
            f5_p.append(r["p"])
        for nm, a in zip(f5_names, bh(f5_p)):
            put(nm, a)
        # score gaps (context, plain t)
        rprobs = [p for t in rtypes for p in probs_of_type[t]]
        for pr, (X, Y) in PAIRS.items():
            g = {p: reward_p[X][p] - reward_p[Y][p] for p in rprobs
                 if p in reward_p[X] and p in reward_p[Y]}
            r = plain_t(units_of(g))
            put(f"gap_{pr}_reward", r["est"])
            put(f"gap_{pr}_reward_ci_low", r["lo95"])
            put(f"gap_{pr}_reward_ci_high", r["hi95"])
            for t in rtypes:
                vals = [g[p] for p in probs_of_type[t] if p in g]
                put(f"gap_{pr}_{t}", np.mean(vals) if vals else NAN)
    except Exception:  # noqa: BLE001
        traceback.print_exc()

# MFP prompt hash and noise floor
try:
    pr_files = [(p, b) for p, b in members if p.rsplit("/", 1)[-1] == f"{VA}_mfp.txt"]
    if pr_files:
        hs = {hashlib.sha256(b).hexdigest() for _, b in pr_files}
        put("mfp_hash_ok", 1 if all(h.startswith("89d90a48") for h in hs) else 0)
    else:
        log(f"prompt file {VA}_mfp.txt not found under the mount: mfp_hash_ok not estimable")
except Exception:  # noqa: BLE001
    traceback.print_exc()

if R["mfp_hash_ok"] == 1:
    diffs = {m: [] for m in VENDORS}
    for m in VENDORS:
        for p in probs_of_type["mfp"]:
            a, b = lnS(m, VA, p), lnS(m, VR, p)
            if np.isfinite(a) and np.isfinite(b):
                diffs[m].append(a - b)
    alld = np.array([x for m in VENDORS for x in diffs[m]], float)
    nrep = len(alld)
    put("rep_n_pairs", nrep)
    if nrep:
        rms = math.sqrt(float(np.mean(alld ** 2)))
        put("rep_rms_log", rms)
        put("rep_rms_log_ci_low", math.sqrt(nrep * rms ** 2 / stats.chi2.ppf(0.975, nrep)))
        put("rep_rms_log_ci_high", math.sqrt(nrep * rms ** 2 / stats.chi2.ppf(0.025, nrep)))
        for m in VENDORS:
            d = np.array(diffs[m])
            put(f"rep_rms_log_{m}", math.sqrt(float(np.mean(d ** 2))) if len(d) else NAN)
        nh = len(dm_ao)
        if nh:
            put("noise_floor_hw_pooled", 1.96 * rms / math.sqrt(2 * nh))
            put("noise_floor_hw_variant", 1.96 * rms / math.sqrt(nh))
        put("noise_floor_hw_type", 1.96 * rms / math.sqrt(16))

# ----------------------------------------------------------------------------
# Server logs: action_took, is_finished, token lines, HTTP lines
# ----------------------------------------------------------------------------
ACT_RX = re.compile(r"""["']action_took["']\s*:""")
FIN_RX = re.compile(r"""["']is_finished["']\s*:\s*(true|false|True|False)""")
TOK_RX = re.compile(r"""(prompt_tokens|completion_tokens|input_tokens|output_tokens|reasoning_tokens|total_tokens|"usage"|cost|usd).*?\d""", re.IGNORECASE)
IN_RX = re.compile(r"(prompt_tokens|input_tokens)\D{0,20}\d", re.IGNORECASE)
OUT_RX = re.compile(r"(completion_tokens|output_tokens)\D{0,20}\d", re.IGNORECASE)
HTTP_RX = re.compile(r"\b\w+ Request: [A-Z]+ [A-Za-z][A-Za-z0-9+.\-]*://")
ENVCODES = sorted(ENVS) if ENV is not None else []

LOGS = {}
log_files = [(p, b) for p, b in members if re.search(r"run_[^/]+_server\.log$", p)]
try:
    for pth, b in log_files:
        var, ven, mod, run, _ = path_groups(pth)
        if None in (var, ven, mod, run):
            log(f"server log without full path groups (not used): {pth}")
            continue
        key = (var, ven, mod, run)
        Lg = LOGS.setdefault(key, {"A": 0, "A_env": Counter(), "part_unassigned": 0, "parts": 0,
                                   "fin_true": 0, "fin_seq": defaultdict(list), "tok_unassigned": 0,
                                   "tok_in": set(), "tok_out": set(), "http": 0})
        for line in b.decode("utf-8", errors="replace").splitlines():
            codes = {c for c in ENVCODES if c in line}
            env = next(iter(codes)) if len(codes) == 1 else None
            a = len(ACT_RX.findall(line))
            f = [x.lower() == "true" for x in FIN_RX.findall(line)]
            Lg["A"] += a
            Lg["fin_true"] += sum(f)
            if a or f:
                Lg["parts"] += 1
                if env is None:
                    Lg["part_unassigned"] += 1
                else:
                    Lg["A_env"][env] += a
                    Lg["fin_seq"][env].extend(f)
            if TOK_RX.search(line):
                if env is None:
                    Lg["tok_unassigned"] += 1
                else:
                    if IN_RX.search(line):
                        Lg["tok_in"].add(env)
                    if OUT_RX.search(line):
                        Lg["tok_out"].add(env)
            if HTTP_RX.search(line):
                Lg["http"] += 1
except Exception:  # noqa: BLE001
    traceback.print_exc()

RUNS_USED = sorted({run_of[p] for p in PROBLEMS})


def splittable(Lg):
    return Lg["part_unassigned"] == 0


if LOGS:
    try:
        # (ii) is_finished parts per episode, where episodes are visible
        ep_max = None
        for (v, m, mo, r), Lg in LOGS.items():
            if v in VARS and splittable(Lg) and Lg["parts"] > 0:
                for e, seq in Lg["fin_seq"].items():
                    c = sum(seq)
                    ep_max = c if ep_max is None else max(ep_max, c)
        put("n_is_finished_parts_per_episode_max", ep_max if ep_max is not None else NAN)
        episodes_ok = ep_max is None or ep_max <= 1

        # censoring, anthropic and openai in va
        censored = {}
        for m in ("anthropic", "openai"):
            keys = [(VA, m, MODEL[m], r) for r in RUNS_USED]
            if not all(k in LOGS for k in keys):
                continue
            if all(splittable(LOGS[k]) for k in keys):
                cs = set()
                for p in PROBLEMS:
                    if S[(m, VA, p)] > 0:
                        seq = LOGS[(VA, m, MODEL[m], run_of[p])]["fin_seq"].get(env_of[p], [])
                        if not seq or not seq[-1]:
                            cs.add((m, VA, p))
                censored[m] = cs
                put(f"n_censored_{m}_va", len(cs))
            elif episodes_ok:
                tot = 0
                for r in RUNS_USED:
                    ne = sum(1 for p in PROBLEMS if run_of[p] == r and S[(m, VA, p)] > 0)
                    tot += max(0, ne - LOGS[(VA, m, MODEL[m], r)]["fin_true"])
                put(f"n_censored_{m}_va", tot)

        # R4
        drop = set(cap) | set().union(*censored.values()) if censored else set(cap)

        def ln_r4(m, v, p):
            return NAN if (m, v, p) in drop else lnS(m, v, p)
        put("rob_no_censored_ao", infer(units_of(dmap_pair(ln_r4, X0, Y0)))["est"])

        # section 6 totals and H4
        ka = [(VA, "anthropic", MODEL["anthropic"], r) for r in RUNS_USED]
        ko = [(VA, "openai", MODEL["openai"], r) for r in RUNS_USED]
        if all(k in LOGS for k in ka + ko):
            split = all(splittable(LOGS[k]) for k in ka + ko)
            if split:
                comp = [p for p in PROBLEMS if S[("anthropic", VA, p)] > 0 and S[("openai", VA, p)] > 0]

                def Ap(m, p):
                    return LOGS[(VA, m, MODEL[m], run_of[p])]["A_env"].get(env_of[p], 0)
                Aa = sum(Ap("anthropic", p) for p in comp)
                Ao = sum(Ap("openai", p) for p in comp)
                Ta = sum(S[("anthropic", VA, p)] for p in comp)
                To = sum(S[("openai", VA, p)] for p in comp)
                q = {}
                for p in comp:
                    a1, a2 = Ap("anthropic", p), Ap("openai", p)
                    if a1 > 0 and a2 > 0:
                        q[p] = math.log(a1 / S[("anthropic", VA, p)]) - math.log(a2 / S[("openai", VA, p)])
                uq = units_of(q)
                put("h4_n_clusters", len(uq))
                if len(uq):
                    r = infer(uq)
                    put("h4_log_act_per_asst_ao", r["est"])
                    put("h4_ci90_low", r["lo90"])
                    put("h4_ci90_high", r["hi90"])
            else:
                put("h4_n_clusters", 0)
                Aa = sum(LOGS[k]["A"] for k in ka)
                Ao = sum(LOGS[k]["A"] for k in ko)
                Ta = sum(S[("anthropic", VA, p)] for p in PROBLEMS if S[("anthropic", VA, p)] > 0)
                To = sum(S[("openai", VA, p)] for p in PROBLEMS if S[("openai", VA, p)] > 0)
            if Ta > 0:
                put("act_per_asst_anthropic_va", Aa / Ta)
            if To > 0:
                put("act_per_asst_openai_va", Ao / To)
            if Aa > 0 and Ao > 0:
                put("act_total_log_ratio_ao_va", math.log(Aa / Ao))
            if Ta > 0 and To > 0:
                put("asst_total_log_ratio_ao_va", math.log(Ta / To))
            al, sl = R["act_total_log_ratio_ao_va"], R["asst_total_log_ratio_ao_va"]
            if np.isfinite(al) and np.isfinite(sl):
                put("act_ratio_ao_va", math.exp(al - sl))
                put("artefact_flag", 1 if (abs(al) <= 0.223 and abs(sl) > 0.223) else 0)

        # Gate T
        tok_un = sum(Lg["tok_unassigned"] for (v, m, mo, r), Lg in LOGS.items() if v in VARS)
        put("n_gate_t_unassignable_lines", tok_un)
        content_in, content_out = set(), set()
        for k, g in df[df["variant"].isin(VARS)].groupby(KEY):
            txt = "\n".join(g["content"])
            if IN_RX.search(txt):
                content_in.add(k)
            if OUT_RX.search(txt):
                content_out.add(k)
        gate = tok_un == 0
        for (m, v, p) in GRID:
            if S[(m, v, p)] <= 0:
                continue
            k4 = (v, m, MODEL[m], p)
            Lg = LOGS.get((v, m, MODEL[m], run_of[p]))
            has_in = k4 in content_in or (Lg is not None and env_of[p] in Lg["tok_in"])
            has_out = k4 in content_out or (Lg is not None and env_of[p] in Lg["tok_out"])
            if not (has_in and has_out):
                gate = False
                break
        put("gate_t_pass", 1 if gate else 0)

        # R7 HTTP lines, run level
        lr = []
        for v in VARS:
            for r in RUNS_USED:
                la = LOGS.get((v, "anthropic", MODEL["anthropic"], r))
                lo = LOGS.get((v, "openai", MODEL["openai"], r))
                if la and lo and la["http"] > 0 and lo["http"] > 0:
                    lr.append(math.log(la["http"] / lo["http"]))
        put("rob_http_log_ratio_ao", float(np.mean(lr)) if lr else NAN)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()
else:
    log("no server logs under the mount: censoring, H4, totals, Gate T and R7 not estimable")
    # R4 still possible for cap pile-up only? Censoring not checkable: plan drops both.
    def ln_r4_cap(m, v, p):
        return NAN if (m, v, p) in cap else lnS(m, v, p)
    put("rob_no_censored_ao", infer(units_of(dmap_pair(ln_r4_cap, X0, Y0)))["est"])

# Gate T pass-only numbers: costs need dated web prices, not derivable here.
if R["gate_t_pass"] == 1:
    for nm in ("cost_median_anthropic", "cost_median_google", "cost_median_openai",
               "t_log_ratio_ao_tokens", "t_ci_low", "t_ci_high"):
        R.pop(nm, None)

# R8 actions.json
try:
    act_files = [(p, b) for p, b in members if p.endswith("actions.json")]
    if act_files:
        import json
        ENT = {}
        pset = set(PROBLEMS)
        for pth, b in act_files:
            var, ven, mod, run, comps = path_groups(pth)
            if var not in VARS or ven is None:
                continue
            pp = [c for c in comps if c in pset]
            prob = pp[0] if len(set(pp)) == 1 else None
            if prob is None and run is not None and ENV is not None:
                cand = [p for p in PROBLEMS if run_of[p] == run and
                        any(env_of[p] in c and sum(e in c for e in ENVCODES) == 1 for c in comps)]
                prob = cand[0] if len(cand) == 1 else None
            if prob is None:
                continue
            obj = json.loads(b.decode("utf-8", errors="replace"))
            if isinstance(obj, list):
                n_ent = len(obj)
            elif isinstance(obj, dict):
                lists = [x for x in obj.values() if isinstance(x, list)]
                n_ent = len(lists[0]) if len(obj) == 1 and lists else len(obj)
            else:
                n_ent = 0
            ENT[(ven, var, prob)] = n_ent
        cells_ok = all(any(k[0] == m and k[1] == v for k in ENT) for m in VENDORS for v in VARS)
        if cells_ok:
            def ln_ent(m, v, p):
                e = ENT.get((m, v, p), 0)
                return math.log(e) if S[(m, v, p)] > 0 and e > 0 else NAN
            u = units_of(dmap_pair(ln_ent, X0, Y0))
            put("rob_actions_json_log_ratio_ao", u.mean() if len(u) else NAN)
except Exception:  # noqa: BLE001
    traceback.print_exc()

# ----------------------------------------------------------------------------
out = {k: (None if (isinstance(v, float) and not math.isfinite(v)) else v) for k, v in R.items()}
log(f"writing {sum(v is not None for v in out.values())} finite of {len(out)} names")
factoryplot.results(out)
log("done")
