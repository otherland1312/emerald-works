#!/usr/bin/env python3
"""
labB-b20 (card B20), stage 5 analysis script. Exploratory: nothing here is confirmatory.

Task id : labB-b20, stage 5-analysis, run r20261105092904-e67fe0 (after critic REVISE 3 of 4,
          r20261104160944-46629f, lab head route r20261104161144-483895, and the owner's grant
          of the full exploration part, r20261105092902-d9fe2d; earlier versions
          r20261104154418-f2f0d2, r20261104122107-f43ecc, r20261104114617-40bd4f)
Date    : 2026-11-05
Role    : analyst (analysis_script). Implements analysis/plan.md (run r20261104113712-457c29).

Revision back from the paper review (run r20261110133644-ac441f, 2026-11-10; paper review
point 1760, one major finding). Additions only. No key number, estimand, seed, B/K rule,
decision rule or primary (lit) reading changes. New columns are appended at the END of the
bootstrap unit outputs, so all existing columns keep their positions and values.
  Z1  Plain excess share of wf, tau_play^2/(tau_play^2 + median s2_wf), the same formula as
      h2_excess_share_w0 (plan number list), with a 95% percentile cluster bootstrap CI from
      the plan's bootstrap (same B, seed children, strata and weighted median s2):
      h4_excess_share_wf{,_ci_low,_ci_high}; also h2_excess_share_w0_ci_low/high. The same
      under the alt validity reading: valalt_h4_excess_share_wf{,_ci_low,_ci_high} and
      valalt_h2_excess_share_w0_ci_low/high.
  Z2  Pair counts by day-gap bin (0, 1-13, > 13, gap undefined): consecutive pairs over all
      explore plays (n_pairs_all_consec_*), consecutive pairs over valid plays
      (n_pairs_valid_consec_*), and ALL within-id play pairs (every pair, not only consecutive)
      of primary plays (n_pairs_primary_allpairs_*). n_pairs_gap* (primary consecutive pairs)
      is unchanged.
  Z3  Sample flow keys: flow_n_plays_* and flow_n_ids_* for each step from explore plays to the
      primary sample, under lit and alt.

Revision after critic REVISE 5 (run r20261106073554-811271, 2026-11-06; critic
r20261106072954-f9ed8d, lab head routes r20261106073438-d90754 and r20261106073519-d1f190).
Additions only, except Y2. No estimand, seed, B/K rule, decision rule or primary (lit) reading
changes.
  Y1  S10 disclosure. rec_compute adds an id-level feedback term (bif * F) to the S10 generator
      (see the comment there). Plan line 104 does not state this term. It is kept, because
      without id-level wf variance the S10 wf play share is a ratio with a near-zero
      denominator. New keys: misspec_tau_play_w0 and misspec_tau_play_wf (the spurious tau_play
      the plan asks S10 to report; rating points for w0, rating points per SD of outcome for
      wf) and misspec_tau_id_w0 and misspec_tau_id_wf (the fitted tau_id behind the shares),
      all medians over the S10 draws.
  Y2  safe_corr has a tolerance: a variable whose range over the draws is at most 1e-9 did not
      vary, and the correlation is reported as 0 with *_undefined = 1. Before, a gamma that
      never varied gave rounding noise (about 3e-15) with *_undefined = 0. As before, an
      undefined correlation counts as passing in ident_pass_* (the absolute value 0 is <= 0.70).
  Y3  Number of distinct gamma values over the bootstrap draws: ident_n_distinct_gamma_{g1,g2,
      mean} (lit) and valalt_ident_n_distinct_gamma_{g1,g2,mean} (alt). The bootstrap units now
      also return gamma_g1 and gamma_g2.
  Y4  valalt_assump_norm_* (alt reading, same ML fits and same statistics as assump_norm_*) and
      valalt_assump_norm_fail_{w0,wf} (1 if rule 3 would trigger under alt). Disclosure only:
      the fallback is decided on the primary reading, and nothing branches on these numbers.

Revision after critic REVISE 4 (run r20261105142903-cda78a, lab head route
r20261105110146-827e8c). Additions only. No estimand, seed, B/K, decision rule or primary (lit)
reading changes; every new number is a sensitivity, a diagnostic or a flag.
  X1  valalt_* (analyst [1,F] validity reading) for every number that failed the last
      comparison: per-group icc/tau_play with CIs and heterogeneity tests, info_wf tertiles,
      method-of-moments tau_play and day-gap bins, beta_logtp, LOPO (own Stage A without last
      plays, own variance components), id_w0_eb_*, ident_corr_*, play_r2, ppc_r1_real/null and
      assump_r1_excess, median_s_*, nofirst/nogap/mixed, G2 no-cursor, bridge, return GLM.
      The valalt bootstrap uses the same SeedSequence children as before.
  X2  Bridge id filter (stated): bridge_* and n_ids_bridge use PRIMARY ids only (2+ valid plays,
      all in one version group), first primary play vs the first later primary play with
      dayNumber difference > 13, w0/wf from the all-valid-play Stage A fit. The rederiver's
      reading (all explore ids with valid plays, design-switch ids included) is reported as
      bridge_allids_* and n_ids_bridge_allids.
  X3  play R2 (stated): play_r2_median = median over primary plays with SST(raw rating) > 0 of
      1 - SSR_p/SST_p; y = raw rating (data col 10); SSR_p = residual SS of rating minus
      wt_g*time_in_play minus c*cursor_c regressed on [1, feedback_F] at the selected gamma
      (so the common terms are in the fit, not removed from y); SST_p = SS of the raw rating
      about its play mean. Rederiver reading (common terms removed from y before SST) is
      play_r2_median_ycommon.
  X4  Parametric-null step diagnostics (stable names nullstep_*, and valalt_nullstep_* for an
      added no-play-variance null under the analyst reading, same seed children 20261106):
      plug-in truth x'beta + EB b_i (median, SD over plays), sigma_p median and divisor
      (n_p - 2), share of simulated ratings outside 0-100 after rint (clipped) and at 0/100
      after clipping, median re-estimated wt and c (gamma fixed), share of simulated plays
      failing validity under lit and under alt (no filter is applied to simulated plays),
      constants for the step rules. assump_r1_excess is now also given under alt.
  X5  Void flags: *_void = 1 when the S0 type I rate at the plan critical value 2.71 exceeds
      0.05 + 2 MC SE, for h2/h4 MDE, recovery_power_share25_*, the analytic LRT p and
      h4_null_claim_counts. Quote the *_cal keys.
  X6  s2 sensitivity scaled by the precision-weighted factor rec_s0_pwz2_* (s2pw_*), next to
      the ratio-of-means version s2infl_*.

Fix round 1 (run r20261105094848-847b79): the return-gap OLS (robustness only) gave NaN
  ret_gap_coef_w0 on the full data. It now uses only plays whose log(1+day_gap) is defined
  (finite dayNumber of both plays, gap >= 0), and reports the excluded counts (ret_gap_n_*).
  Nothing else changes.

Changes in this revision (lab head route r20261104161144-483895, items 1a-1d):
  W1  Full exploration part (28,386 ids) instead of the 200-id pilot. No estimand, rule,
      seed or number of draws changes. The plan's scale-down rule (Section 13) is applied
      by the timing unit `mc_decision` exactly as before; if even the scaled run cannot
      fit, the script stops before the long loops.
  W2  Disclosure of constant-rating plays (critic major 2): counts of primary plays and ids
      with SST(raw rating) = 0, and the share of the Stage B precision weight
      1/(tau_play^2 + s2) that these plays carry in the primary w0 and wf fits
      (const_*). Disclosure only: the primary reading is unchanged.
  W3  d3 diagnostic (critic: s2ratio < 1 but det271_wf 0.335): s2ratio is a ratio of MEANS,
      dominated by plays with large s2, while the precision-weighted ML and LRT are driven
      by plays with small s2. Each recovery and null unit now also returns the mean of
      err^2/s2 per play (z2), a precision-weighted z2 (weights 1/s2) and, for plays whose
      generated ratings were clipped at 0 or 100, their z2 and count. These test that
      reading directly; they are diagnostics, never a replacement of planned numbers.
  W4  Logging capped for the full data (validity and primary-sample differences: count
      plus at most 20 example lines). Final check that every plan key number is present.
  S0 type I 0.43 -> 0.04 / 0.095 (critic major 4): the 0.43 was produced by the script at
      commit e239b24 (run r20261104122107-f43ecc), the 0.04 / 0.095 by commit 09139f0 (run
      r20261104154418-f2f0d2). This role has no shell and cannot read git history, so the
      responsible line is NOT named here [unverified]. The diff to inspect is
      `git diff e239b24 09139f0 -- analysis/main.py`, in StageA.at() (sig2 divisor and the
      common terms in SSR_p) and in rec_compute (source of s2 and of the plug-in values).

Changes in the revision before (critic r20261104124747-b6fd2b, lab head route, D-152):
  V1  Validity rule, PRIMARY = plan-literal reading (plan Section 4, line 48-49):
      (a) base: designVersion 1-5, 30x15 matrix, >= 10 non-NaN col 10 ratings;
      (b) common play set for the gamma argmax: finite feedback_F and var(feedback_F) > 0
          at every grid gamma (the per-play OLS must exist at every gamma to enter the sum);
      (c) gamma, wt, c selected on that one set, SSR_p including wt_g*T and c*C;
      (d) valid = (b) and SSR_p > 1e-8 at the SELECTED gamma with the common terms removed;
      (e) if any play fails (d), Stage A is refitted once on the valid set (that fit is used
          everywhere). n_plays_fail_ssr_selected_gamma records how many failed.
      SENSITIVITY = the earlier analyst reading (SSR on [1, F] only, > 1e-8 at all 21 grid
      gammas), reported under valalt_* with its own Stage A and its own cluster bootstrap
      (same SeedSequence children). Plays and ids that differ are counted (valdiff_*) and
      printed. n_plays_constant_rating is a plain count.
  V2  S0 calibration diagnosis: every recovery and parametric-null draw now also returns the
      mean squared per-play estimation error and the mean s2 (ratio = calibration of s2).
      Three S0 diagnostic variants on the S0 seed stream (common random numbers):
      d1 no rounding/clipping, d2 gamma, wt, c fixed at the plug-in truth, d3 s2 from the true
      sigma_p. An s2-inflation sensitivity (s2 x S0 ratio) is always reported (s2infl_*);
      it never replaces the primary numbers. No branch on the ratio.
  V3  Planned names keep their planned meaning: h2_mde_play_share_w0, h4_mde_play_share_wf,
      recovery_power_share25_* use the critical value 2.71; S0-calibrated versions are *_cal.
  V4  Per-play descriptive check: Spearman of the start-point share vs |u_p| (w0 and wf).
  V5  play_r2 defined (see the comment at its computation); G1 wf CI width reported.

Changes in the previous revision (reply to the critic, findings 1-4 and 6):
  F1  Stage A (gamma, wt, c) is fitted on ALL valid plays of each version group (plan
      Section 4), for the point estimate and in every bootstrap draw. The bootstrap now
      resamples every id with a valid play, stratified by (version group, primary or not);
      design-switch ids form their own stratum. All-ones weights give the point estimate,
      so point estimate and bootstrap use one sample.
  F2  LOPO: Stage A refitted without each primary id's last play; Stage B variance
      components from earlier plays of ids with 2+ earlier plays; EB id parameters for every
      primary id from its earlier plays; prediction of every rating of the last play.
  F3  MDE and power use the 95th percentile of the LR statistic in plug-in scenario S0
      (no play variance) as critical value; the 2.71 versions are kept as *_crit271.
      Every analytic boundary-LRT p is marked uncalibrated; S0-calibrated p are added.
  F4  S11: per-play share of ratings set to the start point ~ Beta with mean equal to the
      observed primary share in each version group (concentration a+b = 10, as before).
  Also: id-level EB w0 = id mean of x'beta plus b_i; robustness variants refit Stage A on
      all valid plays; flags for not-informative mixed/idxg fits; D-079 field record.
Inputs  : /data/gbe-risk-happiness/subjData.tsv  (exploration part only)
          /job/vocabulary.csv
Outputs : /out/results.json (factoryplot.results), one figure (factoryplot.figure)
          /ckpt finished units (factoryplot.unit), never a result
Seeds   : all from the plan. PLAN_SEED = 20261104 (cluster bootstrap over ids),
          20261105 (id-permutation null), 20261106 (no-play-variance parametric null),
          20261110 + s (plug-in recovery scenario s). Each unit is seeded from
          numpy.random.SeedSequence(seed).spawn(n)[index].

D-079 check per field (no linking, no re-identification):
  id            used only as the grouping key inside this table; never joined to anything
  nPlays, timesPlayed, dayNumber, designVersion, dataHdr, data: used as planned
  deviceType    read only for the carried stage 5 condition (descriptive distribution
                and a descriptive per-level tau_play); never linked
  age, isFemale, education, location, nativeLanguage, lifeSatisfaction, timeOfDay,
  _file, _record: never read beyond the header check
  depData       never loaded; no join of subjData to depData by id or by any field
"""
import os
import re
import json
import math
import time
import warnings

import numpy as np
import pandas as pd
from scipy import stats, optimize
import statsmodels.api as sm

import factoryplot

T0 = time.time()

# ----------------------------------------------------------------------------
# 1. Header constants (plan)
# ----------------------------------------------------------------------------
PLAN_SEED = 20261104
SEED_BOOT = PLAN_SEED
SEED_PERM = 20261105
SEED_PNULL = 20261106
SEED_REC0 = 20261110
DATA_PATH = "/data/gbe-risk-happiness/subjData.tsv"
VOCAB_PATH = "/job/vocabulary.csv"
GRID = np.round(np.arange(21) * 0.05, 2)
NG = len(GRID)
LB = 1e-8
LOG2PI = math.log(2.0 * math.pi)
B_FULL, K_FULL = 500, 200
B_SCALED, K_SCALED = 250, 100
PROJ_LIMIT = 1600.0          # plan Section 13 scale-down rule
LRT_CRIT = 2.71              # boundary mixture, alpha 0.05 (plan Section 9)
Z90 = stats.norm.ppf(0.95)
REC_SHARE = {0: 0.0, 1: 0.05, 2: 0.10, 3: 0.25, 4: 0.50, 5: 0.25,
             6: 0.0, 7: 0.0, 8: 0.0, 9: 0.0, 10: 0.0, 11: 0.0}
N_SCEN = len(REC_SHARE)
N_DIAG = 3                   # V2: S0 diagnostic variants d1-d3 (S0 seed stream)
SLIDER_MIN_RATINGS = 5       # fixed now for the unmoved-slider robustness refit

_s = os.environ.get("FACTORY_SANDBOX_S")
if _s is None:
    raise RuntimeError("environment variable FACTORY_SANDBOX_S is not set")
SANDBOX_S = float(_s)

np.seterr(divide="ignore", invalid="ignore")


def log(*a):
    print(f"[{time.time() - T0:8.1f}s]", *a, flush=True)


RES = {}


def put(name, value):
    if name in RES:
        raise RuntimeError(f"result name used twice: {name}")
    if not re.fullmatch(r"[A-Za-z0-9_.]+", name):
        raise RuntimeError(f"bad result name {name}")
    RES[name] = float(value)


_UNIT_NAMES = set()


def unit(name, fn):
    if name in _UNIT_NAMES:
        raise RuntimeError(f"unit name used twice: {name}")
    _UNIT_NAMES.add(name)
    return np.asarray(factoryplot.unit(name, fn), dtype=float).ravel()


# ----------------------------------------------------------------------------
# 2. Data integrity check
# ----------------------------------------------------------------------------
log("reading vocabulary")
voc = pd.read_csv(VOCAB_PATH, dtype=str, keep_default_na=False)
vocab = set(voc["label"].tolist())
PLAN_COLUMNS = ["id", "nPlays", "timesPlayed", "dayNumber", "designVersion",
                "dataHdr", "data", "deviceType"]
for c in PLAN_COLUMNS:
    if c not in vocab:
        raise RuntimeError(f"data integrity: vocabulary.csv has no label {c!r}")

log("reading", DATA_PATH)
tab = pd.read_csv(DATA_PATH, sep="\t", dtype=str, keep_default_na=False, na_filter=False)
header = list(tab.columns)
print("table header:", header)


def _norm(s):
    return re.sub(r"[\s_\-]", "", s).lower()


COL = {}
for c in PLAN_COLUMNS:
    exact = [h for h in header if h == c]
    variants = [h for h in header if h != c and _norm(h) == _norm(c)]
    print(f"expected column {c!r}: exact matches {exact}, non-exact variants {variants}")
    if len(exact) != 1 or variants:
        raise RuntimeError(f"data integrity failure for column {c!r}: expected exactly one exact "
                           f"match, found exact {exact} and variants {variants}")
    COL[c] = exact[0]

D079 = {
    "id": "grouping key inside subjData only; no join to depData or any other table",
    "nPlays": "count of plays per id; no linking",
    "timesPlayed": "play index (practice covariate, gaps); no linking",
    "dayNumber": "day gaps between plays of one id; no calendar date; no linking",
    "designVersion": "version group; no linking",
    "dataHdr": "column-position check only",
    "data": "trial inputs (cols 1,3,4,5,7,8,11) and ratings (col 10); no linking",
    "deviceType": "descriptive distribution and per-level fits (carried condition); no linking",
}
for k, v in D079.items():
    print(f"D-079 check, field {k}: used as {v}; no re-identification")
print("D-079 check: depData never loaded; age, isFemale, education, location, nativeLanguage, "
      "lifeSatisfaction, timeOfDay, _file, _record not read beyond the header")
put("d079_n_fields_checked", len(D079))

has_download_date = int(any(_norm(h) == "downloaddate" for h in header))
print("downloadDate in table header:", bool(has_download_date),
      "(PDF line 36 documents it; the reader has no such field)")
print("lifeSatisfaction in header but not in the PDF field table; not used (plan Section 2)")

# dataHdr gate (stage 5): happiness column and trial input columns must exist
hdr_values = sorted(set(tab[COL["dataHdr"]].tolist()))
if len(hdr_values) != 1:
    raise RuntimeError(f"data integrity: dataHdr is not the same in all rows ({len(hdr_values)} values)")
hdr = json.loads(hdr_values[0])
hdr = [h[0] if isinstance(h, list) and len(h) > 0 else h for h in hdr]
EXPECT_HDR = {1: "nTrial", 3: "certainValue", 4: "winValue", 5: "loseValue",
              7: "choseRisky", 8: "outcome", 10: "happiness", 11: "startValue"}
for pos, name in EXPECT_HDR.items():
    found = hdr[pos - 1] if len(hdr) >= pos else None
    print(f"dataHdr column {pos}: expected {name!r}, found {found!r}")
    if found != name:
        raise RuntimeError(f"stage 5 gate: dataHdr column {pos} expected {name!r}, found {found!r}; "
                           f"B20 stops")

# columns of the 30x15 matrix kept (0-based): 1,3,4,5,7,8,10,11 (1-based)
NEED = [0, 2, 3, 4, 6, 7, 9, 10]
TN, SAFE, WIN, LOSS, CHO, OUT, HAP, CUR = range(8)


def jload(s):
    s = s.strip()
    if s == "":
        return None
    return json.loads(s.replace("null", "NaN"))


def flat_list(s):
    o = jload(s)
    if o is None:
        return []
    return np.asarray(o, dtype=float).ravel().tolist()


def parse_plays(s):
    o = jload(s)
    if o is None or not isinstance(o, list) or len(o) == 0:
        return []
    multi = any(isinstance(e, list) and len(e) > 0 and isinstance(e[0], list) for e in o)
    plays = o if multi else [o]
    out = []
    for p in plays:
        try:
            m = np.asarray(p, dtype=float)
        except (ValueError, TypeError):
            out.append(None)
            continue
        if m.shape == (15, 30):
            m = m.T
        if m.shape != (30, 15):
            out.append(None)
            continue
        out.append(m[:, NEED])
    return out


log("parsing per-play fields")
c_id = tab[COL["id"]].to_numpy()
c_np = tab[COL["nPlays"]].to_numpy()
c_tp = tab[COL["timesPlayed"]].to_numpy()
c_dn = tab[COL["dayNumber"]].to_numpy()
c_dv = tab[COL["designVersion"]].to_numpy()
c_data = tab[COL["data"]].to_numpy()
c_dev = tab[COL["deviceType"]].to_numpy()
n_rows = len(tab)
row_id = np.array([float(x) for x in c_id])
if len(np.unique(row_id)) != n_rows:
    raise RuntimeError("data integrity: id is not unique per row")
nplays_col = np.array([float(x) for x in c_np])

l_row, l_tp, l_dn, l_dv, l_mat = [], [], [], [], []
n_nplays_mismatch = 0
for r in range(n_rows):
    tp = flat_list(c_tp[r])
    dn = flat_list(c_dn[r])
    dv = flat_list(c_dv[r])
    plays = parse_plays(c_data[r])
    L = len(plays)
    if not (len(tp) == L and len(dn) == L and len(dv) == L):
        raise RuntimeError(f"data integrity: row {r}: per-play lengths differ: data {L}, "
                           f"timesPlayed {len(tp)}, dayNumber {len(dn)}, designVersion {len(dv)}")
    if L != nplays_col[r]:
        n_nplays_mismatch += 1
    for j in range(L):
        l_row.append(r)
        l_tp.append(tp[j])
        l_dn.append(dn[j])
        l_dv.append(dv[j])
        l_mat.append(plays[j])
del tab, c_data

a_row = np.array(l_row, dtype=int)
a_tp = np.array(l_tp, dtype=float)
a_dn = np.array(l_dn, dtype=float)
a_dv = np.array(l_dv, dtype=float)
order0 = np.lexsort((a_tp, a_row))
a_row, a_tp, a_dn, a_dv = a_row[order0], a_tp[order0], a_dn[order0], a_dv[order0]
P_ALL = len(a_row)
ARR = np.full((P_ALL, 30, 8), np.nan)
shape_ok = np.zeros(P_ALL, dtype=bool)
for j_new, j_old in enumerate(order0):
    m = l_mat[j_old]
    if m is not None:
        ARR[j_new] = m
        shape_ok[j_new] = True
del l_mat, l_row, l_tp, l_dn, l_dv
log(f"rows (ids) {n_rows}, plays {P_ALL}, plays with a 30x15 matrix {int(shape_ok.sum())}")

# ----------------------------------------------------------------------------
# 3. Units and counts
# ----------------------------------------------------------------------------
put("n_ids_explore", n_rows)
put("n_ids_1play", int(np.sum(nplays_col == 1)))
put("n_ids_2plus", int(np.sum(nplays_col >= 2)))
put("n_ids_3plus", int(np.sum(nplays_col >= 3)))
put("n_ids_5plus", int(np.sum(nplays_col >= 5)))
put("n_ids_10plus", int(np.sum(nplays_col >= 10)))
put("n_plays_explore", P_ALL)
put("n_ids_nplays_mismatch", n_nplays_mismatch)
put("has_download_date", has_download_date)
tn_ok = np.all(ARR[:, :, TN] == np.arange(1, 31)[None, :], axis=1)
put("n_plays_trialnum_mismatch", int(np.sum(shape_ok & ~tn_ok)))

# day gaps and same-day repeats over all explore plays (stage 5 item)
same_row = a_row[1:] == a_row[:-1]
gaps_all = (a_dn[1:] - a_dn[:-1])[same_row]
put("n_consec_pairs_all", len(gaps_all))
put("n_same_day_pairs_all", int(np.sum(gaps_all == 0)))
put("day_gap_all_median", float(np.median(gaps_all)) if len(gaps_all) else 0.0)

# version group
grp_all = np.full(P_ALL, -1, dtype=int)
dv_int = np.isfinite(a_dv) & (a_dv == np.round(a_dv))
grp_all[dv_int & np.isin(a_dv, [1, 2])] = 0
grp_all[dv_int & np.isin(a_dv, [3, 4, 5])] = 1
# design switch over all plays (descriptive)
g_any = np.zeros((n_rows, 2), dtype=int)
for g in (0, 1):
    np.add.at(g_any[:, g], a_row[grp_all == g], 1)
put("n_ids_mixed_allplays", int(np.sum((g_any[:, 0] > 0) & (g_any[:, 1] > 0))))

# outcome: column 8, safe value (column 3) if NaN on a safe choice
outc = ARR[:, :, OUT].copy()
safe_choice = ARR[:, :, CHO] == 0
put("n_trials_safe", int(np.sum(safe_choice & shape_ok[:, None])))
put("n_trials_safe_col8_nan", int(np.sum(safe_choice & np.isnan(outc))))
put("n_trials_safe_col8_eq_col3", int(np.sum(safe_choice & (outc == ARR[:, :, SAFE]))))
fill = safe_choice & np.isnan(outc)
outc[fill] = ARR[:, :, SAFE][fill]

scale = np.zeros(2)
for g in (0, 1):
    v = ARR[(grp_all == g) & shape_ok][:, :, OUT].ravel()
    v = v[np.isfinite(v)]
    if len(v) < 2:
        raise RuntimeError(f"cannot compute scale for version group {g + 1}: no outcomes")
    scale[g] = float(np.std(v, ddof=1))
put("scale_g1", scale[0])
put("scale_g2", scale[1])
o_s = outc / np.where(grp_all >= 0, scale[np.maximum(grp_all, 0)], np.nan)[:, None]

hap = ARR[:, :, HAP]
cur_raw = ARR[:, :, CUR]
rated_all = np.isfinite(hap)


def build(idx, rmask):
    """Per-play arrays at rated trials (compacted), F for every grid gamma."""
    n = rmask.sum(1)
    R = int(max(n.max(), 1))
    order = np.argsort(~rmask, axis=1, kind="stable")[:, :R]
    Mk = (np.arange(R)[None, :] < n[:, None]).astype(float)
    Y = np.where(Mk > 0, np.take_along_axis(hap[idx], order, 1), 0.0)
    T = np.where(Mk > 0, order / 29.0, 0.0)
    g = grp_all[idx]
    cu = np.take_along_axis(cur_raw[idx], order, 1)
    C = np.where((g[:, None] == 1) & (Mk > 0), (cu - 50.0) / 25.0, 0.0)
    C = np.where(np.isfinite(C), C, 0.0)
    o = o_s[idx]
    first = order == 0
    Fr = np.empty((NG, len(idx), R))
    for gi, gam in enumerate(GRID):
        acc = np.zeros(len(idx))
        Ff = np.empty((len(idx), 30))
        for t in range(30):
            acc = gam * acc + o[:, t]
            Ff[:, t] = acc
        Fg = np.take_along_axis(Ff, order, 1)
        Fg = np.where(first, 0.0, Fg)
        Fr[gi] = np.where(Mk > 0, Fg, 0.0)
    return dict(Fr=Fr, Y=Y, T=T, C=C, Mk=Mk, grp=g, order=order, n=n)


def common_checks(bb, min_n):
    """Common play set for the gamma argmax: finite F and var(F) > 0 at every grid gamma."""
    n = bb["n"]
    Fr = bb["Fr"]
    finite = np.isfinite(Fr).all(axis=(0, 2))
    Fz = np.where(np.isfinite(Fr), Fr, 0.0)
    sF = Fz.sum(2)
    sFF = (Fz * Fz).sum(2)
    det = n * sFF - sF ** 2
    varpos = (det / np.maximum(n, 1) ** 2 > 1e-12).all(0)
    return finite & varpos & (n >= min_n)


def alt_checks(bb, min_n):
    """SENSITIVITY reading (earlier analyst rule): SSR of rating on [1, F] only, > 1e-8 at
    every grid gamma, on top of the common set."""
    n = bb["n"]
    Fz = np.where(np.isfinite(bb["Fr"]), bb["Fr"], 0.0)
    sF = Fz.sum(2)
    sFF = (Fz * Fz).sum(2)
    det = n * sFF - sF ** 2
    Y = bb["Y"]
    sy = Y.sum(1)
    syy = (Y * Y).sum(1)
    sFy = np.einsum("gpr,pr->gp", Fz, Y)
    ssr = syy - (sFF * sy ** 2 - 2.0 * sF * sy * sFy + n * sFy ** 2) / det
    ssr_ok = (ssr > 1e-8).all(0)
    return common_checks(bb, min_n) & ssr_ok


def constant_rating(bb):
    n = np.maximum(bb["n"], 1)
    Y = bb["Y"]
    sst = (Y * Y).sum(1) - Y.sum(1) ** 2 / n
    return sst <= 1e-9


def subset_bb(bb, keep):
    out = {}
    for k, v in bb.items():
        out[k] = v[:, keep] if k == "Fr" else v[keep]
    return out


# ----------------------------------------------------------------------------
# Stage A machinery (defined before the validity rule, which uses it; V1)
# ----------------------------------------------------------------------------
class StageA:
    def __init__(self, Fr, T, C, Mk, grp, rho=0.0):
        self.Fr, self.T, self.C, self.Mk, self.grp = Fr, T, C, Mk, grp
        self.P = Mk.shape[0]
        self.ar = np.arange(self.P)
        n = Mk.sum(1)
        self.n = n
        self.sF = Fr.sum(2)
        self.sFF = (Fr * Fr).sum(2)
        self.sFT = (Fr * T[None]).sum(2)
        self.sFC = (Fr * C[None]).sum(2)
        self.sT = T.sum(1)
        self.sC = C.sum(1)
        sTT = (T * T).sum(1)
        sCC = (C * C).sum(1)
        sTC = (T * C).sum(1)
        det = n * self.sFF - self.sF ** 2
        self.i00 = self.sFF / det
        self.i01 = -self.sF / det
        self.i11 = n / det
        i00, i01, i11 = self.i00, self.i01, self.i11
        sT, sC, sFT, sFC = self.sT, self.sC, self.sFT, self.sFC
        self.RTT = sTT - (i00 * sT ** 2 + 2 * i01 * sT * sFT + i11 * sFT ** 2)
        self.RTC = sTC - (i00 * sT * sC + i01 * (sT * sFC + sFT * sC) + i11 * sFT * sFC)
        self.RCC = sCC - (i00 * sC ** 2 + 2 * i01 * sC * sFC + i11 * sFC ** 2)
        if rho == 0.0:
            self.v00, self.v11 = i00, i11
        else:
            R = Mk.shape[1]
            kk = np.arange(R)
            Psi = rho ** np.abs(kk[:, None] - kk[None, :])
            MP = Mk @ Psi
            A00 = (MP * Mk).sum(1)
            A01 = np.einsum("pk,gpk->gp", MP, Fr)
            A11 = ((Fr @ Psi) * Fr).sum(2)
            self.v00 = i00 ** 2 * A00 + 2 * i00 * i01 * A01 + i01 ** 2 * A11
            self.v11 = i01 ** 2 * A00 + 2 * i01 * i11 * A01 + i11 ** 2 * A11

    def ystats(self, Y):
        sy = Y.sum(1)
        syy = (Y * Y).sum(1)
        sTy = (self.T * Y).sum(1)
        sCy = (self.C * Y).sum(1)
        sFy = np.einsum("gpr,pr->gp", self.Fr, Y)
        i00, i01, i11 = self.i00, self.i01, self.i11
        sT, sC, sFT, sFC = self.sT, self.sC, self.sFT, self.sFC
        RTy = sTy - (i00 * sT * sy + i01 * (sT * sFy + sFT * sy) + i11 * sFT * sFy)
        RCy = sCy - (i00 * sC * sy + i01 * (sC * sFy + sFC * sy) + i11 * sFC * sFy)
        Ryy = syy - (i00 * sy ** 2 + 2 * i01 * sy * sFy + i11 * sFy ** 2)
        return dict(Y=Y, sy=sy, syy=syy, sFy=sFy, RTy=RTy, RCy=RCy, Ryy=Ryy)

    def at(self, ys, gi, wt2, c2):
        """Per-play estimates at given group gamma indices gi and common wt2, c2 (per group).
        SSR_p includes the common terms wt_g*T and c*C (plan Section 4, line 48)."""
        gi = np.asarray(gi, dtype=int)
        gp = gi[self.grp]
        ar = self.ar
        wtp = np.asarray(wt2, dtype=float)[self.grp]
        cp = np.asarray(c2, dtype=float)[self.grp]
        ssr_raw = (ys["Ryy"][gp, ar] - 2.0 * (wtp * ys["RTy"][gp, ar] + cp * ys["RCy"][gp, ar])
                   + wtp ** 2 * self.RTT[gp, ar] + 2.0 * wtp * cp * self.RTC[gp, ar]
                   + cp ** 2 * self.RCC[gp, ar])
        ssr = np.maximum(ssr_raw, 1e-10)
        zy0 = ys["sy"] - wtp * self.sT - cp * self.sC
        zy1 = ys["sFy"][gp, ar] - wtp * self.sFT[gp, ar] - cp * self.sFC[gp, ar]
        i00, i01, i11 = self.i00[gp, ar], self.i01[gp, ar], self.i11[gp, ar]
        w0 = i00 * zy0 + i01 * zy1
        wf = i01 * zy0 + i11 * zy1
        sig2 = ssr / (self.n - 2.0)
        return dict(gp=gp, wtp=wtp, cp=cp, w0=w0, wf=wf, sig2=sig2, ssr=ssr, ssr_raw=ssr_raw,
                    s2w0=sig2 * self.v00[gp, ar], s2wf=sig2 * self.v11[gp, ar])

    def fit(self, ys, m, cursor=True, fixed_gi=None):
        gi = np.zeros(2, dtype=int)
        defined = np.zeros(2, dtype=bool)
        wt_g = np.zeros((2, NG))
        c_g = np.zeros((2, NG))
        sels = []
        for g in (0, 1):
            sel = (self.grp == g) & (m > 0)
            sels.append(sel)
            if not sel.any():
                continue
            defined[g] = True
            mm = m[sel]
            ATT = self.RTT[:, sel] @ mm
            ATy = ys["RTy"][:, sel] @ mm
            if g == 1 and cursor:
                ATC = self.RTC[:, sel] @ mm
                ACC = self.RCC[:, sel] @ mm
                ACy = ys["RCy"][:, sel] @ mm
                det = ATT * ACC - ATC ** 2
                wt_g[g] = (ACC * ATy - ATC * ACy) / det
                c_g[g] = (ATT * ACy - ATC * ATy) / det
            else:
                wt_g[g] = ATy / ATT
        if fixed_gi is None:
            wtP = wt_g[self.grp].T
            cP = c_g[self.grp].T
            SSR = (ys["Ryy"] - 2.0 * (wtP * ys["RTy"] + cP * ys["RCy"]) + wtP ** 2 * self.RTT
                   + 2.0 * wtP * cP * self.RTC + cP ** 2 * self.RCC)
            SSR = np.maximum(SSR, 1e-10)
            prof = -(self.n / 2.0) * np.log(SSR / self.n)
            for g in (0, 1):
                if defined[g]:
                    tot = prof[:, sels[g]] @ m[sels[g]]
                    gi[g] = int(np.argmax(tot))
        else:
            gi = np.asarray(fixed_gi, dtype=int).copy()
        wt2 = wt_g[[0, 1], gi]
        c2 = c_g[[0, 1], gi]
        out = self.at(ys, gi, wt2, c2)
        out.update(gi=gi, defined=defined,
                   gamma=np.where(defined, GRID[gi], np.nan),
                   wt=np.where(defined, wt2, np.nan),
                   c=np.where(defined, c2, np.nan))
        return out

    def resid(self, ys, r):
        F = self.Fr[r["gp"], self.ar]
        e = (ys["Y"] - r["wtp"][:, None] * self.T - r["cp"][:, None] * self.C
             - r["w0"][:, None] - r["wf"][:, None] * F)
        return e * self.Mk


def literal_valid(bb, min_n):
    """PRIMARY validity reading (V1): common set for the gamma argmax, then SSR_p (common terms
    removed) > 1e-8 at the selected gamma. Returns (common mask, valid mask, n failing at the
    selected gamma, first-pass gamma per group)."""
    com = common_checks(bb, min_n)
    if not com.any():
        raise RuntimeError("validity: no play in the common set")
    b1 = subset_bb(bb, com)
    sa = StageA(b1["Fr"], b1["T"], b1["C"], b1["Mk"], b1["grp"], 0.0)
    r = sa.fit(sa.ystats(b1["Y"]), np.ones(sa.P), cursor=True)
    ok_sel = r["ssr_raw"] > 1e-8
    keep = com.copy()
    keep[np.flatnonzero(com)[~ok_sel]] = False
    return com, keep, int(np.sum(~ok_sel)), r["gamma"].copy()


# ----------------------------------------------------------------------------
# Validity rule (plan Section 4). PRIMARY = plan-literal reading (V1); SENSITIVITY = earlier
# analyst reading (SSR on [1, F] at all grid gammas). Neither was chosen by its H1 value.
# ----------------------------------------------------------------------------
cand = np.flatnonzero(shape_ok & (grp_all >= 0) & (rated_all.sum(1) >= 10))
log(f"candidate plays {len(cand)}; building per-play arrays")
BB_C = build(cand, rated_all[cand])
const_c = constant_rating(BB_C)
put("n_plays_constant_rating", int(const_c.sum()))
COM_C, OK_LIT, n_fail_sel, gamma_pass1 = literal_valid(BB_C, 10)
OK_ALT = alt_checks(BB_C, 10)
put("n_plays_fail_common_set", int(np.sum(~COM_C)))
put("n_plays_fail_ssr_selected_gamma", n_fail_sel)
put("valsel_gamma_g1_pass1", gamma_pass1[0])
put("valsel_gamma_g2_pass1", gamma_pass1[1])
put("n_plays_constant_rating_valid", int(np.sum(const_c & OK_LIT)))
put("valalt_n_plays_valid", int(OK_ALT.sum()))
lit_only = OK_LIT & ~OK_ALT
alt_only = OK_ALT & ~OK_LIT
put("valdiff_n_plays_lit_only", int(lit_only.sum()))
put("valdiff_n_plays_alt_only", int(alt_only.sum()))
put("valdiff_n_plays_lit_only_constant", int(np.sum(lit_only & const_c)))
MAX_LOG = 20
for lab, msk in (("valid under plan-literal rule only", lit_only),
                 ("valid under analyst [1,F] rule only", alt_only)):
    print(f"validity difference ({lab}): {int(msk.sum())} plays; first {MAX_LOG} listed")
    for j in np.flatnonzero(msk)[:MAX_LOG]:
        pa = cand[j]
        print(f"validity difference ({lab}): id {row_id[a_row[pa]]:.0f}, timesPlayed {a_tp[pa]:.0f}, "
              f"designVersion {a_dv[pa]:.0f}, constant rating {bool(const_c[j])}")

v_all = cand[OK_LIT]                     # all-play indices of valid plays (sorted by row, tp)
BB = subset_bb(BB_C, OK_LIT)
CONST_V = const_c[OK_LIT]                # W2: constant-rating flag per valid play
ALT_VA = cand[OK_ALT]
ALT_BB = subset_bb(BB_C, OK_ALT)
del BB_C
put("n_plays_valid", len(v_all))
put("n_plays_excluded", P_ALL - len(v_all))
put("n_ratings_cursor_nan_g2",
    int(np.sum(rated_all[v_all] & np.isnan(cur_raw[v_all]) & (grp_all[v_all] == 1)[:, None])))

v_row = a_row[v_all]
v_grp = grp_all[v_all]
v_tp = a_tp[v_all]
v_dn = a_dn[v_all]
v_dv = a_dv[v_all]
cnt_g = np.zeros((n_rows, 2), dtype=int)
for g in (0, 1):
    np.add.at(cnt_g[:, g], v_row[v_grp == g], 1)
nvalid = cnt_g.sum(1)
mixed_row = (cnt_g[:, 0] > 0) & (cnt_g[:, 1] > 0)
prim_row = (nvalid >= 2) & ~mixed_row
put("n_ids_mixed", int(mixed_row.sum()))
print("design-switch ids (valid plays in both groups) are dropped from the primary sample (plan 3)")

# primary sample (plays sorted by row then timesPlayed)
pv = np.flatnonzero(prim_row[v_row])     # positions in the valid arrays
p_all = v_all[pv]                        # all-play indices
p_row = v_row[pv]
p_grp = v_grp[pv]
p_tp = v_tp[pv]
p_dn = v_dn[pv]
p_dv = v_dv[pv]
p_logtp = np.log(p_tp)
uniq_rows, p_idc = np.unique(p_row, return_inverse=True)
Ni = len(uniq_rows)
Pp = len(pv)
pid_grp = np.zeros(Ni, dtype=int)
pid_grp[p_idc] = p_grp
pid_nplays = np.bincount(p_idc, minlength=Ni)
max_tp_row = np.full(n_rows, -np.inf)
np.maximum.at(max_tp_row, a_row, a_tp)
n_missing_row = max_tp_row - nplays_col
pid_nmiss = n_missing_row[uniq_rows]
put("n_ids_primary", Ni)
put("n_plays_primary", Pp)
put("n_ids_g1", int(np.sum(pid_grp == 0)))
put("n_ids_g2", int(np.sum(pid_grp == 1)))
put("n_ids_no_gaps", int(np.sum(pid_nmiss == 0)))
log(f"primary sample: ids {Ni} (G1 {int(np.sum(pid_grp == 0))}, G2 {int(np.sum(pid_grp == 1))}), "
    f"plays {Pp}")
if Ni < 3 or np.sum(pid_grp == 0) < 2 or np.sum(pid_grp == 1) < 2:
    raise RuntimeError("primary sample too small for the planned fits (need ids in both groups)")


def pos_in_block(sorted_ids):
    n = len(sorted_ids)
    start = np.r_[True, sorted_ids[1:] != sorted_ids[:-1]]
    idx = np.arange(n)
    first = np.maximum.accumulate(np.where(start, idx, 0))
    return idx - first


p_pos = pos_in_block(p_idc)
ONES_V = np.ones(len(v_all))
PPOS_OF_V = np.full(len(v_all), -1, dtype=int)
PPOS_OF_V[pv] = np.arange(len(pv))


def strata_of(cg):
    """Bootstrap strata over ids with any valid play (F1): 0/1 primary ids in G1/G2,
    2/3 single-valid-play ids in G1/G2, 4 design-switch ids."""
    nv = cg.sum(1)
    mx = (cg[:, 0] > 0) & (cg[:, 1] > 0)
    pr = (nv >= 2) & ~mx
    rg = np.where(cg[:, 1] > 0, 1, 0)
    st = np.full(n_rows, -1, dtype=int)
    st[pr] = rg[pr]
    sg = nv == 1
    st[sg] = 2 + rg[sg]
    st[mx] = 4
    return [np.flatnonzero(st == s) for s in range(5)]


STRATA = strata_of(cnt_g)
for s in range(5):
    put(f"boot_stratum{s}_n_ids", len(STRATA[s]))
print("bootstrap strata (ids):", [len(x) for x in STRATA])

# unmoved slider (carried stage 5 condition; also feeds scenario S11, F4)
rated_v = rated_all[v_all]
hap_v = hap[v_all]
cstart_v = np.where(np.isnan(cur_raw[v_all]) & (v_grp == 0)[:, None], 50.0, cur_raw[v_all])
unmoved_v = rated_v & (hap_v == cstart_v)
rated_p = rated_v[pv]
unmoved_p = unmoved_v[pv]
put("slider_share_ratings_at_start", float(unmoved_p.sum() / rated_p.sum()))
SLIDER_MEAN = np.zeros(2)
for g in (0, 1):
    SLIDER_MEAN[g] = float(unmoved_p[p_grp == g].sum() / rated_p[p_grp == g].sum())
    put(f"slider_share_ratings_at_start_g{g + 1}", SLIDER_MEAN[g])
put("slider_median_per_play", float(np.median(unmoved_p.sum(1))))
if not (np.all(SLIDER_MEAN > 0) and np.all(SLIDER_MEAN < 1)):
    raise RuntimeError(f"S11 needs observed slider shares strictly inside (0, 1), found {SLIDER_MEAN}")


def r1_pooled(e):
    num = np.sum(e[:, 1:] * e[:, :-1])
    den = np.sum(e * e)
    return float(num / den)


# ----------------------------------------------------------------------------
# Stage B machinery
# ----------------------------------------------------------------------------
def _ll(t2, tpv, th, s2, X, idc, n_ids, wi, wp):
    d = tpv + s2
    w = 1.0 / d
    S = np.bincount(idc, w, n_ids)
    den = 1.0 + t2 * S
    wX = X * w[:, None]
    k = X.shape[1]
    Sx = np.empty((n_ids, k))
    for j in range(k):
        Sx[:, j] = np.bincount(idc, wX[:, j], n_ids)
    Sy = np.bincount(idc, w * th, n_ids)
    fac = wi * t2 / den
    wXp = wX * wp[:, None]
    XtVX = wXp.T @ X - (Sx * fac[:, None]).T @ Sx
    XtVy = wXp.T @ th - (Sx * fac[:, None]).T @ Sy
    beta = np.linalg.solve(XtVX, XtVy)
    r = th - X @ beta
    Q = np.bincount(idc, w * r, n_ids)
    quad = np.sum(wp * w * r * r) - np.sum(fac * Q * Q)
    logdet = np.sum(wp * np.log(d)) + np.sum(wi * np.log(den))
    ll = -0.5 * (logdet + quad + np.sum(wp) * LOG2PI)
    return ll, beta, S, den, Q


def fit_ml(th, s2, X, idc, n_ids, wi=None, pg=None, n_pg=1, fixed=(), start=None):
    if wi is None:
        wi = np.ones(n_ids)
    wp = wi[idc]
    if pg is None:
        pg = np.zeros(len(th), dtype=int)
    sw = float(wp.sum())
    mu = float(np.sum(wp * th) / sw)
    v = max(float(np.sum(wp * (th - mu) ** 2) / sw), 1e-6)
    free = [j for j in range(n_pg) if j not in fixed]
    lo, hi = math.log(LB), math.log(1e3 * v + 1.0)
    if start is None:
        p0 = [math.log(0.4 * v)] + [math.log(0.2 * v)] * len(free)
    else:
        t2s, tps = start
        tps = np.atleast_1d(tps)
        p0 = [math.log(max(t2s, LB))] + [math.log(max(float(tps[min(j, len(tps) - 1)]), LB))
                                         for j in free]
    p0 = np.clip(np.array(p0, dtype=float), lo, hi)

    def unpack(p):
        tpg = np.full(n_pg, LB)
        if free:
            tpg[free] = np.exp(p[1:])
        return math.exp(p[0]), tpg

    def nll(p):
        t2, tpg = unpack(p)
        return -_ll(t2, tpg[pg], th, s2, X, idc, n_ids, wi, wp)[0] / sw

    res = optimize.minimize(nll, p0, method="L-BFGS-B", bounds=[(lo, hi)] * len(p0))
    t2, tpg = unpack(res.x)
    ll, beta, S, den, Q = _ll(t2, tpg[pg], th, s2, X, idc, n_ids, wi, wp)
    return dict(t2=t2, tp=tpg, beta=beta, ll=ll, S=S, den=den, Q=Q, ok=bool(res.success))


def fit_mom(th, s2, X, idc, n_ids, tpk, wi=None):
    if wi is None:
        wi = np.ones(n_ids)
    o = np.lexsort((tpk, idc))
    i_s, th_s, s2_s = idc[o], th[o], s2[o]
    same = i_s[1:] == i_s[:-1]
    d = (th_s[1:] - th_s[:-1])[same]
    ss = (s2_s[1:] + s2_s[:-1])[same]
    wpair = wi[i_s[1:][same]]
    tp = max(float(np.sum(wpair * (d * d - ss) / 2.0) / np.sum(wpair)), LB)
    wp = wi[idc]
    beta_ols = np.linalg.solve((X * wp[:, None]).T @ X, (X * wp[:, None]).T @ th)
    c = th - X @ beta_ols
    sc = np.bincount(idc, c, n_ids)
    scc = np.bincount(idc, c * c, n_ids)
    nn = np.bincount(idc, minlength=n_ids).astype(float)
    okk = (nn >= 2) & (wi > 0)
    cross = (sc[okk] ** 2 - scc[okk]) / (nn[okk] * (nn[okk] - 1))
    t2 = max(float(np.sum(wi[okk] * cross) / np.sum(wi[okk])), LB)
    ll, beta, S, den, Q = _ll(t2, np.full(len(th), tp), th, s2, X, idc, n_ids, wi, wp)
    return dict(t2=t2, tp=np.array([tp]), beta=beta, ll=ll, S=S, den=den, Q=Q, ok=True)


def Xfor(logtp, g2=None):
    cols = [np.ones_like(logtp), logtp]
    if g2 is not None and np.min(g2) != np.max(g2):
        cols.append(np.asarray(g2, dtype=float))
    return np.column_stack(cols)


def make_samp(sel, key=None, pooled=True, tpk=None, logtp=None, g2=None):
    plays = np.flatnonzero(sel)
    k = (p_idc if key is None else key)[plays]
    u, inv = np.unique(k, return_inverse=True)
    lt = (p_logtp if logtp is None else logtp)[plays]
    gg = (p_grp if g2 is None else g2)[plays]
    X = Xfor(lt, gg if pooled else None)
    return dict(plays=plays, idc=inv, n_ids=len(u), ukeys=u,
                tpk=(p_tp if tpk is None else tpk)[plays], X=X)


def samp_gen(sel, key, logtp, grp, tpk, pooled=True):
    """As make_samp, with every per-play array given explicitly (X1: analyst-reading samples)."""
    plays = np.flatnonzero(sel)
    u, inv = np.unique(key[plays], return_inverse=True)
    X = Xfor(logtp[plays], grp[plays] if pooled else None)
    return dict(plays=plays, idc=inv, n_ids=len(u), ukeys=u, tpk=tpk[plays], X=X)


CFG ={"rho": 0.0, "m_w0": "ml", "m_wf": "ml"}


def est(method, th, s2, S, wi=None, start=None, pg=None, n_pg=1, fixed=()):
    if method == "ml":
        return fit_ml(th, s2, S["X"], S["idc"], S["n_ids"], wi, pg, n_pg, fixed, start)
    return fit_mom(th, s2, S["X"], S["idc"], S["n_ids"], S["tpk"], wi)


def derive(f, med_s2):
    t2 = f["t2"]
    tp = float(f["tp"][0])
    undef = (t2 <= LB * 1.5) and (tp <= LB * 1.5)
    icc = 0.0 if undef else t2 / (t2 + tp)
    return dict(icc=icc, icc_obs=t2 / (t2 + tp + med_s2), excess=tp / (tp + med_s2),
                share=1.0 - icc, tp_sd=math.sqrt(tp), tid_sd=math.sqrt(t2), undef=float(undef))


def eb(f):
    return f["t2"] * f["Q"] / f["den"], f["t2"] / f["den"]


def wmedian(x, w):
    sel = w > 0
    x, w = x[sel], w[sel]
    o = np.argsort(x, kind="stable")
    cw = np.cumsum(w[o])
    return float(x[o][np.searchsorted(cw, 0.5 * cw[-1])])


def lrt_p(lr):
    return float(0.5 * stats.chi2.sf(lr, 1)) if lr > 0 else 1.0


def bh(p):
    p = np.asarray(p, dtype=float)
    n = len(p)
    o = np.argsort(p)
    ranked = p[o] * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(n)
    out[o] = np.minimum(adj, 1.0)
    return out


CORR_RANGE_TOL = 1e-9        # Y2: a range at or below this over the draws counts as no variation


def safe_corr(a, b):
    """Pearson r and an undefined flag. Degenerate-data guard only, not a branch on a result."""
    if np.ptp(a) <= CORR_RANGE_TOL or np.ptp(b) <= CORR_RANGE_TOL:
        return 0.0, 1.0
    return float(np.corrcoef(a, b)[0, 1]), 0.0


def n_distinct(x):
    """Y3: number of distinct values over the draws (rounded, so float noise does not count)."""
    return int(len(np.unique(np.round(x, 9))))


# ----------------------------------------------------------------------------
# Stage A on real data
# ----------------------------------------------------------------------------
def make_stageA(rho):
    sa_all = StageA(BB["Fr"], BB["T"], BB["C"], BB["Mk"], BB["grp"], rho)
    sa_prim = StageA(BB["Fr"][:, pv], BB["T"][pv], BB["C"][pv], BB["Mk"][pv], BB["grp"][pv], rho)
    return sa_all, sa_prim


PER_PLAY = ("gp", "wtp", "cp", "w0", "wf", "sig2", "ssr", "ssr_raw", "s2w0", "s2wf")


def restrict(r, idx):
    """Keep the common Stage A parameters, slice the per-play arrays."""
    out = dict(r)
    for k in PER_PLAY:
        out[k] = r[k][idx]
    return out


def stageA_point():
    """F1: gamma, wt, c from all valid plays of each group; per-play estimates for all."""
    full = SA_all.fit(YS_all, ONES_V, cursor=True)
    return full, restrict(full, pv)


log("Stage A on real data (all valid plays of each version group)")
SA_all, SA_prim = make_stageA(0.0)
YS_all = SA_all.ystats(BB["Y"])
YS_prim = SA_prim.ystats(BB["Y"][pv])
ONES_P = np.ones(Pp)
RA_FULL, RA = stageA_point()
log(f"gamma G1 {RA['gamma'][0]}, G2 {RA['gamma'][1]}; wt {RA['wt']}; c_G2 {RA['c'][1]}")

S_pool = make_samp(np.ones(Pp, dtype=bool))
S_g1 = make_samp(p_grp == 0, pooled=False)
S_g2 = make_samp(p_grp == 1, pooled=False)


def stageB_pair(r, S, wi=None, starts=(None, None), m_w0=None, m_wf=None):
    m_w0 = CFG["m_w0"] if m_w0 is None else m_w0
    m_wf = CFG["m_wf"] if m_wf is None else m_wf
    pl = S["plays"]
    f0 = est(m_w0, r["w0"][pl], r["s2w0"][pl], S, wi, starts[0])
    f1 = est(m_wf, r["wf"][pl], r["s2wf"][pl], S, wi, starts[1])
    return f0, f1


log("initial Stage B ML fits (primary)")
F0_init, F1_init = stageB_pair(RA, S_pool, m_w0="ml", m_wf="ml")
t_fit0 = time.time()
_ = fit_ml(RA["w0"], RA["s2w0"], S_pool["X"], S_pool["idc"], S_pool["n_ids"])
T_FIT = time.time() - t_fit0


# ----------------------------------------------------------------------------
# Validity SENSITIVITY context (earlier analyst reading, V1): own valid set, own Stage A on
# all its valid plays, own primary sample and strata. Pooled H1-H4 numbers and their cluster
# bootstrap only (no parametric or permutation null under this reading).
# ----------------------------------------------------------------------------
def make_ctx(va, bb, rho):
    sa = StageA(bb["Fr"], bb["T"], bb["C"], bb["Mk"], bb["grp"], rho)
    ys = sa.ystats(bb["Y"])
    vr = a_row[va]
    vg = grp_all[va]
    cg = np.zeros((n_rows, 2), dtype=int)
    for g in (0, 1):
        np.add.at(cg[:, g], vr[vg == g], 1)
    nv = cg.sum(1)
    mx = (cg[:, 0] > 0) & (cg[:, 1] > 0)
    pr = (nv >= 2) & ~mx
    pvx = np.flatnonzero(pr[vr])
    ur, idc = np.unique(vr[pvx], return_inverse=True)
    gg = vg[pvx]
    gid = np.zeros(len(ur), dtype=int)
    gid[idc] = gg
    if len(ur) < 3 or np.sum(gid == 0) < 2 or np.sum(gid == 1) < 2:
        raise RuntimeError("validity sensitivity: primary sample too small (need ids in both groups)")
    ptp = a_tp[va][pvx]
    plogtp = np.log(ptp)
    S = dict(plays=np.arange(len(pvx)), idc=idc, n_ids=len(ur), ukeys=np.arange(len(ur)),
             tpk=ptp, X=Xfor(plogtp, gg))
    Sg = [samp_gen(gg == g, idc, plogtp, gg, ptp, pooled=False) for g in (0, 1)]
    return dict(va=va, sa=sa, ys=ys, vr=vr, pv=pvx, ur=ur, S=S, strata=strata_of(cg),
                gid=gid, n_mixed=int(mx.sum()), pidc=idc, pgrp=gg, ptp=ptp, plogtp=plogtp,
                pdn=a_dn[va][pvx], Sg=Sg, nv_row=nv)


ALT_FIELDS = ["icc_w0", "tp_w0", "tid_w0", "icc_obs_w0", "excess_w0", "icc_wf", "icc_obs_wf",
              "tp_wf", "tid_wf", "share_wf", "gamma_g1", "gamma_g2", "wt_g1", "wt_g2", "c_g2",
              # X1: per-group fits, beta_logtp, median s2, LOPO paired difference
              "g1_icc_w0", "g1_tp_w0", "g1_icc_wf", "g1_tp_wf",
              "g2_icc_w0", "g2_tp_w0", "g2_icc_wf", "g2_tp_wf",
              "blogtp_w0", "blogtp_wf", "meds2_w0", "meds2_wf", "lopo_drmse",
              # Z1: appended at the end
              "excess_wf"]


def ctx_points(ctx, starts, w_row=None, lopo_d=None):
    S = ctx["S"]
    if w_row is None:
        m_all = np.ones(len(ctx["va"]))
        wi = None
    else:
        m_all = w_row[ctx["vr"]]
        wi = w_row[ctx["ur"]]
    full = ctx["sa"].fit(ctx["ys"], m_all, cursor=True)
    r = restrict(full, ctx["pv"])
    if w_row is None:
        m = None
        ms0, msf = float(np.median(r["s2w0"])), float(np.median(r["s2wf"]))
    else:
        m = wi[S["idc"]]
        ms0, msf = wmedian(r["s2w0"], m), wmedian(r["s2wf"], m)
    f0, f1 = stageB_pair(r, S, wi=wi, starts=starts)
    d0, d1 = derive(f0, ms0), derive(f1, msf)
    out = [d0["icc"], d0["tp_sd"], d0["tid_sd"], d0["icc_obs"], d0["excess"], d1["icc"],
           d1["icc_obs"], d1["tp_sd"], d1["tid_sd"], d1["share"], float(full["gamma"][0]),
           float(full["gamma"][1]), float(full["wt"][0]), float(full["wt"][1]), float(full["c"][1])]
    for g in (0, 1):
        Sg = ctx["Sg"][g]
        pl = Sg["plays"]
        wsub = None if wi is None else wi[Sg["ukeys"]]
        a0, a1 = stageB_pair(r, Sg, wi=wsub, starts=starts)
        if m is None:
            g0, g1_ = float(np.median(r["s2w0"][pl])), float(np.median(r["s2wf"][pl]))
        else:
            g0, g1_ = wmedian(r["s2w0"][pl], m[pl]), wmedian(r["s2wf"][pl], m[pl])
        e0, e1 = derive(a0, g0), derive(a1, g1_)
        out += [e0["icc"], e0["tp_sd"], e1["icc"], e1["tp_sd"]]
    out += [float(f0["beta"][1]), float(f1["beta"][1]), ms0, msf]
    if lopo_d is None:
        out.append(0.0)
    elif wi is None:
        out.append(float(np.mean(lopo_d)))
    else:
        out.append(float(np.sum(wi * lopo_d) / np.sum(wi)))
    out.append(d1["excess"])                                  # Z1 (appended at the end)
    return out


def draw_w_row(b, strata):
    """Cluster bootstrap id multiplicities: ids resampled with replacement in each stratum."""
    rng = np.random.default_rng(ss_boot[b])
    w_row = np.zeros(n_rows)
    for ids_s in strata:
        if len(ids_s) == 0:
            continue
        dr = ids_s[rng.integers(0, len(ids_s), len(ids_s))]
        w_row += np.bincount(dr, minlength=n_rows)
    return w_row


ALT_CTX = make_ctx(ALT_VA, ALT_BB, 0.0)
alt_ids = set(ALT_CTX["ur"].tolist())
lit_ids = set(uniq_rows.tolist())
put("valalt_n_ids_primary", len(alt_ids))
put("valalt_n_plays_primary", len(ALT_CTX["pv"]))
put("valalt_n_ids_g1", int(np.sum(ALT_CTX["gid"] == 0)))
put("valalt_n_ids_g2", int(np.sum(ALT_CTX["gid"] == 1)))
put("valalt_n_ids_mixed", ALT_CTX["n_mixed"])
put("valdiff_n_ids_primary_lit_only", len(lit_ids - alt_ids))
put("valdiff_n_ids_primary_alt_only", len(alt_ids - lit_ids))
for lab, ss in (("primary under plan-literal rule only", sorted(lit_ids - alt_ids)),
                ("primary under analyst [1,F] rule only", sorted(alt_ids - lit_ids))):
    print(f"primary-sample difference ({lab}): {len(ss)} ids; first {MAX_LOG} listed")
    for rr in ss[:MAX_LOG]:
        print(f"primary-sample difference ({lab}): id {row_id[rr]:.0f}")


# Z3: sample flow, every step from explore plays to the primary sample (counts only)
def put_flow(pre, va):
    vr = a_row[va]
    vg = grp_all[va]
    cg = np.zeros((n_rows, 2), dtype=int)
    for g in (0, 1):
        np.add.at(cg[:, g], vr[vg == g], 1)
    nv = cg.sum(1)
    mx = (cg[:, 0] > 0) & (cg[:, 1] > 0)
    pr = (nv >= 2) & ~mx
    put(f"{pre}n_plays_valid", len(va))
    put(f"{pre}n_ids_any_valid", int(np.sum(nv >= 1)))
    put(f"{pre}n_ids_no_valid", int(np.sum(nv == 0)))
    put(f"{pre}n_ids_one_valid", int(np.sum(nv == 1)))
    put(f"{pre}n_plays_one_valid_ids", int(np.sum(nv[vr] == 1)))
    put(f"{pre}n_ids_valid_2plus", int(np.sum(nv >= 2)))
    put(f"{pre}n_ids_mixed", int(mx.sum()))
    put(f"{pre}n_plays_mixed_ids", int(np.sum(mx[vr])))
    put(f"{pre}n_ids_primary", int(pr.sum()))
    put(f"{pre}n_plays_primary", int(np.sum(pr[vr])))


put("flow_n_plays_explore", P_ALL)
put("flow_n_plays_matrix_ok", int(shape_ok.sum()))
put("flow_n_plays_version_ok", int(np.sum(shape_ok & (grp_all >= 0))))
put("flow_n_plays_10ratings", len(cand))
put("flow_n_plays_common_set", int(COM_C.sum()))
put_flow("flow_", v_all)
put_flow("valalt_flow_", ALT_VA)


# Z2: pair counts by day-gap bin (descriptive)
def put_gap_bins(pre, gap):
    gap = np.asarray(gap, dtype=float)
    fin = np.isfinite(gap)
    g0 = fin & (gap == 0)
    g1 = fin & (gap >= 1) & (gap <= 13)
    g2 = fin & (gap > 13)
    put(f"{pre}total", len(gap))
    put(f"{pre}gap0", int(g0.sum()))
    put(f"{pre}gap1_13", int(g1.sum()))
    put(f"{pre}gap14plus", int(g2.sum()))
    put(f"{pre}gap_undefined", int(np.sum(~fin)))
    put(f"{pre}gap_other", int(np.sum(fin & ~g0 & ~g1 & ~g2)))   # negative or between 0 and 1


def all_pair_gaps(idc, dn):
    """Day gaps of every within-id play pair (later minus earlier play, plays sorted by id and
    timesPlayed), not only consecutive pairs."""
    out = []
    n = len(idc)
    k = 1
    while k < n:
        same = idc[k:] == idc[:-k]
        if not same.any():
            break
        out.append((dn[k:] - dn[:-k])[same])
        k += 1
    return np.concatenate(out) if out else np.zeros(0)


put_gap_bins("n_pairs_all_consec_", gaps_all)
_vsame = v_row[1:] == v_row[:-1]
put_gap_bins("n_pairs_valid_consec_", (v_dn[1:] - v_dn[:-1])[_vsame])
put_gap_bins("n_pairs_primary_allpairs_", all_pair_gaps(p_idc, p_dn))
put_gap_bins("valalt_n_pairs_primary_allpairs_", all_pair_gaps(ALT_CTX["pidc"], ALT_CTX["pdn"]))

# arrays for simulations on the primary structure
Rp = SA_prim.Mk.shape[1]
Tp, Cp, Mkp = SA_prim.T, SA_prim.C, SA_prim.Mk
START_RAW = 50.0 + 25.0 * Cp   # cursor start on rated trials (G1: 50)


def truth_from(f0, f1):
    b0, _ = eb(f0)
    b1, _ = eb(f1)
    return (S_pool["X"] @ f0["beta"] + b0[S_pool["idc"]],
            S_pool["X"] @ f1["beta"] + b1[S_pool["idc"]])


# ----------------------------------------------------------------------------
# Unit functions: parametric null, permutation null, bootstrap, recovery
# ----------------------------------------------------------------------------
ss_pnull = np.random.SeedSequence(SEED_PNULL).spawn(K_FULL)
ss_perm = np.random.SeedSequence(SEED_PERM).spawn(K_FULL)
ss_boot = np.random.SeedSequence(SEED_BOOT).spawn(B_FULL)
ss_rec = {s: np.random.SeedSequence(SEED_REC0 + s).spawn(K_FULL) for s in range(N_SCEN)}


def sim_null_y(rng, F, tw0, twf, wtp, cp, T, C, sig, Mk):
    """No-play-variance null ratings: truth + Gaussian noise (play sigma_p), rint, then clip to
    0-100 (X4: also returns the share of rated trials outside 0-100 after rint and the share at
    0 or 100 after clipping)."""
    mu = (tw0[:, None] + twf[:, None] * F + wtp[:, None] * T + cp[:, None] * C)
    y_rnd = np.rint(mu + sig[:, None] * rng.standard_normal(Mk.shape))
    mm = Mk > 0
    clip_share = float(np.mean(((y_rnd < 0.0) | (y_rnd > 100.0))[mm]))
    y = np.clip(y_rnd, 0.0, 100.0)
    bound_share = float(np.mean(((y == 0.0) | (y == 100.0))[mm]))
    return y * Mk, clip_share, bound_share


def null_step_cols(r, ys):
    """X4: re-estimated wt (G1, G2) and c (G2) at the fixed gamma, share of simulated plays that
    fail validity under lit (SSR_p with common terms removed <= 1e-8 at the fixed gamma) and
    under alt (SSR on [1, F] <= 1e-8 at any grid gamma), median re-estimated sigma_p."""
    return [float(r["wt"][0]), float(r["wt"][1]), float(r["c"][1]),
            float(np.mean(r["ssr_raw"] <= 1e-8)), float(np.mean((ys["Ryy"] <= 1e-8).any(0))),
            float(np.median(np.sqrt(r["sig2"])))]


def pnull_y(k, ra, tw0, twf):
    rng = np.random.default_rng(ss_pnull[k])
    Fsel = SA_prim.Fr[ra["gp"], SA_prim.ar]
    return sim_null_y(rng, Fsel, tw0, twf, ra["wtp"], ra["cp"], Tp, Cp, np.sqrt(ra["sig2"]), Mkp)


def pnull_r1_compute(k, ra, tw0, twf):
    ys = SA_prim.ystats(pnull_y(k, ra, tw0, twf)[0])
    r = SA_prim.fit(ys, ONES_P, fixed_gi=ra["gi"])
    return [r1_pooled(SA_prim.resid(ys, r))]


def pnull_fit_compute(k, ra, tw0, twf, starts):
    y, clip_s, bound_s = pnull_y(k, ra, tw0, twf)
    ys = SA_prim.ystats(y)
    r = SA_prim.fit(ys, ONES_P, fixed_gi=ra["gi"])
    f0, f1 = stageB_pair(r, S_pool, starts=starts)
    # V2: per-play estimation error against the known null truth, and the mean s2 used
    e0 = r["w0"] - tw0
    ef = r["wf"] - twf
    # W3: per-play standardised squared error z2 = err^2/s2 (equal weight per play) and the
    # precision-weighted z2 (weights 1/s2), the weighting that drives the ML fit
    # X4 (columns 11-18): wt_g1, wt_g2, c_g2, fail_lit, fail_alt, sigma_p median, clip, bound
    return [math.sqrt(f0["tp"][0]), math.sqrt(f1["tp"][0]), r1_pooled(SA_prim.resid(ys, r)),
            float(np.mean(e0 ** 2)), float(np.mean(r["s2w0"])),
            float(np.mean(ef ** 2)), float(np.mean(r["s2wf"])),
            float(np.mean(e0 ** 2 / r["s2w0"])), float(np.mean(ef ** 2 / r["s2wf"])),
            pw_z2(e0, r["s2w0"]), pw_z2(ef, r["s2wf"])] + null_step_cols(r, ys) + [clip_s, bound_s]


def pw_z2(e, s2):
    w = 1.0 / s2
    return float(np.sum(w * e * e / s2) / np.sum(w))


def alt_null_setup(ctx, rho, starts):
    """X4: no-play-variance parametric null under the analyst [1,F] validity reading, built
    exactly like the primary null: Stage A on all valid plays of the reading, plug-in truth
    x'beta + EB b_i from its primary Stage B fits, per-play sigma_p, gamma fixed at its fitted
    value, wt and c re-estimated on the simulated primary plays."""
    pvx = ctx["pv"]
    sa = ctx["sa"]
    full = sa.fit(ctx["ys"], np.ones(sa.P), cursor=True)
    ra = restrict(full, pvx)
    S = ctx["S"]
    f0, f1 = stageB_pair(ra, S, starts=starts)
    sap = StageA(sa.Fr[:, pvx], sa.T[pvx], sa.C[pvx], sa.Mk[pvx], sa.grp[pvx], rho)
    b0, _ = eb(f0)
    b1, _ = eb(f1)
    tw0 = S["X"] @ f0["beta"] + b0[S["idc"]]
    twf = S["X"] @ f1["beta"] + b1[S["idc"]]
    return dict(sa=sap, ra=ra, full=full, f0=f0, f1=f1, gi=np.asarray(ra["gi"], dtype=int),
                F=sap.Fr[ra["gp"], sap.ar], tw0=tw0, twf=twf, S=S,
                starts=((f0["t2"], f0["tp"]), (f1["t2"], f1["tp"])))


def alt_null_compute(k, P):
    rng = np.random.default_rng(ss_pnull[k])     # same seed children as the primary null
    sap, ra = P["sa"], P["ra"]
    y, clip_s, bound_s = sim_null_y(rng, P["F"], P["tw0"], P["twf"], ra["wtp"], ra["cp"],
                                    sap.T, sap.C, np.sqrt(ra["sig2"]), sap.Mk)
    ys = sap.ystats(y)
    r = sap.fit(ys, np.ones(sap.P), fixed_gi=P["gi"])
    f0, f1 = stageB_pair(r, P["S"], starts=P["starts"])
    # columns: 0 tp_w0, 1 tp_wf, 2 r1, 3-8 null_step_cols, 9 clip, 10 bound
    return ([math.sqrt(f0["tp"][0]), math.sqrt(f1["tp"][0]), r1_pooled(sap.resid(ys, r))]
            + null_step_cols(r, ys) + [clip_s, bound_s])


def perm_compute(k, ra, starts):
    rng = np.random.default_rng(ss_perm[k])
    new_idc = S_pool["idc"].copy()
    for g in (0, 1):
        pl = np.flatnonzero(p_grp == g)
        perm = rng.permutation(len(pl))
        new_idc[pl[perm]] = S_pool["idc"][pl]
    Sp = dict(S_pool)
    Sp["idc"] = new_idc
    f0, f1 = stageB_pair(ra, Sp, starts=starts)
    d0 = derive(f0, float(np.median(ra["s2w0"])))
    d1 = derive(f1, float(np.median(ra["s2wf"])))
    return [d0["icc"], d1["icc_obs"], d1["icc"]]


BOOT_FIELDS = ["icc_w0", "tp_w0", "tid_w0", "blogtp_w0", "icc_wf", "tp_wf", "share_wf",
               "meds2_wf", "meds2_w0", "gamma_mean",
               "g1_icc_w0", "g1_tp_w0", "g1_icc_wf", "g2_icc_w0", "g2_tp_w0", "g2_icc_wf",
               "g2_tp_w0_nc", "anchor_delta", "lopo_drmse", "undef_w0", "undef_wf",
               "gamma_g1", "gamma_g2", "excess_w0", "excess_wf"]


def boot_compute(b, starts, lopo_d):
    w_row = draw_w_row(b, STRATA)
    m_all = w_row[v_row]
    wi = w_row[uniq_rows]
    m = wi[p_idc]
    rA = restrict(SA_all.fit(YS_all, m_all, cursor=True), pv)
    rN = restrict(SA_all.fit(YS_all, m_all, cursor=False), pv)
    ms0 = wmedian(rA["s2w0"], m)
    msf = wmedian(rA["s2wf"], m)
    f0, f1 = stageB_pair(rA, S_pool, wi=wi, starts=starts)
    d0, d1 = derive(f0, ms0), derive(f1, msf)
    out = [d0["icc"], d0["tp_sd"], d0["tid_sd"], f0["beta"][1], d1["icc"], d1["tp_sd"],
           d1["share"], msf, ms0, float(np.mean(rA["gamma"]))]
    gres = {}
    for g, S in ((0, S_g1), (1, S_g2)):
        wsub = wi[S["ukeys"]]
        pl = S["plays"]
        a0, a1 = stageB_pair(rA, S, wi=wsub, starts=starts)
        e0 = derive(a0, wmedian(rA["s2w0"][pl], m[pl]))
        e1 = derive(a1, wmedian(rA["s2wf"][pl], m[pl]))
        gres[g] = (e0["icc"], e0["tp_sd"], e1["icc"])
        out += list(gres[g])
    pl = S_g2["plays"]
    an = est(CFG["m_w0"], rN["w0"][pl], rN["s2w0"][pl], S_g2, wi[S_g2["ukeys"]], starts[0])
    tp_nc = derive(an, wmedian(rN["s2w0"][pl], m[pl]))["tp_sd"]
    out += [tp_nc, tp_nc - gres[1][1]]
    out += [float(np.sum(wi * lopo_d) / np.sum(wi)), d0["undef"], d1["undef"]]
    out += [float(rA["gamma"][0]), float(rA["gamma"][1])]     # Y3
    out += [d0["excess"], d1["excess"]]                       # Z1 (appended at the end)
    return out


def ar_series(z, rho):
    u = z.copy()
    for k in range(1, int(p_pos.max()) + 1):
        sel = np.flatnonzero(p_pos == k)
        u[sel] = rho * u[sel - 1] + math.sqrt(1.0 - rho ** 2) * z[sel]
    return u


def rec_compute(s, k, PI, starts, diag=0):
    """diag (V2, S0 only, same seed stream as S0): 1 no rounding or clipping; 2 gamma, wt, c
    fixed at the plug-in truth; 3 s2 from the true sigma_p instead of the estimated one."""
    rng = np.random.default_rng(ss_rec[s][k])
    share = REC_SHARE[s]
    b0 = rng.normal(0.0, PI["tid_w0"], Ni)
    bf = rng.normal(0.0, PI["tid_wf"], Ni)
    fac = math.sqrt(share / (1.0 - share)) if share > 0 else 0.0
    z0 = rng.standard_normal(Pp)
    zf = rng.standard_normal(Pp)
    if s == 5:
        u0 = ar_series(z0, 0.5) * fac * PI["tid_w0"]
        uf = ar_series(zf, 0.5) * fac * PI["tid_wf"]
    else:
        u0 = z0 * fac * PI["tid_w0"]
        uf = zf * fac * PI["tid_wf"]
    bi0, bif = b0[p_idc], bf[p_idc]
    if s == 8:
        chosen = rng.random(Ni) < 0.2
        other = (np.arange(Ni) + 1 + rng.integers(0, max(Ni - 1, 1), Ni)) % Ni
        uu = rng.random(Pp)
        o = np.lexsort((uu, p_idc))
        rank = np.empty(Pp, dtype=int)
        rank[o] = pos_in_block(p_idc[o])
        half = np.maximum(1, pid_nplays[p_idc] // 2)
        sw = chosen[p_idc] & (rank < half)
        bi0 = np.where(sw, b0[other[p_idc]], bi0)
        bif = np.where(sw, bf[other[p_idc]], bif)
    w0 = PI["xb_w0"] + bi0 + u0
    if s == 6:
        w0 = w0 + 2.0 * p_logtp
    wf = PI["xb_wf"] + bif + uf
    sig = PI["sig"].copy()
    if s == 9:
        sig = sig * np.where(rng.random(Pp) < 0.5, 1.5, 1.0)
    eps = rng.standard_normal((Pp, Rp))
    if s == 10:
        # Y1 disclosure: bif * Fsel below is an id-level feedback term that plan line 104 does not
        # state. It is kept so that the S10 wf play share has a real denominator (tau_id(wf)).
        RU = PI["rut"]
        mu = (w0[:, None] + RU["wCR"][:, None] * RU["CR"] + RU["wEV"][:, None] * RU["EV"]
              + RU["wRPE"][:, None] * RU["RPE"] + bif[:, None] * PI["Fsel"]
              + RU["wT"][:, None] * Tp + RU["wC"][:, None] * Cp)
    else:
        mu = (w0[:, None] + wf[:, None] * PI["Fsel"] + PI["wtp"][:, None] * Tp
              + PI["cp"][:, None] * Cp)
    y_lin = mu + sig[:, None] * eps
    y_rnd = np.rint(y_lin)
    clipped = np.any(((y_rnd < 0.0) | (y_rnd > 100.0)) & (Mkp > 0), axis=1)   # W3
    if diag == 1:
        clipped = np.zeros(Pp, dtype=bool)
    y = y_lin if diag == 1 else np.clip(y_rnd, 0.0, 100.0)
    if s == 11:
        # F4: play-specific share ~ Beta(a, b), a + b = 10, mean = observed group share
        mg = SLIDER_MEAN[p_grp]
        q = rng.beta(10.0 * mg, 10.0 * (1.0 - mg))
        hit = rng.random((Pp, Rp)) < q[:, None]
        y = np.where(hit, START_RAW, y)
    y = y * Mkp
    ys = SA_prim.ystats(y)
    if diag == 2:
        r = SA_prim.at(ys, PI["gi"], PI["wt2"], PI["c2"])
    else:
        r = SA_prim.fit(ys, ONES_P, cursor=True)
    if diag == 3:
        r = dict(r)
        vv = sig ** 2
        r["s2w0"] = vv * SA_prim.v00[r["gp"], SA_prim.ar]
        r["s2wf"] = vv * SA_prim.v11[r["gp"], SA_prim.ar]
    out = []
    for th, s2, meth, st in ((r["w0"], r["s2w0"], CFG["m_w0"], starts[0]),
                             (r["wf"], r["s2wf"], CFG["m_wf"], starts[1])):
        f = fit_ml(th, s2, S_pool["X"], S_pool["idc"], Ni, start=st)
        fr = fit_ml(th, s2, S_pool["X"], S_pool["idc"], Ni, fixed=(0,), start=st)
        lr = max(2.0 * (f["ll"] - fr["ll"]), 0.0)
        fs = f if meth == "ml" else fit_mom(th, s2, S_pool["X"], S_pool["idc"], Ni, p_tp)
        d = derive(fs, float(np.median(s2)))
        out += [d["share"], lr, d["tp_sd"], math.sqrt(fs["t2"]), float(fs["beta"][0])]
    share_nc = 0.0
    if s == 7:
        rn = SA_prim.fit(ys, ONES_P, cursor=False)
        fn = est(CFG["m_w0"], rn["w0"], rn["s2w0"], S_pool, start=starts[0])
        share_nc = derive(fn, float(np.median(rn["s2w0"])))["share"]
    out.append(share_nc)
    # V2: per-play estimation error vs the generated play parameter, and the mean s2 used
    e0 = r["w0"] - w0
    ef = r["wf"] - wf
    out += [float(np.mean(e0 ** 2)), float(np.mean(r["s2w0"])), float(np.mean(ef ** 2)),
            float(np.mean(r["s2wf"])), float(np.mean(e0)), float(np.mean(ef))]
    # W3 (columns 17-25): z2 = err^2/s2 per play, mean over plays and precision-weighted;
    # clipped plays: count, then z2 sums over clipped and over unclipped plays (aggregated
    # over draws as sum / count later)
    z0 = e0 ** 2 / r["s2w0"]
    zf = ef ** 2 / r["s2wf"]
    out += [float(np.mean(z0)), float(np.mean(zf)), pw_z2(e0, r["s2w0"]), pw_z2(ef, r["s2wf"]),
            float(clipped.sum()), float(np.sum(z0[clipped])), float(np.sum(zf[clipped])),
            float(np.sum(z0[~clipped])), float(np.sum(zf[~clipped]))]
    return out


# ----------------------------------------------------------------------------
# Plug-in parameters (needed for timing too)
# ----------------------------------------------------------------------------
def rutledge_terms(ra):
    """CR, EV, RPE gamma-discounted sums at rated trials (primary plays), per-group weights."""
    idx = p_all
    order = BB["order"][pv]
    first = order == 0
    cho = ARR[idx][:, :, CHO]
    sc = scale[p_grp][:, None]
    CRt = np.nan_to_num(np.where(cho == 0, ARR[idx][:, :, SAFE], 0.0) / sc)
    EVv = (ARR[idx][:, :, WIN] + ARR[idx][:, :, LOSS]) / 2.0
    EVt = np.nan_to_num(np.where(cho == 1, EVv, 0.0) / sc)
    RPEt = np.nan_to_num(np.where(cho == 1, outc[idx] - EVv, 0.0) / sc)
    gam = ra["gamma"][p_grp]
    out = {}
    for nm, arr in (("CR", CRt), ("EV", EVt), ("RPE", RPEt)):
        acc = np.zeros(Pp)
        Ff = np.empty((Pp, 30))
        for t in range(30):
            acc = gam * acc + arr[:, t]
            Ff[:, t] = acc
        Fg = np.take_along_axis(Ff, order, 1)
        out[nm] = np.where(first | (Mkp == 0), 0.0, Fg)
    Y = BB["Y"][pv]
    n = Mkp.sum(1)
    wts = {k: np.zeros(Pp) for k in ("wCR", "wEV", "wRPE", "wT", "wC")}
    coefs = {}
    for g in (0, 1):
        sel = p_grp == g
        mats = [out["CR"][sel], out["EV"][sel], out["RPE"][sel], Tp[sel]]
        if g == 1:
            mats.append(Cp[sel])
        mk = Mkp[sel] > 0
        cols = []
        for M in mats + [Y[sel]]:
            mean = M.sum(1) / n[sel]
            cols.append((M - mean[:, None])[mk])
        D = np.column_stack(cols[:-1])
        bcoef = np.linalg.lstsq(D, cols[-1], rcond=None)[0]
        if g == 0:
            bcoef = np.r_[bcoef, 0.0]
        coefs[g] = bcoef
        for j, k in enumerate(("wCR", "wEV", "wRPE", "wT", "wC")):
            wts[k][sel] = bcoef[j]
    out.update(wts)
    return out, coefs


def plugin(ra, f0, f1):
    return dict(tid_w0=math.sqrt(f0["t2"]), tid_wf=math.sqrt(f1["t2"]),
                xb_w0=S_pool["X"] @ f0["beta"], xb_wf=S_pool["X"] @ f1["beta"],
                sig=np.sqrt(ra["sig2"]), Fsel=SA_prim.Fr[ra["gp"], SA_prim.ar],
                wtp=ra["wtp"], cp=ra["cp"], rut=rutledge_terms(ra)[0],
                gi=np.asarray(ra["gi"], dtype=int), wt2=np.nan_to_num(ra["wt"]),
                c2=np.nan_to_num(ra["c"]))


# ----------------------------------------------------------------------------
# Compute budget decision (stored as a unit so a resumed run keeps it)
# ----------------------------------------------------------------------------
def decide():
    st = ((F0_init["t2"], F0_init["tp"]), (F1_init["t2"], F1_init["tp"]))
    tw0, twf = truth_from(F0_init, F1_init)
    t = time.time()
    boot_compute(0, st, np.zeros(Ni))
    tb = time.time() - t
    t = time.time()
    perm_compute(0, RA, st)
    tpm = time.time() - t
    t = time.time()
    pnull_r1_compute(0, RA, tw0, twf)
    pnull_fit_compute(0, RA, tw0, twf, st)
    tn = time.time() - t
    PI0 = plugin(RA, F0_init, F1_init)
    t = time.time()
    rec_compute(0, 0, PI0, st)
    tr = time.time() - t
    t = time.time()
    ctx_points(ALT_CTX, st, draw_w_row(0, ALT_CTX["strata"]))
    ta = time.time() - t
    PA = alt_null_setup(ALT_CTX, CFG["rho"], st)      # X4 (setup is one-off, not timed)
    t = time.time()
    alt_null_compute(0, PA)
    tan = time.time() - t
    del PA
    elapsed = time.time() - T0
    rest = 260 * T_FIT + 180.0
    n_rec = N_SCEN + N_DIAG
    full = (elapsed + B_FULL * (tb + ta) + K_FULL * (tpm + tn + tan) + K_FULL * n_rec * tr * 1.05
            + rest)
    scaled = 1.0 if full > PROJ_LIMIT else 0.0
    B_, K_ = (B_SCALED, K_SCALED) if scaled else (B_FULL, K_FULL)
    proj = elapsed + B_ * (tb + ta) + K_ * (tpm + tn + tan) + K_ * n_rec * tr * 1.05 + rest
    return [scaled, proj, full, tb, tpm, tn, tr, T_FIT, elapsed, ta, tan]


log("timing one unit of each kind for the compute rule")
DEC = unit("mc_decision", decide)
MC_SCALED = int(DEC[0])
B_USE = B_SCALED if MC_SCALED else B_FULL
K_USE = K_SCALED if MC_SCALED else K_FULL
log(f"projection full {DEC[2]:.0f}s, used {DEC[1]:.0f}s; scaled down: {MC_SCALED}; B={B_USE}, K={K_USE}")
if DEC[1] > SANDBOX_S - 30.0:
    raise RuntimeError(f"projected run time {DEC[1]:.0f}s exceeds the sandbox limit {SANDBOX_S:.0f}s "
                       f"even after the plan's scale-down; stopping before the long loops")
put("mc_scaled_down", MC_SCALED)
put("k_param_null", K_USE)
put("b_bootstrap", B_USE)

# ----------------------------------------------------------------------------
# 4. Null model, pass 1 (residual r1 for assumption rule 2)
# ----------------------------------------------------------------------------
log("parametric null pass 1 (residual autocorrelation)")
TW0_init, TWF_init = truth_from(F0_init, F1_init)
null_r1 = np.array([unit(f"pnull_r1_{k:04d}",
                         lambda k=k: pnull_r1_compute(k, RA, TW0_init, TWF_init))[0]
                    for k in range(K_USE)])
r1_real = r1_pooled(SA_prim.resid(YS_prim, RA))
r1_null_med = float(np.median(null_r1))
AR_FB = int((r1_real - r1_null_med) > 0.20)
rho_ex = (r1_real - r1_null_med) if AR_FB else 0.0
put("ppc_r1_real", r1_real)
put("ppc_r1_null", r1_null_med)
put("assump_r1_excess", r1_real - r1_null_med)
put("assump_ar1_fallback_used", AR_FB)
log(f"r1 real {r1_real:.4f}, null median {r1_null_med:.4f}, AR(1) fallback {AR_FB}")
if AR_FB:
    CFG["rho"] = rho_ex
    SA_all, SA_prim = make_stageA(rho_ex)
    YS_all = SA_all.ystats(BB["Y"])
    YS_prim = SA_prim.ystats(BB["Y"][pv])
    RA_FULL, RA = stageA_point()
    ALT_CTX = make_ctx(ALT_VA, ALT_BB, rho_ex)

# ----------------------------------------------------------------------------
# 5. Assumption rule 3: normality of play-level and id-level deviations
# ----------------------------------------------------------------------------
F0_ml, F1_ml = stageB_pair(RA, S_pool, m_w0="ml", m_wf="ml")


def norm_check(f, th, s2, nm, S=S_pool, pre="assump_norm_"):
    b, _ = eb(f)
    r = th - S["X"] @ f["beta"] - b[S["idc"]]
    z = r / np.sqrt(f["tp"][0] + s2)
    vb = f["t2"] ** 2 * f["S"] / f["den"]
    zb = np.where(vb > 0, b / np.sqrt(np.maximum(vb, 1e-300)), 0.0)
    vals = dict(play_skew=float(stats.skew(z)), play_exkurt=float(stats.kurtosis(z)),
                eb_skew=float(stats.skew(zb)), eb_exkurt=float(stats.kurtosis(zb)))
    for k, v in vals.items():
        put(f"{pre}{nm}_{k}", v)
    fail = (abs(vals["play_skew"]) > 1.0 or vals["play_exkurt"] > 4.0
            or abs(vals["eb_skew"]) > 1.0 or vals["eb_exkurt"] > 4.0)
    return int(fail)


FB_W0 = norm_check(F0_ml, RA["w0"], RA["s2w0"], "w0")
FB_WF = norm_check(F1_ml, RA["wf"], RA["s2wf"], "wf")
CFG["m_w0"] = "mom" if FB_W0 else "ml"
CFG["m_wf"] = "mom" if FB_WF else "ml"
put("fallback_used_w0", FB_W0)
put("fallback_used_wf", FB_WF)
TAG = f"ar{AR_FB}_e{FB_W0}{FB_WF}"
log(f"normality fallback w0 {FB_W0}, wf {FB_WF}; config tag {TAG}")

# final primary fits
F0, F1 = stageB_pair(RA, S_pool)
STARTS = ((F0_ml["t2"], F0_ml["tp"]), (F1_ml["t2"], F1_ml["tp"]))
MED_S2W0 = float(np.median(RA["s2w0"]))
MED_S2WF = float(np.median(RA["s2wf"]))
D0 = derive(F0, MED_S2W0)
D1 = derive(F1, MED_S2WF)

put("gamma_g1", RA["gamma"][0])
put("gamma_g2", RA["gamma"][1])
put("wt_g1", RA["wt"][0])
put("wt_g2", RA["wt"][1])
put("c_cursor_g2", RA["c"][1])
put("h1_icc_w0", D0["icc"])
put("h1_icc_obs_w0", D0["icc_obs"])
put("tau_id_w0", D0["tid_sd"])
put("median_s_w0", math.sqrt(MED_S2W0))
put("h2_tau_play_w0", D0["tp_sd"])
put("h2_excess_share_w0", D0["excess"])
put("h3_icc_wf", D1["icc"])
put("h3_icc_obs_wf", D1["icc_obs"])
put("tau_id_wf", D1["tid_sd"])
put("median_s_wf", math.sqrt(MED_S2WF))
put("h4_tau_play_wf", D1["tp_sd"])
put("h4_play_share_wf", D1["share"])
put("beta_logtp_w0", F0["beta"][1])
put("beta_logtp_wf", F1["beta"][1])
put("stageB_converged_w0", int(F0["ok"]))
put("stageB_converged_wf", int(F1["ok"]))

# W2: disclosure of constant-rating plays (SST of raw rating = 0) inside the primary sample,
# next to H1-H4. Their wf_hat comes only from removing wt*T and c*C, not from the ratings.
# Disclosure only; the primary reading is not changed by these numbers.
CONST_P = CONST_V[pv]
put("const_n_plays_primary", int(CONST_P.sum()))
put("const_n_ids_primary", int(len(np.unique(p_idc[CONST_P]))))
put("const_share_plays_primary", float(CONST_P.mean()))
for nm, f, s2 in (("w0", F0, RA["s2w0"]), ("wf", F1, RA["s2wf"])):
    wprec = 1.0 / (float(f["tp"][0]) + s2)
    put(f"const_weight_share_{nm}", float(np.sum(wprec[CONST_P]) / np.sum(wprec)))
print(f"constant-rating plays in the primary sample: {int(CONST_P.sum())} plays in "
      f"{int(len(np.unique(p_idc[CONST_P])))} ids; Stage B precision-weight share w0 "
      f"{RES['const_weight_share_w0']:.4f}, wf {RES['const_weight_share_wf']:.4f}")

# boundary LRT (ML) alongside the null p. The analytic mixture p is UNCALIBRATED (critic F3:
# S0 rejects far above 0.05 at 2.71); an S0-calibrated p is added after the recovery run.
LR_OBS = {}
for f, th, s2, nm, key in ((F0_ml, RA["w0"], RA["s2w0"], "h2_lrt_p_w0", "w0"),
                           (F1_ml, RA["wf"], RA["s2wf"], "h4_lrt_p_wf", "wf")):
    fr = fit_ml(th, s2, S_pool["X"], S_pool["idc"], Ni, fixed=(0,))
    LR_OBS[key] = max(2.0 * (f["ll"] - fr["ll"]), 0.0)
    put(nm, lrt_p(LR_OBS[key]))
put("h2_lrt_stat_w0", LR_OBS["w0"])
put("h4_lrt_stat_wf", LR_OBS["wf"])
put("lrt_p_analytic_uncalibrated", 1)

# ----------------------------------------------------------------------------
# Null models, pass 2 (final configuration)
# ----------------------------------------------------------------------------
log("id-permutation null")
perm = np.array([unit(f"perm_{k:04d}_{TAG}", lambda k=k: perm_compute(k, RA, STARTS))
                 for k in range(K_USE)])
put("null_perm_icc_w0_p95", np.percentile(perm[:, 0], 95))
put("null_perm_icc_obs_wf_p95", np.percentile(perm[:, 1], 95))
h3_p = (1 + np.sum(perm[:, 1] >= D1["icc_obs"])) / (K_USE + 1)
put("h3_p_raw", h3_p)

log("parametric null pass 2")
TW0, TWF = truth_from(F0, F1)
pnull = np.array([unit(f"pnull_fit_{k:04d}_{TAG}",
                       lambda k=k: pnull_fit_compute(k, RA, TW0, TWF, STARTS))
                  for k in range(K_USE)])
put("h2_null_p95_w0", np.percentile(pnull[:, 0], 95))
put("null_tau_play_w0_median", np.median(pnull[:, 0]))
put("null_tau_play_wf_p95", np.percentile(pnull[:, 1], 95))
put("null_tau_play_wf_median", np.median(pnull[:, 1]))
put("ppc_r1_null_final", np.median(pnull[:, 2]))
# V2: calibration of s2 in the parametric null (ratio > 1 means s2 understates the true
# per-play estimation variance) and the share of null draws with tau_play at the lower bound
put("null_s2ratio_w0", float(np.mean(pnull[:, 3]) / np.mean(pnull[:, 4])))
put("null_s2ratio_wf", float(np.mean(pnull[:, 5]) / np.mean(pnull[:, 6])))
put("null_z2mean_w0", float(np.mean(pnull[:, 7])))      # W3
put("null_z2mean_wf", float(np.mean(pnull[:, 8])))
put("null_pwz2_w0", float(np.mean(pnull[:, 9])))
put("null_pwz2_wf", float(np.mean(pnull[:, 10])))
put("null_tau_play_w0_atbound_share", float(np.mean(pnull[:, 0] < 0.01)))
put("null_tau_play_wf_atbound_share", float(np.mean(pnull[:, 1] < 0.01)))
h2_p = (1 + np.sum(pnull[:, 0] >= D0["tp_sd"])) / (K_USE + 1)
put("h2_p_raw", h2_p)


def put_nullstep(pre, tw0, twf, sig2, n_rat, Yr, Mkr, wt1, wt2, c2, fail_l, fail_a, sig_re,
                 clip_s, bound_s):
    """X4: parametric-null step diagnostics under stable names (rederiver mirrors them)."""
    put(f"{pre}truth_w0_median", float(np.median(tw0)))
    put(f"{pre}truth_w0_sd", float(np.std(tw0, ddof=1)))
    put(f"{pre}truth_wf_median", float(np.median(twf)))
    put(f"{pre}truth_wf_sd", float(np.std(twf, ddof=1)))
    put(f"{pre}sigma_p_median", float(np.median(np.sqrt(sig2))))
    put(f"{pre}sigma_p_divisor_median", float(np.median(n_rat - 2.0)))
    put(f"{pre}sigma_p_divisor_offset", 2.0)          # divisor = n_p - 2 (w0, wf only)
    put(f"{pre}sigma_p_reest_median", float(np.median(sig_re)))
    put(f"{pre}wt_g1_median", float(np.median(wt1)))
    put(f"{pre}wt_g2_median", float(np.median(wt2)))
    put(f"{pre}c_g2_median", float(np.median(c2)))
    put(f"{pre}clip_share_ratings", float(np.mean(clip_s)))
    put(f"{pre}bound_share_ratings", float(np.mean(bound_s)))
    mk = Mkr > 0
    put(f"{pre}real_bound_share_ratings", float(np.mean(((Yr == 0.0) | (Yr == 100.0))[mk])))
    put(f"{pre}fail_lit_share_plays", float(np.mean(fail_l)))
    put(f"{pre}fail_alt_share_plays", float(np.mean(fail_a)))
    # step rules as constants: gamma fixed at fitted value, wt and c re-estimated on the
    # simulated primary plays, rint then clip, no validity filter on simulated plays
    put(f"{pre}gamma_fixed", 1.0)
    put(f"{pre}wtc_reestimated", 1.0)
    put(f"{pre}rint_then_clip", 1.0)
    put(f"{pre}validity_filter_on_sim", 0.0)


put_nullstep("nullstep_", TW0, TWF, RA["sig2"], SA_prim.n, BB["Y"][pv], Mkp,
             pnull[:, 11], pnull[:, 12], pnull[:, 13], pnull[:, 14], pnull[:, 15], pnull[:, 16],
             pnull[:, 17], pnull[:, 18])

# ----------------------------------------------------------------------------
# Leave-last-play-out prediction (needed per id for the bootstrap)
# ----------------------------------------------------------------------------
# LOPO construction (F2), written out:
#   held out : the last play (largest timesPlayed) of every primary id; n_ids_lopo = all
#              primary ids (each has 1+ earlier play).
#   Stage A  : gamma, wt, c refitted on all valid plays of each group EXCEPT the held-out
#              plays (no leak). Per-play w0, wf, s2 of earlier plays come from this fit; the
#              last play's feedback_F, time and cursor terms use the same gamma, wt, c.
#   Stage B  : beta, tau_id^2, tau_play^2 fitted (planned method) on the earlier plays of
#              primary ids with 2+ earlier plays (Stage B needs 2+ plays per id).
#   EB       : b_i and its variance for every primary id from all its earlier plays, with
#              those variance components (ids with 1 earlier play included).
#   Interval : mean = x'beta + b_i (w0) + (x'beta + b_i)(wf) * F + wt*time + c*cursor;
#              variance = EB var(w0) + tau_play^2(w0) + F^2 (EB var(wf) + tau_play^2(wf))
#              + median sigma_p^2 over the id's earlier plays; w0/wf covariance ignored
#              (plan simplification); 90% interval = mean +/- z_0.95 sqrt(variance).
#   Paired   : per-id RMSE with id-informed vs population-mean (x'beta only) parameters;
#              its CI resamples the per-id differences in the cluster bootstrap.
log("leave-last-play-out prediction")
is_last = np.r_[p_idc[1:] != p_idc[:-1], True]
earlier = ~is_last
m_lopo = ONES_V.copy()
m_lopo[pv[is_last]] = 0.0
RL = restrict(SA_all.fit(YS_all, m_lopo, cursor=True), pv)
put("lopo_gamma_g1", RL["gamma"][0])
put("lopo_gamma_g2", RL["gamma"][1])
put("lopo_wt_g1", RL["wt"][0])
put("lopo_wt_g2", RL["wt"][1])
put("lopo_c_cursor_g2", RL["c"][1])
cnt_e = np.bincount(p_idc[earlier], minlength=Ni)
S_lopo = make_samp(earlier & (cnt_e[p_idc] >= 2))
put("lopo_n_ids_varcomp", S_lopo["n_ids"])
if S_lopo["n_ids"] < 3:
    raise RuntimeError(f"LOPO variance components need 3+ ids with 2+ earlier plays, "
                       f"found {S_lopo['n_ids']}")
FSEL = SA_prim.Fr[RL["gp"], SA_prim.ar]


def lopo_eb(theta, s2, meth):
    pl = S_lopo["plays"]
    f = est(meth, theta[pl], s2[pl], S_lopo)
    tp = float(f["tp"][0])
    e_idx = np.flatnonzero(earlier)
    Xe = Xfor(p_logtp, p_grp)  # same column rule as the pooled sample
    if Xe.shape[1] != S_lopo["X"].shape[1]:
        raise RuntimeError("LOPO design columns differ between fit and prediction")
    r = theta[e_idx] - Xe[e_idx] @ f["beta"]
    w = 1.0 / (tp + s2[e_idx])
    S = np.bincount(p_idc[e_idx], w, Ni)
    Q = np.bincount(p_idc[e_idx], w * r, Ni)
    b = f["t2"] * Q / (1.0 + f["t2"] * S)
    pvv = f["t2"] / (1.0 + f["t2"] * S)
    return f, tp, b, pvv, Xe


fl0, tpl0, bl0, pvl0, Xe = lopo_eb(RL["w0"], RL["s2w0"], CFG["m_w0"])
fl1, tpl1, bl1, pvl1, _ = lopo_eb(RL["wf"], RL["s2wf"], CFG["m_wf"])
li = np.flatnonzero(is_last)
lid = p_idc[li]
sig2_e = pd.Series(RL["sig2"][earlier]).groupby(p_idc[earlier]).median()
med_sig2_id = sig2_e.reindex(np.arange(Ni)).to_numpy()
pop_w0 = Xe[li] @ fl0["beta"]
pop_wf = Xe[li] @ fl1["beta"]
pred_w0 = pop_w0 + bl0[lid]
pred_wf = pop_wf + bl1[lid]
Fl = FSEL[li]
base = RL["wtp"][li][:, None] * Tp[li] + RL["cp"][li][:, None] * Cp[li]
mean_id = pred_w0[:, None] + pred_wf[:, None] * Fl + base
mean_pop = pop_w0[:, None] + pop_wf[:, None] * Fl + base
var_id = (pvl0[lid][:, None] + tpl0 + Fl ** 2 * (pvl1[lid][:, None] + tpl1) + med_sig2_id[lid][:, None])
Yl = BB["Y"][pv][li]
mk = Mkp[li] > 0
cover = np.abs(Yl - mean_id) <= Z90 * np.sqrt(var_id)
put("lopo_cov90", float(np.mean(cover[mk])))
put("lopo_cov90_shortfall", 0.90 - float(np.mean(cover[mk])))   # > 0 means under-coverage
put("lopo_calib_slope", float(np.polyfit(mean_id[mk], Yl[mk], 1)[0]))
nl = mk.sum(1)
rmse_id = np.sqrt(np.sum(((Yl - mean_id) ** 2) * mk, 1) / nl)
rmse_pop = np.sqrt(np.sum(((Yl - mean_pop) ** 2) * mk, 1) / nl)
LOPO_D = np.zeros(Ni)
LOPO_D[lid] = rmse_id - rmse_pop
put("lopo_rmse_id_median", np.median(rmse_id))
put("lopo_rmse_id_p10", np.percentile(rmse_id, 10))
put("lopo_rmse_id_p90", np.percentile(rmse_id, 90))
put("lopo_drmse_mean", float(np.mean(LOPO_D)))
put("n_ids_lopo", len(li))

# ----------------------------------------------------------------------------
# 6. Main tests: cluster bootstrap over ids (stratified by version group)
# ----------------------------------------------------------------------------
log(f"cluster bootstrap B={B_USE}")
BOOT = np.array([unit(f"boot_{b:04d}_{TAG}", lambda b=b: boot_compute(b, STARTS, LOPO_D))
                 for b in range(B_USE)])
BI = {nm: BOOT[:, j] for j, nm in enumerate(BOOT_FIELDS)}
put("boot_undefined_icc_w0", int(BI["undef_w0"].sum()))
put("boot_undefined_icc_wf", int(BI["undef_wf"].sum()))


def pct(x, q):
    return float(np.percentile(x, q))


put("h1_icc_w0_ci_low", pct(BI["icc_w0"], 2.5))
put("h1_icc_w0_ci_high", pct(BI["icc_w0"], 97.5))
put("falsification_stat", pct(BI["icc_w0"], 97.5))
h1_p = (1 + np.sum(BI["icc_w0"] <= 0.50)) / (B_USE + 1)
put("h1_p_raw", h1_p)
put("h2_tau_play_w0_ci_low", pct(BI["tp_w0"], 2.5))
put("h2_tau_play_w0_ci_high", pct(BI["tp_w0"], 97.5))
put("h3_icc_wf_ci_low", pct(BI["icc_wf"], 2.5))
put("h3_icc_wf_ci_high", pct(BI["icc_wf"], 97.5))
put("h4_play_share_wf_ci90_low", pct(BI["share_wf"], 5))
put("h4_play_share_wf_ci90_high", pct(BI["share_wf"], 95))
h4_p = (1 + np.sum(BI["share_wf"] >= 0.10)) / (B_USE + 1)
put("h4_p_equiv_raw", h4_p)
put("h4_ci90_inside_bound", int(pct(BI["share_wf"], 95) < 0.10))
put("beta_logtp_w0_ci_low", pct(BI["blogtp_w0"], 2.5))
put("beta_logtp_w0_ci_high", pct(BI["blogtp_w0"], 97.5))
put("lopo_drmse_ci_low", pct(BI["lopo_drmse"], 2.5))
put("lopo_drmse_ci_high", pct(BI["lopo_drmse"], 97.5))
put("h1_falsified", int(pct(BI["icc_w0"], 97.5) < 0.50))
put("h2_falsified", int(D0["tp_sd"] <= RES["h2_null_p95_w0"]))
# Z1: excess share of play-to-play variance above estimation noise, tau_play^2/(tau_play^2 +
# median s2), for wf (same formula as h2_excess_share_w0), with 95% cluster bootstrap CIs
put("h4_excess_share_wf", D1["excess"])
put("h4_excess_share_wf_ci_low", pct(BI["excess_wf"], 2.5))
put("h4_excess_share_wf_ci_high", pct(BI["excess_wf"], 97.5))
put("h2_excess_share_w0_ci_low", pct(BI["excess_w0"], 2.5))
put("h2_excess_share_w0_ci_high", pct(BI["excess_w0"], 97.5))

# ----------------------------------------------------------------------------
# Validity SENSITIVITY (V1): H1-H4 under the earlier analyst reading, side by side with the
# primary (plan-literal) numbers above. Same B and the same SeedSequence children.
# ----------------------------------------------------------------------------
log("validity sensitivity (analyst [1,F] reading): Stage A/B point fits, null setup, LOPO")
ALT_NULL = alt_null_setup(ALT_CTX, CFG["rho"], STARTS)


def lopo_ctx(ctx):
    """X1: leave-last-play-out prediction under another validity reading, built exactly as the
    primary LOPO (see the LOPO construction comment above)."""
    pvx = ctx["pv"]
    idc = ctx["pidc"]
    nid = ctx["S"]["n_ids"]
    sa = ctx["sa"]
    is_l = np.r_[idc[1:] != idc[:-1], True]
    ear = ~is_l
    m_l = np.ones(len(ctx["va"]))
    m_l[pvx[is_l]] = 0.0
    rl = restrict(sa.fit(ctx["ys"], m_l, cursor=True), pvx)
    cnt = np.bincount(idc[ear], minlength=nid)
    Sl = samp_gen(ear & (cnt[idc] >= 2), idc, ctx["plogtp"], ctx["pgrp"], ctx["ptp"])
    if Sl["n_ids"] < 3:
        raise RuntimeError(f"valalt LOPO variance components need 3+ ids, found {Sl['n_ids']}")
    Xe_ = Xfor(ctx["plogtp"], ctx["pgrp"])
    if Xe_.shape[1] != Sl["X"].shape[1]:
        raise RuntimeError("valalt LOPO design columns differ between fit and prediction")
    e_idx = np.flatnonzero(ear)

    def one(theta, s2, meth):
        pl = Sl["plays"]
        f = est(meth, theta[pl], s2[pl], Sl)
        tp = float(f["tp"][0])
        rr = theta[e_idx] - Xe_[e_idx] @ f["beta"]
        w = 1.0 / (tp + s2[e_idx])
        Sw = np.bincount(idc[e_idx], w, nid)
        Q = np.bincount(idc[e_idx], w * rr, nid)
        return f, tp, f["t2"] * Q / (1.0 + f["t2"] * Sw), f["t2"] / (1.0 + f["t2"] * Sw)

    g0, t0, bb0, pv0 = one(rl["w0"], rl["s2w0"], CFG["m_w0"])
    g1, t1, bb1, pv1 = one(rl["wf"], rl["s2wf"], CFG["m_wf"])
    li_ = np.flatnonzero(is_l)
    lid_ = idc[li_]
    med = (pd.Series(rl["sig2"][ear]).groupby(idc[ear]).median()
           .reindex(np.arange(nid)).to_numpy())
    pw0 = Xe_[li_] @ g0["beta"]
    pwf = Xe_[li_] @ g1["beta"]
    Fl_ = sa.Fr[rl["gp"][li_], pvx[li_]]
    T_ = sa.T[pvx[li_]]
    C_ = sa.C[pvx[li_]]
    Y_ = ctx["ys"]["Y"][pvx[li_]]
    mk_ = sa.Mk[pvx[li_]] > 0
    base_ = rl["wtp"][li_][:, None] * T_ + rl["cp"][li_][:, None] * C_
    m_id = (pw0 + bb0[lid_])[:, None] + (pwf + bb1[lid_])[:, None] * Fl_ + base_
    m_pop = pw0[:, None] + pwf[:, None] * Fl_ + base_
    v_id = (pv0[lid_][:, None] + t0 + Fl_ ** 2 * (pv1[lid_][:, None] + t1) + med[lid_][:, None])
    cov = np.abs(Y_ - m_id) <= Z90 * np.sqrt(v_id)
    nl_ = mk_.sum(1)
    r_id = np.sqrt(np.sum(((Y_ - m_id) ** 2) * mk_, 1) / nl_)
    r_pop = np.sqrt(np.sum(((Y_ - m_pop) ** 2) * mk_, 1) / nl_)
    dd = np.zeros(nid)
    dd[lid_] = r_id - r_pop
    nums = dict(cov90=float(np.mean(cov[mk_])),
                calib_slope=float(np.polyfit(m_id[mk_], Y_[mk_], 1)[0]),
                rmse_id_median=float(np.median(r_id)), rmse_id_p10=float(np.percentile(r_id, 10)),
                rmse_id_p90=float(np.percentile(r_id, 90)), drmse_mean=float(np.mean(dd)),
                n_ids=float(len(li_)), n_ids_varcomp=float(Sl["n_ids"]))
    return nums, dd


ALT_LOPO, ALT_LOPO_D = lopo_ctx(ALT_CTX)
for k_, v_ in ALT_LOPO.items():
    put(f"valalt_lopo_{k_}" if k_ != "n_ids" else "valalt_n_ids_lopo", v_)

log(f"validity sensitivity (analyst [1,F] reading): point and cluster bootstrap B={B_USE}")
ALT_PT = dict(zip(ALT_FIELDS, ctx_points(ALT_CTX, STARTS, lopo_d=ALT_LOPO_D)))
ALT_BOOT = np.array([unit(f"valalt_boot_{b:04d}_{TAG}",
                          lambda b=b: ctx_points(ALT_CTX, STARTS, draw_w_row(b, ALT_CTX["strata"]),
                                                 ALT_LOPO_D))
                     for b in range(B_USE)])
AB = {nm: ALT_BOOT[:, j] for j, nm in enumerate(ALT_FIELDS)}
put("valalt_gamma_g1", ALT_PT["gamma_g1"])
put("valalt_gamma_g2", ALT_PT["gamma_g2"])
put("valalt_wt_g1", ALT_PT["wt_g1"])
put("valalt_wt_g2", ALT_PT["wt_g2"])
put("valalt_c_cursor_g2", ALT_PT["c_g2"])
put("valalt_h1_icc_w0", ALT_PT["icc_w0"])
put("valalt_h1_icc_w0_ci_low", pct(AB["icc_w0"], 2.5))
put("valalt_h1_icc_w0_ci_high", pct(AB["icc_w0"], 97.5))
put("valalt_h1_p_raw", (1 + np.sum(AB["icc_w0"] <= 0.50)) / (B_USE + 1))
put("valalt_h1_icc_obs_w0", ALT_PT["icc_obs_w0"])
put("valalt_tau_id_w0", ALT_PT["tid_w0"])
put("valalt_h2_tau_play_w0", ALT_PT["tp_w0"])
put("valalt_h2_tau_play_w0_ci_low", pct(AB["tp_w0"], 2.5))
put("valalt_h2_tau_play_w0_ci_high", pct(AB["tp_w0"], 97.5))
put("valalt_h2_excess_share_w0", ALT_PT["excess_w0"])
put("valalt_h2_excess_share_w0_ci_low", pct(AB["excess_w0"], 2.5))       # Z1
put("valalt_h2_excess_share_w0_ci_high", pct(AB["excess_w0"], 97.5))
put("valalt_h4_excess_share_wf", ALT_PT["excess_wf"])
put("valalt_h4_excess_share_wf_ci_low", pct(AB["excess_wf"], 2.5))
put("valalt_h4_excess_share_wf_ci_high", pct(AB["excess_wf"], 97.5))
put("valalt_h3_icc_wf", ALT_PT["icc_wf"])
put("valalt_h3_icc_wf_ci_low", pct(AB["icc_wf"], 2.5))
put("valalt_h3_icc_wf_ci_high", pct(AB["icc_wf"], 97.5))
put("valalt_h3_icc_obs_wf", ALT_PT["icc_obs_wf"])
put("valalt_tau_id_wf", ALT_PT["tid_wf"])
put("valalt_h4_tau_play_wf", ALT_PT["tp_wf"])
put("valalt_h4_play_share_wf", ALT_PT["share_wf"])
put("valalt_h4_play_share_wf_ci90_low", pct(AB["share_wf"], 5))
put("valalt_h4_play_share_wf_ci90_high", pct(AB["share_wf"], 95))
put("valalt_h4_p_equiv_raw", (1 + np.sum(AB["share_wf"] >= 0.10)) / (B_USE + 1))
put("valdiff_h1_icc_w0", D0["icc"] - ALT_PT["icc_w0"])   # primary minus sensitivity
# X1: analyst-reading numbers for every number that failed the last comparison
put("valalt_median_s_w0", math.sqrt(ALT_PT["meds2_w0"]))
put("valalt_median_s_wf", math.sqrt(ALT_PT["meds2_wf"]))
put("valalt_beta_logtp_w0", ALT_PT["blogtp_w0"])
put("valalt_beta_logtp_w0_ci_low", pct(AB["blogtp_w0"], 2.5))
put("valalt_beta_logtp_w0_ci_high", pct(AB["blogtp_w0"], 97.5))
put("valalt_beta_logtp_wf", ALT_PT["blogtp_wf"])
put("valalt_lopo_drmse_ci_low", pct(AB["lopo_drmse"], 2.5))
put("valalt_lopo_drmse_ci_high", pct(AB["lopo_drmse"], 97.5))
for nm in ("g1", "g2"):
    for key, out in (("icc_w0", "icc_w0"), ("tp_w0", "tau_play_w0"), ("icc_wf", "icc_wf"),
                     ("tp_wf", "tau_play_wf")):
        put(f"valalt_{nm}_{out}", ALT_PT[f"{nm}_{key}"])
        put(f"valalt_{nm}_{out}_ci_low", pct(AB[f"{nm}_{key}"], 2.5))
        put(f"valalt_{nm}_{out}_ci_high", pct(AB[f"{nm}_{key}"], 97.5))
het_pa = []
for key, out in (("icc_w0", "het_icc_w0"), ("tp_w0", "het_tau_play_w0"), ("icc_wf", "het_icc_wf")):
    diff = ALT_PT[f"g1_{key}"] - ALT_PT[f"g2_{key}"]
    se = math.sqrt(np.var(AB[f"g1_{key}"], ddof=1) + np.var(AB[f"g2_{key}"], ddof=1))
    z = diff / se
    put(f"valalt_{out}_diff", diff)
    put(f"valalt_{out}_z", z)
    het_pa.append(float(2.0 * stats.norm.sf(abs(z))))
adjBa = bh(het_pa)
put("valalt_het_icc_w0_p_adj", adjBa[0])
put("valalt_het_tau_play_w0_p_adj", adjBa[1])
put("valalt_het_icc_wf_p_adj", adjBa[2])
ag_mean = (AB["gamma_g1"] + AB["gamma_g2"]) / 2.0
for out, a, b in (("ident_corr_tau_gamma_w0", AB["tp_w0"], ag_mean),
                  ("ident_corr_tau_gamma_wf", AB["tp_wf"], ag_mean),
                  ("ident_corr_tau_s2_wf", AB["tp_wf"], AB["meds2_wf"]),
                  ("ident_corr_tau_s2_w0", AB["tp_w0"], AB["meds2_w0"])):
    c, u = safe_corr(a, b)
    put(f"valalt_{out}", c)
    put(f"valalt_{out}_undefined", u)
# Y3: how often gamma moved over the draws under the alt reading
put("valalt_ident_n_distinct_gamma_g1", n_distinct(AB["gamma_g1"]))
put("valalt_ident_n_distinct_gamma_g2", n_distinct(AB["gamma_g2"]))
put("valalt_ident_n_distinct_gamma_mean", n_distinct(ag_mean))

# Y4: normality statistics of assumption rule 3 under the alt reading (ML fits, as for the
# primary check). Disclosure only: the fallback is decided on the primary reading above.
_a_f0, _a_f1 = stageB_pair(ALT_NULL["ra"], ALT_CTX["S"], starts=STARTS, m_w0="ml", m_wf="ml")
put("valalt_assump_norm_fail_w0", norm_check(_a_f0, ALT_NULL["ra"]["w0"], ALT_NULL["ra"]["s2w0"], "w0",
                                             S=ALT_CTX["S"], pre="valalt_assump_norm_"))
put("valalt_assump_norm_fail_wf", norm_check(_a_f1, ALT_NULL["ra"]["wf"], ALT_NULL["ra"]["s2wf"], "wf",
                                             S=ALT_CTX["S"], pre="valalt_assump_norm_"))

# X4: no-play-variance parametric null under the analyst reading (same seed children)
log(f"validity sensitivity: parametric null K={K_USE}")
ALT_PN = np.array([unit(f"valalt_pnull_{k:04d}_{TAG}", lambda k=k: alt_null_compute(k, ALT_NULL))
                   for k in range(K_USE)])
_asa = ALT_NULL["sa"]
alt_r1_real = r1_pooled(ALT_CTX["sa"].resid(ALT_CTX["ys"], ALT_NULL["full"])[ALT_CTX["pv"]])
put("valalt_ppc_r1_real", alt_r1_real)
put("valalt_ppc_r1_null", float(np.median(ALT_PN[:, 2])))
put("valalt_assump_r1_excess", alt_r1_real - float(np.median(ALT_PN[:, 2])))
put("valalt_null_tau_play_w0_median", float(np.median(ALT_PN[:, 0])))
put("valalt_h2_null_p95_w0", float(np.percentile(ALT_PN[:, 0], 95)))
put("valalt_null_tau_play_wf_p95", float(np.percentile(ALT_PN[:, 1], 95)))
put("valalt_null_tau_play_wf_median", float(np.median(ALT_PN[:, 1])))
put("valalt_h2_p_raw", (1 + np.sum(ALT_PN[:, 0] >= ALT_PT["tp_w0"])) / (K_USE + 1))
put_nullstep("valalt_nullstep_", ALT_NULL["tw0"], ALT_NULL["twf"], ALT_NULL["ra"]["sig2"], _asa.n,
             ALT_CTX["ys"]["Y"][ALT_CTX["pv"]], _asa.Mk, ALT_PN[:, 3], ALT_PN[:, 4], ALT_PN[:, 5],
             ALT_PN[:, 6], ALT_PN[:, 7], ALT_PN[:, 8], ALT_PN[:, 9], ALT_PN[:, 10])
print("parametric-null steps (lit | alt): truth w0 median "
      f"{RES['nullstep_truth_w0_median']:.3f} | {RES['valalt_nullstep_truth_w0_median']:.3f}; "
      f"sigma_p median {RES['nullstep_sigma_p_median']:.3f} | "
      f"{RES['valalt_nullstep_sigma_p_median']:.3f}; clip share "
      f"{RES['nullstep_clip_share_ratings']:.4f} | {RES['valalt_nullstep_clip_share_ratings']:.4f}; "
      f"null tau_play(w0) median {RES['null_tau_play_w0_median']:.3f} | "
      f"{RES['valalt_null_tau_play_w0_median']:.3f}")

# ----------------------------------------------------------------------------
# 7. Correction: family A (BH, 4 tests)
# ----------------------------------------------------------------------------
adjA = bh([h1_p, h2_p, h3_p, h4_p])
put("h1_p_adj", adjA[0])
put("h2_p_adj", adjA[1])
put("h3_p_adj", adjA[2])
put("h4_p_equiv_adj", adjA[3])

# identifiability correlations over bootstrap draws
c, u = safe_corr(BI["tp_w0"], BI["gamma_mean"])
put("ident_corr_tau_gamma_w0", c)
put("ident_corr_tau_gamma_w0_undefined", u)
c, u = safe_corr(BI["tp_wf"], BI["gamma_mean"])
put("ident_corr_tau_gamma_wf", c)
put("ident_corr_tau_gamma_wf_undefined", u)
c, u = safe_corr(BI["tp_wf"], BI["meds2_wf"])
put("ident_corr_tau_s2_wf", c)
put("ident_corr_tau_s2_wf_undefined", u)
c, u = safe_corr(BI["tp_w0"], BI["meds2_w0"])
put("ident_corr_tau_s2_w0", c)
put("ident_corr_tau_s2_w0_undefined", u)
# Y3: how often gamma moved over the draws under the primary (lit) reading
put("ident_n_distinct_gamma_g1", n_distinct(BI["gamma_g1"]))
put("ident_n_distinct_gamma_g2", n_distinct(BI["gamma_g2"]))
put("ident_n_distinct_gamma_mean", n_distinct(BI["gamma_mean"]))

# ----------------------------------------------------------------------------
# 8. Group mandate: per version group, CIs, heterogeneity (family B)
# ----------------------------------------------------------------------------
log("group fits")
gpt = {}
for g, S, nm in ((0, S_g1, "g1"), (1, S_g2, "g2")):
    pl = S["plays"]
    a0, a1 = stageB_pair(RA, S, starts=STARTS)
    e0 = derive(a0, float(np.median(RA["s2w0"][pl])))
    e1 = derive(a1, float(np.median(RA["s2wf"][pl])))
    gpt[g] = (e0["icc"], e0["tp_sd"], e1["icc"])
    put(f"{nm}_icc_w0", e0["icc"])
    put(f"{nm}_tau_play_w0", e0["tp_sd"])
    put(f"{nm}_icc_wf", e1["icc"])
    put(f"{nm}_tau_play_wf", e1["tp_sd"])
    for key, out in (("icc_w0", "icc_w0"), ("tp_w0", "tau_play_w0"), ("icc_wf", "icc_wf")):
        put(f"{nm}_{out}_ci_low", pct(BI[f"{nm}_{key}"], 2.5))
        put(f"{nm}_{out}_ci_high", pct(BI[f"{nm}_{key}"], 97.5))

# V5: width of the G1 wf CI, reported so that stage 6 can mark G1 wf as not identified
put("g1_icc_wf_ci_width", RES["g1_icc_wf_ci_high"] - RES["g1_icc_wf_ci_low"])
put("g2_icc_wf_ci_width", RES["g2_icc_wf_ci_high"] - RES["g2_icc_wf_ci_low"])

het_p = []
for j, (key, out) in enumerate((("icc_w0", "het_icc_w0"), ("tp_w0", "het_tau_play_w0"),
                                ("icc_wf", "het_icc_wf"))):
    diff = gpt[0][j] - gpt[1][j]
    se = math.sqrt(np.var(BI[f"g1_{key}"], ddof=1) + np.var(BI[f"g2_{key}"], ddof=1))
    z = diff / se
    p = float(2.0 * stats.norm.sf(abs(z)))
    put(f"{out}_diff", diff)
    put(f"{out}_z", z)
    het_p.append(p)
adjB = bh(het_p)
put("het_icc_w0_p_adj", adjB[0])
put("het_tau_play_w0_p_adj", adjB[1])
put("het_icc_wf_p_adj", adjB[2])

# anchoring: G2 without cursor term
RN = restrict(SA_all.fit(YS_all, ONES_V, cursor=False), pv)
pl = S_g2["plays"]
an = est(CFG["m_w0"], RN["w0"][pl], RN["s2w0"][pl], S_g2, start=STARTS[0])
tp_nc = derive(an, float(np.median(RN["s2w0"][pl])))["tp_sd"]
put("g2_tau_play_w0_nocursor", tp_nc)
put("g2_gamma_nocursor", RN["gamma"][1])
put("anchor_delta_tau_play_w0", tp_nc - gpt[1][1])
put("anchor_delta_tau_play_w0_ci_low", pct(BI["anchor_delta"], 2.5))
put("anchor_delta_tau_play_w0_ci_high", pct(BI["anchor_delta"], 97.5))

# ----------------------------------------------------------------------------
# Recovery simulation (plug-in run): MDE, identifiability, trial-1 check
# ----------------------------------------------------------------------------
log("plug-in recovery simulation")
PI = plugin(RA, F0, F1)
_, RUT_COEF = rutledge_terms(RA)
for g in (0, 1):
    for j, k in enumerate(("cr", "ev", "rpe", "t", "c")):
        put(f"rec_rutledge_g{g + 1}_w{k}", RUT_COEF[g][j])
REC = {}
for s in range(N_SCEN):
    REC[s] = np.array([unit(f"rec_s{s:02d}_{k:04d}_{TAG}",
                            lambda s=s, k=k: rec_compute(s, k, PI, STARTS))
                       for k in range(K_USE)])
    log(f"recovery scenario S{s} done")
REC_D = {}
for d in range(1, N_DIAG + 1):
    REC_D[d] = np.array([unit(f"rec_s00d{d}_{k:04d}_{TAG}",
                              lambda d=d, k=k: rec_compute(0, k, PI, STARTS, diag=d))
                         for k in range(K_USE)])
    log(f"S0 diagnostic d{d} done")
# columns: 0 share_w0, 1 lr_w0, 2 tp_w0, 3 tid_w0, 4 b0_w0, 5 share_wf, 6 lr_wf, 7 tp_wf,
#          8 tid_wf, 9 b0_wf, 10 share_w0_nocursor (S7), 11 mean err^2 w0, 12 mean s2 w0,
#          13 mean err^2 wf, 14 mean s2 wf, 15 mean err w0, 16 mean err wf
# V2: S0 calibration diagnosis. s2ratio = mean squared per-play error / mean s2; a value
# above 1 means s2 understates the estimation variance. d1-d3 isolate rounding/clipping,
# the plug-in of gamma, wt, c, and the use of an estimated sigma_p.
for nm, ce, cs, cm, cl, ctp in (("w0", 11, 12, 15, 1, 2), ("wf", 13, 14, 16, 6, 7)):
    put(f"rec_s0_s2ratio_{nm}", float(np.mean(REC[0][:, ce]) / np.mean(REC[0][:, cs])))
    put(f"rec_s0_meanerr_{nm}", float(np.mean(REC[0][:, cm])))
    put(f"rec_s0_tau_play_med_{nm}", float(np.median(REC[0][:, ctp])))
    for d in range(1, N_DIAG + 1):
        A = REC_D[d]
        put(f"rec_s0d{d}_s2ratio_{nm}", float(np.mean(A[:, ce]) / np.mean(A[:, cs])))
        put(f"rec_s0d{d}_share_med_{nm}", float(np.median(A[:, 0 if nm == "w0" else 5])))
        put(f"rec_s0d{d}_tau_play_med_{nm}", float(np.median(A[:, ctp])))
        put(f"rec_s0d{d}_det271_{nm}", float(np.mean(A[:, cl] > LRT_CRIT)))
# W3: calibration that matches the precision weighting of the ML fit. z2mean = mean over
# plays of err^2/s2 (1 = calibrated); pwz2 = the same weighted by 1/s2. Clipped / unclipped
# split: plays with any generated rating outside 0-100 before clipping (d1 has no clipping,
# so its split is not computed, by design).
for lab, A in [("s0", REC[0])] + [(f"s0d{d}", REC_D[d]) for d in range(1, N_DIAG + 1)]:
    for nm, cz, cp_, ccs, cus in (("w0", 17, 19, 22, 24), ("wf", 18, 20, 23, 25)):
        put(f"rec_{lab}_z2mean_{nm}", float(np.mean(A[:, cz])))
        put(f"rec_{lab}_pwz2_{nm}", float(np.mean(A[:, cp_])))
        if lab != "s0d1":
            n_cl = float(np.sum(A[:, 21]))
            n_un = float(Pp * A.shape[0]) - n_cl
            put(f"rec_{lab}_z2_clipped_{nm}", float(np.sum(A[:, ccs]) / max(n_cl, 1.0)))
            put(f"rec_{lab}_z2_unclipped_{nm}", float(np.sum(A[:, cus]) / max(n_un, 1.0)))
    if lab != "s0d1":
        put(f"rec_{lab}_clipped_play_share", float(np.sum(A[:, 21]) / (Pp * A.shape[0])))
# F3: calibrated critical value = 95th percentile of the LR statistic in S0, which is the
# no-play-variance parametric null of the plug-in model (S1-S5 differ from S0 only in the
# play share, so S0 is their own null; S6-S11 have share 0 and their rate is a false
# positive rate at that critical value).
CRIT_CAL = {"w0": float(np.percentile(REC[0][:, 1], 95)),
            "wf": float(np.percentile(REC[0][:, 6], 95))}
put("rec_crit_cal_w0", CRIT_CAL["w0"])
put("rec_crit_cal_wf", CRIT_CAL["wf"])
det = {}
det_cal = {}
for s in range(N_SCEN):
    A = REC[s]
    tru = REC_SHARE[s]
    for nm, cs, cl in (("w0", 0, 1), ("wf", 5, 6)):
        put(f"rec_s{s}_share_med_{nm}", np.median(A[:, cs]))
        put(f"rec_s{s}_mae_{nm}", np.mean(np.abs(A[:, cs] - tru)))
        det[(s, nm)] = float(np.mean(A[:, cl] > LRT_CRIT))
        det_cal[(s, nm)] = float(np.mean(A[:, cl] > CRIT_CAL[nm]))
        put(f"rec_s{s}_det_{nm}", det[(s, nm)])
        put(f"rec_s{s}_det_cal_{nm}", det_cal[(s, nm)])
put("rec_s7_share_med_w0_nocursor", np.median(REC[7][:, 10]))
put("rec_s0_typeI_crit271_w0", det[(0, "w0")])
put("rec_s0_typeI_crit271_wf", det[(0, "wf")])


def mde_of(dd, nm):
    mde = 1.0          # 1.0 = no grid share reached 0.80
    for s, sh in ((1, 0.05), (2, 0.10), (3, 0.25), (4, 0.50)):
        if dd[(s, nm)] >= 0.80:
            mde = sh
            break
    return mde


# V3: planned names keep the planned meaning (critical value 2.71, plan Section 9);
# S0-calibrated versions are under *_cal.
put("h2_mde_play_share_w0", mde_of(det, "w0"))
put("h4_mde_play_share_wf", mde_of(det, "wf"))
put("h2_mde_play_share_w0_cal", mde_of(det_cal, "w0"))
put("h4_mde_play_share_wf_cal", mde_of(det_cal, "wf"))
put("recovery_power_share25_w0", det[(3, "w0")])
put("recovery_power_share25_wf", det[(3, "wf")])
put("recovery_power_share25_w0_cal", det_cal[(3, "w0")])
put("recovery_power_share25_wf_cal", det_cal[(3, "wf")])
# S0-calibrated p of the observed boundary LRT (K plug-in S0 draws)
for nm, out in (("w0", "h2_lrt_p_w0_cal"), ("wf", "h4_lrt_p_wf_cal")):
    put(out, (1 + np.sum(REC[0][:, 1 if nm == "w0" else 6] >= LR_OBS[nm])) / (K_USE + 1))
# F4: spurious play shares from the unmoved-slider scenario at the observed shares,
# reported next to H2, H3 and H4. The identifiability rule (plan Section 9) does not use S11.
put("slider_spurious_share_w0", RES["rec_s11_share_med_w0"])
put("slider_spurious_share_wf", RES["rec_s11_share_med_wf"])
put("slider_spurious_det_cal_w0", det_cal[(11, "w0")])
put("slider_spurious_det_cal_wf", det_cal[(11, "wf")])
put("ident_mae_share_s0_w0", RES["rec_s0_mae_w0"])
put("ident_mae_share_s0_wf", RES["rec_s0_mae_wf"])
put("misspec_share_w0", RES["rec_s10_share_med_w0"])
put("misspec_share_wf", RES["rec_s10_share_med_wf"])
# Y1: the spurious tau_play the plan asks S10 to report, and the tau_id behind the shares. Medians
# over the S10 draws; w0 in rating points, wf in rating points per SD of outcome.
put("misspec_tau_play_w0", float(np.median(REC[10][:, 2])))
put("misspec_tau_play_wf", float(np.median(REC[10][:, 7])))
put("misspec_tau_id_w0", float(np.median(REC[10][:, 3])))
put("misspec_tau_id_wf", float(np.median(REC[10][:, 8])))
put("hetero_share_wf", RES["rec_s9_share_med_wf"])
put("hetero_share_w0", RES["rec_s9_share_med_w0"])
tid_true = PI["tid_w0"]
put("trial1_bias_tau_id_w0", float(np.median((REC[0][:, 3] - tid_true) / tid_true)))
b0_true = float(F0["beta"][0])
put("trial1_bias_mean_w0", float(np.median((REC[0][:, 4] - b0_true) / b0_true)))
for nm in ("w0", "wf"):
    passed = (RES[f"ident_mae_share_s0_{nm}"] <= 0.10
              and abs(RES[f"ident_corr_tau_gamma_{nm}"]) <= 0.70
              and abs(RES[f"ident_corr_tau_s2_{nm}"]) <= 0.70
              and RES[f"rec_s9_share_med_{nm}"] <= 0.10
              and RES[f"rec_s10_share_med_{nm}"] <= 0.10)
    put(f"ident_pass_{nm}", int(passed))
put("h4_null_claim_counts", int(RES["h4_ci90_inside_bound"] == 1 and RES["ident_pass_wf"] == 1
                                and RES["h4_mde_play_share_wf"] <= 0.25))
put("h4_null_claim_counts_cal", int(RES["h4_ci90_inside_bound"] == 1 and RES["ident_pass_wf"] == 1
                                    and RES["h4_mde_play_share_wf_cal"] <= 0.25))
# X5: void flags for the plan-literal keys that use the critical value 2.71. Fixed rule: void if
# the S0 (no play variance) rejection rate at 2.71 exceeds 0.05 + 2 Monte Carlo SE. The flag
# changes no other number; quote the *_cal keys for MDE, power and the LRT p.
TYPEI_BOUND = 0.05 + 2.0 * math.sqrt(0.05 * 0.95 / K_USE)
put("rec_s0_typeI_bound", TYPEI_BOUND)
for nm, mde_key, pow_key, lrt_key in (("w0", "h2_mde_play_share_w0", "recovery_power_share25_w0",
                                       "h2_lrt_p_w0"),
                                      ("wf", "h4_mde_play_share_wf", "recovery_power_share25_wf",
                                       "h4_lrt_p_wf")):
    vflag = int(det[(0, nm)] > TYPEI_BOUND)
    put(f"{mde_key}_void", vflag)
    put(f"{pow_key}_void", vflag)
    put(f"{lrt_key}_void", vflag)
put("h4_null_claim_counts_void", RES["h4_mde_play_share_wf_void"])
print(f"void flags (S0 type I at 2.71 vs bound {TYPEI_BOUND:.4f}): w0 "
      f"{RES['h2_mde_play_share_w0_void']:.0f}, wf {RES['h4_mde_play_share_wf_void']:.0f}; "
      "quote *_cal for MDE, power and LRT p")
print(f"wf identifiability next to the slider artefact: ident_pass_wf {RES['ident_pass_wf']:.0f} "
      f"(plan rule, S11 not part of it); S11 spurious wf share {RES['rec_s11_share_med_wf']:.4f}; "
      "see tau_play_wf_t1..t3 for the information gradient")

# V2: s2-inflation sensitivity, always computed (never replaces the primary numbers):
# every s2_ip is multiplied by the S0 ratio of its parameter.
for nm, th, s2, meth, st, ms in (("w0", RA["w0"], RA["s2w0"], CFG["m_w0"], STARTS[0], MED_S2W0),
                                 ("wf", RA["wf"], RA["s2wf"], CFG["m_wf"], STARTS[1], MED_S2WF)):
    fac = RES[f"rec_s0_s2ratio_{nm}"]
    put(f"s2infl_factor_{nm}", fac)
    fi = est(meth, th, s2 * fac, S_pool, start=st)
    di = derive(fi, ms * fac)
    fa = fit_ml(th, s2 * fac, S_pool["X"], S_pool["idc"], Ni, start=st)
    fr = fit_ml(th, s2 * fac, S_pool["X"], S_pool["idc"], Ni, fixed=(0,), start=st)
    put(f"s2infl_lrt_stat_{nm}", max(2.0 * (fa["ll"] - fr["ll"]), 0.0))
    put(f"s2infl_icc_{nm}", di["icc"])
    put(f"s2infl_icc_obs_{nm}", di["icc_obs"])
    put(f"s2infl_tau_play_{nm}", di["tp_sd"])
    put(f"s2infl_tau_id_{nm}", di["tid_sd"])
    put(f"s2infl_excess_share_{nm}", di["excess"])
    put(f"s2infl_play_share_{nm}", di["share"])

# X6: the same sensitivity with s2 scaled by the precision-weighted factor rec_s0_pwz2 (the
# understatement that matters for the precision-weighted ML fit); never replaces the primary.
for nm, th, s2, meth, st, ms in (("w0", RA["w0"], RA["s2w0"], CFG["m_w0"], STARTS[0], MED_S2W0),
                                 ("wf", RA["wf"], RA["s2wf"], CFG["m_wf"], STARTS[1], MED_S2WF)):
    fac = RES[f"rec_s0_pwz2_{nm}"]
    put(f"s2pw_factor_{nm}", fac)
    fi = est(meth, th, s2 * fac, S_pool, start=st)
    di = derive(fi, ms * fac)
    fa = fit_ml(th, s2 * fac, S_pool["X"], S_pool["idc"], Ni, start=st)
    fr = fit_ml(th, s2 * fac, S_pool["X"], S_pool["idc"], Ni, fixed=(0,), start=st)
    put(f"s2pw_lrt_stat_{nm}", max(2.0 * (fa["ll"] - fr["ll"]), 0.0))
    put(f"s2pw_icc_{nm}", di["icc"])
    put(f"s2pw_icc_obs_{nm}", di["icc_obs"])
    put(f"s2pw_tau_play_{nm}", di["tp_sd"])
    put(f"s2pw_tau_id_{nm}", di["tid_sd"])
    put(f"s2pw_excess_share_{nm}", di["excess"])
    put(f"s2pw_play_share_{nm}", di["share"])

# ----------------------------------------------------------------------------
# 9. Robustness (descriptive, no correction)
# ----------------------------------------------------------------------------
log("robustness")


def fit_report(prefix, r, S, n_plays=None):
    pl = S["plays"]
    a0, a1 = stageB_pair(r, S, starts=STARTS)
    e0 = derive(a0, float(np.median(r["s2w0"][pl])))
    e1 = derive(a1, float(np.median(r["s2wf"][pl])))
    put(f"{prefix}_icc_w0", e0["icc"])
    put(f"{prefix}_tau_play_w0", e0["tp_sd"])
    put(f"{prefix}_icc_wf", e1["icc"])
    put(f"{prefix}_tau_play_wf", e1["tp_sd"])
    put(f"{prefix}_n_ids", S["n_ids"])
    put(f"{prefix}_n_plays", len(pl) if n_plays is None else n_plays)
    return e0, e1


# info_wf tertiles
info = 1.0 / RA["s2wf"]
cuts = np.quantile(info, [1.0 / 3.0, 2.0 / 3.0])
tert = np.digitize(info, cuts)
for th, s2, nm in ((RA["w0"], RA["s2w0"], "w0"), (RA["wf"], RA["s2wf"], "wf")):
    ft = fit_ml(th, s2, S_pool["X"], S_pool["idc"], Ni, pg=tert, n_pg=3)
    for j in range(3):
        put(f"tau_play_{nm}_t{j + 1}", math.sqrt(ft["tp"][j]))
    fr = fit_ml(th, s2, S_pool["X"], S_pool["idc"], Ni, pg=tert, n_pg=3, fixed=(2,))
    put(f"tau_play_{nm}_t3_lrt_p", lrt_p(max(2.0 * (ft["ll"] - fr["ll"]), 0.0)))


# method of moments (unweighted), overall and by day gap
def mom_pairs(theta, s2, sel_pairs=None):
    same = p_idc[1:] == p_idc[:-1]
    d = theta[1:] - theta[:-1]
    ss = s2[1:] + s2[:-1]
    gap = p_dn[1:] - p_dn[:-1]
    keep = same if sel_pairs is None else same & sel_pairs(gap)
    if keep.sum() == 0:
        raise RuntimeError("no consecutive play pairs for a method-of-moments number")
    v = float(np.mean((d[keep] ** 2 - ss[keep]) / 2.0))
    return math.sqrt(max(v, 0.0)), int(keep.sum())


put("mom_tau_play_w0", mom_pairs(RA["w0"], RA["s2w0"])[0])
put("mom_tau_play_wf", mom_pairs(RA["wf"], RA["s2wf"])[0])
for nm, rule in (("gap0", lambda g: g == 0), ("gap1_13", lambda g: (g >= 1) & (g <= 13)),
                 ("gap14plus", lambda g: g > 13)):
    v, n = mom_pairs(RA["w0"], RA["s2w0"], rule)
    put(f"mom_tau_play_w0_{nm}", v)
    put(f"n_pairs_{nm}", n)

# practice: drop first play (ids with 3+ plays); no missing plays
S_nf = make_samp((pid_nplays[p_idc] >= 3) & (p_pos > 0))
fit_report("nofirst", RA, S_nf)          # writes nofirst_icc_w0
S_ng = make_samp(pid_nmiss[p_idc] == 0)
fit_report("nogap", RA, S_ng)            # writes nogap_icc_w0

# per designVersion (>= 200 single-version repeat ids)
pid_dvmin = np.full(Ni, np.inf)
pid_dvmax = np.full(Ni, -np.inf)
np.minimum.at(pid_dvmin, p_idc, p_dv)
np.maximum.at(pid_dvmax, p_idc, p_dv)
for v in (1, 2, 3, 4, 5):
    ids_v = (pid_dvmin == v) & (pid_dvmax == v)
    put(f"dv{v}_n_single_version_ids", int(ids_v.sum()))
    if ids_v.sum() >= 200:
        fit_report(f"dv{v}", RA, make_samp(ids_v[p_idc], pooled=False))

# version-mixed sensitivity and id x group units (Stage A refit on these plays)
v_logtp = np.log(v_tp)
mix_sel = nvalid[v_row] >= 2
# Stage A for both is the all-valid-play fit (F1), so with n_ids_mixed = 0 these equal the
# primary fit by construction and are flagged not informative.
S_mix = make_samp(mix_sel, key=v_row, tpk=v_tp, logtp=v_logtp, g2=v_grp)
e0, _ = fit_report("mixed", RA_FULL, S_mix)
unit_key = v_row * 2 + v_grp
ucnt = pd.Series(1, index=unit_key).groupby(level=0).sum()
uk_ok = ucnt.reindex(unit_key).to_numpy() >= 2
S_ixg = make_samp(uk_ok, key=unit_key, tpk=v_tp, logtp=v_logtp, g2=v_grp)
fit_report("idxg", RA_FULL, S_ixg)
put("mixed_informative", int(RES["n_ids_mixed"] > 0))
put("idxg_informative", int(RES["n_ids_mixed"] > 0))

# gamma one grid step pair (0.10) below and above (wt, c re-estimated on all valid plays)
for nm, step in (("gamma_minus", -2), ("gamma_plus", 2)):
    gi_f = np.clip(RA["gi"] + step, 0, NG - 1)
    r = restrict(SA_all.fit(YS_all, ONES_V, fixed_gi=gi_f), pv)
    fit_report(nm, r, S_pool)


def variant(prefix, keep_v, rmask_v):
    """Refit Stage A on all valid plays kept (changed rating mask), Stage B on primary ids
    whose kept plays number 2 or more."""
    kidx = np.flatnonzero(keep_v)
    bb = build(v_all[kidx], rmask_v[kidx])
    _, okv, _, _ = literal_valid(bb, SLIDER_MIN_RATINGS)   # primary (plan-literal) rule, V1
    sub = kidx[okv]
    bb = subset_bb(bb, okv)
    sa = StageA(bb["Fr"], bb["T"], bb["C"], bb["Mk"], bb["grp"], CFG["rho"])
    ys = sa.ystats(bb["Y"])
    r = sa.fit(ys, np.ones(len(sub)))
    pp = PPOS_OF_V[sub]
    isp = pp >= 0
    ids_k = np.where(isp, p_idc[np.maximum(pp, 0)], 0)
    cnt = np.bincount(ids_k[isp], minlength=Ni)
    q = np.flatnonzero(isp & (cnt[ids_k] >= 2))
    rq = restrict(r, q)
    ppq = pp[q]
    S = make_samp(np.ones(len(q), dtype=bool), key=p_idc[ppq], tpk=p_tp[ppq],
                  logtp=p_logtp[ppq], g2=p_grp[ppq])
    put(f"{prefix}_gamma_g1", r["gamma"][0])
    put(f"{prefix}_gamma_g2", r["gamma"][1])
    return fit_report(prefix, rq, S)


ALL_V = np.ones(len(v_all), dtype=bool)
# trial-1 rating removed
rm_t1 = rated_v.copy()
rm_t1[:, 0] = False
variant("t1removed", ALL_V, rm_t1)
# plays with 3+ ratings at 0 or 100 excluded
n_bound_v = np.sum(rated_v & ((hap_v == 0) | (hap_v == 100)), 1)
put("n_plays_primary_bounded3", int(np.sum(n_bound_v[pv] >= 3)))
variant("bounded_excl", n_bound_v < 3, rated_v)
# unmoved slider (carried stage 5 condition): ratings equal to the cursor start point dropped
variant("slider_drop", ALL_V, rated_v & ~unmoved_v)

# deviceType (carried stage 5 condition): distribution of primary ids, per-level if >= 20%
dev_id = np.array([str(c_dev[r]) for r in uniq_rows])
levels, counts = np.unique(dev_id, return_counts=True)
for lv, cn in zip(levels, counts):
    nm = re.sub(r"[^A-Za-z0-9]", "_", lv) or "blank"
    share = cn / Ni
    put(f"device_share_{nm}", share)
    if share >= 0.20:
        fit_report(f"device_{nm}", RA, make_samp((dev_id == lv)[p_idc]))

# play-level descriptives
# play_r2 definition (V5; the plan does not define it): for each primary play,
#   R^2_p = 1 - SSR_p / SST_p, with
#   SSR_p = sum over rated trials of (rating - wt_g*time_in_play - c*cursor_c - w0_p
#           - wf_p*feedback_F)^2 at the selected gamma (the common terms are part of the fit),
#   SST_p = sum over rated trials of (rating - mean rating of the play)^2 (raw rating).
# Plays with SST_p = 0 (constant rating) have no R^2 and are left out of the median.
sst = YS_prim["syy"] - YS_prim["sy"] ** 2 / SA_prim.n
r2_def = sst > 1e-9
put("play_r2_median", float(np.median(1.0 - RA["ssr"][r2_def] / sst[r2_def])))
put("n_plays_r2_undefined", int(np.sum(~r2_def)))
b_w0, _ = eb(F0)
# id-level w0 = mean over the id's primary plays of x'beta, plus the EB id effect b_i
xb_mean = np.bincount(p_idc, S_pool["X"] @ F0["beta"], Ni) / pid_nplays
id_level = xb_mean + b_w0
put("id_w0_eb_sd", float(np.std(id_level, ddof=1)))
put("id_w0_eb_p10", np.percentile(id_level, 10))
put("id_w0_eb_p90", np.percentile(id_level, 90))

# V4: descriptive per-play check (critic, lab head route): does the play's share of ratings
# at the cursor start point go with the size of its play-level deviation |u_p|?
# u_p = theta_hat - x'beta - EB b_i, primary plays. Spearman, no correction, not a test of H2-H4.
share_start_p = unmoved_p.sum(1) / rated_p.sum(1)
for nm, f, th in (("w0", F0, RA["w0"]), ("wf", F1, RA["wf"])):
    bq, _ = eb(f)
    u = th - S_pool["X"] @ f["beta"] - bq[S_pool["idc"]]
    undefined = int(np.std(share_start_p) == 0 or np.std(np.abs(u)) == 0)
    put(f"slider_absu_undefined_{nm}", undefined)
    if not undefined:      # degenerate-data guard only (a constant variable), not a result branch
        sp = stats.spearmanr(share_start_p, np.abs(u))
        put(f"slider_absu_spearman_{nm}", float(sp.statistic))
        put(f"slider_absu_spearman_p_{nm}", float(sp.pvalue))
put("slider_absu_n_plays", Pp)

# Carrillo-like bridge: first play vs first later play > 13 days apart (primary ids)
first_idx = np.flatnonzero(p_pos == 0)
dn_first = np.empty(Ni)
dn_first[p_idc[first_idx]] = p_dn[first_idx]
cand_l = np.flatnonzero(p_dn - dn_first[p_idc] > 13)
ids_l, pos_l = np.unique(p_idc[cand_l], return_index=True)
later = cand_l[pos_l]
fst = np.empty(Ni, dtype=int)
fst[p_idc[first_idx]] = first_idx
fi = fst[ids_l]
if len(ids_l) < 3:
    raise RuntimeError(f"bridge needs at least 3 ids with a pair > 13 days apart, found {len(ids_l)}")
put("n_ids_bridge", len(ids_l))
put("bridge_pearson_w0", stats.pearsonr(RA["w0"][fi], RA["w0"][later]).statistic)
put("bridge_spearman_w0", stats.spearmanr(RA["w0"][fi], RA["w0"][later]).statistic)
put("bridge_pearson_wf", stats.pearsonr(RA["wf"][fi], RA["wf"][later]).statistic)
put("bridge_spearman_wf", stats.spearmanr(RA["wf"][fi], RA["wf"][later]).statistic)


def bridge_gen(pre, n_name, idc, dn, w0, wf):
    """X2: same bridge on any sorted (id, timesPlayed) play set: first play of each id vs its
    first later play with a dayNumber difference > 13."""
    nid = int(idc.max()) + 1
    pos = pos_in_block(idc)
    f_idx = np.flatnonzero(pos == 0)
    dnf = np.empty(nid)
    dnf[idc[f_idx]] = dn[f_idx]
    cl = np.flatnonzero(dn - dnf[idc] > 13)
    il, pl_ = np.unique(idc[cl], return_index=True)
    lat = cl[pl_]
    fs = np.empty(nid, dtype=int)
    fs[idc[f_idx]] = f_idx
    ff = fs[il]
    if len(il) < 3:
        raise RuntimeError(f"bridge {pre}: needs at least 3 ids with a pair > 13 days apart")
    put(n_name, len(il))
    put(f"{pre}_pearson_w0", stats.pearsonr(w0[ff], w0[lat]).statistic)
    put(f"{pre}_spearman_w0", stats.spearmanr(w0[ff], w0[lat]).statistic)
    put(f"{pre}_pearson_wf", stats.pearsonr(wf[ff], wf[lat]).statistic)
    put(f"{pre}_spearman_wf", stats.spearmanr(wf[ff], wf[lat]).statistic)


# X2: rederiver's bridge reading (all explore ids with valid plays, design-switch ids included)
bridge_gen("bridge_allids", "n_ids_bridge_allids", np.unique(v_row, return_inverse=True)[1], v_dn,
           RA_FULL["w0"], RA_FULL["wf"])


def play_r2_ycommon(Y, T, C, Mk, r):
    """X3: rederiver's R2 reading: SST of (rating - wt*time - c*cursor) about its play mean."""
    n = Mk.sum(1)
    z = (Y - r["wtp"][:, None] * T - r["cp"][:, None] * C) * Mk
    sstz = (z * z).sum(1) - z.sum(1) ** 2 / n
    d = sstz > 1e-9
    return float(np.median(1.0 - r["ssr"][d] / sstz[d])), int(np.sum(~d))


_r2c, _r2u = play_r2_ycommon(BB["Y"][pv], Tp, Cp, Mkp, RA)
put("play_r2_median_ycommon", _r2c)
put("n_plays_r2_ycommon_undefined", _r2u)

# return selection over all valid explore plays (single-play ids included)
log("return-selection models")
R_all = RA_FULL                            # all-valid-play Stage A fit (F1)
pos_all = v_all                            # positions in the sorted all-play arrays
nxt_same = np.r_[a_row[1:] == a_row[:-1], False]
next_obs = nxt_same[pos_all].astype(float)
next_dn = np.r_[a_dn[1:], np.nan][pos_all]
gap_next = next_dn - v_dn
fb_total = np.nansum(o_s[v_all], 1)


def zsc(x):
    return (x - x.mean()) / x.std()


Xr = np.column_stack([np.ones(len(v_all)), zsc(R_all["w0"]), zsc(fb_total), v_logtp,
                      (v_grp == 1).astype(float)])
ret_fb = 0
with warnings.catch_warnings(record=True) as wl:
    warnings.simplefilter("always")
    try:
        gl = sm.GLM(next_obs, Xr, family=sm.families.Binomial()).fit(
            cov_type="cluster", cov_kwds={"groups": v_row})
        conv = bool(getattr(gl, "converged", True))
    except Exception as ex:
        if "separation" in (str(ex) + type(ex).__name__).lower():
            gl, conv = None, False
        else:
            raise
    sep = any("separation" in (str(w.message) + w.category.__name__).lower() for w in wl)
if gl is None or sep or not conv:
    ret_fb = 1
    mw = stats.mannwhitneyu(R_all["w0"][next_obs == 1], R_all["w0"][next_obs == 0])
    put("ret_mw_p", float(mw.pvalue))
put("ret_fallback_used", ret_fb)
if gl is None:
    raise RuntimeError("return logistic model failed by separation; ret_or_w0 cannot be computed "
                       "(Mann-Whitney fallback p printed in ret_mw_p)")
bw, sew = float(gl.params[1]), float(gl.bse[1])
put("ret_or_w0", math.exp(bw))
put("ret_or_w0_ci_low", math.exp(bw - 1.959963984540054 * sew))
put("ret_or_w0_ci_high", math.exp(bw + 1.959963984540054 * sew))
put("ret_or_fb", math.exp(float(gl.params[2])))
put("n_plays_return", len(v_all))
# Fix round 1 (r20261105094848-847b79): on the full exploration part the gap OLS returned NaN
# coefficients, because statsmodels OLS propagates NaN in y. log(1+day_gap) is undefined when
# dayNumber of this or the next play is missing, and a negative gap (next play by timesPlayed
# has an earlier dayNumber) is not a day gap. Those plays are left out of this robustness OLS
# only, by a data-validity rule that does not look at any result; their counts are reported.
gap_fin = np.isfinite(gap_next)
put("ret_gap_n_next_obs", int(np.sum(next_obs == 1)))
put("ret_gap_n_excl_nan", int(np.sum((next_obs == 1) & ~gap_fin)))
put("ret_gap_n_excl_negative", int(np.sum((next_obs == 1) & gap_fin & (gap_next < 0))))
hn = (next_obs == 1) & gap_fin & (gap_next >= 0)
put("ret_gap_n_plays", int(hn.sum()))
print(f"return gap OLS: {int(np.sum(next_obs == 1))} plays with a later play, "
      f"{int(np.sum((next_obs == 1) & ~gap_fin))} with missing dayNumber, "
      f"{int(np.sum((next_obs == 1) & gap_fin & (gap_next < 0)))} with a negative gap, "
      f"{int(hn.sum())} used")
if hn.sum() > 5:
    og = sm.OLS(np.log1p(gap_next[hn]), Xr[hn]).fit(cov_type="cluster",
                                                     cov_kwds={"groups": v_row[hn]})
    put("ret_gap_coef_w0", float(og.params[1]))
    put("ret_gap_coef_w0_ci_low", float(og.conf_int()[1, 0]))
    put("ret_gap_coef_w0_ci_high", float(og.conf_int()[1, 1]))
print("return model: no downloadDate field in the table, so right-censoring by the end of data "
      "collection (2015-10-05) is a stated limit of ret_or_w0")

# ----------------------------------------------------------------------------
# X1: robustness and descriptive numbers under the analyst [1,F] validity reading (valalt_*),
# each computed exactly as its primary counterpart above, on that reading's own sample.
# ----------------------------------------------------------------------------
log("validity sensitivity: robustness and descriptive numbers")
A_RA, A_FULL = ALT_NULL["ra"], ALT_NULL["full"]
A_F0, A_F1 = ALT_NULL["f0"], ALT_NULL["f1"]
A_S = ALT_CTX["S"]
A_idc = ALT_CTX["pidc"]
A_Ni = A_S["n_ids"]
A_pv = ALT_CTX["pv"]
A_sa = ALT_CTX["sa"]
A_pos = pos_in_block(A_idc)
A_np = np.bincount(A_idc, minlength=A_Ni)

# info_wf tertiles (pooled cut points of the reading's own primary plays)
a_info = 1.0 / A_RA["s2wf"]
a_tert = np.digitize(a_info, np.quantile(a_info, [1.0 / 3.0, 2.0 / 3.0]))
for th, s2, nm in ((A_RA["w0"], A_RA["s2w0"], "w0"), (A_RA["wf"], A_RA["s2wf"], "wf")):
    ft = fit_ml(th, s2, A_S["X"], A_S["idc"], A_Ni, pg=a_tert, n_pg=3)
    for j in range(3):
        put(f"valalt_tau_play_{nm}_t{j + 1}", math.sqrt(ft["tp"][j]))
    fr = fit_ml(th, s2, A_S["X"], A_S["idc"], A_Ni, pg=a_tert, n_pg=3, fixed=(2,))
    put(f"valalt_tau_play_{nm}_t3_lrt_p", lrt_p(max(2.0 * (ft["ll"] - fr["ll"]), 0.0)))


def mom_gen(theta, s2, idc, dn, rule=None):
    same = idc[1:] == idc[:-1]
    d = theta[1:] - theta[:-1]
    ss = s2[1:] + s2[:-1]
    gap = dn[1:] - dn[:-1]
    keep = same if rule is None else same & rule(gap)
    if keep.sum() == 0:
        raise RuntimeError("no consecutive play pairs for a valalt method-of-moments number")
    v = float(np.mean((d[keep] ** 2 - ss[keep]) / 2.0))
    return math.sqrt(max(v, 0.0)), int(keep.sum())


put("valalt_mom_tau_play_w0", mom_gen(A_RA["w0"], A_RA["s2w0"], A_idc, ALT_CTX["pdn"])[0])
put("valalt_mom_tau_play_wf", mom_gen(A_RA["wf"], A_RA["s2wf"], A_idc, ALT_CTX["pdn"])[0])
for nm, rule in (("gap0", lambda g: g == 0), ("gap1_13", lambda g: (g >= 1) & (g <= 13)),
                 ("gap14plus", lambda g: g > 13)):
    v, n = mom_gen(A_RA["w0"], A_RA["s2w0"], A_idc, ALT_CTX["pdn"], rule)
    put(f"valalt_mom_tau_play_w0_{nm}", v)
    put(f"valalt_n_pairs_{nm}", n)

# drop first play (ids with 3+ plays), no missing plays, version-mixed
fit_report("valalt_nofirst", A_RA, samp_gen((A_np[A_idc] >= 3) & (A_pos > 0), A_idc,
                                            ALT_CTX["plogtp"], ALT_CTX["pgrp"], ALT_CTX["ptp"]))
a_nmiss = n_missing_row[ALT_CTX["ur"]]
fit_report("valalt_nogap", A_RA, samp_gen(a_nmiss[A_idc] == 0, A_idc, ALT_CTX["plogtp"],
                                          ALT_CTX["pgrp"], ALT_CTX["ptp"]))
a_vr = ALT_CTX["vr"]
a_vtp = a_tp[ALT_VA]
fit_report("valalt_mixed", A_FULL, samp_gen(ALT_CTX["nv_row"][a_vr] >= 2, a_vr, np.log(a_vtp),
                                            grp_all[ALT_VA], a_vtp))

# G2 without the cursor term
a_rn = restrict(A_sa.fit(ALT_CTX["ys"], np.ones(len(ALT_VA)), cursor=False), A_pv)
a_sg2 = ALT_CTX["Sg"][1]
a_pl = a_sg2["plays"]
a_an = est(CFG["m_w0"], a_rn["w0"][a_pl], a_rn["s2w0"][a_pl], a_sg2, start=STARTS[0])
a_tpnc = derive(a_an, float(np.median(a_rn["s2w0"][a_pl])))["tp_sd"]
put("valalt_g2_tau_play_w0_nocursor", a_tpnc)
put("valalt_anchor_delta_tau_play_w0", a_tpnc - ALT_PT["g2_tp_w0"])

# play R2, both readings of its definition (X3)
a_Y = ALT_CTX["ys"]["Y"][A_pv]
a_T, a_C, a_Mk = A_sa.T[A_pv], A_sa.C[A_pv], A_sa.Mk[A_pv]
a_n = a_Mk.sum(1)
a_sst = (a_Y * a_Y).sum(1) - a_Y.sum(1) ** 2 / a_n
a_def = a_sst > 1e-9
put("valalt_play_r2_median", float(np.median(1.0 - A_RA["ssr"][a_def] / a_sst[a_def])))
put("valalt_n_plays_r2_undefined", int(np.sum(~a_def)))
_r2c, _r2u = play_r2_ycommon(a_Y, a_T, a_C, a_Mk, A_RA)
put("valalt_play_r2_median_ycommon", _r2c)
put("valalt_n_plays_r2_ycommon_undefined", _r2u)

# id-level EB w0
a_b0, _ = eb(A_F0)
a_lvl = np.bincount(A_idc, A_S["X"] @ A_F0["beta"], A_Ni) / A_np + a_b0
put("valalt_id_w0_eb_sd", float(np.std(a_lvl, ddof=1)))
put("valalt_id_w0_eb_p10", np.percentile(a_lvl, 10))
put("valalt_id_w0_eb_p90", np.percentile(a_lvl, 90))

# bridge: primary ids of this reading, and all ids with valid plays of this reading
bridge_gen("valalt_bridge", "valalt_n_ids_bridge", A_idc, ALT_CTX["pdn"],
           A_RA["w0"], A_RA["wf"])
bridge_gen("valalt_bridge_allids", "valalt_n_ids_bridge_allids",
           np.unique(a_vr, return_inverse=True)[1], a_dn[ALT_VA], A_FULL["w0"], A_FULL["wf"])

# return-selection logistic GLM over all valid plays of this reading (plan rule 5 fallback)
a_next = nxt_same[ALT_VA].astype(float)
a_Xr = np.column_stack([np.ones(len(ALT_VA)), zsc(A_FULL["w0"]), zsc(np.nansum(o_s[ALT_VA], 1)),
                        np.log(a_vtp), (grp_all[ALT_VA] == 1).astype(float)])
a_gl = None
a_conv = False
with warnings.catch_warnings(record=True) as wl:
    warnings.simplefilter("always")
    try:
        a_gl = sm.GLM(a_next, a_Xr, family=sm.families.Binomial()).fit(
            cov_type="cluster", cov_kwds={"groups": a_row[ALT_VA]})
        a_conv = bool(getattr(a_gl, "converged", True))
    except Exception as ex:
        if "separation" in (str(ex) + type(ex).__name__).lower():
            a_gl = None
        else:
            raise
    a_sep = any("separation" in (str(w.message) + w.category.__name__).lower() for w in wl)
a_fb = int(a_gl is None or a_sep or not a_conv)
put("valalt_ret_fallback_used", a_fb)
put("valalt_n_plays_return", len(ALT_VA))
if a_fb:
    put("valalt_ret_mw_p", float(stats.mannwhitneyu(A_FULL["w0"][a_next == 1],
                                                    A_FULL["w0"][a_next == 0]).pvalue))
if a_gl is not None:
    a_bw, a_sew = float(a_gl.params[1]), float(a_gl.bse[1])
    put("valalt_ret_or_w0", math.exp(a_bw))
    put("valalt_ret_or_w0_ci_low", math.exp(a_bw - 1.959963984540054 * a_sew))
    put("valalt_ret_or_w0_ci_high", math.exp(a_bw + 1.959963984540054 * a_sew))

# ----------------------------------------------------------------------------
# 10. Figure
# ----------------------------------------------------------------------------
factoryplot.figure("b20_param_null_tau_play_w0", "hist", pnull[:, 0],
                   labels=("tau_play_w0 (rating points)", "Count"),
                   n_inferential="k_param_null",
                   title="No-play-variance null of tau_play(w0), primary sample")

# ----------------------------------------------------------------------------
# 11. Results
# ----------------------------------------------------------------------------
bad = [k for k, v in RES.items() if not np.isfinite(v)]
if bad:
    raise RuntimeError(f"non-finite result numbers: {bad}")
# W4: every key number of the plan must be present under its planned name
PLAN_KEYS = """n_ids_explore n_ids_2plus n_ids_3plus n_ids_5plus n_ids_10plus n_plays_valid
n_plays_excluded n_ids_primary n_plays_primary n_ids_g1 n_ids_g2 n_ids_mixed n_ids_no_gaps
gamma_g1 gamma_g2 scale_g1 scale_g2 c_cursor_g2 wt_g1 wt_g2 h1_icc_w0 h1_icc_w0_ci_low
h1_icc_w0_ci_high falsification_stat h1_p_adj h1_icc_obs_w0 tau_id_w0 median_s_w0
h2_tau_play_w0 h2_tau_play_w0_ci_low h2_tau_play_w0_ci_high h2_excess_share_w0 h2_null_p95_w0
h2_p_adj h3_icc_wf h3_icc_wf_ci_low h3_icc_wf_ci_high h3_icc_obs_wf h3_p_adj tau_id_wf
median_s_wf h4_tau_play_wf h4_play_share_wf h4_play_share_wf_ci90_low h4_play_share_wf_ci90_high
h4_p_equiv_adj h4_mde_play_share_wf h2_mde_play_share_w0 recovery_power_share25_w0
recovery_power_share25_wf ident_mae_share_s0_w0 ident_mae_share_s0_wf ident_corr_tau_gamma_w0
ident_corr_tau_gamma_wf ident_corr_tau_s2_wf ident_pass_w0 ident_pass_wf trial1_bias_tau_id_w0
null_perm_icc_w0_p95 null_perm_icc_obs_wf_p95 null_tau_play_w0_median null_tau_play_wf_p95
misspec_share_w0 misspec_share_wf hetero_share_wf g1_icc_w0 g1_icc_w0_ci_low g1_icc_w0_ci_high
g2_icc_w0 g2_icc_w0_ci_low g2_icc_w0_ci_high g1_tau_play_w0 g1_tau_play_w0_ci_low
g1_tau_play_w0_ci_high g2_tau_play_w0 g2_tau_play_w0_ci_low g2_tau_play_w0_ci_high g1_icc_wf
g1_icc_wf_ci_low g1_icc_wf_ci_high g2_icc_wf g2_icc_wf_ci_low g2_icc_wf_ci_high het_icc_w0_diff
het_icc_w0_p_adj het_tau_play_w0_diff het_tau_play_w0_p_adj het_icc_wf_diff het_icc_wf_p_adj
g2_tau_play_w0_nocursor anchor_delta_tau_play_w0 anchor_delta_tau_play_w0_ci_low
anchor_delta_tau_play_w0_ci_high tau_play_wf_t1 tau_play_wf_t2 tau_play_wf_t3
tau_play_wf_t3_lrt_p tau_play_w0_t1 tau_play_w0_t3 mom_tau_play_w0 mom_tau_play_wf
mom_tau_play_w0_gap0 mom_tau_play_w0_gap1_13 mom_tau_play_w0_gap14plus beta_logtp_w0
beta_logtp_w0_ci_low beta_logtp_w0_ci_high beta_logtp_wf mixed_icc_w0 mixed_tau_play_w0
nogap_icc_w0 nofirst_icc_w0 ret_or_w0 ret_or_w0_ci_low ret_or_w0_ci_high n_plays_return
bridge_pearson_w0 bridge_spearman_w0 bridge_pearson_wf bridge_spearman_wf n_ids_bridge
lopo_cov90 lopo_calib_slope lopo_rmse_id_median lopo_rmse_id_p10 lopo_rmse_id_p90
lopo_drmse_mean lopo_drmse_ci_low lopo_drmse_ci_high n_ids_lopo id_w0_eb_sd id_w0_eb_p10
id_w0_eb_p90 play_r2_median ppc_r1_real ppc_r1_null fallback_used_w0 fallback_used_wf
mc_scaled_down""".split()
missing = [k for k in PLAN_KEYS if k not in RES]
if missing:
    raise RuntimeError(f"plan key numbers missing from the results: {missing}")
print(f"all {len(PLAN_KEYS)} plan key numbers present")
log(f"writing {len(RES)} numbers")
factoryplot.results(RES)
log("done")
