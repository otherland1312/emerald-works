#!/usr/bin/env python3
"""
B22 stage 5 analysis script. EXPLORATORY: exploration ids only; nothing here is a confirmatory result.

Task      : project labB-b22, stage 5-analysis, analysis_script run r20261104162346-12e1fa,
            fix round 1 run r20261104171448-e2eba4 (one-run compute_level projection)
Date      : 2026-11-04
Role      : analyst (statistician); implements analysis/plan.md revision 5.1 as frozen
Inputs    : /data/gbe-dryad-prr4xgxkk/subjData.tsv (exploration part, read-only)
            /job/vocabulary.csv
            env FACTORY_SANDBOX_S (wall-time budget of one sandbox run)
Outputs   : /out/results.json (factoryplot.results), figures (factoryplot.figure),
            /out/group_slots.json, /out/data_checks.json, /out/step0_dryrun.json (compute_level, timings)
Checkpoint: /ckpt through factoryplot.unit (each fit, scoring pass, permutation and swap repeat is one unit)
Seeds     : fixed by the plan, used everywhere through these constants only:
            22022 id bootstrap, 22023 donor swap, 22024 randomised PIT, 22025 sign-flip fallback,
            22026 group bootstrap, 22027 within-id permutation null, 22028 synthetic dry run.

Long-run behaviour (fix round 1): the whole pipeline must fit ONE sandbox run. Step 0a times every unit
type at level 0 (on 1/10 of the full-size S0 ids, scaled up) and fixes compute_level as the smallest level
whose projected TOTAL run time fits 0.8 x FACTORY_SANDBOX_S (plan section 12 projection rules); if none
fits it stops before any long fit. Every heavy step is still a checkpointed unit (restart safety). Before
a unit starts, the script stops with a clear message if less than 10% of FACTORY_SANDBOX_S is left.
Results are written only when every unit is finished.

Fix round 2 (run r20261105092904-84292b, after critic r20261104175417-13f706 REVISE and lab head
r20261104175614-d9fb83). What changed, and nothing else:
- Undefined numbers. The plan defines some numbers as NaN (merged group slots, Cochran Q not run,
  falsification_k_first when no k fires). factoryplot.results accepts only finite values and fails on a
  missing plan key, so a plan key that is undefined still carries the value -999 in results.json, but it
  is now listed with its reason in /out/undefined_numbers.json, and chk_n_undefined_plan_numbers counts
  them. Undefined check (non-plan) numbers are left out of results.json and listed in the same file.
- Age. The age column is a code 1 to 7 with no documented map to years. The plan's year-band names
  (age18to29 ...) are undefined (-999 with a reason) while age is coded; the same partition is reported
  under code-based names (age_code1to2, age_code3, age_code4, age_code5, age_code6to7) as check numbers,
  and the family C age test uses these code groups.
- EM. Cap raised from 500 to EM_MAXIT under the plan's stopping rule (total log-likelihood change below
  1e-6). Iterations, final change and a convergence flag are reported for H, H0s, H0sd, H0sda, Hg and Ha.
- Pilot label (chk_pilot, /out/run_label.json), raw H2 and H5 codes, the timesPlayed minimum and the
  designVersion mix of ids with no first play, the rating-1-after-trial-1 sensitivity (descriptive), and
  the correlated-sigma synthetic scenario S1gs (descriptive).

Fix run r20261105093832-3c7d61 (the run above stopped in step 0a: level 4 projected 1998s, cap 1440s).
What changed, and nothing else:
- Step 0a projection. The projection counted every real-data fit, scoring pass and permutation repeat at
  full synthetic size (17,000 training / 11,300 held-out ids). The real-data units now scale with the
  number of mounted exploration ids (an upper bound for training and held-out ids; read from the id
  column only, before step 0), with a floor of 1/TIME_SUB, which is the measured subsample time itself.
  The synthetic step 0b units stay at full size. Level definitions, the 0.8 x FACTORY_SANDBOX_S cap and
  the per-unit time guard are unchanged. Depends only on id counts and run time, never on outcomes.
- mi_of: the division is done only on cells with pi(g,s) > 0 (same value, no divide-by-zero warning).

Fix run r20261105142903-521d1d (the run on the full exploration part stopped: pi_gs_mi = inf from mi_of).
What changed, and nothing else:
- mi_of now works in log space: log pi(g,s) - log pi(g) - log pi(s) over cells with pi(g,s) > 0, and
  empty cells contribute 0 (0 log 0 = 0, plan section 19 definition). Cause of the inf: with the EM cap
  at 5,000 some cells hold subnormal weights, so pi(g) pi(s) underflowed to 0 while pi(g,s) > 0. The
  estimand is unchanged. mi_of is the only entropy or mutual-information computation in the script
  (pi_gs_mi, sim_pi_gs_mi_S1g, sim_pi_gs_mi_S1gs all use it); the other log terms go through lsf/lpi
  (floored at 1e-300) or guarded divisions.

Fix round 3 (run r20261106081041-a4a1d7, after critic r20261106080436-f603ec REVISE and lab head
r20261106080925-86f30f). What changed, and nothing else:
- First play. The global all() switch is replaced by a per-id rule (first_play_rule). Primary set (plan
  section 2 item 2, literal): the play with timesPlayed == 1. An id with no such play has no first play and
  is excluded. Named sensitivity sens_incl_*: the primary set plus those ids, each with its first play
  element (order confirmed from dayNumber). Two edge cases are counted: several plays with timesPlayed == 1
  (earliest taken), and a timesPlayed list that cannot be aligned with the plays (plan fallback, first
  element, for that id). The definition of timesPlayed stays [unverified]: the PDF and .m are not extracted.
- is_counter failure counts per clause (chk_firstrule_*) and the selection report of the ids with no
  timesPlayed == 1 (chk_nofirst_*; reason [unverified]).
- EM cap: stays 5,000 (chk_em_cap). No change in this round; plan.md says 500 and is not in this role's
  write scope, so the difference is logged as a deviation. Its source is a process decision, no outcome.
- Added AFTER SEEING RESULTS, all descriptive, no rule changes, names start with posthoc_: H0sd over H0sd_w
  on the permuted ratings (seed 22027); synthetic scenario S0ar (AR(1) residuals, rho fixed at AR_RHO, no
  drift spread, no outcome-weight spread); HHwg_perm and the E band under S0, S1, S1g; the E band low bound
  and HHwg_perm of the rbX sets; rb4 means without end ratings; per-design CIs for location and age groups.
- Before any long fit, prep_compute runs on the first rows as a format check (no number is kept).

Fix round 4 (run r20261106100219-2b8f1e, after critic r20261106095655-3a0213 REVISE and lab head
r20261106100052-f43939). EM_MAXIT, seeds, rules and primary scoring are unchanged. What changed, and nothing else:
- em() keeps pi as it stands after EM_SNAP = 500 M steps of the same loop (same start, or pi at the stop if the
  tolerance stops the loop earlier). Nothing in the primary fit reads it.
- Added AFTER SEEING RESULTS, descriptive, no rule uses them: cap500_* (H family rescored with the iteration-500
  pi of H, floor as in the primary scoring); chk_pi_zero_* and chk_pi_lt1e300_* per EM fit at both caps
  (lt1e300 includes the exact zeros); chk_em_dlast_at500_*; nofloor_* (H_wg, H_wgm and the sigma-mixture models
  rescored at cap 5,000 with true log pi, minus infinity for empty cells); nofloorH_* (H itself rescored the
  same way, because a floor fix would change both sides of the contrast).
- Plan alignment: cov90_H_noends, cov50_H_noends and pit_maxdev_H_noends now follow plan.md:127 (per-id averages,
  ids without such targets left out). The earlier pooled values stay as pooled_*.

Run r20261110133701-b670dd (owner decision record 180 and D-046, 2026-11-10). What changed, and nothing else:
- Not estimable numbers. Every number the plan defines as NaN or that the data cannot estimate (put_undef) is
  now written as NaN in results.json, never as -999. This covers plan keys (falsification_k_first when no k
  fires, the plan's year-band age groups while age is coded, merged group slots, Cochran Q not run) and check
  keys, which were left out before and are now NaN too. -999.0 survives only as NA_UNIT, an internal marker
  inside the checkpointed prep unit (pack needs finite arrays); a guard stops the run if it reaches results.
  The primary number must be estimable. No computation, seed, rule or estimand changes.
- Field definitions (timesPlayed, dayNumber, id unit, slider start): the check is waived by the owner. They
  stay [unverified] assumptions from data/docs/gbe-dryad-prr4xgxkk/README_Rutledge_GBE_risk_data.md. No new
  extraction, no code change from this.

Run r20261112154754-e12a40 (back from the paper review, point 1934). Every existing number, name and
computation is unchanged; the additions draw no random numbers (they reuse the shared bootstrap index matrix,
seed 22022) and come after the values they read. Added, descriptive, no rule uses them (revreview_names):
- H over R1 per k, max-t band and k 6 to 11 mean with CI (rev_gain_HR1_*).
- P per-position log score: id-bootstrap CIs at k 1 and 11 and for the slope, the ratio of the P slope to the
  H-P gain slope with its CI, and the one-tenth criterion of claim C2 as 0/1 numbers (rev_p_*).
- Share of held-out ids with a duplicate profile in training, an upper bound (rev_dup_profile_heldout_share).
- H5 band over k 6 to 11, the quantity the code 1 rule tests (h5_H0sdH0sdw_band_*_k6to11).
- k = 0 identity maximum against the plan's 1e-9 check, and EM summary (rev_k0_*, rev_em_*).
- H1 t statistic, df and log10 p, since the raw p underflows to 0 (rev_h1_*).
"""

import os
import sys
import time
import json
import hashlib
import ast

import numpy as np
import pandas as pd
from scipy import stats, optimize
from scipy.special import ndtr
from statsmodels.stats.multitest import multipletests

import factoryplot

T_START = time.time()
BUDGET = float(os.environ.get("FACTORY_SANDBOX_S", "inf"))
MARGIN = 0.1 * BUDGET if np.isfinite(BUDGET) else 0.0

DATA = "/data/gbe-dryad-prr4xgxkk/subjData.tsv"
VOCAB = "/job/vocabulary.csv"
OUT = "/out"

SEED_BOOT = 22022
SEED_SWAP = 22023
SEED_PIT = 22024
SEED_FLIP = 22025
SEED_GROUP = 22026
SEED_PERM = 22027
SEED_SIM = 22028

DELTA = 0.02
PRIMARY = "h1_gain_HP_mean"   # plan primary number; must be estimable
NA_UNIT = -999.0     # internal marker inside checkpoint units only (pack needs finite arrays); never written as a result
NOT_ESTIMABLE = float("nan")   # D-046: value written for every number the data cannot estimate; see undefined_numbers.json
EM_TOL = 1e-6        # plan section 3 stopping rule
EM_MAXIT = 5000      # fix round 2: cap raised from 500 (lab head r20261104175614-d9fb83)
EM_SNAP = 500        # fix round 4: pi kept after this many M steps, the plan's literal cap (descriptive numbers only)
UNITS_EXPLORE_FULL = 28386   # split record units_explore of subjData.tsv
RHO_GS = 0.8         # S1gs: correlation of log sigma with gamma (synthetic, arbitrary)
LOG2PI = np.log(2.0 * np.pi)
J = 12               # ratings per play

GAM19 = np.round(np.arange(1, 20) * 0.05, 2)
GAM10 = np.round(0.05 + np.arange(10) * 0.10, 2)

N_TR_SIM, N_HO_SIM = 17000, 11300
SCEN = {  # outcome-weight SD, drift SD, gamma uniform 0.3 to 0.9
    "S0": (0.0, 0.05, False), "S1": (0.2, 0.05, False), "S1g": (0.0, 0.05, True),
    "S0d": (0.0, 0.0, False), "S1d": (0.0, 0.2, False), "S1d_half": (0.0, 0.1, False)}
SCEN_ORDER = ["S0", "S1", "S1g", "S0d", "S1d", "S1d_half"]
SCEN["S1gs"] = (0.0, 0.05, True)   # as S1g, plus log sigma correlated with gamma (descriptive only)
SCEN["S0ar"] = (0.0, 0.0, False)   # as S0d, plus AR(1) residuals within the play (post hoc, descriptive only)
SCEN_SEED = {sc: i + 1 for i, sc in enumerate(SCEN_ORDER)}
SCEN_SEED["S1gs"] = 7
SCEN_SEED["S0ar"] = 8
AR_RHO = 0.5         # S0ar: lag-1 residual correlation between ratings (synthetic, arbitrary)

NEED_TABLE = ["id", "age", "data", "dataHdr", "dayNumber", "designVersion", "deviceType",
              "location", "timesPlayed"]
EXTRA_PROFILE = ["isFemale", "education", "nativeLanguage", "lifeSatisfaction"]
NEED_HDR = ["nTrial", "certainValue", "winValue", "loseValue", "choseRisky", "outcome",
            "happiness", "startValue"]

SLOTS = ["design12", "design35", "dev1", "dev2", "dev3", "devother", "age18to29", "age30to39",
         "age40to49", "age50to59", "age60plus", "loc1", "loc2", "loc3", "locother"]
AGE_PLAN = ["age18to29", "age30to39", "age40to49", "age50to59", "age60plus"]
AGE_CODE = ["age_code1to2", "age_code3", "age_code4", "age_code5", "age_code6to7"]
EM_MODELS = ["H", "H0s", "H0sd", "H0sda", "Hg", "Ha"]
SENS = ["sens_r1after_gain_HP_mean", "sens_r1after_gain_HP_ci_low", "sens_r1after_gain_HP_ci_high",
        "sens_r1after_HHwg_mean", "sens_r1after_HHwg_ci_low", "sens_r1after_HHwg_ci_high",
        "sens_r1after_gamma_star", "sens_r1after_cov90_H", "sens_r1after_tj1_share_one"]
ROWKEYS = ["vid", "Y", "X", "tj", "design", "dev", "age", "age_missing", "loc", "loc_missing", "frac1",
           "frac2", "tj_alt"]
FIRSTRULE = ["with_plays", "fail_len", "fail_finite", "fail_ge1", "fail_int", "fail_unique", "fail_any",
             "no_one", "multi_one", "one_not_element0", "order_viol", "literal", "multi_earliest",
             "len_fallback", "len_fallback_no_one"]
SENS_INCL = (["sens_incl_" + x for x in (
    "n_ids_valid", "n_ids_train", "n_ids_heldout", "n_added_valid", "n_added_heldout", "gamma_star",
    "gain_HP_mean", "gain_HP_ci_low", "gain_HP_ci_high", "HHwg_mean", "HHwg_ci_low", "HHwg_ci_high",
    "HHwg_band_min_low", "HHwg_band_max_high", "HHwg_band_min_low_k6to11", "HHwgperm_mean",
    "E_band_min_low_k6to11", "h2_decision_code", "H0sdH0sdw_mean", "H0sdH0sdw_ci_low", "H0sdH0sdw_ci_high",
    "H0sdH0sdw_band_min_low", "H0sdH0sdw_band_max_high", "h5_decision_code", "cov90_H", "cov90_H_ci_low",
    "cov90_H_ci_high", "cov50_H", "cov50_H_ci_low", "cov50_H_ci_high", "pit_maxdev_H_ci_high",
    "h6_decision_code", "added_gain_HP_mean", "added_gain_HP_ci_low", "added_gain_HP_ci_high",
    "added_HHwg_mean", "added_HHwg_ci_low", "added_HHwg_ci_high")])
PH_SLOTS = ["loc1", "loc2", "loc3", "locother"] + AGE_CODE
PH_RB = ["rb4", "rb6", "rb7", "rb8", "rb9"]


def posthoc_names():
    """Numbers added after seeing results (critic r20261106080436-f603ec): descriptive, no rule changes."""
    N = ["posthoc_h5_perm_mean", "posthoc_h5_perm_k5", "posthoc_h5_perm_k11", "posthoc_h5_perm_k6to11_mean",
         "posthoc_h5_perm_sd_repeats", "posthoc_h5_E_k6to11_mean", "posthoc_h5_E_band_min_low_k6to11",
         "posthoc_h5_E_band_max_high_k6to11", "posthoc_h5_perm_share_k6to11", "posthoc_h2_perm_share_k6to11",
         "posthoc_h2_perm_expectation_met", "posthoc_HHwg_noends_mean", "posthoc_rb4_gain_HP_noends_mean",
         "posthoc_rb4_HHwg_noends_mean", "posthoc_sim_ar_rho", "posthoc_sim_lag1r_S0d",
         "posthoc_sim_lag1r_S0ar", "posthoc_real_lag1r"]
    for sc in ("S0", "S1", "S1g"):
        N += [f"posthoc_sim_HHwgperm_mean_{sc}", f"posthoc_sim_HHwgperm_k6to11_mean_{sc}",
              f"posthoc_sim_E_band_min_low_k6to11_{sc}"]
    for sc in ("S0d", "S1d", "S0ar"):
        N += [f"posthoc_sim_h5_mean_{sc}", f"posthoc_sim_h5_k5_{sc}", f"posthoc_sim_h5_k11_{sc}",
              f"posthoc_sim_h5_hw_{sc}", f"posthoc_sim_h5_code_{sc}", f"posthoc_sim_h5perm_mean_{sc}",
              f"posthoc_sim_h5perm_k6to11_mean_{sc}", f"posthoc_sim_h5_E_band_min_low_k6to11_{sc}",
              f"posthoc_sim_upd_H0sdw_k5_{sc}", f"posthoc_sim_upd_H0sdw_k11_{sc}"]
    for tag in PH_RB:
        N += [f"posthoc_{tag}_E_band_min_low_k6to11", f"posthoc_{tag}_HHwgperm_mean"]
    for s_ in PH_SLOTS:
        for f_ in ("design12", "design35"):
            N.append(f"posthoc_n_{s_}_{f_}")
            for c_ in ("gain_HP", "HHwg"):
                N += [f"posthoc_{c_}_{s_}_{f_}_mean", f"posthoc_{c_}_{s_}_{f_}_ci_low",
                      f"posthoc_{c_}_{s_}_{f_}_ci_high"]
    return N


CF_CURVES = ("h2_HHwg", "h2_HHwgm")
CF_FIELDS = ("mean", "ci_low", "ci_high", "k5", "k11", "band_max_high")
NF_MODELS = ("H", "Hwg", "Hwgm", "H0s", "H0sd", "H0sdw", "H0sda", "Hg")


def capfloor_names():
    """Numbers added after seeing results (lab head r20261106100052-f43939): descriptive, no rule uses them."""
    N = ["chk_em_snapshot_iter", "cap500_pi_gs_mi", "pooled_cov90_H_noends", "pooled_cov50_H_noends",
         "pooled_pit_maxdev_H_noends"]
    for tag in ("cap500", "nofloor"):
        for c_ in CF_CURVES:
            N += [f"{tag}_{c_}_{f_}" for f_ in CF_FIELDS]
        N += [f"{tag}_upd_Hwg_k11", f"{tag}_HHwgm_minus_HHwg_mean"]
    N += ["nofloorH_h2_HHwg_mean", "nofloorH_h2_HHwgm_mean"]
    N += ["nofloor_h5_H0sdH0sdw_mean", "nofloor_h5_H0sdH0sdw_k11", "nofloor_h5_H0sdH0sdw_band_max_high",
          "nofloor_h4_gain_H0sH0m_mean"]
    for m_ in NF_MODELS:
        N += [f"nofloor_maxabs_{m_}", f"nofloor_nchanged_{m_}"]
    for M in EM_MODELS:
        N += [f"chk_pi_zero_cap5000_{M}", f"chk_pi_lt1e300_cap5000_{M}", f"chk_pi_zero_cap500_{M}",
              f"chk_pi_lt1e300_cap500_{M}", f"chk_em_dlast_at500_{M}"]
    return N


K0_IDENTITY = ["gain_HP_k0", "h2_HHwg_k0", "h2_HHw_k0", "gamma_HwHwg_k0", "h2_HHwgm_k0", "h2_Dm_k0",
               "h5_H0sdH0sdw_k0", "upd_k0_maxabs", "hw_prior_maxabs", "hwg_prior_maxabs", "hwgm_prior_maxabs",
               "h0sdw_prior_maxabs"]


def revreview_names():
    """Numbers added after the paper review (back_from_paper_review point 1934): descriptive, no rule uses
    them, and no existing number changes. Each answers one finding (see the handoff)."""
    N = ["rev_gain_HR1_k1", "rev_gain_HR1_k5", "rev_gain_HR1_k11", "rev_gain_HR1_band_min_low",
         "rev_gain_HR1_band_max_high", "rev_gain_HR1_band_halfwidth_max", "rev_gain_HR1_band_min_low_k6to11",
         "rev_gain_HR1_n_k_band_low_le0", "rev_gain_HR1_k6to11_mean", "rev_gain_HR1_k6to11_ci_low",
         "rev_gain_HR1_k6to11_ci_high"]
    N += ["rev_p_logscore_slope_perid_mean", "rev_p_logscore_slope_ci_low", "rev_p_logscore_slope_ci_high",
          "rev_p_logscore_k1_ci_low", "rev_p_logscore_k1_ci_high", "rev_p_logscore_k11_ci_low",
          "rev_p_logscore_k11_ci_high", "rev_p_gain_slope_ratio", "rev_p_gain_slope_ratio_ci_low",
          "rev_p_gain_slope_ratio_ci_high", "rev_p_slope_tenth_rule_point", "rev_p_slope_tenth_rule_ci"]
    N += ["rev_dup_profile_heldout_share"]
    N += ["h5_H0sdH0sdw_band_min_low_k6to11", "h5_H0sdH0sdw_band_max_high_k6to11",
          "rev_h5_band_min_low_k6to11_minus_delta"]
    N += ["rev_k0_identity_maxabs", "rev_k0_identity_pass_1e9", "rev_em_n_fits", "rev_em_n_converged",
          "rev_em_iter_max", "rev_em_dlast_max"]
    N += ["rev_h1_ttest_df", "rev_h1_ttest_t", "rev_h1_p_raw_log10", "rev_h1_p_raw_log10_normal",
          "rev_h1_p_adj_log10_upper"]
    return N


def log(msg):
    print(f"[{time.time() - T_START:8.1f}s] {msg}", flush=True)


# --------------------------------------------------------------------------------------------
# Result names (dry check before any work) and emission
# --------------------------------------------------------------------------------------------

def curve_names(prefix, fields):
    out = []
    for f in fields:
        if f == "k0":
            out.append(prefix + "_k0")
        elif f == "mean":
            out.append(prefix + "_mean")
        elif f == "ci":
            out += [prefix + "_ci_low", prefix + "_ci_high"]
        elif f in ("k1", "k5", "k11"):
            out.append(f"{prefix}_{f}")
        elif f == "band":
            out += [prefix + "_band_min_low", prefix + "_band_max_high"]
        elif f == "bandlow":
            out.append(prefix + "_band_min_low")
        elif f == "k6band":
            out += [prefix + "_band_min_low_k6to11", prefix + "_band_max_high_k6to11"]
        elif f == "hw":
            out.append(prefix + "_band_halfwidth_max")
        else:
            raise ValueError(f)
    return out


STD = ["k0", "mean", "ci", "k1", "k5", "k11", "band"]


def plan_names():
    N = ["n_ids_explore", "n_ids_valid", "n_ids_excluded", "n_ids_train", "n_ids_heldout",
         "n_ratings_scored", "n_ids_rankdef", "n_ids_endheavy", "gamma_star", "sigma_P",
         "compute_level",
         "h1_gain_HP_mean", "h1_gain_HP_ci_low", "h1_gain_HP_ci_high", "h1_p_adj",
         "gain_HP_k0", "gain_HP_k1", "gain_HP_k5", "gain_HP_k11", "gain_HP_band_min_low",
         "gain_HP_band_max_high", "h1b_slope_HP", "h1b_slope_ci_low", "h1b_slope_ci_high",
         "h1b_p_adj", "falsification_stat", "falsification_trigger", "falsification_k_first",
         "falsification_n_k", "gain_HP_perid_q10", "gain_HP_perid_q50", "gain_HP_perid_q90",
         "upd_k0_maxabs", "hw_prior_maxabs", "hwg_prior_maxabs", "hwgm_prior_maxabs",
         "h0sdw_prior_maxabs"]
    for M in ["H0", "H0s", "H0sd", "H0sda", "Hg", "N", "Ha", "Hfix", "Hw", "Hwg", "H0sdw"]:
        N += curve_names("upd_" + M, ["mean", "ci", "k1", "k5", "k11", "band"])
    N += ["gain_H0P_k0", "gain_H0sP_k0", "gain_H0sdP_k0", "gain_H0sdaP_k0", "gain_HgP_k0",
          "gain_NP_k0"]
    N += curve_names("h2_HHwg", ["k0", "mean", "ci", "k1", "k5", "k11", "band", "k6band", "hw"])
    N += ["h2_decision_code", "h2_label_code"]
    N += curve_names("h2_HHw", STD)
    N += curve_names("gamma_HwHwg", STD)
    N += ["pi_gs_mi"]
    N += curve_names("h2_HHwgm", STD)
    N += curve_names("h2_Dm", STD)
    N += curve_names("h2_D", ["k0", "mean", "ci", "k1", "k5", "k11", "k6band"])
    N += ["h2_HHwgperm_mean", "h2_HHwgperm_k6to11_mean", "h2_HHwgperm_sd_repeats",
          "h2_E_k6to11_mean", "h2_E_band_min_low_k6to11"]
    for pre in ["gain_HH0sda", "m_HH0sda"]:
        N += [f"{pre}_mean", f"{pre}_k1", f"{pre}_k5", f"{pre}_k11", f"{pre}_k6to11_mean",
              f"{pre}_k6to11_ci_low", f"{pre}_k6to11_ci_high", f"{pre}_band_min_low_k6to11"]
    N += ["gain_H0sdaH0sd_mean", "m_H0sdaH0sd_mean", "m_H0sdaH0sd_band_min_low",
          "m_H0sdaH0sd_band_max_high"]
    N += ["sim_mde_HHwg", "sim_band_halfwidth_HHwg_max", "sim_HHwg_mean_S1", "sim_HHw_mean_S1",
          "sim_HHwg_mean_S1g", "sim_HHw_mean_S1g", "sim_HwHwg_mean_S1g",
          "sim_h2_decision_code_S0", "sim_h2_decision_code_S1", "sim_h2_decision_code_S1g",
          "sim_D_raw_mean_S0", "sim_D_raw_mean_S1", "sim_Dm_mean_S1",
          "sim_band_halfwidth_H5_max", "sim_h5_decision_code_S0d", "sim_h5_decision_code_S1d",
          "sim_h5_decision_code_S1d_half", "sim_D5_raw_mean_S1d", "sim_cov90_H0sd_S1",
          "sim_cov90_H_S1"]
    N += ["h3_p_adj", "gain_H0P_mean", "gain_H0P_ci_low", "gain_H0P_ci_high"]
    N += ["h4_gain_H0sH0m_mean", "h4_gain_H0sH0m_ci_low", "h4_gain_H0sH0m_ci_high",
          "h4_gain_H0sH0m_band_min_low", "h4_p_adj", "gain_H0sH0_mean", "gain_H0sH0_ci_low",
          "gain_H0sH0_ci_high"]
    N += curve_names("h5_H0sdH0sdw", ["k0", "mean", "ci", "k1", "k5", "k11", "band", "hw"])
    N += ["h5_decision_code", "h5_upddiff_mean", "h5_upddiff_ci_low", "h5_upddiff_ci_high",
          "gain_H0sdH0s_mean", "gain_HgH0sd_mean", "gain_HHg_mean", "m_HgH0sd_mean",
          "m_HHg_mean"]
    N += ["h7_gain_HfixN_k1to3_mean", "h7_gain_HfixN_ci_low", "h7_gain_HfixN_ci_high",
          "h7_p_adj", "h7_gain_HN_k1to3_mean", "h7_gain_HN_ci_low", "h7_gain_HN_ci_high",
          "gain_HHfix_k1to3_mean", "h7_gain_HfixNmap_k1to3_mean", "h7_gain_HNmap_k1to3_mean",
          "gain_NP_mean"]
    for M in ["H", "P", "N"]:
        N += [f"cov90_{M}", f"cov90_{M}_ci_low", f"cov90_{M}_ci_high", f"cov50_{M}",
              f"cov50_{M}_ci_low", f"cov50_{M}_ci_high", f"pit_maxdev_{M}",
              f"pit_maxdev_{M}_ci_high"]
        if M == "H":
            N += ["h6_decision_code"]
    N += ["cov90_H0sd", "cov90_Nmap", "end_mass_obs", "end_mass_pred_H", "cov90_H_noends",
          "cov50_H_noends", "pit_maxdev_H_noends", "cov90_H_perid_sd",
          "cov90_H_perid_sd_binom_ratio", "gain_HP_noends_mean", "gain_H0P_noends_mean",
          "upd_H0_noends_mean", "gain_HP_endheavy_share"]
    N += curve_names("gain_H0R1", ["mean", "ci", "k1", "k5", "k11", "bandlow"])
    N += ["gain_HR1_mean", "gain_HR1_ci_low", "gain_HR1_ci_high"]
    N += ["null_gain_HP_mean", "null_gain_HP_ci_low", "null_gain_HP_ci_high", "null_swap_sd"]
    N += ["gain_PP0_mean", "p_logscore_k1", "p_logscore_k11", "p_logscore_slope"]
    for X in SLOTS:
        N += [f"gain_HP_{X}_mean", f"gain_HP_{X}_ci_low", f"gain_HP_{X}_ci_high",
              f"HHwg_{X}_mean", f"HHwg_{X}_ci_low", f"HHwg_{X}_ci_high"]
    N += ["het_Q_HP_design", "het_I2_HP_design", "het_I2_HHwg_design", "het_p_HP_design_adj",
          "het_p_HHwg_design_adj", "het_p_HP_device_adj", "het_p_HHwg_device_adj",
          "het_p_HP_age_adj", "het_p_HHwg_age_adj", "het_p_HP_location_adj",
          "het_p_HHwg_location_adj"]
    N += ["tb_gain_HP_mean", "tb_gain_HP_ci_low", "tb_gain_HP_ci_high", "tb_HHwg_mean",
          "tb_HHwg_ci_low", "tb_HHwg_ci_high"]
    N += ["rb1_sd1_h7_HfixN_mean", "rb1_sd10_h7_HfixN_mean", "rb1_sd1_h7_HfixNmap_mean",
          "rb1_sd10_h7_HfixNmap_mean", "rb1_sd1_cov90_N", "rb1_sd10_cov90_N"]
    N += ["rb4_squeeze_n"]
    for X in ["rb4", "rb6", "rb7", "rb8", "rb9"]:
        N += [f"{X}_n_ids_heldout", f"{X}_gain_HP_mean", f"{X}_gain_HP_ci_low",
              f"{X}_gain_HP_ci_high", f"{X}_HHwg_mean", f"{X}_HHwg_ci_low", f"{X}_HHwg_ci_high",
              f"{X}_HHwg_band_min_low", f"{X}_HHwg_band_max_high", f"{X}_h2_decision_code",
              f"{X}_cov90_H"]
    N += ["rb10_h4_upddiff_mean", "rb10_h4_upddiff_ci_low", "rb10_h4_upddiff_ci_high"]
    N += curve_names("m_HaH0sda", ["mean", "k1", "k5", "k11", "band"])
    return N


TESTS = ["h1", "h1b", "h3", "h4", "h7"]


def check_names():
    N = ["chk_rating_scale_min", "chk_rating_scale_max", "chk_r", "chk_n_distinct_rating_scaled",
         "chk_n_plays_explore", "chk_share_plays_30trials", "chk_share_plays_12ratings",
         "chk_timesPlayed_is_counter", "chk_n_ids_no_first_play", "chk_n_ids_multiplay",
         "chk_n_ids_nan_amounts", "chk_dayNumber_first_zero_share", "chk_nTrial_increasing_share",
         "chk_rating1_on_trial_row_share", "chk_rating_nontrial_row_share", "chk_tj12_eq30_share",
         "chk_startvalue_eq_prev_share", "chk_startvalue_mode", "chk_startvalue_mode_share",
         "chk_identical_consec_share", "chk_end_share_raw", "chk_age_max",
         "chk_designVersion_min", "chk_designVersion_max", "chk_dup_profile_ids",
         "chk_dup_profile_heldout_in_train", "chk_pi_H_nonzero"]
    for M in EM_MODELS:
        N += [f"chk_em_iter_{M}", f"chk_em_dlast_{M}", f"chk_em_conv_{M}"]
    N += ["chk_em_cap"]
    for h in TESTS:
        N += [f"chk_{h}_n", f"chk_{h}_skew", f"chk_{h}_exkurt", f"chk_{h}_ttest_used",
              f"chk_{h}_stat", f"chk_{h}_p_raw"]
    N += [f"n_heldout_{s}" for s in SLOTS + AGE_CODE]
    for s in AGE_CODE:
        N += [f"gain_HP_{s}_mean", f"gain_HP_{s}_ci_low", f"gain_HP_{s}_ci_high",
              f"HHwg_{s}_mean", f"HHwg_{s}_ci_low", f"HHwg_{s}_ci_high"]
    N += ["chk_age_coded", "chk_n_heldout_age_ungrouped", "chk_devother_equals_pooled",
          "chk_locother_equals_pooled"]
    N += ["sim_pi_gs_mi_S1g", "sim_hwg_prior_maxabs_S0", "tb_rev_run", "tb_rev_gain_HP_mean",
          "tb_rev_HHwg_mean", "n_swap_fallback_donors", "tb_n_ids_heldout", "rb7_n_ids_train",
          "rb9_n_ids_train_design12", "chk_step0a_projected_total_s"]
    N += ["h2_decision_code_raw", "h5_decision_code_raw", "chk_pilot", "chk_n_units_full_explore",
          "chk_n_undefined_plan_numbers"]
    N += ["chk_nofirst_n_noplays", "chk_nofirst_n_with_plays", "chk_nofirst_tpmin_min",
          "chk_nofirst_tpmin_median", "chk_nofirst_tpmin_max", "chk_nofirst_n_design12",
          "chk_nofirst_n_design35", "chk_nofirst_n_design_missing"]
    N += [f"chk_nofirst_n_dv{d}" for d in range(1, 6)]
    N += ["chk_nofirst_chosen_is_tpmin", "chk_nofirst_daynum_min", "chk_nofirst_daynum_median",
          "chk_nofirst_daynum_max", "chk_nofirst_daynum_zero_share"]
    N += [f"chk_firstrule_{k}" for k in FIRSTRULE]
    N += SENS
    N += SENS_INCL
    N += ["sim_pi_gs_mi_S1gs", "sim_HHwg_mean_S1gs", "sim_HHwgm_mean_S1gs", "sim_HHwgm_minus_HHwg_S1gs",
          "desc_h2_HHwgm_minus_HHwg_mean"]
    N += posthoc_names()
    N += capfloor_names()
    N += revreview_names()
    return N


PLAN_NAMES = plan_names()
CHECK_NAMES = check_names()
ALL_NAMES = PLAN_NAMES + CHECK_NAMES
ALLSET = set(ALL_NAMES)
PLANSET = set(PLAN_NAMES)
R = {}
UNDEF = {}   # name -> reason, for numbers the plan defines as NaN or that cannot be defined on this mount


def dry_check_names():
    import re
    if len(ALLSET) != len(ALL_NAMES):
        dup = sorted({x for x in ALL_NAMES if ALL_NAMES.count(x) > 1})
        raise RuntimeError(f"duplicate result names: {dup}")
    bad = [x for x in ALL_NAMES if not re.fullmatch(r"[A-Za-z0-9_.]+", x)]
    if bad:
        raise RuntimeError(f"invalid result names: {bad}")
    log(f"dry check of result names: {len(PLAN_NAMES)} plan names, {len(CHECK_NAMES)} check names")


def put(name, val, plan_value=True):
    if name not in ALLSET:
        raise RuntimeError(f"result name not in the fixed list: {name}")
    if name in R:
        raise RuntimeError(f"result name set twice: {name}")
    v = float(val)
    if not np.isfinite(v):
        if name in PLANSET:
            raise RuntimeError(f"plan number {name} is not finite ({v}); this is an error, not a missing key")
        put_undef(name, f"value not finite ({v})")
        return
    R[name] = v


def put_undef(name, reason):
    """Number the data cannot estimate (owner decision D-046): written as NaN, so the runner records it as
    not estimable, and listed with its reason. Never a sentinel. Applies to plan and check keys alike."""
    if name not in ALLSET:
        raise RuntimeError(f"result name not in the fixed list: {name}")
    if name in R or name in UNDEF:
        raise RuntimeError(f"result name set twice: {name}")
    UNDEF[name] = reason
    R[name] = NOT_ESTIMABLE
    print(f"NOT ESTIMABLE (NaN) {name}: {reason}", flush=True)


def put_curve(prefix, kc, fields):
    for f in fields:
        if f == "k0":
            put(prefix + "_k0", kc["k"][0])
        elif f == "mean":
            put(prefix + "_mean", kc["mean"])
        elif f == "ci":
            put(prefix + "_ci_low", kc["ci"][0])
            put(prefix + "_ci_high", kc["ci"][1])
        elif f in ("k1", "k5", "k11"):
            put(f"{prefix}_{f}", kc["k"][int(f[1:])])
        elif f == "band":
            put(prefix + "_band_min_low", kc["low"].min())
            put(prefix + "_band_max_high", kc["high"].max())
        elif f == "bandlow":
            put(prefix + "_band_min_low", kc["low"].min())
        elif f == "k6band":
            put(prefix + "_band_min_low_k6to11", kc["low"][5:].min())
            put(prefix + "_band_max_high_k6to11", kc["high"][5:].max())
        elif f == "hw":
            put(prefix + "_band_halfwidth_max", kc["hw"])


# --------------------------------------------------------------------------------------------
# Checkpoint units: a dict of numeric arrays packed into one numeric vector
# --------------------------------------------------------------------------------------------

USED_UNITS = set()


def pack(d):
    parts = [np.array([float(len(d))])]
    for k, v in d.items():
        a = np.asarray(v, dtype=float)
        if not np.all(np.isfinite(a)):
            raise RuntimeError(f"non-finite values in unit array '{k}'")
        head = [float(len(k))] + [float(ord(ch)) for ch in k] + [float(a.ndim)] + [float(s) for s in a.shape]
        parts.append(np.array(head))
        parts.append(a.ravel())
    return np.concatenate(parts)


def unpack(v):
    v = np.asarray(v, dtype=float).ravel()
    n = int(v[0])
    pos = 1
    d = {}
    for _ in range(n):
        kl = int(v[pos]); pos += 1
        k = "".join(chr(int(x)) for x in v[pos:pos + kl]); pos += kl
        nd = int(v[pos]); pos += 1
        shape = tuple(int(x) for x in v[pos:pos + nd]); pos += nd
        size = int(np.prod(shape)) if nd else 1
        d[k] = v[pos:pos + size].reshape(shape); pos += size
    return d


def unit(name, compute):
    if name in USED_UNITS:
        raise RuntimeError(f"unit name used twice in one run: {name}")
    USED_UNITS.add(name)

    def c():
        el = time.time() - T_START
        if el > BUDGET - MARGIN:
            raise RuntimeError(
                f"STOP: time budget. Elapsed {el:.0f}s of FACTORY_SANDBOX_S={BUDGET:.0f}s before unit "
                f"'{name}'. Finished units are in /ckpt; rerun this unchanged script to resume.")
        log(f"unit start: {name}")
        t0 = time.time()
        d = dict(compute())
        d["_elapsed"] = np.array(time.time() - t0)
        log(f"unit done : {name} ({float(d['_elapsed']):.1f}s)")
        return pack(d)

    return unpack(factoryplot.unit(name, c))


# --------------------------------------------------------------------------------------------
# Small numeric helpers
# --------------------------------------------------------------------------------------------

def lsf(bp):
    return np.log(np.maximum(bp, 1e-300))


def lpi(pi):
    return np.log(np.maximum(np.asarray(pi, float), 1e-300))[None, :, None]


def log_true(pi):
    """True log pi: minus infinity for empty cells, subnormal cells keep their own log (no 1e-300 floor)."""
    pi = np.asarray(pi, float)
    out = np.full(pi.shape, -np.inf)
    pos = pi > 0
    out[pos] = np.log(pi[pos])
    return out


def kern(X, tj, g):
    """Exponential forgetting kernels at every rating: (n, 12, 3). X (n, 30, 3), tj (n, 12)."""
    n = X.shape[0]
    g = np.asarray(g, dtype=float)
    gg = g[:, None] if g.ndim == 1 else g
    k = np.zeros((n, 3))
    cum = np.zeros((n, 31, 3))
    for t in range(30):
        k = gg * k + X[:, t, :]
        cum[:, t + 1, :] = k
    return np.take_along_axis(cum, np.repeat(tj[:, :, None], 3, axis=2), axis=1)


def Zfull(K, T):
    return np.concatenate([np.ones(T.shape + (1,)), K, T[..., None]], axis=2)


def Cb(C):
    return np.broadcast_to(C[:, None, :], (C.shape[0], J, C.shape[1]))


def edge_t(x, tf):
    if tf is None:
        return x
    xs = (np.clip(x, 0.0, 1.0) * (tf - 1.0) + 0.5) / tf
    return np.log(xs) - np.log1p(-xs)


def logit_sq(Y, tf):
    return edge_t(Y, tf)


def lstsq(A, b):
    return np.linalg.lstsq(A, b, rcond=None)[0]


def kfilter(Zu, fu, yu, vu, mu0, V0, s2, Zp=None, fp=None, vp=None, store=True, prior_only=False):
    """Sequential conjugate updating for a linear-Gaussian component, vectorised over ids and sigma.
    Update data: Zu (n,J,d), fu (n,J), yu (n,J), vu (n,J) extra per-rating variance or None.
    Prediction data (default: same as update data): Zp, fp, vp.
    Returns pm, pv (n,S,J) predictive mean/var of target j given ratings < j, L (n,S,J) cumulative
    Gaussian log likelihood of ratings < j, pm0 (n,J) and pv0 (n,S,J) prior predictive, cum (n,S)."""
    n, Jn, d = Zu.shape
    s2 = np.asarray(s2, dtype=float)
    S = s2.shape[0]
    same = Zp is None
    if same:
        Zp, fp, vp = Zu, fu, vu
    mu0 = np.asarray(mu0, dtype=float)
    V0 = np.asarray(V0, dtype=float)
    res = {}
    if store or prior_only:
        q = np.einsum("njd,de,nje->nj", Zp, V0, Zp)
        res["pm0"] = fp + np.einsum("njd,d->nj", Zp, mu0)
        pv0 = q[:, None, :] + s2[None, :, None]
        if vp is not None:
            pv0 = pv0 + vp[:, None, :]
        res["pv0"] = pv0
        if prior_only:
            return res
    mu = np.broadcast_to(mu0, (n, S, d)).copy()
    V = np.broadcast_to(V0, (n, S, d, d)).copy()
    cum = np.zeros((n, S))
    if store:
        pm = np.empty((n, S, Jn)); pv = np.empty((n, S, Jn)); L = np.empty((n, S, Jn))
    for j in range(Jn):
        if store:
            z = Zp[:, j, :]
            Vz = np.einsum("nsij,nj->nsi", V, z)
            L[:, :, j] = cum
            pm[:, :, j] = fp[:, j, None] + np.einsum("nsi,ni->ns", mu, z)
            v = np.einsum("nsi,ni->ns", Vz, z) + s2[None, :]
            if vp is not None:
                v = v + vp[:, j, None]
            pv[:, :, j] = v
        if store and same:
            Vzu = Vz; mu_u = pm[:, :, j]; var_u = pv[:, :, j]
        else:
            zu = Zu[:, j, :]
            Vzu = np.einsum("nsij,nj->nsi", V, zu)
            mu_u = fu[:, j, None] + np.einsum("nsi,ni->ns", mu, zu)
            var_u = np.einsum("nsi,ni->ns", Vzu, zu) + s2[None, :]
            if vu is not None:
                var_u = var_u + vu[:, j, None]
        e = yu[:, j, None] - mu_u
        cum = cum - 0.5 * (LOG2PI + np.log(var_u) + e * e / var_u)
        if j < Jn - 1:
            Gk = Vzu / var_u[..., None]
            mu = mu + Gk * e[..., None]
            V = V - Gk[..., :, None] * Vzu[..., None, :]
    if store:
        res.update(pm=pm, pv=pv, L=L)
    res["cum"] = cum
    return res


def comp_score(pm, pv, y, r, tf=None, end=False):
    """Per-component censored bin probability of y (bin width r, ends include the censored mass)."""
    sd = np.sqrt(pv)
    lo = y - r / 2.0
    hi = y + r / 2.0
    lo_o = (lo <= 0.0)[:, None, :]
    hi_o = (hi >= 1.0)[:, None, :]
    a = (edge_t(lo, tf)[:, None, :] - pm) / sd
    b = (edge_t(hi, tf)[:, None, :] - pm) / sd
    Fa = ndtr(a)
    Fb = ndtr(b)
    inner = np.where(a > 0, ndtr(-a) - ndtr(-b), Fb - Fa)
    bp = np.where(lo_o, np.where(hi_o, 1.0, Fb), np.where(hi_o, ndtr(-a), inner))
    flo = np.broadcast_to(np.where(lo_o, 0.0, Fa), bp.shape)
    out = {"bp": bp, "flo": flo}
    if end:
        out["end"] = np.broadcast_to(ndtr(-pm / sd) + ndtr((pm - 1.0) / sd), bp.shape)
    return out


class Acc:
    """Streaming mixture accumulator with log weights (log-sum-exp scaling over components)."""

    def __init__(self, n):
        self.M = np.full((n, J), -np.inf)
        self.B = np.zeros((n, J)); self.bp = np.zeros((n, J))
        self.flo = np.zeros((n, J)); self.end = np.zeros((n, J))

    def add(self, logw, bp, flo=None, end=None):
        logw = np.broadcast_to(logw, bp.shape)
        newM = np.maximum(self.M, logw.max(axis=1))
        sc = np.exp(self.M - newM)
        w = np.exp(logw - newM[:, None, :])
        self.B = self.B * sc + w.sum(1)
        self.bp = self.bp * sc + (w * bp).sum(1)
        if flo is not None:
            self.flo = self.flo * sc + (w * flo).sum(1)
        if end is not None:
            self.end = self.end * sc + (w * end).sum(1)
        self.M = newM

    def get(self):
        return self.bp / self.B, self.flo / self.B, self.end / self.B


def mix(logw, sc):
    a = Acc(sc["bp"].shape[0])
    a.add(logw, sc["bp"], sc["flo"])
    return a.get()


def mom(resid, Z):
    """Method-of-moments between-id covariance of per-id OLS estimates; rank-deficient ids skipped."""
    n, Jn, d = Z.shape
    rank = np.linalg.matrix_rank(Z)
    ok = rank == d
    Zo = Z[ok]; ro = resid[ok]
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


def em(LL, tol=EM_TOL, maxit=EM_MAXIT, snap=EM_SNAP):
    """Mixture-weight EM, uniform start; stop when the total log-likelihood change is below tol or at
    maxit iterations. Returns pi and diagnostics (iterations, last change, converged flag), plus pi and the
    last change as they stand after snap M steps (at the stop, if the tolerance stops the loop earlier)."""
    n, Cn = LL.shape
    mx = LL.max(1, keepdims=True)
    E = np.exp(LL - mx)
    smx = float(mx.sum())
    pi = np.full(Cn, 1.0 / Cn)
    prev = None
    it = 0
    dlast = 1e300
    conv = False
    pi_snap = None
    d_snap = None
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
        if it + 1 == snap:
            pi_snap = pi.copy()
            d_snap = dlast
    if pi_snap is None:
        pi_snap = pi.copy()
        d_snap = dlast
    return pi, {"iter": float(it), "dlast": float(dlast), "conv": float(conv), "pi500": pi_snap,
                "dlast500": float(d_snap)}


def emd(prefix, d):
    return {f"{prefix}_iter": np.array(d["iter"]), f"{prefix}_dlast": np.array(d["dlast"]),
            f"{prefix}_conv": np.array(d["conv"]), f"{prefix}_pi500": np.asarray(d["pi500"], float),
            f"{prefix}_dlast500": np.array(d["dlast500"])}


def r_rule(vals):
    """Plan section 2 item 5: most common positive step between sorted distinct values (6 decimals)."""
    u = np.unique(np.round(vals, 6))
    steps = np.round(np.diff(u), 6)
    steps = steps[steps > 0]
    if steps.size == 0:
        raise RuntimeError("r rule: fewer than two distinct rating values")
    us, cnt = np.unique(steps, return_counts=True)
    return max(float(us[np.argmax(cnt)]), 1e-4), int(u.size)


def build_C(design, dev, fit_idx):
    """Covariate dummies: designVersion (reference 3 if present in the fit's training ids, else the
    smallest present level) and deviceType (levels with at least 1% of the fit's training ids, rest
    'other'; reference = the most common class)."""
    pres = sorted(set(design[fit_idx].tolist()))
    ref = 3 if 3 in pres else pres[0]
    dl = [l for l in pres if l != ref]
    nfit = len(fit_idx)
    lv, cnt = np.unique(dev[fit_idx], return_counts=True)
    keep = lv[cnt >= 0.01 * nfit]
    devc = np.where(np.isin(dev, keep), dev, -1)
    lv2, cnt2 = np.unique(devc[fit_idx], return_counts=True)
    order = sorted(zip(lv2.tolist(), cnt2.tolist()), key=lambda t: (-t[1], t[0]))
    refd = order[0][0]
    dvl = [l for l in sorted(lv2.tolist()) if l != refd]
    cols = [(design == l).astype(float) for l in dl] + [(devc == l).astype(float) for l in dvl]
    C = np.stack(cols, 1) if cols else np.zeros((len(design), 0))
    return C, devc


def make_ctx(Y, X, tj, C, r, tf=None):
    Yfit = Y if tf is None else logit_sq(Y, tf)
    Lp = np.zeros_like(Yfit)
    Lp[:, 1:] = Yfit[:, :-1]
    first = np.zeros_like(Yfit)
    first[:, 0] = 1.0
    return dict(Yfit=Yfit, Y=Y, X=X, tj=tj.astype(int), T=tj / 30.0, C=C, Lp=Lp, first=first,
                r=float(r), tf=tf)


# --------------------------------------------------------------------------------------------
# Fitting (training ids only)
# --------------------------------------------------------------------------------------------

def fit_H(ctx, tr, gam, nS, extra):
    """H hyperparameters (m_g, Sigma_R(g), S grid, joint pi(g,s)); extra 'sim' adds H0s/H0sd,
    'full' adds sigma_P, H0sda, Hg and R1."""
    Y = ctx["Yfit"][tr]; X = ctx["X"][tr]; tj = ctx["tj"][tr]; T = ctx["T"][tr]; C = ctx["C"][tr]
    n = len(tr); p = C.shape[1]; G = len(gam)
    CB = Cb(C)
    coefs = np.zeros((G, 5 + p)); rss = np.zeros(G); Sig = np.zeros((G, 5, 5)); nrd = np.zeros(G)
    sds = []
    for gi, g in enumerate(gam):
        K = kern(X, tj, g); Z = Zfull(K, T)
        Xd = np.concatenate([Z, CB], 2).reshape(n * J, 5 + p)
        c = lstsq(Xd, Y.ravel())
        e = Y.ravel() - Xd @ c
        rss[gi] = e @ e; coefs[gi] = c
        Sig[gi], nrd[gi], sd = mom(Y - (C @ c[5:5 + p])[:, None], Z)
        sds.append(sd)
    gs = int(np.argmin(rss))
    sd = sds[gs]; sd = sd[np.isfinite(sd)]
    lo = max(float(np.percentile(sd, 2.5)), ctx["r"] / 2.0)
    hi = float(np.percentile(sd, 97.5))
    if not hi > lo:
        raise RuntimeError(f"sigma grid: 97.5th percentile {hi} not above lower end {lo}")
    Sg = np.geomspace(lo, hi, nS)
    s2 = Sg ** 2
    LL = np.zeros((n, G * nS))
    for gi, g in enumerate(gam):
        K = kern(X, tj, g); Z = Zfull(K, T)
        f = np.repeat((C @ coefs[gi, 5:5 + p])[:, None], J, 1)
        LL[:, gi * nS:(gi + 1) * nS] = kfilter(Z, f, Y, None, coefs[gi, :5], Sig[gi], s2, store=False)["cum"]
    pi, d_ = em(LL)
    hy = dict(gam=np.asarray(gam, float), coef=coefs, Sig=Sig, S=Sg, pi=pi, gstar=np.array(gs),
              n_rankdef=np.array(nrd[gs]), rss=rss)
    hy.update(emd("em", d_))
    if extra in ("sim", "full"):
        g = gam[gs]; K = kern(X, tj, g); cs = coefs[gs]; ca = C @ cs[5:5 + p]
        ones = np.ones((n, J))
        Z0 = ones[..., None]
        f0 = K @ cs[1:4] + T * cs[4] + ca[:, None]
        Sig0 = mom(Y - f0, Z0)[0]
        pi0, d0 = em(kfilter(Z0, f0, Y, None, cs[[0]], Sig0, s2, store=False)["cum"])
        f1 = K @ cs[1:4] + ca[:, None]
        Z1 = np.stack([ones, T], 2)
        Sig1 = mom(Y - f1, Z1)[0]
        pi1, d1 = em(kfilter(Z1, f1, Y, None, cs[[0, 4]], Sig1, s2, store=False)["cum"])
        hy.update(Sig0=Sig0, pi0=pi0, Sig1=Sig1, pi1=pi1)
        hy.update(emd("em0", d0)); hy.update(emd("em1", d1))
        if extra == "full":
            v00 = float(Sig0[0, 0])
            r0 = Y - f0 - cs[0]
            s1 = r0.sum(1); ss = (r0 ** 2).sum(1)

            def nll(ls_):
                sq = np.exp(2.0 * ls_)
                v1 = J * v00 + sq
                return 0.5 * np.sum(J * LOG2PI + np.log(v1) + (J - 1) * np.log(sq)
                                    + s1 ** 2 / (J * v1) + (ss - s1 ** 2 / J) / sq)

            opt = optimize.minimize_scalar(nll, bounds=(np.log(1e-4), np.log(2.0)), method="bounded",
                                           options={"xatol": 1e-10})
            sigma_P = float(np.exp(opt.x))
            Lp = ctx["Lp"][tr]; fr = ctx["first"][tr]
            Xa = np.concatenate([Zfull(K, T), CB, Lp[..., None], fr[..., None]], 2).reshape(n * J, 7 + p)
            ca2 = lstsq(Xa, Y.ravel())
            f2 = K @ ca2[1:4] + (C @ ca2[5:5 + p])[:, None] + fr * ca2[6 + p]
            Z2 = np.stack([ones, T, Lp], 2)
            m2 = ca2[[0, 4, 5 + p]]
            Sig2 = mom(Y - f2, Z2)[0]
            pi2, d2 = em(kfilter(Z2, f2, Y, None, m2, Sig2, s2, store=False)["cum"])
            o = K @ cs[1:4]
            Z3 = np.stack([ones, T, o], 2)
            f3 = np.repeat(ca[:, None], J, 1)
            m3 = np.array([cs[0], cs[4], 1.0])
            Sig3 = mom(Y - f3, Z3)[0]
            pi3, d3 = em(kfilter(Z3, f3, Y, None, m3, Sig3, s2, store=False)["cum"])
            hy.update(emd("em2", d2)); hy.update(emd("em3", d3))
            Xr = np.concatenate([ones[..., None], Lp[..., None], T[..., None], K, CB], 2)[:, 1:, :]
            Xr = Xr.reshape(n * (J - 1), 6 + p)
            cr1 = lstsq(Xr, Y[:, 1:].ravel())
            er = Y[:, 1:].ravel() - Xr @ cr1
            sd_r1 = float(np.sqrt(er @ er / (n * (J - 1) - (6 + p))))
            hy.update(sigma_P=np.array(sigma_P), ca2=ca2, Sig2=Sig2, pi2=pi2, Sig3=Sig3, pi3=pi3,
                      cr1=cr1, sd_r1=np.array(sd_r1))
    return hy


def fit_Ha(ctx, tr, gam, Sg):
    Y = ctx["Yfit"][tr]; X = ctx["X"][tr]; tj = ctx["tj"][tr]; T = ctx["T"][tr]; C = ctx["C"][tr]
    Lp = ctx["Lp"][tr]; fr = ctx["first"][tr]
    n = len(tr); p = C.shape[1]; G = len(gam); nS = len(Sg); s2 = Sg ** 2
    CB = Cb(C)
    coefs = np.zeros((G, 7 + p)); Sig = np.zeros((G, 6, 6)); LL = np.zeros((n, G * nS))
    for gi, g in enumerate(gam):
        K = kern(X, tj, g); Z5 = Zfull(K, T)
        Xa = np.concatenate([Z5, CB, Lp[..., None], fr[..., None]], 2).reshape(n * J, 7 + p)
        c = lstsq(Xa, Y.ravel()); coefs[gi] = c
        fa = (C @ c[5:5 + p])[:, None] + fr * c[6 + p]
        Za = np.concatenate([Z5, Lp[..., None]], 2)
        Sig[gi] = mom(Y - fa, Za)[0]
        LL[:, gi * nS:(gi + 1) * nS] = kfilter(Za, fa, Y, None, c[[0, 1, 2, 3, 4, 5 + p]], Sig[gi], s2,
                                               store=False)["cum"]
    pi, d_ = em(LL)
    out = dict(gam=np.asarray(gam, float), coef=coefs, Sig=Sig, S=np.asarray(Sg, float), pi=pi)
    out.update(emd("em", d_))
    return out


# --------------------------------------------------------------------------------------------
# Scoring (held-out ids)
# --------------------------------------------------------------------------------------------

HMODES = {
    "main": {"H", "P", "Hw", "Hwp", "Hwg", "Hwgm", "pit", "endH"},
    "sim": {"H", "P", "Hw", "Hwp", "Hwg", "pit"},
    "simgm": {"H", "P", "Hw", "Hwg", "Hwgm"},
    "rb": {"H", "P", "Hw", "Hwg", "pit"},
    "perm": {"H", "Hw", "Hwg"},
    "swap": {"H"},
    "prior": {"P"},
    "cap500": {"H", "P", "Hw", "Hwp", "Hwg", "Hwgm"},
    "nofloor": {"H", "Hwg", "Hwgm"},
}


def score_hfam(hy, ctx, idx, mode, yfit=None, yorig=None, donor=None, floor=True):
    """H, P = H_prior, H_w, H_wg, H_wgm (and their priors) on targets of ids idx.
    floor=False uses true log pi (descriptive nofloor numbers); the primary scoring keeps floor=True."""
    want = HMODES[mode]
    X = ctx["X"][idx]; tj = ctx["tj"][idx]; T = ctx["T"][idx]; C = ctx["C"][idx]
    if yorig is None:
        yfit = ctx["Yfit"][idx]; yorig = ctx["Y"][idx]
    r = ctx["r"]; tf = ctx["tf"]; n = len(idx); p = C.shape[1]
    gam = hy["gam"]; Sg = hy["S"]; s2 = Sg ** 2; G = len(gam); S = len(Sg)
    pi = hy["pi"].reshape(G, S)
    lpg = np.log(np.maximum(pi, 1e-300)) if floor else log_true(pi)
    pis = pi.sum(0); pig = pi.sum(1)
    pgs = np.divide(pi, pis[None, :], out=np.zeros_like(pi), where=pis[None, :] > 0)
    acc = {m: Acc(n) for m in ("H", "P", "Hw", "Hwp") if m in want}
    need_w = bool(want & {"Hw", "Hwg", "Hwgm", "Hwp"})
    if "Hwg" in want:
        a_s = np.zeros((n, S, J)); Ma = np.full((n, J), -np.inf); b_s = np.zeros((n, S, J))
    if "Hwgm" in want:
        wgm = np.zeros((n, J))
    if "Hwp" in want:
        bwgp = np.zeros((n, S, J)); wgmp = np.zeros((n, J))
    if donor is not None:
        Xd = ctx["X"][donor]; tjd = ctx["tj"][donor]; Td = ctx["T"][donor]; Cd = ctx["C"][donor]
        yd = ctx["Yfit"][donor]
    ui = [0, 4]; wi = [1, 2, 3]
    for gi in range(G):
        if not floor and pig[gi] <= 0:
            continue   # an empty g carries no weight; its all minus infinity row would give 0/0 in the scaling
        g = gam[gi]; c = hy["coef"][gi]; V0 = hy["Sig"][gi]
        lp = lpg[gi][None, :, None]
        K = kern(X, tj, g); Z = Zfull(K, T)
        f = np.repeat((C @ c[5:5 + p])[:, None], J, 1)
        if ("H" in want) or ("P" in want):
            if donor is None:
                o = kfilter(Z, f, yfit, None, c[:5], V0, s2, prior_only=("H" not in want))
            else:
                Kd = kern(Xd, tjd, g); Zd = Zfull(Kd, Td)
                fd = np.repeat((Cd @ c[5:5 + p])[:, None], J, 1)
                o = kfilter(Zd, fd, yd, None, c[:5], V0, s2, Zp=Z, fp=f, vp=None)
            if "H" in want:
                sc = comp_score(o["pm"], o["pv"], yorig, r, tf, end=("endH" in want))
                acc["H"].add(lp + o["L"], sc["bp"], sc["flo"], sc.get("end"))
            if "P" in want:
                sc = comp_score(o["pm0"][:, None, :], o["pv0"], yorig, r, tf)
                acc["P"].add(lp, sc["bp"], sc["flo"])
        if need_w:
            Suu = V0[np.ix_(ui, ui)]; Swu = V0[np.ix_(wi, ui)]; Sww = V0[np.ix_(wi, wi)]
            A = Swu @ np.linalg.inv(Suu)
            Sc = Sww - A @ Swu.T
            Zw = Z[:, :, ui] + K @ A
            vw = np.einsum("nji,ik,njk->nj", K, Sc, K)
            fw = f + K @ (c[wi] - A @ c[ui])
            upd_w = bool(want & {"Hw", "Hwg", "Hwgm"})
            ow = kfilter(Zw, fw, yfit, vw, c[ui], Suu, s2, prior_only=not upd_w)
            if upd_w:
                scw = comp_score(ow["pm"], ow["pv"], yorig, r, tf)
                lw = lp + ow["L"]
                if "Hw" in want:
                    acc["Hw"].add(lw, scw["bp"])
                if "Hwg" in want:
                    newM = np.maximum(Ma, lw.max(1))
                    a_s = a_s * np.exp(Ma - newM)[:, None, :] + np.exp(lw - newM[:, None, :])
                    Ma = newM
                    b_s += pgs[gi][None, :, None] * scw["bp"]
                if "Hwgm" in want and pig[gi] > 0:
                    mx = lw.max(1, keepdims=True)
                    ww = np.exp(lw - mx)
                    ww = ww / ww.sum(1, keepdims=True)
                    wgm += pig[gi] * (ww * scw["bp"]).sum(1)
            if "Hwp" in want:
                scwp = comp_score(ow["pm0"][:, None, :], ow["pv0"], yorig, r, tf)
                acc["Hwp"].add(lp, scwp["bp"])
                bwgp += pgs[gi][None, :, None] * scwp["bp"]
                wgmp += (pi[gi][None, :, None] * scwp["bp"]).sum(1)
    out = {}
    if "H" in acc:
        bp, flo, endm = acc["H"].get()
        out["ls_H"] = lsf(bp)
        if "pit" in want:
            out["flo_H"] = flo
        if "endH" in want:
            out["end_H"] = endm
    if "P" in acc:
        bp, flo, _ = acc["P"].get()
        out["ls_P"] = lsf(bp)
        if "pit" in want:
            out["flo_P"] = flo
    if "Hw" in acc:
        out["ls_Hw"] = lsf(acc["Hw"].get()[0])
    if "Hwp" in acc:
        out["ls_Hwp"] = lsf(acc["Hwp"].get()[0])
        out["ls_Hwgp"] = lsf((pis[None, :, None] * bwgp).sum(1) / pis.sum())
        out["ls_Hwgmp"] = lsf(wgmp / pi.sum())
    if "Hwg" in want:
        out["ls_Hwg"] = lsf((a_s * b_s).sum(1) / a_s.sum(1))
    if "Hwgm" in want:
        out["ls_Hwgm"] = lsf(wgm / pig.sum())
    return out


def score_ha(hyA, ctx, idx):
    X = ctx["X"][idx]; tj = ctx["tj"][idx]; T = ctx["T"][idx]; C = ctx["C"][idx]
    yfit = ctx["Yfit"][idx]; yorig = ctx["Y"][idx]; Lp = ctx["Lp"][idx]; fr = ctx["first"][idx]
    r = ctx["r"]; tf = ctx["tf"]; n = len(idx); p = C.shape[1]
    gam = hyA["gam"]; s2 = hyA["S"] ** 2; G = len(gam); S = len(hyA["S"])
    lpg = np.log(np.maximum(hyA["pi"].reshape(G, S), 1e-300))
    aU = Acc(n); aP = Acc(n)
    for gi, g in enumerate(gam):
        c = hyA["coef"][gi]
        K = kern(X, tj, g)
        Za = np.concatenate([Zfull(K, T), Lp[..., None]], 2)
        fa = (C @ c[5:5 + p])[:, None] + fr * c[6 + p]
        o = kfilter(Za, fa, yfit, None, c[[0, 1, 2, 3, 4, 5 + p]], hyA["Sig"][gi], s2)
        sc = comp_score(o["pm"], o["pv"], yorig, r, tf)
        scp = comp_score(o["pm0"][:, None, :], o["pv0"], yorig, r, tf)
        lp = lpg[gi][None, :, None]
        aU.add(lp + o["L"], sc["bp"], sc["flo"])
        aP.add(lp, scp["bp"], scp["flo"])
    return {"ls_Ha": lsf(aU.get()[0]), "ls_Hap": lsf(aP.get()[0])}


def score_gstar(hy, ctx, idx, mode, floor=True):
    """Gamma_star models: H0s, H0m, H0sd, H0sd_w (always); H0, H0sda, Hg, H_fix, N, N_map, R1 (full).
    floor=False uses true log pi in the sigma mixtures (descriptive nofloor numbers)."""
    lpf = lpi if floor else (lambda pi_: log_true(pi_)[None, :, None])
    X = ctx["X"][idx]; tj = ctx["tj"][idx]; T = ctx["T"][idx]; C = ctx["C"][idx]
    yfit = ctx["Yfit"][idx]; yorig = ctx["Y"][idx]; Lp = ctx["Lp"][idx]; fr = ctx["first"][idx]
    r = ctx["r"]; tf = ctx["tf"]; n = len(idx); p = C.shape[1]
    gs = int(hy["gstar"]); g = hy["gam"][gs]; cs = hy["coef"][gs]; ca = C @ cs[5:5 + p]
    s2 = hy["S"] ** 2
    K = kern(X, tj, g)
    ones = np.ones((n, J))
    out = {}

    def sc_u(o, s2override=None):
        pv = o["pv"] if s2override is None else np.broadcast_to(s2override, o["pm"].shape)
        return comp_score(o["pm"], pv, yorig, r, tf)

    def sc_p(o):
        return comp_score(o["pm0"][:, None, :], o["pv0"], yorig, r, tf)

    Z0 = ones[..., None]
    f0 = K @ cs[1:4] + T * cs[4] + ca[:, None]
    o = kfilter(Z0, f0, yfit, None, cs[[0]], hy["Sig0"], s2)
    lp = lpf(hy["pi0"])
    su, sp = sc_u(o), sc_p(o)
    out["ls_H0s"] = lsf(mix(lp + o["L"], su)[0])
    out["ls_H0m"] = lsf(mix(lp, su)[0])
    out["ls_H0sp"] = lsf(mix(lp, sp)[0])

    S1 = hy["Sig1"]
    f1 = K @ cs[1:4] + ca[:, None]
    Z1 = np.stack([ones, T], 2)
    o = kfilter(Z1, f1, yfit, None, cs[[0, 4]], S1, s2)
    lp = lpf(hy["pi1"])
    su, sp = sc_u(o), sc_p(o)
    bp, flo, _ = mix(lp + o["L"], su)
    out["ls_H0sd"] = lsf(bp); out["flo_H0sd"] = flo
    out["ls_H0sdp"] = lsf(mix(lp, sp)[0])
    a = S1[1, 0] / S1[0, 0]
    vT = S1[1, 1] - a * S1[0, 1]
    Zc = (1.0 + a * T)[..., None]
    fc = f1 + T * (cs[4] - a * cs[0])
    vc = T * T * vT
    o = kfilter(Zc, fc, yfit, vc, cs[[0]], S1[:1, :1], s2)
    su, sp = sc_u(o), sc_p(o)
    out["ls_H0sdw"] = lsf(mix(lp + o["L"], su)[0])
    out["ls_H0sdwp"] = lsf(mix(lp, sp)[0])

    if mode == "full":
        sP2 = np.array([float(hy["sigma_P"]) ** 2])
        o = kfilter(Z0, f0, yfit, None, cs[[0]], hy["Sig0"], sP2)
        out["ls_H0"] = lsf(sc_u(o)["bp"][:, 0, :]); out["ls_H0p"] = lsf(sc_p(o)["bp"][:, 0, :])
        c2 = hy["ca2"]
        f2 = K @ c2[1:4] + (C @ c2[5:5 + p])[:, None] + fr * c2[6 + p]
        Z2 = np.stack([ones, T, Lp], 2)
        o = kfilter(Z2, f2, yfit, None, c2[[0, 4, 5 + p]], hy["Sig2"], s2)
        lp = lpf(hy["pi2"])
        out["ls_H0sda"] = lsf(mix(lp + o["L"], sc_u(o))[0]); out["ls_H0sdap"] = lsf(mix(lp, sc_p(o))[0])
        oo = K @ cs[1:4]
        Z3 = np.stack([ones, T, oo], 2)
        f3 = np.repeat(ca[:, None], J, 1)
        o = kfilter(Z3, f3, yfit, None, np.array([cs[0], cs[4], 1.0]), hy["Sig3"], s2)
        lp = lpf(hy["pi3"])
        out["ls_Hg"] = lsf(mix(lp + o["L"], sc_u(o))[0]); out["ls_Hgp"] = lsf(mix(lp, sc_p(o))[0])
        Zf = Zfull(K, T)
        ff = np.repeat(ca[:, None], J, 1)
        SH = hy["Sig"][gs]
        o = kfilter(Zf, ff, yfit, None, cs[:5], SH, sP2)
        out["ls_Hfix"] = lsf(sc_u(o)["bp"][:, 0, :]); out["ls_Hfixp"] = lsf(sc_p(o)["bp"][:, 0, :])
        for tag, mult in (("", 9.0), ("1", 1.0), ("100", 100.0)):
            Vn = np.diag(mult * np.diag(SH))
            o = kfilter(Zf, ff, yfit, None, cs[:5], Vn, sP2)
            su = sc_u(o)
            out["ls_N" + tag] = lsf(su["bp"][:, 0, :]); out["flo_N" + tag] = su["flo"][:, 0, :]
            if tag == "":
                out["ls_Np"] = lsf(sc_p(o)["bp"][:, 0, :])
            sm = sc_u(o, s2override=sP2[None, :, None])
            out["ls_Nmap" + tag] = lsf(sm["bp"][:, 0, :]); out["flo_Nmap" + tag] = sm["flo"][:, 0, :]
        c1 = hy["cr1"]
        Xr = np.concatenate([ones[..., None], Lp[..., None], T[..., None], K, Cb(C)], 2)
        pm = Xr @ c1
        sc = comp_score(pm[:, None, :], np.full((1, 1, 1), float(hy["sd_r1"]) ** 2), yorig, r, tf)
        bp = sc["bp"][:, 0, :].copy()
        bp[:, 0] = 1.0  # R1 undefined at k = 0; this column is never used
        out["ls_R1"] = lsf(bp)
    return out


def score_h5perm(hy, ctx, idx, ys):
    """H0sd and H0sd_w updated on and scored against the given ratings ys (post hoc H5 permutation number).
    Same construction as score_gstar; trial history and T_trial stay fixed."""
    X = ctx["X"][idx]; tj = ctx["tj"][idx]; T = ctx["T"][idx]; C = ctx["C"][idx]
    r = ctx["r"]; tf = ctx["tf"]; n = len(idx); p = C.shape[1]
    gs = int(hy["gstar"]); g = hy["gam"][gs]; cs = hy["coef"][gs]; ca = C @ cs[5:5 + p]
    s2 = hy["S"] ** 2
    K = kern(X, tj, g)
    S1 = hy["Sig1"]
    lp = lpi(hy["pi1"])
    f1 = K @ cs[1:4] + ca[:, None]
    Z1 = np.stack([np.ones((n, J)), T], 2)
    o = kfilter(Z1, f1, ys, None, cs[[0, 4]], S1, s2)
    ls_a = lsf(mix(lp + o["L"], comp_score(o["pm"], o["pv"], ys, r, tf))[0])
    a = S1[1, 0] / S1[0, 0]
    vT = S1[1, 1] - a * S1[0, 1]
    Zc = (1.0 + a * T)[..., None]
    fc = f1 + T * (cs[4] - a * cs[0])
    vc = T * T * vT
    o = kfilter(Zc, fc, ys, vc, cs[[0]], S1[:1, :1], s2)
    ls_b = lsf(mix(lp + o["L"], comp_score(o["pm"], o["pv"], ys, r, tf))[0])
    return {"ls_H0sd": ls_a, "ls_H0sdw": ls_b}


def lag1_of(hy, ctx, idx):
    """Pooled lag-1 correlation between ratings of residuals from the population fixed part at gamma_star,
    after removing each id's own mean (biased down by the demeaning; compare only like with like)."""
    X = ctx["X"][idx]; tj = ctx["tj"][idx]; T = ctx["T"][idx]; C = ctx["C"][idx]
    p = C.shape[1]
    gs = int(hy["gstar"]); cs = hy["coef"][gs]
    K = kern(X, tj, hy["gam"][gs])
    e = ctx["Yfit"][idx] - (K @ cs[1:4] + T * cs[4] + (C @ cs[5:5 + p])[:, None])
    e = e - e.mean(1, keepdims=True)
    return float(np.corrcoef(e[:, :-1].ravel(), e[:, 1:].ravel())[0, 1])


# --------------------------------------------------------------------------------------------
# Bootstrap, curves, tests, decision rules
# --------------------------------------------------------------------------------------------

class Boot:
    def __init__(self, n, B, seed):
        rng = np.random.default_rng(seed)
        self.n = n
        self.W = np.zeros((B, n))
        done = 0
        while done < B:
            m = min(200, B - done)
            idx = rng.integers(0, n, size=(m, n))
            for j in range(m):
                self.W[done + j] = np.bincount(idx[j], minlength=n)
            done += m

    def mean(self, x):
        return self.W @ x / self.n


def kcurve(d, bt):
    kmean = d.mean(0)
    sub = d[:, 1:J]
    avg = sub.mean(1)
    bavg = bt.mean(avg)
    bk = bt.mean(sub)
    g = kmean[1:J]
    se = bk.std(0, ddof=1)
    safe = np.where(se > 0, se, 1.0)
    t = np.where(se[None, :] > 0, np.abs(bk - g[None, :]) / safe[None, :], 0.0).max(1)
    c = float(np.quantile(t, 0.95))
    return dict(k=kmean, avg=avg, mean=float(avg.mean()), ci=np.quantile(bavg, [0.025, 0.975]),
                se_mean=float(bavg.std(ddof=1)), low=g - c * se, high=g + c * se,
                hw=float((c * se).max()))


def mean_ci(x, bt):
    b = bt.mean(x)
    q = np.quantile(b, [0.025, 0.975])
    return float(x.mean()), float(q[0]), float(q[1])


def base_code(low, high, Elow=None):
    if np.all(low > -DELTA) and np.all(high < DELTA):
        return 0
    if np.all(low[5:] > DELTA) and (Elow is None or np.all(Elow[5:] > DELTA)):
        return 1
    if np.all(high[5:] < -DELTA):
        return -1
    return 2


def h2_final(code, hw_real, sim):
    if code == 0 and (sim["sim_band_halfwidth_HHwg_max"] > DELTA or hw_real > DELTA):
        code = 2
    if code == 0 and not (sim["sim_h2_decision_code_S1"] == 1 and sim["sim_h2_decision_code_S1g"] == 1):
        code = 2
    if code == 1 and sim["sim_h2_decision_code_S0"] == 1:
        code = 2
    return code


def h5_final(code, hw_real, sim):
    if code == 0 and (sim["sim_band_halfwidth_H5_max"] > DELTA or hw_real > DELTA):
        code = 2
    if code == 0 and sim["sim_h5_decision_code_S1d"] != 1:
        code = 2
    if code == 1 and sim["sim_h5_decision_code_S0d"] == 1:
        code = 2
    return code


def signflip_p(x, nflip=10000):
    rng = np.random.default_rng(SEED_FLIP)
    n = len(x)
    obs = abs(float(x.mean()))
    cnt = 0
    done = 0
    while done < nflip:
        m = min(500, nflip - done)
        s = rng.integers(0, 2, size=(m, n)) * 2 - 1
        cnt += int((np.abs((s * x).mean(1)) >= obs).sum())
        done += m
    return (cnt + 1.0) / (nflip + 1.0)


def effect_test(x, tag):
    """Plan section 9: t-test if n >= 500, |g1| <= 2, excess kurtosis <= 7; else sign-flip."""
    n = len(x)
    g1 = float(stats.skew(x))
    g2 = float(stats.kurtosis(x))
    ok = n >= 500 and np.isfinite(g1) and abs(g1) <= 2 and np.isfinite(g2) and g2 <= 7
    if ok:
        t = stats.ttest_1samp(x, 0.0)
        stat, p = float(t.statistic), float(t.pvalue)
    else:
        stat, p = float(x.mean()), signflip_p(x)
    print(f"test {tag}: n={n} skew={g1:.4f} exkurt={g2:.4f} {'t-test' if ok else 'sign-flip'} "
          f"stat={stat:.6g} df={n - 1} p_raw={p:.6g}", flush=True)
    put(f"chk_{tag}_n", n); put(f"chk_{tag}_skew", g1); put(f"chk_{tag}_exkurt", g2)
    put(f"chk_{tag}_ttest_used", int(ok)); put(f"chk_{tag}_stat", stat); put(f"chk_{tag}_p_raw", p)
    return p


def calib(pit, bt=None):
    n = pit.shape[0]
    Pk = pit[:, 1:J]
    c90 = (Pk >= 0.05) & (Pk <= 0.95)
    c50 = (Pk >= 0.25) & (Pk <= 0.75)
    bins = np.clip((Pk * 10).astype(int), 0, 9)
    cnt = np.stack([(bins == b).sum(1) for b in range(10)], 1).astype(float)
    tot = 11.0 * n
    out = dict(cov90=c90.sum() / tot, cov50=c50.sum() / tot,
               maxdev=float(np.abs(cnt.sum(0) / tot - 0.1).max()), c90=c90, c50=c50, bins=bins)
    if bt is not None:
        b90 = bt.mean(c90.sum(1).astype(float)) / 11.0
        b50 = bt.mean(c50.sum(1).astype(float)) / 11.0
        bdev = np.abs(bt.mean(cnt) / 11.0 - 0.1).max(1)
        out.update(cov90_ci=np.quantile(b90, [0.025, 0.975]), cov50_ci=np.quantile(b50, [0.025, 0.975]),
                   maxdev_ci_high=float(np.quantile(bdev, 0.95)))
    return out


def pit_of(flo, ls):
    V = np.random.default_rng(SEED_PIT).random(flo.shape)
    return flo + V * np.exp(ls)


def mi_of(hy):
    """Mutual information (nats) of the fitted joint prior weights pi(g,s), plan section 19: sum over
    cells with pi(g,s) > 0 of pi log(pi / (pi(g) pi(s))); empty cells contribute 0 (0 log 0 = 0).
    Computed in log space: after long EM runs some cells hold subnormal weights, and the product
    pi(g) pi(s) of two tiny marginals underflows to 0 (the cause of the earlier inf). For a cell with
    pi(g,s) > 0 both marginals are at least pi(g,s) > 0, so every log term below is finite."""
    G = len(hy["gam"]); S = len(hy["S"])
    pi = np.asarray(hy["pi"], dtype=float).reshape(G, S)
    if np.any(pi < 0) or not np.all(np.isfinite(pi)):
        raise RuntimeError("mi_of: pi(g,s) has negative or non-finite weights")
    pi = pi / pi.sum()
    pg = pi.sum(1); ps = pi.sum(0)
    gi, si = np.nonzero(pi > 0)
    pc = pi[gi, si]
    lr = np.log(pc) - np.log(pg[gi]) - np.log(ps[si])
    return float((pc * lr).sum())


def lvl_params(L):
    return dict(B=2000 if L < 1 else 1000, nrep=5 if L < 2 else 2, gam=GAM19 if L < 3 else GAM10,
                nS=20 if L < 4 else 10)


def perm_draws(Yh, nrep):
    rng = np.random.default_rng(SEED_PERM)
    return [rng.permuted(Yh, axis=1) for _ in range(nrep)]


# --------------------------------------------------------------------------------------------
# Step 0: synthetic dry run
# --------------------------------------------------------------------------------------------

def trial_lists():
    risky = [59, 66, 72, 79, 85, 92, 98, 105, 111, 118, 124, 131, 137, 144, 150]
    gain = np.array([(s, x, 0.0) for s in (35, 45, 55) for x in risky], float)
    loss = np.array([(-s, 0.0, -x) for s in (35, 45, 55) for x in risky], float)
    mixed = np.array([(0.0, w, l) for w in (40, 55, 75)
                      for l in (-10, -19, -28, -37, -46, -54, -63, -72, -81, -90)], float)
    return gain, loss, mixed


def gen_sim(sc):
    """Synthetic data per plan section 11 (uncorrelated design 3-5 trial lists from the README)."""
    sdw, sdT, ug = SCEN[sc]
    N = N_TR_SIM + N_HO_SIM
    rng = np.random.default_rng([SEED_SIM, SCEN_SEED[sc]])
    Gl, Ll, Ml = trial_lists()
    gi = np.argsort(rng.random((N, 45)), 1)[:, :11]
    li = np.argsort(rng.random((N, 45)), 1)[:, :11]
    mi = np.argsort(rng.random((N, 30)), 1)[:, :8]
    trials = np.concatenate([Gl[gi], Ml[mi], Ll[li]], 1)
    order = np.argsort(rng.random((N, 30)), 1)
    trials = np.take_along_axis(trials, order[:, :, None], 1)
    choose = rng.random((N, 30)) < 0.5
    win = rng.random((N, 30)) < 0.5
    cv, wv, lv = trials[..., 0], trials[..., 1], trials[..., 2]
    ev = (wv + lv) / 2.0
    outc = np.where(win, wv, lv)
    X = np.stack([np.where(choose, 0.0, cv), np.where(choose, ev, 0.0),
                  np.where(choose, outc - ev, 0.0)], 2) / 100.0
    gaps = np.array([3] * 8 + [2] * 3)
    gp = np.take_along_axis(np.broadcast_to(gaps, (N, 11)), np.argsort(rng.random((N, 11)), 1), 1)
    tj = np.concatenate([np.zeros((N, 1), int), np.cumsum(gp, 1)], 1).astype(int)
    b0 = 0.6 + 0.15 * rng.standard_normal(N)
    wT = -0.05 + sdT * rng.standard_normal(N)
    w = 0.3 + sdw * rng.standard_normal((N, 3))
    sig = 0.08 * np.exp(0.4 * rng.standard_normal(N))
    gam = np.random.default_rng(SEED_SIM).uniform(0.3, 0.9, N) if ug else np.full(N, 0.6)
    if sc == "S1gs":
        # log sigma correlated with gamma (corr RHO_GS); same median 0.08 and log-SD 0.4 as the others
        zg = (gam - 0.6) / np.sqrt(0.36 / 12.0)
        e_ = np.random.default_rng([SEED_SIM, 99]).standard_normal(N)
        sig = 0.08 * np.exp(0.4 * (RHO_GS * zg + np.sqrt(1.0 - RHO_GS ** 2) * e_))
    K = kern(X, tj, gam)
    T = tj / 30.0
    z = rng.standard_normal((N, J))
    if sc == "S0ar":
        # AR(1) over ratings with the same marginal SD as the other scenarios
        for j in range(1, J):
            z[:, j] = AR_RHO * z[:, j - 1] + np.sqrt(1.0 - AR_RHO ** 2) * z[:, j]
    y = b0[:, None] + (K * w[:, None, :]).sum(2) + wT[:, None] * T + sig[:, None] * z
    y = np.round(np.clip(y, 0.0, 1.0), 3)
    return y, X, tj


SIM_MEMO = {}


def run_sim(sc, L):
    key = (sc, L)
    if key in SIM_MEMO:
        return SIM_MEMO[key]
    lp_ = lvl_params(L)
    mode = "full" if sc == "S0" else ("h2" if sc in ("S1", "S1g") else "h5")
    y, X, tj = gen_sim(sc)
    r_sim, _ = r_rule(y.ravel())
    N = y.shape[0]
    ctx = make_ctx(y, X, tj, np.zeros((N, 0)), r_sim)
    tr = np.arange(N_TR_SIM); ho = np.arange(N_TR_SIM, N)
    pre = f"L{L}.sim.{sc}"
    out = {}
    if sc == "S1gs":
        # descriptive only (carried condition): H fit and H / H_wg / H_wgm scoring, no permutation null
        out["hy"] = unit(pre + ".fit", lambda: fit_H(ctx, tr, lp_["gam"], lp_["nS"], "none"))
        hy = out["hy"]
        out["sH"] = unit(pre + ".scoreH", lambda: score_hfam(hy, ctx, ho, "simgm"))
        SIM_MEMO[key] = out
        return out
    out["hy"] = unit(pre + ".fit", lambda: fit_H(ctx, tr, lp_["gam"], lp_["nS"], "full" if mode == "full" else "sim"))
    hy = out["hy"]
    if mode == "full":
        out["hyA"] = unit(pre + ".fitA", lambda: fit_Ha(ctx, tr, lp_["gam"], hy["S"]))
    if mode in ("full", "h2"):
        out["sH"] = unit(pre + ".scoreH", lambda: score_hfam(hy, ctx, ho, "sim"))
    out["sG"] = unit(pre + ".scoreG", lambda: score_gstar(hy, ctx, ho, "full" if mode == "full" else "sim"))
    if mode == "full":
        hyA = out["hyA"]
        out["sA"] = unit(pre + ".scoreA", lambda: score_ha(hyA, ctx, ho))
    if mode in ("full", "h2"):
        py = perm_draws(ctx["Y"][ho], lp_["nrep"])
        out["perm"] = [unit(pre + f".perm.{k}", lambda k=k: score_hfam(hy, ctx, ho, "perm", yfit=py[k], yorig=py[k]))
                       for k in range(lp_["nrep"])]
    if sc in ("S0d", "S1d", "S0ar"):
        py5 = perm_draws(ctx["Y"][ho], lp_["nrep"])
        out["perm5"] = [unit(pre + f".perm5.{k}", lambda k=k: score_h5perm(hy, ctx, ho, py5[k]))
                        for k in range(lp_["nrep"])]
    if sc in ("S0d", "S0ar"):
        out["lag1"] = unit(pre + ".lag1", lambda: {"r": np.array(lag1_of(hy, ctx, tr))})
    SIM_MEMO[key] = out
    return out


def sim_summary(out, bt):
    res = {}
    sG = out["sG"]
    if "sH" in out:
        sH = out["sH"]
        HHwg = sH["ls_H"] - sH["ls_Hwg"]
        kc = kcurve(HHwg, bt)
        permd = np.mean([p["ls_H"] - p["ls_Hwg"] for p in out["perm"]], axis=0)
        kE = kcurve(HHwg - permd, bt)
        res["code"] = base_code(kc["low"], kc["high"], kE["low"])
        res["HHwg_mean"] = kc["mean"]; res["hw"] = kc["hw"]; res["se"] = kc["se_mean"]
        res["HHw_mean"] = float((sH["ls_H"] - sH["ls_Hw"])[:, 1:J].mean())
        res["HwHwg_mean"] = float((sH["ls_Hw"] - sH["ls_Hwg"])[:, 1:J].mean())
        res["D_raw"] = float((sH["ls_H"] - sG["ls_H0sd"])[:, 1:J].mean())
        res["Dm"] = float(((sH["ls_H"] - sH["ls_P"]) - (sG["ls_H0sd"] - sG["ls_H0sdp"]))[:, 1:J].mean())
        res["cov90_H"] = calib(pit_of(sH["flo_H"], sH["ls_H"]))["cov90"]
        res["cov90_H0sd"] = calib(pit_of(sG["flo_H0sd"], sG["ls_H0sd"]))["cov90"]
        res["hwg_prior_maxabs"] = float(np.abs(sH["ls_Hwgp"] - sH["ls_P"]).max())
        res["perm_mean"] = float(permd[:, 1:J].mean())
        res["perm_k6"] = float(permd[:, 6:J].mean())
        res["E_low_k6"] = float(kE["low"][5:].min())
    d5 = sG["ls_H0sd"] - sG["ls_H0sdw"]
    k5 = kcurve(d5, bt)
    res["code5"] = base_code(k5["low"], k5["high"], None)
    res["hw5"] = k5["hw"]
    res["D5"] = float((sG["ls_H0sd"] - sG["ls_H0s"])[:, 1:J].mean())
    res["h5_mean"] = k5["mean"]; res["h5_k5"] = float(k5["k"][5]); res["h5_k11"] = float(k5["k"][11])
    u5 = sG["ls_H0sdw"] - sG["ls_H0sdwp"]
    res["upd_k5"] = float(u5[:, 5].mean()); res["upd_k11"] = float(u5[:, 11].mean())
    if "perm5" in out:
        pm5 = np.mean([p["ls_H0sd"] - p["ls_H0sdw"] for p in out["perm5"]], axis=0)
        res["perm5_mean"] = float(pm5[:, 1:J].mean())
        res["perm5_k6"] = float(pm5[:, 6:J].mean())
        res["E5_low_k6"] = float(kcurve(d5 - pm5, bt)["low"][5:].min())
    if "lag1" in out:
        res["lag1"] = float(out["lag1"]["r"])
    res["mi"] = mi_of(out["hy"])
    return res


MOUNT = {}               # mounted id count, set by check_columns (id column only)
TIME_SUB = 10            # step 0a times level-0 units on 1/10 of the full-size S0 ids, scaled by 10
PREP_RESERVE = 0.10      # share of FACTORY_SANDBOX_S reserved for reading and preparing the real data
STEP0 = {}


def choose_level():
    """Step 0a (plan section 12), adapted to one sandbox run for the whole script (deviation logged).
    Every unit type of the pipeline is timed once at level 0 on synthetic S0 data of full-size structure,
    using 1/TIME_SUB of the ids (cost is linear in ids; a small n overstates per-id time, so the projection
    is conservative). The plan's projection rules (B halved at level 1, repeats 5 to 2 at level 2, gamma grid
    10/19 at level 3, sigma grid 10/20 at level 4) are applied to the TOTAL projected time of all steps, which
    must fit 0.8 x FACTORY_SANDBOX_S. Depends only on run time, never on outcome values."""

    def timing():
        y, X, tj = gen_sim("S0")
        r_sim, _ = r_rule(y.ravel())
        ntr = N_TR_SIM // TIME_SUB
        nho = N_HO_SIM // TIME_SUB
        sel = np.concatenate([np.arange(ntr), N_TR_SIM + np.arange(nho)])
        ctx = make_ctx(y[sel], X[sel], tj[sel], np.zeros((len(sel), 0)), r_sim)
        trs = np.arange(ntr); hos = np.arange(ntr, ntr + nho)
        p0 = lvl_params(0)
        out = {}
        t0 = time.time(); hy = fit_H(ctx, trs, p0["gam"], p0["nS"], "full"); out["fitF"] = time.time() - t0
        t0 = time.time(); hyA = fit_Ha(ctx, trs, p0["gam"], hy["S"]); out["fitA"] = time.time() - t0
        t0 = time.time(); sH = score_hfam(hy, ctx, hos, "main"); out["scoreH"] = time.time() - t0
        t0 = time.time(); sG = score_gstar(hy, ctx, hos, "full"); out["scoreG"] = time.time() - t0
        t0 = time.time(); score_ha(hyA, ctx, hos); out["scoreA"] = time.time() - t0
        py = perm_draws(ctx["Y"][hos], 1)[0]
        t0 = time.time(); pm = score_hfam(hy, ctx, hos, "perm", yfit=py, yorig=py); out["perm"] = time.time() - t0
        t0 = time.time()
        bt = Boot(nho, p0["B"], SEED_BOOT)
        sim_summary({"sH": sH, "sG": sG, "perm": [pm], "hy": hy}, bt)
        out["boot"] = time.time() - t0
        out["el_end"] = time.time() - T_START   # stored, so a resumed run picks the same level
        return {k: np.array(v) for k, v in out.items()}

    tm = unit(f"step0a.timing.S0.sub{TIME_SUB}", timing)
    t = {k: float(tm[k]) * TIME_SUB for k in ("fitF", "fitA", "scoreH", "scoreG", "scoreA", "perm", "boot")}
    log("step 0a level-0 unit times, projected to full size: "
        + ", ".join(f"{k} {v:.1f}s" for k, v in t.items()))
    cap = 0.8 * BUDGET
    el = float(tm["el_end"])
    reserve = PREP_RESERVE * BUDGET if np.isfinite(BUDGET) else 0.0
    # Unit counts of the whole pipeline (sim step 0b + real steps 1 to 5); conservative choices:
    # every fit_H counted as a 'full' fit, every H-family scoring pass as a 'main' pass, every donor
    # swap repeat as a permutation repeat, every robustness set at full held-out size.
    # Fix round 2 adds: sim S1gs (one fit, one scoring pass) and the real rating-1 sensitivity (one fit,
    # one scoring pass, one bootstrap summary).
    # Fix run r20261105093832-3c7d61: the real-data units scale with the mounted id count (upper bound
    # for training and held-out ids), floored at 1/TIME_SUB (the measured subsample time itself). The
    # synthetic units stay at full size.
    # Fix round 3 adds: sim S0ar (one fit, one gamma-star pass); the real inclusive first-play set (one fit,
    # one H pass, one gamma-star pass, its permutation repeats, one bootstrap summary); the H5 permutation
    # passes (real main, sim S0d, S1d, S0ar), each counted as one full gamma-star pass (an upper bound).
    nm = float(MOUNT["n_ids"])
    f_tr = max(nm / N_TR_SIM, 1.0 / TIME_SUB)   # real fits (training ids <= mounted ids)
    f_ho = max(nm / N_HO_SIM, 1.0 / TIME_SUB)   # real scoring, permutation, swap, bootstrap
    log(f"real-data scale factors: fits {f_tr:.4f}, scoring {f_ho:.4f} ({int(nm)} mounted ids)")
    sim_fit, real_fit = 8, 9          # sim: 6 scenarios + S1gs + S0ar; real: H, P0, rb4, rb6, rb7, rb8, rb9, sens, incl
    sim_fitA, real_fitA = 1, 1
    sim_scoreA, real_scoreA = 1, 1
    # Fix round 4 adds two real H-family passes (cap500, nofloor) and one real gamma-star pass (nofloor).
    sim_scoreH, real_scoreH = 4, 13   # sim S0, S1, S1g, S1gs; real main, P0, rb4, rb6, rb7, rb8, rb9, tb, tb rev, sens, incl, cap500, nofloor
    sim_boot, real_boot = 7, 14       # 7 sim summaries; about 14 summary-equivalents for real step 4
    proj_all = {}
    proj_parts = {}
    for L in range(5):
        p = lvl_params(L)
        nrep = p["nrep"]
        fb = 0.5 if L >= 1 else 1.0
        fg = 10.0 / 19.0 if L >= 3 else 1.0
        fs = 0.5 if L >= 4 else 1.0
        sim_perm = 3 * nrep                # sim S0/S1/S1g
        real_perm = 7 * nrep + nrep        # real main, rb4, rb6, rb7, rb8, rb9, incl; swap
        sim_scoreG = 7 + 3 * nrep          # 7 scenarios; H5 permutation under S0d, S1d, S0ar
        real_scoreG = 3 + nrep             # main, incl, nofloor; H5 permutation on the main set
        proj_sim = (fg * fs * (sim_fit * t["fitF"] + sim_fitA * t["fitA"] + sim_scoreA * t["scoreA"]
                               + sim_scoreH * t["scoreH"] + sim_perm * t["perm"])
                    + fs * sim_scoreG * t["scoreG"] + fb * sim_boot * t["boot"])
        proj_real = (fg * fs * (f_tr * (real_fit * t["fitF"] + real_fitA * t["fitA"])
                                + f_ho * (real_scoreA * t["scoreA"] + real_scoreH * t["scoreH"]
                                          + real_perm * t["perm"]))
                     + f_ho * (fs * real_scoreG * t["scoreG"] + fb * real_boot * t["boot"]))
        proj = proj_sim + proj_real
        total = el + reserve + proj
        proj_all[L] = total
        proj_parts[L] = {"sim": proj_sim, "real": proj_real}
        log(f"level {L}: elapsed {el:.0f}s + data reserve {reserve:.0f}s + projected sim {proj_sim:.0f}s "
            f"+ projected real {proj_real:.0f}s = {total:.0f}s (cap {cap:.0f}s)")
        if total <= cap:
            STEP0.update(compute_level=L, projected_total_s=total, cap_s=cap,
                         unit_times_level0_full_size_s=t, projected_total_by_level_s=proj_all,
                         projected_parts_by_level_s=proj_parts, real_scale_fit=f_tr,
                         real_scale_score=f_ho, n_mounted_ids=int(nm),
                         time_subsample_factor=TIME_SUB)
            with open(os.path.join(OUT, "step0_dryrun.json"), "w") as fh:
                json.dump(STEP0, fh, indent=1, default=float)
            return L
    raise RuntimeError(f"STOP (plan section 12): no compute_level fits one sandbox run; projected totals "
                       f"by level {proj_all}, cap {cap:.0f}s. Stopping before any long fit.")


def sim_numbers(L):
    bt = Boot(N_HO_SIM, lvl_params(L)["B"], SEED_BOOT)
    res = {sc: sim_summary(run_sim(sc, L), bt) for sc in SCEN_ORDER + ["S0ar"]}
    del bt
    s = {}
    s["sim_mde_HHwg"] = 2.8 * res["S0"]["se"]
    s["sim_band_halfwidth_HHwg_max"] = res["S0"]["hw"]
    s["sim_HHwg_mean_S1"] = res["S1"]["HHwg_mean"]
    s["sim_HHw_mean_S1"] = res["S1"]["HHw_mean"]
    s["sim_HHwg_mean_S1g"] = res["S1g"]["HHwg_mean"]
    s["sim_HHw_mean_S1g"] = res["S1g"]["HHw_mean"]
    s["sim_HwHwg_mean_S1g"] = res["S1g"]["HwHwg_mean"]
    s["sim_h2_decision_code_S0"] = res["S0"]["code"]
    s["sim_h2_decision_code_S1"] = res["S1"]["code"]
    s["sim_h2_decision_code_S1g"] = res["S1g"]["code"]
    s["sim_D_raw_mean_S0"] = res["S0"]["D_raw"]
    s["sim_D_raw_mean_S1"] = res["S1"]["D_raw"]
    s["sim_Dm_mean_S1"] = res["S1"]["Dm"]
    s["sim_band_halfwidth_H5_max"] = res["S0d"]["hw5"]
    s["sim_h5_decision_code_S0d"] = res["S0d"]["code5"]
    s["sim_h5_decision_code_S1d"] = res["S1d"]["code5"]
    s["sim_h5_decision_code_S1d_half"] = res["S1d_half"]["code5"]
    s["sim_D5_raw_mean_S1d"] = res["S1d"]["D5"]
    s["sim_cov90_H0sd_S1"] = res["S1"]["cov90_H0sd"]
    s["sim_cov90_H_S1"] = res["S1"]["cov90_H"]
    extra = {"sim_pi_gs_mi_S1g": res["S1g"]["mi"], "sim_hwg_prior_maxabs_S0": res["S0"]["hwg_prior_maxabs"]}
    og = run_sim("S1gs", L)
    sHg = og["sH"]
    a_ = float((sHg["ls_H"] - sHg["ls_Hwg"])[:, 1:J].mean())
    b_ = float((sHg["ls_H"] - sHg["ls_Hwgm"])[:, 1:J].mean())
    extra.update({"sim_pi_gs_mi_S1gs": mi_of(og["hy"]), "sim_HHwg_mean_S1gs": a_,
                  "sim_HHwgm_mean_S1gs": b_, "sim_HHwgm_minus_HHwg_S1gs": b_ - a_})
    # added after seeing results, descriptive (posthoc_ names); no rule uses these
    for sc in ("S0", "S1", "S1g"):
        extra[f"posthoc_sim_HHwgperm_mean_{sc}"] = res[sc]["perm_mean"]
        extra[f"posthoc_sim_HHwgperm_k6to11_mean_{sc}"] = res[sc]["perm_k6"]
        extra[f"posthoc_sim_E_band_min_low_k6to11_{sc}"] = res[sc]["E_low_k6"]
    for sc in ("S0d", "S1d", "S0ar"):
        extra[f"posthoc_sim_h5_mean_{sc}"] = res[sc]["h5_mean"]
        extra[f"posthoc_sim_h5_k5_{sc}"] = res[sc]["h5_k5"]
        extra[f"posthoc_sim_h5_k11_{sc}"] = res[sc]["h5_k11"]
        extra[f"posthoc_sim_h5_hw_{sc}"] = res[sc]["hw5"]
        extra[f"posthoc_sim_h5_code_{sc}"] = res[sc]["code5"]
        extra[f"posthoc_sim_h5perm_mean_{sc}"] = res[sc]["perm5_mean"]
        extra[f"posthoc_sim_h5perm_k6to11_mean_{sc}"] = res[sc]["perm5_k6"]
        extra[f"posthoc_sim_h5_E_band_min_low_k6to11_{sc}"] = res[sc]["E5_low_k6"]
        extra[f"posthoc_sim_upd_H0sdw_k5_{sc}"] = res[sc]["upd_k5"]
        extra[f"posthoc_sim_upd_H0sdw_k11_{sc}"] = res[sc]["upd_k11"]
    extra["posthoc_sim_ar_rho"] = AR_RHO
    extra["posthoc_sim_lag1r_S0d"] = res["S0d"]["lag1"]
    extra["posthoc_sim_lag1r_S0ar"] = res["S0ar"]["lag1"]
    for k, v in s.items():
        log(f"dry run {k} = {v}")
    return s, extra


# --------------------------------------------------------------------------------------------
# Data integrity and preparation
# --------------------------------------------------------------------------------------------

def parse_cell(s):
    if s is None:
        return None
    s = str(s).strip()
    if s == "" or s.lower() in ("nan", "none", "null"):
        return None
    try:
        return json.loads(s)
    except ValueError:
        try:
            return ast.literal_eval(s)
        except Exception:
            return json.loads(s.replace("nan", "NaN"))


def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        out = []
        for x in v:
            if isinstance(x, list):
                out.extend(as_list(x))
            else:
                out.append(x)
        return out
    return [v]


def fnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return np.nan
    return v


def check_hdr(hdr):
    col = {}
    for nm in NEED_HDR:
        exact = [i for i, h in enumerate(hdr) if h == nm]
        near = [h for h in hdr if h != nm and h.strip().lower() == nm.lower()]
        print(f"dataHdr check: expected '{nm}' found exact positions {exact} near variants {near}", flush=True)
        if len(exact) != 1 or near:
            raise RuntimeError(f"DATA INTEGRITY: dataHdr field '{nm}': expected one exact match, "
                               f"found exact {exact}, near variants {near}; header {hdr}")
        col[nm] = exact[0]
    return col


def check_columns():
    vocab = pd.read_csv(VOCAB, dtype=str, keep_default_na=False)
    labels = list(vocab["label"])
    header = list(pd.read_csv(DATA, sep="\t", nrows=0).columns)
    print(f"table header: {header}", flush=True)
    for name in NEED_TABLE + EXTRA_PROFILE:
        nvoc = labels.count(name)
        exact = [h for h in header if h == name]
        near = [h for h in header if h != name and h.strip().lower() == name.lower()]
        print(f"column check: expected '{name}' vocabulary entries {nvoc} found exact {exact} near {near}", flush=True)
        if nvoc != 1:
            raise RuntimeError(f"DATA INTEGRITY: vocabulary needs exactly one label '{name}', found {nvoc}")
        if len(exact) != 1 or near:
            raise RuntimeError(f"DATA INTEGRITY: column '{name}': expected one exact match, found exact {exact}, "
                               f"near variants {near}")
    head = pd.read_csv(DATA, sep="\t", dtype=str, keep_default_na=False, nrows=3, usecols=["dataHdr"])
    check_hdr([str(x) for x in parse_cell(head["dataHdr"].iloc[0])])
    # Mounted id count (id column only; no outcome is read), used only to scale the step 0a projection
    ids = pd.read_csv(DATA, sep="\t", dtype=str, keep_default_na=False, usecols=["id"])["id"]
    MOUNT["n_ids"] = int(ids.nunique())
    MOUNT["n_rows"] = int(len(ids))
    log(f"mounted table: {MOUNT['n_rows']} rows, {MOUNT['n_ids']} distinct ids")
    if MOUNT["n_ids"] < 1:
        raise RuntimeError("DATA INTEGRITY: the mounted subjData.tsv has no ids")


def to_plays(obj, ncol):
    if obj is None:
        return []
    if not isinstance(obj, list):
        raise RuntimeError(f"DATA INTEGRITY: 'data' cell has type {type(obj).__name__}, expected a list")
    if len(obj) == 0:
        return []
    if isinstance(obj[0], list) and len(obj[0]) > 0 and isinstance(obj[0][0], list):
        mats = obj
    else:
        mats = [obj]
    out = []
    for m in mats:
        a = np.array(m, dtype=float)
        if a.ndim == 1 and a.size == ncol:
            a = a[None, :]
        if a.ndim != 2:
            raise RuntimeError(f"DATA INTEGRITY: play matrix with {a.ndim} dimensions")
        if a.shape[1] != ncol and a.shape[0] == ncol:
            a = a.T
        if a.shape[1] != ncol:
            raise RuntimeError(f"DATA INTEGRITY: play matrix shape {a.shape} does not match dataHdr length {ncol}")
        out.append(a)
    return out


def split_frac(i, seed_str):
    h = hashlib.sha256(f"{seed_str}:{int(i)}".encode()).hexdigest()
    return int(h, 16) / float(2 ** 256)


def first_play_rule(tp_l, dn_l, plays_l):
    """Per-id first play (plan section 2 item 2). Returns the play index per id for the primary set (-1: no
    first play), the same for the inclusive sensitivity set, and counts per clause and per rule branch.
    - timesPlayed list aligned with the plays: primary = the play with timesPlayed == 1 (several: the
      earliest in data order, counted). No such play: excluded from the primary set; the inclusive set takes
      the first play element.
    - timesPlayed list not aligned with the plays: the plan's fallback for this id, the first play element.
    The fallback and the tie need the play order, confirmed per id from dayNumber; if it is not, stop."""
    N = len(plays_l)
    prim = np.full(N, -1)
    incl = np.full(N, -1)
    c = {k: 0 for k in FIRSTRULE}

    def need_order(i):
        v = np.array(dn_l[i], float)
        if not (len(v) == len(plays_l[i]) and np.all(np.isfinite(v)) and np.all(np.diff(v) >= 0)):
            raise RuntimeError(f"STOP (plan section 2 item 2): row {i} needs the play order and dayNumber "
                               f"does not confirm it ({len(v)} dayNumber values, {len(plays_l[i])} plays).")

    for i in range(N):
        npl = len(plays_l[i])
        if npl == 0:
            continue
        c["with_plays"] += 1
        v = np.array(tp_l[i], float)
        fin = v[np.isfinite(v)]
        clause = {"len": len(v) == npl, "finite": fin.size == v.size, "ge1": bool(np.all(fin >= 1)),
                  "int": bool(np.all(fin == np.round(fin))), "unique": len(np.unique(fin)) == fin.size}
        for k_, ok in clause.items():
            c["fail_" + k_] += int(not ok)
        c["fail_any"] += int(not all(clause.values()))
        w = np.where(v == 1)[0]
        c["no_one"] += int(len(w) == 0)
        c["multi_one"] += int(len(w) > 1)
        if clause["len"] and clause["finite"] and np.any(np.diff(v) < 0):
            c["order_viol"] += 1
        if not clause["len"]:
            need_order(i)
            prim[i] = 0; incl[i] = 0
            c["len_fallback"] += 1
            c["len_fallback_no_one"] += int(len(w) == 0)
        elif len(w) == 0:
            need_order(i)
            incl[i] = 0
        else:
            prim[i] = int(w[0]); incl[i] = int(w[0])
            c["one_not_element0"] += int(w[0] != 0)
            if len(w) > 1:
                need_order(i)
                c["multi_earliest"] += 1
            else:
                c["literal"] += 1
    return prim, incl, c


def prep_compute(nrows=None):
    df = pd.read_csv(DATA, sep="\t", dtype=str, keep_default_na=False, usecols=NEED_TABLE + EXTRA_PROFILE,
                     nrows=nrows)
    N = len(df)
    ids = np.array([int(float(s)) for s in df["id"]])
    if len(np.unique(ids)) != N:
        raise RuntimeError("DATA INTEGRITY: id is not unique per row")
    hdr0 = None; col = None
    plays_l, tp_l, dn_l, dv_l = [], [], [], []
    hap_all = []
    n_play = n30 = n12 = 0
    for dcell, hcell, tpc, dnc, dvc in zip(df["data"], df["dataHdr"], df["timesPlayed"], df["dayNumber"],
                                          df["designVersion"]):
        h = [str(x) for x in (parse_cell(hcell) or [])]
        if hdr0 is None:
            hdr0 = h; col = check_hdr(hdr0)
        elif h != hdr0:
            raise RuntimeError(f"DATA INTEGRITY: dataHdr differs between ids: {h} vs {hdr0}")
        plays = to_plays(parse_cell(dcell), len(hdr0))
        for M in plays:
            n_play += 1
            n30 += int(np.isfinite(M[:, col["choseRisky"]]).sum() == 30)
            hv = M[:, col["happiness"]]
            hv = hv[np.isfinite(hv)]
            n12 += int(hv.size == 12)
            hap_all.append(hv)
        plays_l.append(plays)
        tp_l.append([fnum(x) for x in as_list(parse_cell(tpc))])
        dn_l.append([fnum(x) for x in as_list(parse_cell(dnc))])
        dv_l.append([fnum(x) for x in as_list(parse_cell(dvc))])
    # First play per id (plan section 2 item 2), decided id by id
    first_prim, first_incl, frule = first_play_rule(tp_l, dn_l, plays_l)
    counter_ok = frule["fail_any"] == 0
    log("first-play rule counts: " + ", ".join(f"{k} {v}" for k, v in frule.items()))
    # Ids with no timesPlayed == 1 (selection report). Why they lack that play is [unverified]: the codebook
    # PDF and the .m are not extracted. Design and dayNumber are those of the play the inclusive set uses.
    nf_noplays = 0
    nf_tpmin, nf_dv, nf_dn, nf_ismin = [], [], [], []
    for i in range(N):
        if first_prim[i] >= 0:
            continue
        if len(plays_l[i]) == 0:
            nf_noplays += 1
            continue
        ci = first_incl[i]
        tpv = np.array(tp_l[i], float)
        fin = np.isfinite(tpv)
        tmin = float(tpv[fin].min()) if fin.any() else -1.0
        nf_tpmin.append(tmin)
        nf_ismin.append(float(fin[ci] and tpv[ci] == tmin))
        dvl = dv_l[i]
        dvv = dvl[ci] if len(dvl) == len(plays_l[i]) else (dvl[0] if len(dvl) == 1 else np.nan)
        nf_dv.append(float(dvv) if np.isfinite(dvv) else -1.0)
        dnl = dn_l[i]
        dnv = dnl[ci] if len(dnl) == len(plays_l[i]) else np.nan
        nf_dn.append(float(dnv) if np.isfinite(dnv) else -1.0)
    hap = np.concatenate(hap_all)
    smin, smax = float(hap.min()), float(hap.max())
    if not smax > smin:
        raise RuntimeError("DATA INTEGRITY: rating scale has a single value")
    r, ndist = r_rule((hap - smin) / (smax - smin))
    log(f"rating scale from all exploration plays: min {smin} max {smax}; r = {r}; distinct scaled values {ndist}")
    dev_raw = [str(s).strip() for s in df["deviceType"]]
    # Rows are built for the inclusive set; primary marks the primary set. Every check below counts
    # primary ids only, so the data checks describe the primary set.
    keep_rows = []
    primary = []
    Ys, Xs, tjs, dvs, devs, dn0s = [], [], [], [], [], []
    tjas = []
    n_nofirst = n_nanamt = 0
    r1tr = nontr = tj12 = 0
    sv_eq = sv_n = 0
    sv_all = []
    ident = 0
    ntinc = 0
    for i in range(N):
        isp = first_prim[i] >= 0
        if not isp:
            n_nofirst += 1
        fi = first_incl[i]
        if fi < 0:
            continue
        M = plays_l[i][fi]
        dvl = dv_l[i]
        if len(dvl) == len(plays_l[i]):
            dvv = dvl[fi]
        elif len(dvl) == 1:
            dvv = dvl[0]
        else:
            dvv = np.nan
        dstr = dev_raw[i]
        dev_missing = dstr == "" or dstr.lower() in ("nan", "none", "null")
        cr = M[:, col["choseRisky"]]
        trow = np.isfinite(cr)
        hv = M[:, col["happiness"]]
        rrow = np.isfinite(hv)
        if trow.sum() != 30 or rrow.sum() != 12 or not np.isfinite(dvv) or dev_missing:
            continue
        cv = M[trow, col["certainValue"]]; wv = M[trow, col["winValue"]]; lv = M[trow, col["loseValue"]]
        ou = M[trow, col["outcome"]]
        gch = cr[trow] > 0.5
        if not (np.all(np.isfinite(cv)) and np.all(np.isfinite(wv)) and np.all(np.isfinite(lv))
                and np.all(np.isfinite(ou[gch]))):
            n_nanamt += int(isp)
            continue
        ev = (wv + lv) / 2.0
        X = np.stack([np.where(gch, 0.0, cv), np.where(gch, ev, 0.0), np.where(gch, ou - ev, 0.0)], 1) / 100.0
        pos = np.where(rrow)[0]
        ct = np.cumsum(trow)
        tj = np.concatenate([[0], ct[pos[1:]]]).astype(int)
        # Main convention [unverified]: rating 1 is the pre-trial rating (0 trials before it).
        # Sensitivity (descriptive): rating 1 read as coming after the trial on its row.
        tja = np.concatenate([[ct[pos[0]]], ct[pos[1:]]]).astype(int)
        y = (hv[pos] - smin) / (smax - smin)
        if isp:
            r1tr += int(trow[pos[0]]); nontr += int((~trow[pos]).sum()); tj12 += int(tj[-1] == 30)
            sv = M[pos, col["startValue"]]
            fin = np.isfinite(sv[1:])
            sv_eq += int((np.abs(sv[1:] - hv[pos][:-1]) < 1e-9)[fin].sum()); sv_n += int(fin.sum())
            sv_all.append(sv[np.isfinite(sv)])
            ident += int((np.diff(hv[pos]) == 0).sum())
            nt = M[trow, col["nTrial"]]
            ntinc += int(np.all(np.isfinite(nt)) and np.all(np.diff(nt) > 0))
            dnl = dn_l[i]
            dn0s.append(dnl[fi] if len(dnl) == len(plays_l[i]) else (dnl[0] if len(dnl) >= 1 else np.nan))
        keep_rows.append(i); Ys.append(y); Xs.append(X); tjs.append(tj); dvs.append(dvv); devs.append(dstr)
        tjas.append(tja); primary.append(isp)
    keep_rows = np.array(keep_rows, int)
    primary = np.array(primary, bool)
    nv = int(primary.sum())
    Y = np.array(Ys); Xa = np.array(Xs); TJ = np.array(tjs); design = np.array(dvs, float)
    devnames = sorted(set(devs))
    dev = np.array([devnames.index(s) for s in devs], float)
    vid = ids[keep_rows]
    age = np.array([fnum(df["age"].iloc[i]) for i in keep_rows])
    loc = np.array([fnum(df["location"].iloc[i]) for i in keep_rows])
    frac1 = np.array([split_frac(i, "b22-dev-v1") for i in vid])
    frac2 = np.array([split_frac(i, "b22-dev-v2") for i in vid])
    prof_cols = ["age", "isFemale", "education", "location", "nativeLanguage", "lifeSatisfaction", "deviceType"]
    prof = pd.Series(["|".join(str(df[c].iloc[i]).strip() for c in prof_cols) for i in keep_rows[primary]])
    cnts = prof.map(prof.value_counts())
    dup_ids = int((cnts >= 2).sum())
    frac1p = frac1[primary]
    trs = set(prof[frac1p < 0.6].tolist())
    dup_ho = int(sum(1 for s, f in zip(prof, frac1p) if f >= 0.6 and s in trs))
    sv_cat = np.concatenate(sv_all) if sv_all else np.array([np.nan])
    us, uc = np.unique(np.round(sv_cat, 6), return_counts=True)
    dn0 = np.array(dn0s, float)
    Yp = Y[primary]; designp = design[primary]; agep = age[primary]
    ends_raw = ((Yp == 0) | (Yp == 1)).mean()
    nmulti = int(sum(1 for i in range(N) if len(plays_l[i]) > 1))
    log(f"prep: {N} exploration ids, {n_play} plays, {nv} valid first plays in the primary set, {len(Y)} in the "
        f"inclusive set; every id passes all counter clauses: {counter_ok}")
    devcodes = np.array([ord(ch) for ch in "\x00".join(devnames)], float)
    return dict(prim=primary.astype(float), **{f"c_{k}": np.array(v) for k, v in frule.items()},
                vid=vid, Y=Y, X=Xa, tj=TJ, design=design, dev=dev, age=np.nan_to_num(age, nan=-1.0),
                age_missing=(~np.isfinite(age)).astype(float), loc=np.nan_to_num(loc, nan=-1.0),
                loc_missing=(~np.isfinite(loc)).astype(float), frac1=frac1, frac2=frac2, devcodes=devcodes,
                n_explore=np.array(N), r=np.array(r), smin=np.array(smin), smax=np.array(smax),
                n_distinct=np.array(ndist), n_plays=np.array(n_play), share30=np.array(n30 / max(n_play, 1)),
                share12=np.array(n12 / max(n_play, 1)), counter_ok=np.array(float(counter_ok)),
                n_nofirst=np.array(n_nofirst), n_multi=np.array(nmulti), n_nanamt=np.array(n_nanamt),
                dn_first_zero=np.array(float(np.mean(dn0 == 0)) if nv else 0.0),
                ntinc=np.array(ntinc / max(nv, 1)), r1tr=np.array(r1tr / max(nv, 1)),
                nontr=np.array(nontr / max(12 * nv, 1)), tj12=np.array(tj12 / max(nv, 1)),
                sv_eq=np.array(sv_eq / max(sv_n, 1)),
                sv_mode=np.array(float(us[np.argmax(uc)]) if np.isfinite(us[0]) else NA_UNIT),
                sv_mode_share=np.array(float(uc.max() / uc.sum())),
                ident=np.array(ident / max(11 * nv, 1)), ends_raw=np.array(float(ends_raw)),
                age_max=np.array(float(np.nanmax(agep)) if np.any(np.isfinite(agep)) else NA_UNIT),
                dv_min=np.array(float(designp.min())), dv_max=np.array(float(designp.max())),
                dup_ids=np.array(dup_ids), dup_ho=np.array(dup_ho),
                tj_alt=np.array(tjas), nf_noplays=np.array(nf_noplays), nf_tpmin=np.array(nf_tpmin, float),
                nf_dv=np.array(nf_dv, float), nf_dn=np.array(nf_dn, float), nf_ismin=np.array(nf_ismin, float))


def age_bands(age, missing):
    coded = np.nanmax(np.where(missing > 0, np.nan, age)) <= 10
    band = np.full(len(age), -1)
    if coded:
        # Age is stored as a category code 1-7 (column facts). No documented map from codes to years, so
        # groups are code-based (age_code1to2, age_code3, age_code4, age_code5, age_code6to7) and the plan's
        # year-band numbers are undefined until the codebook names a source.
        mp = {1: 0, 2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 7: 4}
        for i, a in enumerate(age):
            if missing[i] == 0 and int(a) in mp and a == int(a):
                band[i] = mp[int(a)]
    else:
        for i, a in enumerate(age):
            if missing[i] == 0:
                if 18 <= a < 30: band[i] = 0
                elif 30 <= a < 40: band[i] = 1
                elif 40 <= a < 50: band[i] = 2
                elif 50 <= a < 60: band[i] = 3
                elif a >= 60: band[i] = 4
    return band, bool(coded)


def draw_donors(fam_h, devc_h, nrep):
    rng = np.random.default_rng(SEED_SWAP)
    n = len(fam_h)
    out = np.zeros((nrep, n), dtype=int)
    nfb = 0
    cell = fam_h * 100 + (devc_h + 1)
    cells = np.unique(cell)
    for rep in range(nrep):
        for cv in cells:
            pos = np.where(cell == cv)[0]
            m = len(pos)
            if m >= 2:
                j = rng.integers(0, m - 1, size=m)
                out[rep, pos] = pos[(np.arange(m) + 1 + j) % m]
            else:
                fpos = np.where(fam_h == fam_h[pos[0]])[0]
                others = fpos[fpos != pos[0]]
                out[rep, pos[0]] = pos[0] if len(others) == 0 else others[rng.integers(0, len(others))]
                if rep == 0:
                    nfb += 1
    return out, nfb


# --------------------------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------------------------

def main():
    log("B22 stage 5 analysis (exploratory). Plan: analysis/plan.md revision 5.1")
    log(f"FACTORY_SANDBOX_S = {BUDGET}; units stop starting after {BUDGET - MARGIN:.0f}s")
    dry_check_names()
    check_columns()
    # Format check before any long fit: the full preparation on the first rows. Nothing from it is kept.
    pack(prep_compute(nrows=200))
    log("preparation format check on the first 200 rows passed")

    # ---------------- Step 0: synthetic dry run (before real data) ----------------
    L = choose_level()
    lp_ = lvl_params(L)
    B, nrep, gam, nS = lp_["B"], lp_["nrep"], lp_["gam"], lp_["nS"]
    log(f"compute_level = {L}: B {B}, repeats {nrep}, gamma grid {len(gam)}, sigma grid {nS}")
    for sc in SCEN_ORDER:
        run_sim(sc, L)
    SIM, SIMX = sim_numbers(L)

    # ---------------- Step 1: real data preparation ----------------
    Pall = unit("real.prep", prep_compute)
    designI = np.round(Pall["design"]).astype(int); devI = Pall["dev"].astype(int)
    if not set(np.unique(designI).tolist()) <= {1, 2, 3, 4, 5}:
        raise RuntimeError(f"DATA INTEGRITY: designVersion levels {sorted(set(designI.tolist()))} outside 1-5")
    primI = Pall["prim"] > 0
    # Everything below uses the primary set; the *I names hold the inclusive sensitivity set.
    P = dict(Pall)
    for k_ in ROWKEYS:
        P[k_] = Pall[k_][primI]
    Y = P["Y"]; X = P["X"]; tj = P["tj"].astype(int)
    design = np.round(P["design"]).astype(int); dev = P["dev"].astype(int)
    nv = len(Y)
    r = float(P["r"])
    fam = np.where(np.isin(design, [1, 2]), 12, 35)
    tr = np.where(P["frac1"] < 0.6)[0]
    ho = np.where(P["frac1"] >= 0.6)[0]
    n = len(ho)
    devnames = "".join(chr(int(c)) for c in P["devcodes"]).split("\x00")
    C, devc = build_C(design, dev, tr)
    ctx = make_ctx(Y, X, tj, C, r)
    log(f"units: {int(P['n_explore'])} exploration ids, {nv} valid, {len(tr)} training, {n} held-out")
    for f_ in (12, 35):
        log(f"  design{f_}: train {int((fam[tr] == f_).sum())}, held-out {int((fam[ho] == f_).sum())}")
    for c_ in np.unique(dev):
        log(f"  deviceType {devnames[c_]}: train {int((dev[tr] == c_).sum())}, held-out {int((dev[ho] == c_).sum())}")

    pre = f"L{L}.real"
    hy = unit(pre + ".fit.H", lambda: fit_H(ctx, tr, gam, nS, "full"))
    hyA = unit(pre + ".fit.Ha", lambda: fit_Ha(ctx, tr, gam, hy["S"]))
    ctx0 = make_ctx(Y, X, tj, np.zeros((nv, 0)), r)
    hyP0 = unit(pre + ".fit.P0", lambda: fit_H(ctx0, tr, gam, nS, "none"))
    gs = int(hy["gstar"])
    log(f"gamma_star {float(hy['gam'][gs])}, sigma_P {float(hy['sigma_P'])}, "
        f"S grid {float(hy['S'][0]):.5f}..{float(hy['S'][-1]):.5f}")

    # ---------------- Step 2: nulls first ----------------
    permsY = perm_draws(Y[ho], nrep)
    perms = [unit(pre + f".perm.{k}", lambda k=k: score_hfam(hy, ctx, ho, "perm", yfit=permsY[k], yorig=permsY[k]))
             for k in range(nrep)]
    donors, nfb = draw_donors(fam[ho], devc[ho], nrep)
    swaps = [unit(pre + f".swap.{k}", lambda k=k: score_hfam(hy, ctx, ho, "swap", donor=ho[donors[k]]))
             for k in range(nrep)]
    # H0sd and H0sd_w on the same permuted ratings (added after seeing results, descriptive)
    perm5 = [unit(pre + f".perm5.{k}", lambda k=k: score_h5perm(hy, ctx, ho, permsY[k])) for k in range(nrep)]

    # ---------------- Step 3: ladder scoring ----------------
    sH = unit(pre + ".score.H", lambda: score_hfam(hy, ctx, ho, "main"))
    sA = unit(pre + ".score.Ha", lambda: score_ha(hyA, ctx, ho))
    sG = unit(pre + ".score.G", lambda: score_gstar(hy, ctx, ho, "full"))
    sP0 = unit(pre + ".score.P0", lambda: score_hfam(hyP0, ctx0, ho, "prior"))

    # Cap and floor comparison (added after seeing results, descriptive; the primary scoring is untouched)
    hy500 = dict(hy, pi=hy["em_pi500"])
    sC500 = unit(pre + ".cap500.score.H", lambda: score_hfam(hy500, ctx, ho, "cap500"))
    sNF = unit(pre + ".nofloor.score.H", lambda: score_hfam(hy, ctx, ho, "nofloor", floor=False))
    gNF = unit(pre + ".nofloor.score.G", lambda: score_gstar(hy, ctx, ho, "full", floor=False))

    # ---------------- Step 5: robustness refits (units) ----------------
    tf4 = 12.0 * nv
    ctx4 = make_ctx(Y, X, tj, C, r, tf4)
    hy4 = unit(pre + ".rb4.fit", lambda: fit_H(ctx4, tr, gam, nS, "none"))
    s4 = unit(pre + ".rb4.score", lambda: score_hfam(hy4, ctx4, ho, "rb"))
    p4 = [unit(pre + f".rb4.perm.{k}", lambda k=k: score_hfam(hy4, ctx4, ho, "perm",
                                                              yfit=logit_sq(permsY[k], tf4), yorig=permsY[k]))
          for k in range(nrep)]

    keep = Y.var(1) > 0
    tr6 = tr[keep[tr]]; ho6 = ho[keep[ho]]
    C6, _ = build_C(design, dev, tr6)
    ctx6 = make_ctx(Y, X, tj, C6, r)
    hy6 = unit(pre + ".rb6.fit", lambda: fit_H(ctx6, tr6, gam, nS, "none"))
    s6 = unit(pre + ".rb6.score", lambda: score_hfam(hy6, ctx6, ho6, "rb"))
    py6 = perm_draws(Y[ho6], nrep)
    p6 = [unit(pre + f".rb6.perm.{k}", lambda k=k: score_hfam(hy6, ctx6, ho6, "perm", yfit=py6[k], yorig=py6[k]))
          for k in range(nrep)]

    m12 = fam[ho] == 12
    tr7 = tr[fam[tr] == 35]; ho7 = ho[~m12]; ho12 = ho[m12]
    C7, _ = build_C(design, dev, tr7)
    ctx7 = make_ctx(Y, X, tj, C7, r)
    hy7 = unit(pre + ".rb7.fit", lambda: fit_H(ctx7, tr7, gam, nS, "none"))
    s7 = unit(pre + ".rb7.score", lambda: score_hfam(hy7, ctx7, ho7, "rb"))
    py7 = perm_draws(Y[ho7], nrep)
    p7 = [unit(pre + f".rb7.perm.{k}", lambda k=k: score_hfam(hy7, ctx7, ho7, "perm", yfit=py7[k], yorig=py7[k]))
          for k in range(nrep)]
    stb = unit(pre + ".tb.score", lambda: score_hfam(hy7, ctx7, ho12, "rb"))

    tr8 = np.where(P["frac2"] < 0.6)[0]; ho8 = np.where(P["frac2"] >= 0.6)[0]
    C8, _ = build_C(design, dev, tr8)
    ctx8 = make_ctx(Y, X, tj, C8, r)
    hy8 = unit(pre + ".rb8.fit", lambda: fit_H(ctx8, tr8, gam, nS, "none"))
    s8 = unit(pre + ".rb8.score", lambda: score_hfam(hy8, ctx8, ho8, "rb"))
    py8 = perm_draws(Y[ho8], nrep)
    p8 = [unit(pre + f".rb8.perm.{k}", lambda k=k: score_hfam(hy8, ctx8, ho8, "perm", yfit=py8[k], yorig=py8[k]))
          for k in range(nrep)]

    tr12 = tr[fam[tr] == 12]
    C9, _ = build_C(design, dev, tr12)
    ctx9 = make_ctx(Y, X, tj, C9, r)
    hy9 = unit(pre + ".rb9.fit12", lambda: fit_H(ctx9, tr12, gam, nS, "none"))
    s9a = unit(pre + ".rb9.score12", lambda: score_hfam(hy9, ctx9, ho12, "rb"))
    p9 = []
    for k in range(nrep):
        pa = unit(pre + f".rb9.perm.{k}.d12", lambda k=k: score_hfam(hy9, ctx9, ho12, "perm",
                                                                     yfit=permsY[k][m12], yorig=permsY[k][m12]))
        pb = unit(pre + f".rb9.perm.{k}.d35", lambda k=k: score_hfam(hy7, ctx7, ho7, "perm",
                                                                     yfit=permsY[k][~m12], yorig=permsY[k][~m12]))
        p9.append((pa, pb))
    tb_rev = len(tr12) >= 2000
    if tb_rev:
        stbr = unit(pre + ".tbrev.score", lambda: score_hfam(hy9, ctx9, ho7, "rb"))

    # Rating-1 sensitivity (descriptive, carried condition): rating 1 read as after the trial on its row.
    tjS = P["tj_alt"].astype(int)
    ctxS = make_ctx(Y, X, tjS, C, r)
    hyS = unit(pre + ".sens_r1after.fit", lambda: fit_H(ctxS, tr, gam, nS, "none"))
    sS = unit(pre + ".sens_r1after.score", lambda: score_hfam(hyS, ctxS, ho, "rb"))

    # Inclusive first-play set (named sensitivity): primary ids plus ids with no timesPlayed == 1, refitted.
    YI = Pall["Y"]
    trI = np.where(Pall["frac1"] < 0.6)[0]; hoI = np.where(Pall["frac1"] >= 0.6)[0]
    CI, _ = build_C(designI, devI, trI)
    ctxI = make_ctx(YI, Pall["X"], Pall["tj"].astype(int), CI, r)
    hyI = unit(pre + ".incl.fit", lambda: fit_H(ctxI, trI, gam, nS, "sim"))
    sI = unit(pre + ".incl.scoreH", lambda: score_hfam(hyI, ctxI, hoI, "rb"))
    gI = unit(pre + ".incl.scoreG", lambda: score_gstar(hyI, ctxI, hoI, "sim"))
    pyI = perm_draws(YI[hoI], nrep)
    pI = [unit(pre + f".incl.perm.{k}", lambda k=k: score_hfam(hyI, ctxI, hoI, "perm", yfit=pyI[k], yorig=pyI[k]))
          for k in range(nrep)]

    # ---------------- Step 4: estimates, tests, groups ----------------
    log("all units finished; computing estimates")
    bt = Boot(n, B, SEED_BOOT)
    LS = {}
    for d in (sH, sA, sG):
        for k_, v in d.items():
            if k_.startswith("ls_"):
                LS[k_[3:]] = v
    LS["P0"] = sP0["ls_P"]
    PRIOR = {"H": "P", "H0": "H0p", "H0s": "H0sp", "H0m": "H0sp", "H0sd": "H0sdp", "H0sdw": "H0sdwp",
             "H0sda": "H0sdap", "Hg": "Hgp", "Hfix": "Hfixp", "N": "Np", "Ha": "Hap", "Hw": "Hwp",
             "Hwg": "Hwgp", "Hwgm": "Hwgmp"}
    U = {m: LS[m] - LS[PRIOR[m]] for m in PRIOR}
    Yho = Y[ho]

    # counts and hyperparameters
    put("n_ids_explore", P["n_explore"]); put("n_ids_valid", nv); put("n_ids_excluded", float(P["n_explore"]) - nv)
    put("n_ids_train", len(tr)); put("n_ids_heldout", n); put("n_ratings_scored", 11 * n)
    put("n_ids_rankdef", hy["n_rankdef"])
    endheavy = ((Yho == 0) | (Yho == 1)).sum(1) > 6
    put("n_ids_endheavy", int(endheavy.sum()))
    put("gamma_star", hy["gam"][gs]); put("sigma_P", hy["sigma_P"]); put("compute_level", L)
    put("chk_step0a_projected_total_s", STEP0["projected_total_s"])
    put("chk_pi_H_nonzero", int((hy["pi"] > 1e-12).sum()))
    put("chk_em_cap", EM_MAXIT)
    for M_, src, key in (("H", hy, "em"), ("H0s", hy, "em0"), ("H0sd", hy, "em1"), ("H0sda", hy, "em2"),
                         ("Hg", hy, "em3"), ("Ha", hyA, "em")):
        put(f"chk_em_iter_{M_}", src[key + "_iter"]); put(f"chk_em_dlast_{M_}", src[key + "_dlast"])
        put(f"chk_em_conv_{M_}", src[key + "_conv"])
        log(f"EM {M_}: iterations {int(src[key + '_iter'])} of cap {EM_MAXIT}, last change "
            f"{float(src[key + '_dlast']):.3g}, converged {int(src[key + '_conv'])}")
    # pi cell counts per EM fit at both caps; lt1e300 includes the exact zeros (added after seeing results)
    put("chk_em_snapshot_iter", EM_SNAP)
    for M_, src, key, pik in (("H", hy, "em", "pi"), ("H0s", hy, "em0", "pi0"), ("H0sd", hy, "em1", "pi1"),
                              ("H0sda", hy, "em2", "pi2"), ("Hg", hy, "em3", "pi3"), ("Ha", hyA, "em", "pi")):
        for cap_, pi_ in (("cap5000", src[pik]), ("cap500", src[key + "_pi500"])):
            put(f"chk_pi_zero_{cap_}_{M_}", int((pi_ == 0).sum()))
            put(f"chk_pi_lt1e300_{cap_}_{M_}", int((pi_ < 1e-300).sum()))
            log(f"pi cells {M_} {cap_}: {int((pi_ == 0).sum())} exactly 0, {int((pi_ < 1e-300).sum())} below 1e-300, "
                f"of {pi_.size}")
        put(f"chk_em_dlast_at500_{M_}", src[key + "_dlast500"])

    # H1, falsification
    kHP = kcurve(LS["H"] - LS["P"], bt)
    put("h1_gain_HP_mean", kHP["mean"]); put("h1_gain_HP_ci_low", kHP["ci"][0]); put("h1_gain_HP_ci_high", kHP["ci"][1])
    put_curve("gain_HP", kHP, ["k0", "k1", "k5", "k11", "band"])
    kk = np.arange(1, J) - 6.0
    slopes = ((LS["H"] - LS["P"])[:, 1:J] * kk).sum(1) / (kk ** 2).sum()
    m_, lo_, hi_ = mean_ci(slopes, bt)
    put("h1b_slope_HP", m_); put("h1b_slope_ci_low", lo_); put("h1b_slope_ci_high", hi_)
    fs = min(kHP["ci"][0], kHP["low"].min())
    a_ = kHP["ci"][0] <= 0; b_ = kHP["low"].min() <= 0
    put("falsification_stat", fs)
    put("falsification_trigger", (1 if a_ else 0) + (2 if b_ else 0))
    ks = np.where(kHP["low"] <= 0)[0]
    if len(ks):
        put("falsification_k_first", float(ks[0] + 1))
    else:
        put_undef("falsification_k_first", "no k in 1 to 11 has an H-P band lower bound at or below 0; "
                                           "plan defines the value as NaN")
    put("falsification_n_k", len(ks))
    q = np.quantile(kHP["avg"], [0.1, 0.5, 0.9])
    put("gain_HP_perid_q10", q[0]); put("gain_HP_perid_q50", q[1]); put("gain_HP_perid_q90", q[2])

    # identity checks
    put("upd_k0_maxabs", max(abs(float(U[m][:, 0].mean())) for m in U))
    put("hw_prior_maxabs", np.abs(LS["Hwp"] - LS["P"]).max())
    put("hwg_prior_maxabs", np.abs(LS["Hwgp"] - LS["P"]).max())
    put("hwgm_prior_maxabs", np.abs(LS["Hwgmp"] - LS["P"]).max())
    put("h0sdw_prior_maxabs", np.abs(LS["H0sdwp"] - LS["H0sdp"]).max())

    kU = {}
    for M in ["H0", "H0s", "H0sd", "H0sda", "Hg", "N", "Ha", "Hfix", "Hw", "Hwg", "H0sdw"]:
        kU[M] = kcurve(U[M], bt)
        put_curve("upd_" + M, kU[M], ["mean", "ci", "k1", "k5", "k11", "band"])
    for M in ["H0", "H0s", "H0sd", "H0sda", "Hg", "N"]:
        put(f"gain_{M}P_k0", (LS[M] - LS["P"])[:, 0].mean())

    # H2
    HHwg = LS["H"] - LS["Hwg"]
    kW = kcurve(HHwg, bt)
    put_curve("h2_HHwg", kW, ["k0", "mean", "ci", "k1", "k5", "k11", "band", "k6band", "hw"])
    pdiff = [p["ls_H"] - p["ls_Hwg"] for p in perms]
    repm = [float(d[:, 1:J].mean()) for d in pdiff]
    put("h2_HHwgperm_mean", np.mean(repm))
    put("h2_HHwgperm_k6to11_mean", np.mean([float(d[:, 6:J].mean()) for d in pdiff]))
    put("h2_HHwgperm_sd_repeats", np.std(repm, ddof=1))
    E = HHwg - np.mean(pdiff, axis=0)
    kE = kcurve(E, bt)
    put("h2_E_k6to11_mean", E[:, 6:J].mean()); put("h2_E_band_min_low_k6to11", kE["low"][5:].min())
    code2_raw = base_code(kW["low"], kW["high"], kE["low"])
    code2 = h2_final(code2_raw, kW["hw"], SIM)
    put("h2_decision_code", code2)
    put("h2_decision_code_raw", code2_raw)
    # plan.md:180 states the expected sign of HHwg_perm (at or below 0); reported plainly, no rule changes
    pmean = float(np.mean(repm))
    put("posthoc_h2_perm_expectation_met", int(pmean <= 0))
    put("posthoc_h2_perm_share_k6to11", np.mean(pdiff, axis=0)[:, 6:J].mean() / HHwg[:, 6:J].mean())
    log(f"plan.md:180 expected HHwg_perm at or below 0; observed mean {pmean}; expectation met: {pmean <= 0}")
    put_curve("h2_HHw", kcurve(LS["H"] - LS["Hw"], bt), STD)
    put_curve("gamma_HwHwg", kcurve(LS["Hw"] - LS["Hwg"], bt), STD)
    put("pi_gs_mi", mi_of(hy))
    kWm = kcurve(LS["H"] - LS["Hwgm"], bt)
    put_curve("h2_HHwgm", kWm, STD)
    put("desc_h2_HHwgm_minus_HHwg_mean", kWm["mean"] - kW["mean"])
    put_curve("h2_Dm", kcurve(U["H"] - U["H0sd"], bt), STD)
    put_curve("h2_D", kcurve(LS["H"] - LS["H0sd"], bt), ["k0", "mean", "ci", "k1", "k5", "k11", "k6band"])
    lab = {}
    for pre_, d in (("gain_HH0sda", LS["H"] - LS["H0sda"]), ("m_HH0sda", U["H"] - U["H0sda"])):
        kc = kcurve(d, bt)
        m6, l6, h6 = mean_ci(d[:, 6:J].mean(1), bt)
        put(f"{pre_}_mean", kc["mean"]); put(f"{pre_}_k1", kc["k"][1]); put(f"{pre_}_k5", kc["k"][5])
        put(f"{pre_}_k11", kc["k"][11]); put(f"{pre_}_k6to11_mean", m6); put(f"{pre_}_k6to11_ci_low", l6)
        put(f"{pre_}_k6to11_ci_high", h6); put(f"{pre_}_band_min_low_k6to11", kc["low"][5:].min())
        lab[pre_] = (kc["low"][5:].min() > DELTA) or (l6 > DELTA)
    put("h2_label_code", int(code2 == 1 and lab["gain_HH0sda"] and lab["m_HH0sda"]))
    put("gain_H0sdaH0sd_mean", (LS["H0sda"] - LS["H0sd"])[:, 1:J].mean())
    kc = kcurve(U["H0sda"] - U["H0sd"], bt)
    put("m_H0sdaH0sd_mean", kc["mean"]); put("m_H0sdaH0sd_band_min_low", kc["low"].min())
    put("m_H0sdaH0sd_band_max_high", kc["high"].max())

    # Cap and floor numbers (added after seeing results, descriptive; no rule reads them)
    def put_capfloor(tag, dW_, dWm_, upd_k11):
        kw_ = kcurve(dW_, bt)
        km_ = kcurve(dWm_, bt)
        for nm_, kc_ in (("h2_HHwg", kw_), ("h2_HHwgm", km_)):
            put(f"{tag}_{nm_}_mean", kc_["mean"])
            put(f"{tag}_{nm_}_ci_low", kc_["ci"][0]); put(f"{tag}_{nm_}_ci_high", kc_["ci"][1])
            put(f"{tag}_{nm_}_k5", kc_["k"][5]); put(f"{tag}_{nm_}_k11", kc_["k"][11])
            put(f"{tag}_{nm_}_band_max_high", kc_["high"].max())
        put(f"{tag}_upd_Hwg_k11", upd_k11)
        put(f"{tag}_HHwgm_minus_HHwg_mean", km_["mean"] - kw_["mean"])

    # cap500: H, H_wg and H_wgm all use the iteration-500 pi, with the same floor as the primary scoring
    put("cap500_pi_gs_mi", mi_of(hy500))
    put_capfloor("cap500", sC500["ls_H"] - sC500["ls_Hwg"], sC500["ls_H"] - sC500["ls_Hwgm"],
                 (sC500["ls_Hwg"] - sC500["ls_Hwgp"])[:, 11].mean())
    # nofloor: as briefed, primary H against H_wg and H_wgm rescored with true log pi, at cap 5,000
    put_capfloor("nofloor", LS["H"] - sNF["ls_Hwg"], LS["H"] - sNF["ls_Hwgm"],
                 (sNF["ls_Hwg"] - LS["Hwgp"])[:, 11].mean())
    # nofloorH: H rescored the same way, so both sides of the contrast use true log pi
    put("nofloorH_h2_HHwg_mean", (sNF["ls_H"] - sNF["ls_Hwg"])[:, 1:J].mean(1).mean())
    put("nofloorH_h2_HHwgm_mean", (sNF["ls_H"] - sNF["ls_Hwgm"])[:, 1:J].mean(1).mean())
    k5nf = kcurve(gNF["ls_H0sd"] - gNF["ls_H0sdw"], bt)
    put("nofloor_h5_H0sdH0sdw_mean", k5nf["mean"]); put("nofloor_h5_H0sdH0sdw_k11", k5nf["k"][11])
    put("nofloor_h5_H0sdH0sdw_band_max_high", k5nf["high"].max())
    put("nofloor_h4_gain_H0sH0m_mean", (gNF["ls_H0s"] - gNF["ls_H0m"])[:, 1:J].mean(1).mean())
    for m_ in NF_MODELS:
        src_ = sNF if m_ in ("H", "Hwg", "Hwgm") else gNF
        dabs = np.abs(src_["ls_" + m_] - LS[m_])
        put(f"nofloor_maxabs_{m_}", dabs.max())
        put(f"nofloor_nchanged_{m_}", int((dabs > 1e-9).sum()))

    for k_, v in SIM.items():
        put(k_, v)
    for k_, v in SIMX.items():
        put(k_, v)

    # H3, H4
    p_h1 = effect_test(kHP["avg"], "h1")
    p_h1b = effect_test(slopes, "h1b")
    p_h3 = effect_test(kU["H0"]["avg"], "h3")
    m_, lo_, hi_ = mean_ci((LS["H0"] - LS["P"])[:, 1:J].mean(1), bt)
    put("gain_H0P_mean", m_); put("gain_H0P_ci_low", lo_); put("gain_H0P_ci_high", hi_)
    k4 = kcurve(LS["H0s"] - LS["H0m"], bt)
    put_curve("h4_gain_H0sH0m", k4, ["mean", "ci", "bandlow"])
    p_h4 = effect_test(k4["avg"], "h4")
    m_, lo_, hi_ = mean_ci((LS["H0s"] - LS["H0"])[:, 1:J].mean(1), bt)
    put("gain_H0sH0_mean", m_); put("gain_H0sH0_ci_low", lo_); put("gain_H0sH0_ci_high", hi_)

    # H5
    k5 = kcurve(LS["H0sd"] - LS["H0sdw"], bt)
    put_curve("h5_H0sdH0sdw", k5, ["k0", "mean", "ci", "k1", "k5", "k11", "band", "hw"])
    code5_raw = base_code(k5["low"], k5["high"], None)
    put("h5_decision_code", h5_final(code5_raw, k5["hw"], SIM))
    put("h5_decision_code_raw", code5_raw)
    # paper review: the quantity the code 1 rule tests (band lower bound over k 6 to 11), same k5 band
    put("h5_H0sdH0sdw_band_min_low_k6to11", k5["low"][5:].min())
    put("h5_H0sdH0sdw_band_max_high_k6to11", k5["high"][5:].max())
    put("rev_h5_band_min_low_k6to11_minus_delta", k5["low"][5:].min() - DELTA)
    # H5 on the permuted ratings (added after seeing results, descriptive; the H5 rule has no E condition)
    d5 = LS["H0sd"] - LS["H0sdw"]
    pd5 = [p["ls_H0sd"] - p["ls_H0sdw"] for p in perm5]
    rep5 = [float(d[:, 1:J].mean()) for d in pd5]
    pm5 = np.mean(pd5, axis=0)
    kE5 = kcurve(d5 - pm5, bt)
    put("posthoc_h5_perm_mean", np.mean(rep5)); put("posthoc_h5_perm_k5", pm5[:, 5].mean())
    put("posthoc_h5_perm_k11", pm5[:, 11].mean()); put("posthoc_h5_perm_k6to11_mean", pm5[:, 6:J].mean())
    put("posthoc_h5_perm_sd_repeats", np.std(rep5, ddof=1))
    put("posthoc_h5_E_k6to11_mean", (d5 - pm5)[:, 6:J].mean())
    put("posthoc_h5_E_band_min_low_k6to11", kE5["low"][5:].min())
    put("posthoc_h5_E_band_max_high_k6to11", kE5["high"][5:].max())
    put("posthoc_h5_perm_share_k6to11", pm5[:, 6:J].mean() / d5[:, 6:J].mean())
    put("posthoc_real_lag1r", lag1_of(hy, ctx, tr))
    m_, lo_, hi_ = mean_ci((U["H0sd"] - U["H0s"])[:, 1:J].mean(1), bt)
    put("h5_upddiff_mean", m_); put("h5_upddiff_ci_low", lo_); put("h5_upddiff_ci_high", hi_)
    put("gain_H0sdH0s_mean", (LS["H0sd"] - LS["H0s"])[:, 1:J].mean())
    put("gain_HgH0sd_mean", (LS["Hg"] - LS["H0sd"])[:, 1:J].mean())
    put("gain_HHg_mean", (LS["H"] - LS["Hg"])[:, 1:J].mean())
    put("m_HgH0sd_mean", (U["Hg"] - U["H0sd"])[:, 1:J].mean())
    put("m_HHg_mean", (U["H"] - U["Hg"])[:, 1:J].mean())

    # H7
    x7 = (LS["Hfix"] - LS["N"])[:, 1:4].mean(1)
    m_, lo_, hi_ = mean_ci(x7, bt)
    put("h7_gain_HfixN_k1to3_mean", m_); put("h7_gain_HfixN_ci_low", lo_); put("h7_gain_HfixN_ci_high", hi_)
    p_h7 = effect_test(x7, "h7")
    m_, lo_, hi_ = mean_ci((LS["H"] - LS["N"])[:, 1:4].mean(1), bt)
    put("h7_gain_HN_k1to3_mean", m_); put("h7_gain_HN_ci_low", lo_); put("h7_gain_HN_ci_high", hi_)
    put("gain_HHfix_k1to3_mean", (LS["H"] - LS["Hfix"])[:, 1:4].mean())
    put("h7_gain_HfixNmap_k1to3_mean", (LS["Hfix"] - LS["Nmap"])[:, 1:4].mean())
    put("h7_gain_HNmap_k1to3_mean", (LS["H"] - LS["Nmap"])[:, 1:4].mean())
    put("gain_NP_mean", (LS["N"] - LS["P"])[:, 1:J].mean())
    put("rb1_sd1_h7_HfixN_mean", (LS["Hfix"] - LS["N1"])[:, 1:4].mean())
    put("rb1_sd10_h7_HfixN_mean", (LS["Hfix"] - LS["N100"])[:, 1:4].mean())
    put("rb1_sd1_h7_HfixNmap_mean", (LS["Hfix"] - LS["Nmap1"])[:, 1:4].mean())
    put("rb1_sd10_h7_HfixNmap_mean", (LS["Hfix"] - LS["Nmap100"])[:, 1:4].mean())

    # Family A correction
    padj = multipletests([p_h1, p_h1b, p_h3, p_h4, p_h7], alpha=0.05, method="fdr_bh")[1]
    put("h1_p_adj", padj[0]); put("h1b_p_adj", padj[1]); put("h3_p_adj", padj[2]); put("h4_p_adj", padj[3])
    put("h7_p_adj", padj[4])
    # paper review: h1 p values below double precision, reported on the log10 scale with the t statistic
    # and df (descriptive). BH gives p_adj <= 5 x p_raw for the smallest p, hence the upper bound.
    tt1 = stats.ttest_1samp(kHP["avg"], 0.0)
    df1 = len(kHP["avg"]) - 1
    lp1 = (np.log(2.0) + float(stats.t.logsf(abs(float(tt1.statistic)), df1))) / np.log(10.0)
    put("rev_h1_ttest_df", df1); put("rev_h1_ttest_t", float(tt1.statistic))
    put("rev_h1_p_raw_log10", lp1)
    put("rev_h1_p_raw_log10_normal", (np.log(2.0) + float(stats.norm.logsf(abs(float(tt1.statistic))))) / np.log(10.0))
    put("rev_h1_p_adj_log10_upper", lp1 + np.log10(5.0))

    # H6 calibration
    cal = {}
    for M, flo, ls_ in (("H", sH["flo_H"], LS["H"]), ("P", sH["flo_P"], LS["P"]), ("N", sG["flo_N"], LS["N"])):
        cal[M] = calib(pit_of(flo, ls_), bt)
        c_ = cal[M]
        put(f"cov90_{M}", c_["cov90"]); put(f"cov90_{M}_ci_low", c_["cov90_ci"][0]); put(f"cov90_{M}_ci_high", c_["cov90_ci"][1])
        put(f"cov50_{M}", c_["cov50"]); put(f"cov50_{M}_ci_low", c_["cov50_ci"][0]); put(f"cov50_{M}_ci_high", c_["cov50_ci"][1])
        put(f"pit_maxdev_{M}", c_["maxdev"]); put(f"pit_maxdev_{M}_ci_high", c_["maxdev_ci_high"])
    cH = cal["H"]
    put("h6_decision_code", int(cH["cov90_ci"][0] >= 0.88 and cH["cov90_ci"][1] <= 0.92 and cH["cov50_ci"][0] >= 0.47
                                and cH["cov50_ci"][1] <= 0.53 and cH["maxdev_ci_high"] <= 0.01))
    put("cov90_H0sd", calib(pit_of(sG["flo_H0sd"], LS["H0sd"]))["cov90"])
    put("cov90_Nmap", calib(pit_of(sG["flo_Nmap"], LS["Nmap"]))["cov90"])
    put("rb1_sd1_cov90_N", calib(pit_of(sG["flo_N1"], LS["N1"]))["cov90"])
    put("rb1_sd10_cov90_N", calib(pit_of(sG["flo_N100"], LS["N100"]))["cov90"])
    ends = (Yho == 0) | (Yho == 1)
    put("end_mass_obs", ends[:, 1:J].mean())
    put("end_mass_pred_H", sH["end_H"][:, 1:J].mean())
    inner = ~ends[:, 1:J]
    has = inner.sum(1) > 0
    nin = inner.sum(1)[has]
    # plan.md:127: per-id averages over the targets inside (0, 1), ids without such targets left out
    put("cov90_H_noends", ((cH["c90"] & inner).sum(1)[has] / nin).mean())
    put("cov50_H_noends", ((cH["c50"] & inner).sum(1)[has] / nin).mean())
    bin_shares = np.stack([((cH["bins"] == b_) & inner).sum(1)[has] / nin for b_ in range(10)], 1)
    put("pit_maxdev_H_noends", np.abs(bin_shares.mean(0) - 0.1).max())
    # the earlier pooled reading (every target weighs the same), kept for comparison
    put("pooled_cov90_H_noends", cH["c90"][inner].mean())
    put("pooled_cov50_H_noends", cH["c50"][inner].mean())
    bins_in = cH["bins"][inner]
    put("pooled_pit_maxdev_H_noends", np.abs(np.bincount(bins_in, minlength=10) / bins_in.size - 0.1).max())
    pc = cH["c90"].mean(1)
    put("cov90_H_perid_sd", pc.std(ddof=1)); put("cov90_H_perid_sd_binom_ratio", pc.std(ddof=1) / 0.0905)

    def noend_mean(d):
        s_ = (d[:, 1:J] * inner).sum(1)
        return float((s_[has] / inner.sum(1)[has]).mean())
    put("gain_HP_noends_mean", noend_mean(LS["H"] - LS["P"]))
    put("gain_H0P_noends_mean", noend_mean(LS["H0"] - LS["P"]))
    put("upd_H0_noends_mean", noend_mean(U["H0"]))
    put("posthoc_HHwg_noends_mean", noend_mean(HHwg))
    put("gain_HP_endheavy_share", kHP["avg"][endheavy].sum() / kHP["avg"].sum())

    # R1
    dR = LS["H0"] - LS["R1"]
    dR[:, 0] = 0.0
    put_curve("gain_H0R1", kcurve(dR, bt), ["mean", "ci", "k1", "k5", "k11", "bandlow"])
    m_, lo_, hi_ = mean_ci((LS["H"] - LS["R1"])[:, 1:J].mean(1), bt)
    put("gain_HR1_mean", m_); put("gain_HR1_ci_low", lo_); put("gain_HR1_ci_high", hi_)
    # paper review: H over R1 per k and its max-t band (same shared index matrix; R1 undefined at k = 0,
    # so column 0 is set to 0 as for H0 over R1; the band uses k = 1 to 11 only)
    dHR = LS["H"] - LS["R1"]
    dHR[:, 0] = 0.0
    kHR = kcurve(dHR, bt)
    put("rev_gain_HR1_k1", kHR["k"][1]); put("rev_gain_HR1_k5", kHR["k"][5]); put("rev_gain_HR1_k11", kHR["k"][11])
    put("rev_gain_HR1_band_min_low", kHR["low"].min()); put("rev_gain_HR1_band_max_high", kHR["high"].max())
    put("rev_gain_HR1_band_halfwidth_max", kHR["hw"])
    put("rev_gain_HR1_band_min_low_k6to11", kHR["low"][5:].min())
    put("rev_gain_HR1_n_k_band_low_le0", int((kHR["low"] <= 0).sum()))
    m_, lo_, hi_ = mean_ci(dHR[:, 6:J].mean(1), bt)
    put("rev_gain_HR1_k6to11_mean", m_); put("rev_gain_HR1_k6to11_ci_low", lo_); put("rev_gain_HR1_k6to11_ci_high", hi_)

    # donor swap
    sw = [(s["ls_H"] - LS["P"])[:, 1:J].mean(1) for s in swaps]
    put("null_gain_HP_mean", np.mean([x.mean() for x in sw]))
    m_, lo_, hi_ = mean_ci(sw[0], bt)
    put("null_gain_HP_ci_low", lo_); put("null_gain_HP_ci_high", hi_)
    put("null_swap_sd", np.std([x.mean() for x in sw], ddof=1))
    put("n_swap_fallback_donors", nfb)

    # position and cohort
    put("gain_PP0_mean", (LS["P"] - LS["P0"])[:, 1:J].mean())
    pk = LS["P"].mean(0)
    put("p_logscore_k1", pk[1]); put("p_logscore_k11", pk[11])
    put("p_logscore_slope", np.polyfit(np.arange(1, J), pk[1:J], 1)[0])
    # paper review: P per-position log score with id-bootstrap CIs, and the one-tenth criterion of the C2
    # claim (P slope against the H-P gain slope h1b_slope_HP), descriptive. Every held-out id has all 11
    # targets, so the mean of the per-id OLS slopes equals the slope of the per-k means.
    pslopes = (LS["P"][:, 1:J] * kk).sum(1) / (kk ** 2).sum()
    m_, lo_, hi_ = mean_ci(pslopes, bt)
    put("rev_p_logscore_slope_perid_mean", m_); put("rev_p_logscore_slope_ci_low", lo_)
    put("rev_p_logscore_slope_ci_high", hi_)
    _, lo_, hi_ = mean_ci(LS["P"][:, 1], bt)
    put("rev_p_logscore_k1_ci_low", lo_); put("rev_p_logscore_k1_ci_high", hi_)
    _, lo_, hi_ = mean_ci(LS["P"][:, 11], bt)
    put("rev_p_logscore_k11_ci_low", lo_); put("rev_p_logscore_k11_ci_high", hi_)
    ratio = float(pslopes.mean() / slopes.mean())
    bratio = bt.mean(pslopes) / bt.mean(slopes)
    rq = np.quantile(bratio, [0.025, 0.975])
    put("rev_p_gain_slope_ratio", ratio)
    put("rev_p_gain_slope_ratio_ci_low", rq[0]); put("rev_p_gain_slope_ratio_ci_high", rq[1])
    put("rev_p_slope_tenth_rule_point", int(abs(ratio) < 0.1))
    put("rev_p_slope_tenth_rule_ci", int(rq[0] > -0.1 and rq[1] < 0.1))

    # robustness 10, 11
    m_, lo_, hi_ = mean_ci((U["H0s"] - U["H0"])[:, 1:J].mean(1), bt)
    put("rb10_h4_upddiff_mean", m_); put("rb10_h4_upddiff_ci_low", lo_); put("rb10_h4_upddiff_ci_high", hi_)
    put_curve("m_HaH0sda", kcurve(U["Ha"] - U["H0sda"], bt), ["mean", "k1", "k5", "k11", "band"])

    # ---------------- Group mandate ----------------
    avgHP = kHP["avg"]; avgW = kW["avg"]
    slot_pos = {"design12": np.where(fam[ho] == 12)[0], "design35": np.where(fam[ho] == 35)[0]}
    merged = set()
    smap = {}
    lv, cnt = np.unique(dev[tr], return_counts=True)
    rank = [l for l, _ in sorted(zip(lv.tolist(), cnt.tolist()), key=lambda t: (-t[1], devnames[t[0]]))][:3]
    devslot = np.full(n, 3)
    for j_, l in enumerate(rank):
        devslot[dev[ho] == l] = j_
        smap[f"dev{j_ + 1}"] = devnames[l]
    for j_ in range(len(rank)):
        if (devslot == j_).sum() < 200:
            merged.add(f"dev{j_ + 1}"); devslot[devslot == j_] = 3
    for j_ in range(3):
        slot_pos[f"dev{j_ + 1}"] = np.where(devslot == j_)[0] if f"dev{j_ + 1}" not in merged and j_ < len(rank) else None
    slot_pos["devother"] = np.where(devslot == 3)[0]
    band, coded = age_bands(P["age"], P["age_missing"])
    bh = band[ho]
    AGE_USED = AGE_CODE if coded else AGE_PLAN
    AGE_OTHER = AGE_PLAN if coded else AGE_CODE
    for j_, nm in enumerate(AGE_USED):
        slot_pos[nm] = np.where(bh == j_)[0]
    put("chk_age_coded", int(coded))
    put("chk_n_heldout_age_ungrouped", int((bh < 0).sum()))
    locv = P["loc"]; locm = P["loc_missing"] > 0
    lv, cnt = np.unique(locv[tr][~locm[tr]], return_counts=True)
    lrank = [l for l, _ in sorted(zip(lv.tolist(), cnt.tolist()), key=lambda t: (-t[1], t[0]))][:3]
    locslot = np.full(n, 3)
    for j_, l in enumerate(lrank):
        locslot[(locv[ho] == l) & ~locm[ho]] = j_
        smap[f"loc{j_ + 1}"] = l
    for j_ in range(len(lrank)):
        if (locslot == j_).sum() < 200:
            merged.add(f"loc{j_ + 1}"); locslot[locslot == j_] = 3
    for j_ in range(3):
        slot_pos[f"loc{j_ + 1}"] = np.where(locslot == j_)[0] if f"loc{j_ + 1}" not in merged and j_ < len(lrank) else None
    slot_pos["locother"] = np.where(locslot == 3)[0]
    rngG = np.random.default_rng(SEED_GROUP)
    gstat = {}
    age_reason = ("age is stored as a code 1 to 7 with no documented map to years; the plan's year bands "
                  "are not defined on this coding; the same partition is reported as age_code1to2, "
                  "age_code3, age_code4, age_code5, age_code6to7") if coded else \
                 "age is stored in years, so the plan's year bands are used and code groups are not defined"
    for s_ in AGE_OTHER:
        put_undef(f"n_heldout_{s_}", age_reason)
        for c_ in ("gain_HP", "HHwg"):
            for f_ in ("mean", "ci_low", "ci_high"):
                put_undef(f"{c_}_{s_}_{f_}", age_reason)
    GROUP_ORDER = SLOTS[:6] + AGE_USED + SLOTS[11:]
    for s_ in GROUP_ORDER:
        pos = slot_pos[s_]
        ng = 0 if pos is None else len(pos)
        put(f"n_heldout_{s_}", ng)
        log(f"group {s_}: held-out n = {ng}{' (merged into other)' if s_ in merged else ''}")
        if ng == 0:
            why = ("ranked slot with fewer than 200 held-out ids, merged into its 'other' slot "
                   "(plan section 10: numbers are NaN)") if s_ in merged else \
                  "no held-out ids in this slot (slot not filled on this mount); plan defines the value as NaN"
            for c_ in ("gain_HP", "HHwg"):
                for f_ in ("mean", "ci_low", "ci_high"):
                    put_undef(f"{c_}_{s_}_{f_}", why)
            continue
        xa = avgHP[pos]; xb = avgW[pos]
        bA, bB = [], []
        done = 0
        while done < B:
            m = min(200, B - done)
            idx = rngG.integers(0, ng, size=(m, ng))
            bA.append(xa[idx].mean(1)); bB.append(xb[idx].mean(1))
            done += m
        bA = np.concatenate(bA); bB = np.concatenate(bB)
        for c_, x_, b__ in (("gain_HP", xa, bA), ("HHwg", xb, bB)):
            qq = np.quantile(b__, [0.025, 0.975])
            put(f"{c_}_{s_}_mean", x_.mean()); put(f"{c_}_{s_}_ci_low", qq[0]); put(f"{c_}_{s_}_ci_high", qq[1])
            gstat[(c_, s_)] = (float(x_.mean()), float(b__.std(ddof=1)), ng)
    groupings = {"design": ["design12", "design35"], "device": ["dev1", "dev2", "dev3", "devother"],
                 "age": list(AGE_USED),
                 "location": ["loc1", "loc2", "loc3", "locother"]}
    qres = {}
    for gname, sl in groupings.items():
        for c_ in ("gain_HP", "HHwg"):
            use = [gstat[(c_, s_)] for s_ in sl if (c_, s_) in gstat and gstat[(c_, s_)][2] >= 200
                   and gstat[(c_, s_)][1] > 0]
            if len(use) < 2:
                qres[(gname, c_)] = None
                continue
            ms = np.array([u[0] for u in use]); ses = np.array([u[1] for u in use])
            w = 1.0 / ses ** 2
            mw = (w * ms).sum() / w.sum()
            Q = float((w * (ms - mw) ** 2).sum())
            df_ = len(use) - 1
            qres[(gname, c_)] = (Q, float(stats.chi2.sf(Q, df_)), max(0.0, (Q - df_) / Q) if Q > 0 else 0.0)
    run_keys = [k_ for k_ in qres if qres[k_] is not None]
    adj = dict(zip(run_keys, multipletests([qres[k_][1] for k_ in run_keys], alpha=0.05, method="fdr_bh")[1])) if run_keys else {}
    cname = {"gain_HP": "HP", "HHwg": "HHwg"}
    q_reason = ("Cochran Q not run: fewer than 2 group slots with at least 200 held-out ids "
                "(plan section 9: test not run, NaN)")
    for (gname, c_), v in qres.items():
        if v is not None:
            put(f"het_p_{cname[c_]}_{gname}_adj", adj[(gname, c_)])
        else:
            put_undef(f"het_p_{cname[c_]}_{gname}_adj", q_reason)
    for nm_, key_, ix_ in (("het_Q_HP_design", ("design", "gain_HP"), 0),
                           ("het_I2_HP_design", ("design", "gain_HP"), 2),
                           ("het_I2_HHwg_design", ("design", "HHwg"), 2)):
        if qres[key_] is not None:
            put(nm_, qres[key_][ix_])
        else:
            put_undef(nm_, q_reason)
    put("chk_devother_equals_pooled", int(len(slot_pos["devother"]) == n))
    put("chk_locother_equals_pooled", int(len(slot_pos["locother"]) == n))

    # Location and age groups within each design family (added after seeing results, descriptive).
    # Own random stream, so the plan's group numbers above are unchanged.
    rngC = np.random.default_rng([SEED_GROUP, 1])
    famh = fam[ho]
    for s_ in PH_SLOTS:
        pos = slot_pos.get(s_)
        for ftag, fv in (("design12", 12), ("design35", 35)):
            cell = np.array([], int) if pos is None else pos[famh[pos] == fv]
            ng = len(cell)
            put(f"posthoc_n_{s_}_{ftag}", ng)
            for c_, x_all in (("gain_HP", avgHP), ("HHwg", avgW)):
                if ng < 2:
                    why = f"{ng} held-out ids in this location or age group within this design family"
                    for f_ in ("mean", "ci_low", "ci_high"):
                        put_undef(f"posthoc_{c_}_{s_}_{ftag}_{f_}", why)
                    continue
                x_ = x_all[cell]
                bs = []
                done = 0
                while done < B:
                    m = min(200, B - done)
                    bs.append(x_[rngC.integers(0, ng, size=(m, ng))].mean(1))
                    done += m
                qq = np.quantile(np.concatenate(bs), [0.025, 0.975])
                put(f"posthoc_{c_}_{s_}_{ftag}_mean", x_.mean())
                put(f"posthoc_{c_}_{s_}_{ftag}_ci_low", qq[0])
                put(f"posthoc_{c_}_{s_}_{ftag}_ci_high", qq[1])

    # ---------------- Robustness numbers ----------------
    def rb_put(tag, sR, permsR):
        nr = sR["ls_H"].shape[0]
        btr = Boot(nr, B, SEED_BOOT)
        kp = kcurve(sR["ls_H"] - sR["ls_P"], btr)
        dW = sR["ls_H"] - sR["ls_Hwg"]
        kw = kcurve(dW, btr)
        pm_ = np.mean([p["ls_H"] - p["ls_Hwg"] for p in permsR], axis=0)
        ke = kcurve(dW - pm_, btr)
        put(f"posthoc_{tag}_E_band_min_low_k6to11", ke["low"][5:].min())
        put(f"posthoc_{tag}_HHwgperm_mean", pm_[:, 1:J].mean())
        put(f"{tag}_n_ids_heldout", nr)
        put(f"{tag}_gain_HP_mean", kp["mean"]); put(f"{tag}_gain_HP_ci_low", kp["ci"][0]); put(f"{tag}_gain_HP_ci_high", kp["ci"][1])
        put(f"{tag}_HHwg_mean", kw["mean"]); put(f"{tag}_HHwg_ci_low", kw["ci"][0]); put(f"{tag}_HHwg_ci_high", kw["ci"][1])
        put(f"{tag}_HHwg_band_min_low", kw["low"].min()); put(f"{tag}_HHwg_band_max_high", kw["high"].max())
        put(f"{tag}_h2_decision_code", h2_final(base_code(kw["low"], kw["high"], ke["low"]), kw["hw"], SIM))
        put(f"{tag}_cov90_H", calib(pit_of(sR["flo_H"], sR["ls_H"]))["cov90"])

    put("rb4_squeeze_n", tf4)
    rb_put("rb4", s4, p4)
    put("posthoc_rb4_gain_HP_noends_mean", noend_mean(s4["ls_H"] - s4["ls_P"]))
    put("posthoc_rb4_HHwg_noends_mean", noend_mean(s4["ls_H"] - s4["ls_Hwg"]))
    rb_put("rb6", s6, p6)
    rb_put("rb7", s7, p7)
    rb_put("rb8", s8, p8)
    keys9 = ["ls_H", "ls_P", "ls_Hwg", "flo_H"]
    s9 = {k_: np.zeros((n, J)) for k_ in keys9}
    for k_ in keys9:
        s9[k_][m12] = s9a[k_]; s9[k_][~m12] = s7[k_]
    p9c = []
    for pa, pb in p9:
        d_ = {k_: np.zeros((n, J)) for k_ in ("ls_H", "ls_Hwg")}
        for k_ in d_:
            d_[k_][m12] = pa[k_]; d_[k_][~m12] = pb[k_]
        p9c.append(d_)
    rb_put("rb9", s9, p9c)
    put("rb7_n_ids_train", len(tr7)); put("rb9_n_ids_train_design12", len(tr12))
    ntb = len(ho12)
    bttb = Boot(ntb, B, SEED_BOOT)
    m_, lo_, hi_ = mean_ci((stb["ls_H"] - stb["ls_P"])[:, 1:J].mean(1), bttb)
    put("tb_gain_HP_mean", m_); put("tb_gain_HP_ci_low", lo_); put("tb_gain_HP_ci_high", hi_)
    m_, lo_, hi_ = mean_ci((stb["ls_H"] - stb["ls_Hwg"])[:, 1:J].mean(1), bttb)
    put("tb_HHwg_mean", m_); put("tb_HHwg_ci_low", lo_); put("tb_HHwg_ci_high", hi_)
    put("tb_n_ids_heldout", ntb)
    put("tb_rev_run", int(tb_rev))
    if tb_rev:
        put("tb_rev_gain_HP_mean", (stbr["ls_H"] - stbr["ls_P"])[:, 1:J].mean())
        put("tb_rev_HHwg_mean", (stbr["ls_H"] - stbr["ls_Hwg"])[:, 1:J].mean())
    else:
        why = (f"reverse time block not run: {len(tr12)} designVersion 1-2 training ids, plan needs at "
               f"least 2,000 (plan section 10)")
        put_undef("tb_rev_gain_HP_mean", why); put_undef("tb_rev_HHwg_mean", why)

    # rating-1 sensitivity (descriptive)
    btS = bt   # same held-out ids, same shared index matrix
    kS = kcurve(sS["ls_H"] - sS["ls_P"], btS)
    put("sens_r1after_gain_HP_mean", kS["mean"]); put("sens_r1after_gain_HP_ci_low", kS["ci"][0])
    put("sens_r1after_gain_HP_ci_high", kS["ci"][1])
    m_, lo_, hi_ = mean_ci((sS["ls_H"] - sS["ls_Hwg"])[:, 1:J].mean(1), btS)
    put("sens_r1after_HHwg_mean", m_); put("sens_r1after_HHwg_ci_low", lo_); put("sens_r1after_HHwg_ci_high", hi_)
    put("sens_r1after_gamma_star", hyS["gam"][int(hyS["gstar"])])
    put("sens_r1after_cov90_H", calib(pit_of(sS["flo_H"], sS["ls_H"]))["cov90"])
    put("sens_r1after_tj1_share_one", float(np.mean(tjS[:, 0] == 1)))

    # Inclusive first-play set (named sensitivity; never replaces the primary numbers)
    nI = len(hoI)
    btI = Boot(nI, B, SEED_BOOT)
    kpI = kcurve(sI["ls_H"] - sI["ls_P"], btI)
    dWI = sI["ls_H"] - sI["ls_Hwg"]
    kwI = kcurve(dWI, btI)
    pmI = np.mean([p["ls_H"] - p["ls_Hwg"] for p in pI], axis=0)
    keI = kcurve(dWI - pmI, btI)
    k5I = kcurve(gI["ls_H0sd"] - gI["ls_H0sdw"], btI)
    calI = calib(pit_of(sI["flo_H"], sI["ls_H"]), btI)
    addedH = ~primI[hoI]
    put("sens_incl_n_ids_valid", len(YI)); put("sens_incl_n_ids_train", len(trI))
    put("sens_incl_n_ids_heldout", nI); put("sens_incl_n_added_valid", int((~primI).sum()))
    put("sens_incl_n_added_heldout", int(addedH.sum()))
    put("sens_incl_gamma_star", hyI["gam"][int(hyI["gstar"])])
    put("sens_incl_gain_HP_mean", kpI["mean"]); put("sens_incl_gain_HP_ci_low", kpI["ci"][0])
    put("sens_incl_gain_HP_ci_high", kpI["ci"][1])
    put("sens_incl_HHwg_mean", kwI["mean"]); put("sens_incl_HHwg_ci_low", kwI["ci"][0])
    put("sens_incl_HHwg_ci_high", kwI["ci"][1]); put("sens_incl_HHwg_band_min_low", kwI["low"].min())
    put("sens_incl_HHwg_band_max_high", kwI["high"].max())
    put("sens_incl_HHwg_band_min_low_k6to11", kwI["low"][5:].min())
    put("sens_incl_HHwgperm_mean", pmI[:, 1:J].mean())
    put("sens_incl_E_band_min_low_k6to11", keI["low"][5:].min())
    put("sens_incl_h2_decision_code", h2_final(base_code(kwI["low"], kwI["high"], keI["low"]), kwI["hw"], SIM))
    put("sens_incl_H0sdH0sdw_mean", k5I["mean"]); put("sens_incl_H0sdH0sdw_ci_low", k5I["ci"][0])
    put("sens_incl_H0sdH0sdw_ci_high", k5I["ci"][1]); put("sens_incl_H0sdH0sdw_band_min_low", k5I["low"].min())
    put("sens_incl_H0sdH0sdw_band_max_high", k5I["high"].max())
    put("sens_incl_h5_decision_code", h5_final(base_code(k5I["low"], k5I["high"], None), k5I["hw"], SIM))
    put("sens_incl_cov90_H", calI["cov90"]); put("sens_incl_cov90_H_ci_low", calI["cov90_ci"][0])
    put("sens_incl_cov90_H_ci_high", calI["cov90_ci"][1])
    put("sens_incl_cov50_H", calI["cov50"]); put("sens_incl_cov50_H_ci_low", calI["cov50_ci"][0])
    put("sens_incl_cov50_H_ci_high", calI["cov50_ci"][1])
    put("sens_incl_pit_maxdev_H_ci_high", calI["maxdev_ci_high"])
    put("sens_incl_h6_decision_code", int(calI["cov90_ci"][0] >= 0.88 and calI["cov90_ci"][1] <= 0.92
                                          and calI["cov50_ci"][0] >= 0.47 and calI["cov50_ci"][1] <= 0.53
                                          and calI["maxdev_ci_high"] <= 0.01))
    del btI
    nA = int(addedH.sum())
    if nA >= 2:
        btA = Boot(nA, B, SEED_BOOT)
        m_, lo_, hi_ = mean_ci(kpI["avg"][addedH], btA)
        put("sens_incl_added_gain_HP_mean", m_); put("sens_incl_added_gain_HP_ci_low", lo_)
        put("sens_incl_added_gain_HP_ci_high", hi_)
        m_, lo_, hi_ = mean_ci(kwI["avg"][addedH], btA)
        put("sens_incl_added_HHwg_mean", m_); put("sens_incl_added_HHwg_ci_low", lo_)
        put("sens_incl_added_HHwg_ci_high", hi_)
        del btA
    else:
        for c_ in ("gain_HP", "HHwg"):
            for f_ in ("mean", "ci_low", "ci_high"):
                put_undef(f"sens_incl_added_{c_}_{f_}", f"{nA} added held-out ids")

    # ---------------- Data checks (stage 5 carried conditions) ----------------
    put("chk_rating_scale_min", P["smin"]); put("chk_rating_scale_max", P["smax"]); put("chk_r", P["r"])
    put("chk_n_distinct_rating_scaled", P["n_distinct"]); put("chk_n_plays_explore", P["n_plays"])
    put("chk_share_plays_30trials", P["share30"]); put("chk_share_plays_12ratings", P["share12"])
    put("chk_timesPlayed_is_counter", P["counter_ok"]); put("chk_n_ids_no_first_play", P["n_nofirst"])
    put("chk_n_ids_multiplay", P["n_multi"]); put("chk_n_ids_nan_amounts", P["n_nanamt"])
    put("chk_dayNumber_first_zero_share", P["dn_first_zero"]); put("chk_nTrial_increasing_share", P["ntinc"])
    put("chk_rating1_on_trial_row_share", P["r1tr"]); put("chk_rating_nontrial_row_share", P["nontr"])
    put("chk_tj12_eq30_share", P["tj12"]); put("chk_startvalue_eq_prev_share", P["sv_eq"])
    if float(P["sv_mode"]) == NA_UNIT:
        put_undef("chk_startvalue_mode", "no finite startValue in the valid first plays")
    else:
        put("chk_startvalue_mode", P["sv_mode"])
    put("chk_startvalue_mode_share", P["sv_mode_share"])
    put("chk_identical_consec_share", P["ident"]); put("chk_end_share_raw", P["ends_raw"])
    if float(P["age_max"]) == NA_UNIT:
        put_undef("chk_age_max", "no finite age value in the valid ids")
    else:
        put("chk_age_max", P["age_max"])
    put("chk_designVersion_min", P["dv_min"]); put("chk_designVersion_max", P["dv_max"])
    put("chk_dup_profile_ids", P["dup_ids"]); put("chk_dup_profile_heldout_in_train", P["dup_ho"])
    # paper review: share of held-out ids whose profile also occurs in training (an upper bound on
    # leakage across installs, not an estimate; no linking)
    put("rev_dup_profile_heldout_share", float(P["dup_ho"]) / n)

    # ids with no first play (reason [unverified])
    nf_tp = np.asarray(P["nf_tpmin"], float).ravel()
    nf_dv = np.asarray(P["nf_dv"], float).ravel()
    put("chk_nofirst_n_noplays", P["nf_noplays"]); put("chk_nofirst_n_with_plays", len(nf_tp))
    tp_ok = nf_tp[nf_tp >= 0]
    if tp_ok.size:
        put("chk_nofirst_tpmin_min", tp_ok.min()); put("chk_nofirst_tpmin_median", float(np.median(tp_ok)))
        put("chk_nofirst_tpmin_max", tp_ok.max())
    else:
        for nm_ in ("chk_nofirst_tpmin_min", "chk_nofirst_tpmin_median", "chk_nofirst_tpmin_max"):
            put_undef(nm_, "no excluded id with plays and a finite timesPlayed list")
    put("chk_nofirst_n_design12", int(np.isin(np.round(nf_dv), [1, 2]).sum()))
    put("chk_nofirst_n_design35", int(np.isin(np.round(nf_dv), [3, 4, 5]).sum()))
    put("chk_nofirst_n_design_missing", int((nf_dv < 0).sum()))
    for d_ in range(1, 6):
        put(f"chk_nofirst_n_dv{d_}", int((np.round(nf_dv) == d_).sum()))
    nf_dn = np.asarray(P["nf_dn"], float).ravel()
    nf_ismin = np.asarray(P["nf_ismin"], float).ravel()
    dn_ok = nf_dn[nf_dn >= 0]
    if nf_ismin.size:
        put("chk_nofirst_chosen_is_tpmin", nf_ismin.sum())
    else:
        put_undef("chk_nofirst_chosen_is_tpmin", "no id with plays lacks timesPlayed == 1")
    if dn_ok.size:
        put("chk_nofirst_daynum_min", dn_ok.min()); put("chk_nofirst_daynum_median", float(np.median(dn_ok)))
        put("chk_nofirst_daynum_max", dn_ok.max()); put("chk_nofirst_daynum_zero_share", float(np.mean(dn_ok == 0)))
    else:
        for nm_ in ("chk_nofirst_daynum_min", "chk_nofirst_daynum_median", "chk_nofirst_daynum_max",
                    "chk_nofirst_daynum_zero_share"):
            put_undef(nm_, "no id with plays, no timesPlayed == 1 and a finite dayNumber")
    for k_ in FIRSTRULE:
        put(f"chk_firstrule_{k_}", P["c_" + k_])

    # pilot label (mount size, not an outcome)
    pilot = float(P["n_explore"]) < UNITS_EXPLORE_FULL
    put("chk_pilot", int(pilot)); put("chk_n_units_full_explore", UNITS_EXPLORE_FULL)
    tag = (f"PILOT: {int(P['n_explore'])}-unit pilot mount ({n} held-out ids) of the "
           f"{UNITS_EXPLORE_FULL}-id exploration part; exploratory only") if pilot else \
          f"full exploration part ({int(P['n_explore'])} ids, {n} held-out); exploratory only"
    log(tag)

    tjd = {f"rating_{j + 1}": {str(int(v)): int(c) for v, c in zip(*np.unique(tj[:, j], return_counts=True))}
           for j in range(J)}
    tpc = {str(int(v)): int(c) for v, c in zip(*np.unique(tp_ok, return_counts=True))} if tp_ok.size else {}
    dvc = {str(int(v)): int(c) for v, c in zip(*np.unique(np.round(nf_dv), return_counts=True))} if nf_dv.size else {}
    with open(os.path.join(OUT, "data_checks.json"), "w") as fh:
        json.dump({"run_label": tag,
                   "rating_to_trial_index_counts_valid_first_plays": tjd,
                   "rating_to_trial_convention": "rating 1 = pre-trial rating (0 trials before it) [unverified]; "
                                                 "a rating on trial row t comes after trial t [unverified]; "
                                                 "sensitivity sens_r1after_* reads rating 1 as after trial 1",
                   "age_coded_as_category": coded,
                   "age_groups": ("code-based: age_code1to2 = codes 1-2, age_code3, age_code4, age_code5, "
                                  "age_code6to7 = codes 6-7; no year mapping (no documented source)") if coded
                   else "year bands from age in years",
                   "first_play_rule": "per id: the play with timesPlayed == 1 (several: earliest in data order); "
                                      "no such play: excluded from the primary set, first play element in the "
                                      "inclusive set (sens_incl_*); timesPlayed list not aligned with the plays: "
                                      "first play element for that id; definition of timesPlayed [unverified]",
                   "no_first_play_ids": {"reason": "[unverified] codebook not extracted; field definition check "
                                                   "waived by owner decision record 180 (2026-11-10)",
                                         "n_without_plays": int(P["nf_noplays"]),
                                         "timesPlayed_min_counts": tpc,
                                         "designVersion_counts_(-1_missing)": dvc},
                   "device_levels": devnames}, fh, indent=1)
    with open(os.path.join(OUT, "group_slots.json"), "w") as fh:
        json.dump({"slots": smap, "merged_into_other": sorted(merged),
                   "devother_equals_pooled": bool(len(slot_pos["devother"]) == n),
                   "locother_equals_pooled": bool(len(slot_pos["locother"]) == n),
                   "note": "when every ranked slot is merged, the 'other' slot holds all held-out ids and its "
                           "numbers are the pooled result (CIs differ only by the group bootstrap seed 22026)"},
                  fh, indent=1)

    # ---------------- Figures ----------------
    ttag = "B22 pilot, exploratory" if pilot else "B22 exploratory"
    factoryplot.figure("b22_perid_gain_H_over_P", "hist", x=kHP["avg"],
                       labels=("Per-id mean gain of H over P (nats per rating)", "Number of held-out ids"),
                       n_inferential="n_ids_heldout",
                       title=f"{ttag}: per-id mean H over P gain, k 1 to 11")
    factoryplot.figure("b22_perid_gain_H_over_Hwg", "hist", x=kW["avg"],
                       labels=("Per-id mean gain of H over H_wg (nats per rating)", "Number of held-out ids"),
                       n_inferential="n_ids_heldout",
                       title=f"{ttag}: per-id mean H over H_wg gain, k 1 to 11")

    # paper review: k = 0 identity checks against the plan's 1e-9 code check, and EM diagnostics in one place
    k0max = max(abs(R[k_]) for k_ in K0_IDENTITY)
    put("rev_k0_identity_maxabs", k0max)
    put("rev_k0_identity_pass_1e9", int(k0max < 1e-9))
    put("rev_em_n_fits", len(EM_MODELS))
    put("rev_em_n_converged", int(sum(R[f"chk_em_conv_{M_}"] for M_ in EM_MODELS)))
    put("rev_em_iter_max", max(R[f"chk_em_iter_{M_}"] for M_ in EM_MODELS))
    put("rev_em_dlast_max", max(R[f"chk_em_dlast_{M_}"] for M_ in EM_MODELS))

    # ---------------- Results ----------------
    n_undef_plan = sum(1 for k_ in UNDEF if k_ in PLANSET)
    put("chk_n_undefined_plan_numbers", n_undef_plan)
    missing = [k_ for k_ in ALL_NAMES if k_ not in R]
    if missing:
        raise RuntimeError(f"result names not computed: {missing}")
    bad = [k_ for k_ in ALL_NAMES if np.isfinite(R[k_]) and k_ not in UNDEF and R[k_] == NA_UNIT]
    if bad:
        raise RuntimeError(f"sentinel value {NA_UNIT} reached results (D-046): {bad}")
    if PRIMARY in UNDEF or not np.isfinite(R[PRIMARY]):
        raise RuntimeError(f"primary number {PRIMARY} is not estimable")
    with open(os.path.join(OUT, "undefined_numbers.json"), "w") as fh:
        json.dump({"note": ("Numbers the plan defines as NaN or that the data on this mount cannot estimate. "
                            "Owner decision D-046: each is written as NaN in results.json (the runner records "
                            "it as not estimable), never as a sentinel. No claim rests on any of them."),
                   "run_label": tag,
                   "numbers": {k_: {"value": None, "in_results_json_as": "NaN",
                                    "plan_key": k_ in PLANSET, "reason": v_}
                               for k_, v_ in UNDEF.items()}}, fh, indent=1)
    with open(os.path.join(OUT, "posthoc_numbers.json"), "w") as fh:
        json.dump({"note": ("Added after seeing results (critic r20261106080436-f603ec, lab head "
                            "r20261106080925-86f30f; capfloor_names: critic r20261106095655-3a0213, lab head "
                            "r20261106100052-f43939). Descriptive and exploratory. No decision rule uses them."),
                   "names": posthoc_names(), "capfloor_names": capfloor_names(),
                   "paper_review_names": revreview_names()}, fh, indent=1)
    with open(os.path.join(OUT, "run_label.json"), "w") as fh:
        json.dump({"label": tag, "pilot": bool(pilot), "n_ids_explore_mounted": int(P["n_explore"]),
                   "n_ids_explore_full": UNITS_EXPLORE_FULL, "n_ids_heldout": int(n),
                   "compute_level": int(L), "em_cap": EM_MAXIT}, fh, indent=1)
    log(f"writing {len(R)} numbers ({len(UNDEF)} not estimable as NaN, {n_undef_plan} of them plan keys, "
        f"see undefined_numbers.json); "
        f"h1_gain_HP_mean = {R['h1_gain_HP_mean']}")
    factoryplot.results({k_: R[k_] for k_ in ALL_NAMES if k_ in R})
    log("done")


if __name__ == "__main__":
    main()
