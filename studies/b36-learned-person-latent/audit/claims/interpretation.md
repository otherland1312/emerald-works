# B36 interpretation (stage 6, exploratory)

All results are exploratory. Unit: one GBE id, first play, k = 1 to 11 targets unless stated. Primary held-out n = 10,159 ids. Data: GBE deposit, Zenodo 4421847 v4, CC0 1.0, commercial use allowed.

## Unexpected direction

The plan's main hypothesis H2 said J beats H, and the owner prior expected J over H between -0.05 and +0.03 nats (a null most likely). The result is far outside both: J is much worse than H. Every learned model (J, C, JF, CF) is worse than its closed-form comparator. This is not re-described as predicted anywhere below.

## Re-derivation status and tags (read first)

- The comparison record shows 125 of 219 numbers matched by the blind re-derivation from the mounted dumps (reviews/1624/rederive.py), no mismatch, and 94 "not derived". `all_pass` is false only because of the "not derived" rows.
- The runner's `carried_tags`, however, list 204 names as "not re-derived", including h1 to h9 numbers that the comparison shows as matched, and list only `endmass_obs` and `csmass_obs` as confirmed. I follow the runner's tags: every claim below cites one of those two confirmed numbers, no claim cites the primary number `h2_gain_JH`, and every claim is proposed `weak`. This discrepancy between the comparison record and `carried_tags` is flagged for the lab head.
- Tag (carried, major): s0_*, s1syn_*, s2syn_*, null_*, ref_*, stale_* and state_word_allowed, gap_*, collapse_*, sel_d_*, p9_*, sec_gain_Jssl*, the b33rule numbers, endmass_J/H/F, cal_JF_*, s1_gain_JH, s1_P_shift, diff_prim_s1_* and leak_reading_* are "not independently re-derived (needs retraining or quantities not dumped)".
- n_ids_s1_heldout (9,832) is not re-derived.
- h4, h5 and h9 p values are recorded as 0.0 (t test underflow). They are quoted as "< 1e-300", citing result_notes.json by sha256 f81bb7bb757c9ca3477bc1dc2950069c181b54dce67db0851533beef8c0abb68; its entries are unconfirmed by any agent.
- Seed-inclusive CIs (sens_seedincl_*) are not plan numbers and are not re-derived.
- Re-derivation checks arithmetic after the dumps only. It never checks how H, P, F or the networks were fitted.

## 1. Descriptive

- **Main contrast (H2).** J predicts the next rating worse than H. The upper end of the 95 percent id-bootstrap CI of J over H (`falsification_stat`) is -0.349 nats per rating, reading code -2 ("worse"), BH-adjusted bootstrap-t p 0.0005 (the smallest value the bootstrap-t can give). H2 is falsified, and the equivalence reading H2e is not supported. In the same frame: when ratings are simulated from H itself, J still loses to H by -0.324 nats (`s1syn_gain_JH`), and in S2syn no learned model recovers planted structure at 0.70 or 1.24 delta (all recovered flags 0, recovered shares -4 to -12). These synthetic numbers are not independently re-derived.
- **Objective test (H3).** J is worse than the supervised control C: -0.210 nats (CI -0.218 to -0.202), reading -2. With seed variance included the CI is -0.271 to -0.148 (not re-derived); single seeds range from -0.320 to -0.133, so the size of the gap depends on the seed. J-ssl (selected on the JEPA loss only) is also worse than C, -0.248 (not re-derived).
- **Learned versus closed form (H4).** C is worse than H: -0.148 nats (CI -0.155 to -0.142), p < 1e-300, reading -2. S2syn recovery for C is 0 at both levels (not re-derived).
- **Format-matched (H5, H9).** With the same hurdle for end and no-move classes, JF is worse than F by -0.215 (CI -0.221 to -0.209) and CF is worse than F by -0.100 (CI -0.104 to -0.095), both p < 1e-300, readings -2. The plan allows a format reading of code -2 only if `s2syn_recovered_JFF_d1` = 1; it is 0 (not re-derived), so no format reading is made.
- **Format component.** F beats H by +0.358 nats (CI 0.345 to 0.371). End-bin targets are 6.9 percent of held-out targets (`endmass_obs` 0.0689) and slider-not-moved targets 21.8 percent (`csmass_obs` 0.2176). H puts 3.1 percent mass on end bins and J 3.4 percent (`endmass_H`, `endmass_J`, not re-derived); F puts 6.0 percent (`endmass_F`, not re-derived).
- **Sanity (H1, H7).** J beats the population prior P by +0.260 (CI 0.248 to 0.273) and the untrained encoder R by +0.270 (CI 0.258 to 0.281). J with its own z beats J with a partner's z by +0.770 (not re-derived), and the null stop rule did not fire (null_gain_JpermQ_ci_low -0.498, not re-derived).
- **Trend over k (H6).** The per-id slope of J over H on k is -0.011 nats per rating seen (CI -0.013 to -0.009). The plan predicted a positive slope. J falls further behind H as more ratings are seen.
- **Calibration (H8).** J is miscalibrated and over-dispersed: 50 percent coverage 0.646 (CI 0.642 to 0.651, band 0.48 to 0.52), 90 percent coverage 0.924 (CI 0.921 to 0.927, band 0.88 to 0.92), PIT max deviation 0.045 with lower bound 0.043 (bound 0.01), reading -1. Per-id coverage spread is 1.55 times the binomial SD. H, for reference: cov50 0.523, cov90 0.893, PIT upper bound 0.013.
- **Strata.** J over H is -0.469 (CI -0.486 to -0.452) in design versions 1 to 2 (n 3,565) and -0.297 (CI -0.309 to -0.286) in versions 3 to 5 (n 6,594), heterogeneity z -16.4, BH p 4.4e-60. For JF over F: -0.251 versus -0.196, z -7.8, BH p 7.1e-15. On end-bin targets J over H is -0.738 (CI -0.818 to -0.656, 2,125 ids); on interior targets -0.293 (CI -0.304 to -0.281, 10,051 ids). The rater-resolution strata are not estimable: no held-out id gave a non-integer rating.
- **Spread.** Median per-id J over H is -0.245; 10th percentile -0.914, 90th percentile +0.088; 20.4 percent of ids have a positive per-id mean.
- **Leakage checks.** Dropping ids whose profile occurs in training (S2, n 4,403) changes J over H by +0.008 (paired CI -0.003 to +0.019), inside plus or minus 0.02. Post-stratified S2: -0.371. The S1 refit differs by -0.036 (CI -0.047 to -0.025, not re-derived), but S1 also changed the selected latent size (16 against 8) and the refit seed, so it is confounded and not evidence. leak_reading is 0 (unresolved).
- **k = 0.** At the first target J is worse than H by -0.124; H equals P at k = 0, so J's k = 0 readout is also -0.124 worse than P.

## 2. Mechanistic (readings, all HYPOTHESIS)

Most parsimonious first:

1. **Fit or optimisation failure of this implementation.** J loses to H even when H generated the data (-0.324), and no network recovers planted structure in S2syn. So the networks, as trained here (numpy on CPU, fixed budget, d = 8), do not reach what the data allow. The real-data deficit is then mostly a property of this implementation, not evidence about learned representations in general. Note also `check_em_conv` = 0 (H and P EM hit the 4,999 iteration cap), which affects the comparator, not only J.
2. **Over-dispersed probe.** J's 50 percent interval covers 65 percent of targets. A predictive that is too wide loses log score on every target, also on interior targets. A probe whose log SD does not adapt enough to the id would give this pattern and the growing deficit with k (H sharpens with each rating, J's width does not). This is a scale problem, separable from a location problem.
3. **Format and end mass.** J's largest per-target losses are on end bins (-0.738), and J puts about half the observed end mass there. The censored-normal probe cannot hold a separate point mass for slider ends or no-move responses. But JF, which gets F's hurdle, still loses -0.215 on the interior, so format alone does not explain the deficit.
4. **Reliance on the latest input, not on a person summary.** Freezing J's latent after rating 6 costs J 0.918 nats against 0.258 for H (not re-derived). J leans on fresh inputs, plausibly the last rating. This does not show that J holds a better or worse person summary; the "state" flag is mechanically 1 but not interpretable, and the word "state" is not used for J.
5. **JEPA objective mismatch.** Latent prediction with an EMA target may keep features not aligned with the rating. This would explain J below C, but C is also below H, so it cannot explain the main gap.

## 3. Integration

- The H over P anchor (0.618, CI 0.605 to 0.631) matches B22's own value to the 15th digit (B22 report line 198, per the critic), so the H and P scores are the same as in B22.
- The format result agrees with B22 C11 (H under-predicts end mass, 0.028 against 0.069 observed in B22; here H 0.031 against 0.069). Response format is the largest predictable component found: F over H +0.358.
- P9 numbers (not re-derived): J z_5 explains 82 percent of held-out variance in H's posterior intercept, against 6 percent for R. This shows J holds what H's intercept holds (largely the mean of seen ratings). It does not show that H's variables are sufficient or correct.
- **Charter confounders.**
  - Population differences: design versions are app versions from different periods, with different cursor rules (fixed 50 in 1 to 2, random 25 to 75 in 3 to 5) and device mixes. The design-version heterogeneity (z -16.4) is descriptive and cannot be assigned to cursor rule versus cohort versus device. Device levels also differ (Cochran Q 78.4, descriptive, not re-derived).
  - Task framing and response format: only partly controlled (JF and CF over F cover end and no-move classes; rounding and personal SD are not separated). Rater resolution could not be tested (0 non-integer raters).
  - Duplicate persons: S2 suggests the primary estimate does not depend on ids with common profiles (diff inside plus or minus 0.02), but S2 is a demographic selection and the profile key is a proxy, not identity.
  - Memorisation: J's fit to held-out gap is not larger than H's (gap_diff_JH -0.003, CI -0.016 to +0.009, not re-derived).
  - Mood in learning, choice models: not addressed; the choice stage is deferred (O5).

## 4. Computational follow-up

1. Location versus scale decomposition of J's loss (from existing dumps plus J's predicted mean and SD): rescore J with a single global SD rescale fitted on validation ids. If most of the -0.36 disappears, reading 2 (over-dispersion) is supported; if not, it is rejected. This is outcome-informed and needs an owner decision and the label "post hoc exploratory deviation".
2. Capacity check on S1syn: train J and C longer or larger on H-generated data until s1syn_gain_JH is within plus or minus 0.02. Only after that is a real-data null or negative interpretable about structure. Same owner condition.
3. Design-version confounding: within design versions 3 to 5, compare J over H by cursor start near 50 versus far from 50. A gap that tracks cursor start supports an anchoring-format reading; none favours cohort or device.
4. End-mass calibration: compute J's predicted end-bin mass per design stratum against observed, to see whether the end-bin loss concentrates where end responses are common.
5. Re-derivation completion: compute n_ids_s1_heldout with the stated hash rule and the h3 seed-inclusive CI from the per-seed dumps.

## 5. Verification route

- H2, H3, H4, H5, H9, H6, H1, H7, H8: the locked confirmation part of GBE (18,681 ids) with the frozen pipeline. The negative signs would be confirmed if the CIs again exclude 0 in the same direction; refuted if J over H reaches the plus or minus 0.02 band. Note this verifies the result for this implementation only.
- Independent open dataset: a momentary-mood task with known outcomes (for example the Study 1b candidates named in the charter, Schaaf et al. 2024 OSF pe23t), only after a clean data register row and licence check [unverified].
- No forecast event applies.
- A second implementation would check reproducibility, not the hypothesis.
- Any new study with people: out of scope, D-018.

## Claims

See the structured output. All claims are proposed `weak` (re-derivation `all_pass` false; runner tags).
