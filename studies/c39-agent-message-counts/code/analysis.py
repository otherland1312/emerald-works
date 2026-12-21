#!/usr/bin/env python3
"""
Task:    labC-c39, card C39, stage 5 analysis script (EXPLORATORY, no holdout)
Date:    2026-11-14
Role:    analyst (stage 5), run r20261114092421-60526c; revised in run
         r20261114101937-7750ed after critic r20261114101733-f81185 (REVISE 1) and
         lab head r20261114101909-659f0c: checks whose input files are absent are
         written as not estimable (NaN), never as 0. Gate T is "not tested" when no
         server log is mounted. Plain file counts are kept under *_found / n_*_logs
         names and are labelled as counts of files found, not check results.
         h1_friedman_p rule (common variants per problem) confirmed by the lab head.
Plan:    analysis/plan.md, stage 3 revision 2 (run r20261112161846-9ca1e6), frozen.
Inputs:  /data/autumnbench-experiments/records.tsv
         raw members of store zenodo-17728515-v3 (results.csv, run_*_server.log,
         actions.json, *_mfp.txt prompt files), loose or inside a .zip anywhere
         under /data, if mounted (plan route (ii)); /job/vocabulary.csv
Outputs: /out/results.json (factoryplot.results), /out/null_model.json,
         /out/setup_tables.json, figure via factoryplot.figure
Seed:    20261112 (plan seed), used for every random draw.
"""

import io
import itertools
import json
import os
import re
import time
import hashlib
import warnings
import zipfile

import numpy as np
import pandas as pd
from scipy import stats

import factoryplot

T0 = time.time()
SEED = 20261112
N_PERM = 20000
DATASET = "autumnbench-experiments"
DATA_ROOT = "/data"
RECORDS = os.path.join(DATA_ROOT, DATASET, "records.tsv")
VOCAB = "/job/vocabulary.csv"
OUT = "/out"
EXPECTED_ROWS = 21546          # split record, rows_explore
BOUND = 0.405                  # ln 1.5, plan sections 2 and 7
ART_CUT = 0.223                # ln 1.25, plan section 7 artefact rule
NEAR_ZERO = 2                  # plan 1.4, stated assumption
NAN = float("nan")
SANDBOX_S = float(os.environ.get("FACTORY_SANDBOX_S", "nan"))
print(f"sandbox budget (s): {SANDBOX_S}")

PAPER_ENVS = {"S2KT7", "27VWC", "KFQYT", "B8AKZ", "4CKC2", "4T8TR", "QDHS3", "NTQ4Y"}
TYPES = ["mfp", "planning", "cd"]
VENDORS = ["anthropic", "google", "openai"]
VCODES = ["va", "vr"]
PAIRS = {"ao": ("anthropic", "openai"), "ag": ("anthropic", "google"), "go": ("google", "openai")}
VR_NAME = "new_system_prompt_refined"
# MFP prompt hashes from the dataset record (plan 1.6, [V] dataset record); used
# only if the prompt files are not mounted.
RECORD_MFP_HASH = {
    "new_system_prompt_mfp.txt": "89d90a48",
    "new_system_prompt_refined_mfp.txt": "89d90a48",
    "system_prompt_tutorial_mfp.txt": "da488278",
}
MFP_HASH_PREFIX = "89d90a48"
# Plan 1.4 rule (a): flagged before any values by the survey buckets.
TRUNC_RULE_A = {("google", "va")}

NONTURN_RE = [re.compile(p, re.IGNORECASE) for p in [
    r"rate.?limit", r"too many requests", r"\b429\b", r"internal server error",
    r"service unavailable", r"\boverloaded", r"api.?error", r"error code",
    r"invalid_request_error", r"resource_exhausted", r"quota exceeded",
    r"request timed out", r"timeout error", r"connection error", r"retrying",
    r"retry attempt", r"traceback \(most recent call last\)"]]
USAGE_RE = re.compile(r'(prompt_tokens|completion_tokens|input_tokens|output_tokens|'
                      r'reasoning_tokens|total_tokens|"usage"|cost|usd).*?\d', re.IGNORECASE)
TOK_IN_RE = re.compile(r'(prompt_tokens|input_tokens)\W{0,5}(\d+)', re.IGNORECASE)
TOK_OUT_RE = re.compile(r'(completion_tokens|output_tokens)\W{0,5}(\d+)', re.IGNORECASE)
HTTP_RE = re.compile(r'\w+ Request: ([A-Z]+) (\w+)://([^/\s:]+)')

R = {}            # results
SETUP = {}        # setup tables written to /out/setup_tables.json


def fin(x):
    return x is not None and np.isfinite(x)


# ---------------------------------------------------------------------------
# 2. Data integrity check
# ---------------------------------------------------------------------------
vocab = pd.read_csv(VOCAB, dtype=str, keep_default_na=False)
VOCAB_LABELS = set(vocab["label"])


def map_columns(needed, header, where):
    for name in needed:
        if name not in VOCAB_LABELS:
            raise RuntimeError(f"[integrity] {where}: '{name}' not in vocabulary.csv")
        exact = [h for h in header if h == name]
        loose = [h for h in header if h != name and h.strip().lower() == name.strip().lower()]
        print(f"[integrity] {where}: expected '{name}' found exact={exact} variants={loose}")
        if len(exact) != 1 or loose:
            raise RuntimeError(f"[integrity] {where}: expected exactly one exact column '{name}', "
                               f"found exact={exact}, non-exact={loose}, header={header}")


with open(RECORDS, encoding="utf-8") as fh:
    raw_header = fh.readline().rstrip("\n").rstrip("\r").split("\t")
NEEDED = ["_file", "model", "run", "seg_a", "seg_b", "stem", "variant", "vendor",
          "problem", "content", "role"]
map_columns(NEEDED, raw_header, "records.tsv")
recs = pd.read_csv(RECORDS, sep="\t", dtype=str, keep_default_na=False, na_filter=False)
print(f"records.tsv rows: {len(recs)} (expected {EXPECTED_ROWS})")
if len(recs) != EXPECTED_ROWS:
    raise RuntimeError(f"[integrity] records.tsv has {len(recs)} rows, split record says {EXPECTED_ROWS}")

# stems and roles per stem (stage 5 item)
SETUP["stem_role_counts"] = {f"{s}|{r}": int(n) for (s, r), n in
                            recs.groupby(["stem", "role"]).size().items()}
print("stem x role:", SETUP["stem_role_counts"])

# ---------------------------------------------------------------------------
# Derived keys (plan 1.2) and the lab head's challenge_type fallback (m4)
# ---------------------------------------------------------------------------


def type_of(value):
    s = value.lower()
    hits = set()
    if "mfp" in s or "masked" in s:
        hits.add("mfp")
    if "plan" in s:
        hits.add("planning")
    if "cd" in s or "change" in s:
        hits.add("cd")
    return hits.pop() if len(hits) == 1 else None


type_source = None
for code, col in [(0, "run"), (1, "seg_a"), (2, "seg_b")]:
    mapped = recs[col].map(type_of)
    if mapped.isna().any():
        print(f"challenge_type from {col}: {int(mapped.isna().sum())} rows match no or several rules")
        continue
    per = recs.assign(_t=mapped).groupby("_t")["problem"].nunique()
    print(f"challenge_type from {col}: problems per type {per.to_dict()}")
    if len(per) == 3 and set(per.index) == set(TYPES) and (per == 8).all():
        type_source = code
        recs["challenge_type"] = mapped
        break
if type_source is None:
    raise RuntimeError("challenge_type: none of run, seg_a, seg_b gives 3 types with 8 problems each")
print(f"challenge_type source code: {type_source} (0 run, 1 seg_a, 2 seg_b)")
if recs.groupby("problem")["challenge_type"].nunique().max() != 1:
    raise RuntimeError("a problem maps to more than one challenge_type")

env_cands = []
for code, col in [(1, "seg_a"), (2, "seg_b")]:
    vals = sorted(recs[col].unique())
    if len(vals) != 8:
        continue
    if all(set(recs.loc[recs[col] == v, "challenge_type"].unique()) == set(TYPES) for v in vals):
        env_cands.append((code, col))
if len(env_cands) == 2:
    env_cands = [(c, col) for c, col in env_cands if set(recs[col].unique()) == PAPER_ENVS]
ENV_OK = len(env_cands) == 1
if ENV_OK:
    env_source, ENV_COL = env_cands[0]
    if recs.groupby("problem")[ENV_COL].nunique().max() != 1:
        raise RuntimeError("a problem maps to more than one environment value")
    recs["environment"] = recs[ENV_COL]
else:
    env_source, ENV_COL = 0, None
    recs["environment"] = recs["problem"]
    print("environment not identifiable: environment clustering not applied")
print(f"environment source code: {env_source} (1 seg_a, 2 seg_b, 0 none)")

variant_names = sorted(recs["variant"].unique())
if VR_NAME not in variant_names:
    raise RuntimeError(f"variant {VR_NAME} not found; found {variant_names}")
va_cands = [v for v in variant_names if v + "_refined" == VR_NAME]
if len(va_cands) != 1:
    raise RuntimeError(f"cannot identify va from {variant_names}")
VA_NAME = va_cands[0]
THIRD = [v for v in variant_names if v not in (VA_NAME, VR_NAME)]
VNAME = {"va": VA_NAME, "vr": VR_NAME}
VCODE_OF = {VA_NAME: "va", VR_NAME: "vr"}
print(f"variants found: {variant_names}; va = {VA_NAME}; vr = {VR_NAME}; not analysed: {THIRD}")
SETUP["variants"] = {"va": VA_NAME, "vr": VR_NAME, "not_analysed": THIRD,
                     "rows_per_variant": recs["variant"].value_counts().to_dict()}

if sorted(recs["vendor"].unique()) != VENDORS:
    raise RuntimeError(f"vendors {sorted(recs['vendor'].unique())} != {VENDORS}")
MODEL_OF = {}
for m in VENDORS:
    mods = sorted(recs.loc[recs["vendor"] == m, "model"].unique())
    if len(mods) != 1:
        raise RuntimeError(f"vendor {m} has models {mods}; plan forms pairs per model (not implemented)")
    MODEL_OF[m] = mods[0]
print("model per vendor:", MODEL_OF)
SETUP["model_per_vendor"] = MODEL_OF

PROBS = sorted(recs["problem"].unique())
PTYPE = recs.groupby("problem")["challenge_type"].first().to_dict()
PENV = recs.groupby("problem")["environment"].first().to_dict()
ENVS = sorted(set(PENV.values()))
PROBS_T = {t: [p for p in PROBS if PTYPE[p] == t] for t in TYPES}
ENV_CODES = sorted(set(recs[ENV_COL].unique())) if ENV_OK else []
RUN_VALUES = sorted(recs["run"].unique())
RUNENV_TO_PROB = {}
for (rv, ev), sub in recs.groupby(["run", "environment"]):
    ps = sub["problem"].unique()
    RUNENV_TO_PROB[(rv, ev)] = ps[0] if len(ps) == 1 else None
print(f"problems: {len(PROBS)}; per type: { {t: len(v) for t, v in PROBS_T.items()} }; "
      f"environments: {len(ENVS) if ENV_OK else 0}")

# ---------------------------------------------------------------------------
# 3. Units: trajectories, step rows, non-turn rows
# ---------------------------------------------------------------------------
if not (recs["stem"] == "assistant").any():
    raise RuntimeError("no stem 'assistant': plan 1.3 fallback (max over stems) needed, stopping")


def is_nonturn(c):
    if c.strip() == "":
        return 1
    if len(c) <= 1000 and any(rx.search(c) for rx in NONTURN_RE):
        return 1
    return 0


step = recs[(recs["stem"] == "assistant") & (recs["role"] == "assistant")].copy()
step["nonturn"] = step["content"].map(is_nonturn)
step["nchar"] = step["content"].str.len()
KEYS = ["variant", "vendor", "model", "problem"]
g = (step.groupby(KEYS + ["_file"])
     .agg(S=("role", "size"), NT=("nonturn", "sum"), CH=("nchar", "sum")).reset_index())
traj = (g.groupby(KEYS)
        .agg(S=("S", "mean"), NT=("NT", "mean"), CH=("CH", "mean"), nfiles=("_file", "nunique"))
        .reset_index())
multi = traj[traj["nfiles"] > 1]
print(f"trajectories with more than one assistant file: {len(multi)}")
SETUP["multi_file_trajectories"] = multi[KEYS + ["nfiles"]].to_dict("records")
TRAJ_ALL = {(r.variant, r.vendor, r.model, r.problem): r for r in traj.itertuples(index=False)}

# grid of analysed trajectories: (vcode, vendor, problem)
TR = {}
for vc in VCODES:
    for m in VENDORS:
        for p in PROBS:
            r = TRAJ_ALL.get((VNAME[vc], m, MODEL_OF[m], p))
            if r is None or r.S <= 0:
                TR[(vc, m, p)] = dict(S=0.0, S_turn=0.0, CH=0.0, present=False)
            else:
                TR[(vc, m, p)] = dict(S=float(r.S), S_turn=float(r.S - r.NT), CH=float(r.CH), present=True)

nonempty_problems_all = traj.loc[traj["S"] >= 1, "problem"].nunique()
R["n_units"] = nonempty_problems_all
R["n_env"] = len(ENVS) if ENV_OK else 0
R["n_traj"] = sum(1 for v in TR.values() if v["present"])
R["n_traj_empty"] = sum(1 for v in TR.values() if not v["present"])
R["n_traj_near_zero"] = sum(1 for v in TR.values() if v["present"] and v["S"] <= NEAR_ZERO)
R["challenge_type_source"] = type_source
R["environment_source"] = env_source
R["n_variants_found"] = len(variant_names)
R["n_rows_not_analysed_variants"] = int(recs["variant"].isin(THIRD).sum())

an_step = step[step["variant"].isin([VA_NAME, VR_NAME])]
R["n_nonturn_rows"] = int(an_step["nonturn"].sum())
for m in VENDORS:
    for vc in VCODES:
        sub = an_step[(an_step["vendor"] == m) & (an_step["variant"] == VNAME[vc])]
        R[f"n_nonturn_{m}_{vc}"] = int(sub["nonturn"].sum())

# cell-count table problem x run x vendor x model x variant (all variants)
cells = []
for (v, m, mod, p), r in sorted(TRAJ_ALL.items()):
    cells.append(dict(variant=v, vendor=m, model=mod, problem=p, run=PTYPE[p], S=float(r.S),
                      nonturn=float(r.NT), nfiles=int(r.nfiles)))
SETUP["cell_table"] = cells
for m in VENDORS:
    for vc in VCODES:
        ss = [TR[(vc, m, p)]["S"] for p in PROBS if TR[(vc, m, p)]["present"]]
        n_ne = len(ss)
        n_empty_nz = sum(1 for p in PROBS if (not TR[(vc, m, p)]["present"]) or TR[(vc, m, p)]["S"] <= NEAR_ZERO)
        R[f"n_traj_{m}_{vc}"] = n_ne
        R[f"s_median_{m}_{vc}"] = float(np.median(ss)) if ss else NAN
        R[f"s_nearzero_share_{m}_{vc}"] = n_empty_nz / len(PROBS)
        print(f"cell {m} {vc}: non-empty {n_ne}/{len(PROBS)}, median S {R[f's_median_{m}_{vc}']}, "
              f"empty or near-zero share {R[f's_nearzero_share_{m}_{vc}']:.4f}")

# ---------------------------------------------------------------------------
# Raw members (route ii): scan /data, loose files and zip members
# ---------------------------------------------------------------------------


def is_target(base):
    return (base == "results.csv" or (base.startswith("run_") and base.endswith("server.log"))
            or base == "actions.json" or base.endswith("_mfp.txt"))


MEMBERS = []   # (display path, inner path, loader)
for root, dirs, files in os.walk(DATA_ROOT):
    dirs.sort()
    for f in sorted(files):
        full = os.path.join(root, f)
        if f.lower().endswith(".zip"):
            zf = zipfile.ZipFile(full)
            for info in sorted(zf.infolist(), key=lambda i: i.filename):
                if info.is_dir():
                    continue
                base = info.filename.rsplit("/", 1)[-1]
                if is_target(base):
                    MEMBERS.append((full + "!" + info.filename, info.filename,
                                    (lambda z=zf, n=info.filename: z.read(n))))
        elif full != RECORDS and is_target(f):
            rel = os.path.relpath(full, DATA_ROOT).replace(os.sep, "/")
            MEMBERS.append((full, rel, (lambda pth=full: open(pth, "rb").read())))

VARIANT_SET, VENDOR_SET = set(variant_names), set(VENDORS)
MODEL_SET, RUN_SET = set(MODEL_OF.values()), set(RUN_VALUES)


def path_groups(inner):
    comps = inner.split("/")[:-1]

    def one(vals):
        s = {c for c in comps if c in vals}
        return s.pop() if len(s) == 1 else None
    return one(VARIANT_SET), one(VENDOR_SET), one(MODEL_SET), one(RUN_SET)


def base_of(inner):
    return inner.rsplit("/", 1)[-1]


res_members = [x for x in MEMBERS if base_of(x[1]) == "results.csv"]
log_members = [x for x in MEMBERS if base_of(x[1]).startswith("run_") and base_of(x[1]).endswith("server.log")]
act_members = [x for x in MEMBERS if base_of(x[1]) == "actions.json"]
prm_members = [x for x in MEMBERS if base_of(x[1]).endswith("_mfp.txt")]
print(f"raw members found: results.csv {len(res_members)}, server logs {len(log_members)}, "
      f"actions.json {len(act_members)}, mfp prompt files {len(prm_members)}")
# Pure counts of files found (labelled as such, not check results).
R["n_server_logs"] = len(log_members)
R["n_actions_json_files"] = len(act_members)
R["n_results_files_found"] = len(res_members)
R["n_mfp_prompt_files_found"] = len(prm_members)
HAVE_RES = len(res_members) > 0
HAVE_LOGS = len(log_members) > 0
HAVE_ACT = len(act_members) > 0
R["raw_members_mounted"] = int(HAVE_RES or HAVE_LOGS or HAVE_ACT or len(prm_members) > 0)
if not HAVE_RES:
    print("results.csv not mounted: results listing, join and Reward are NOT TESTED (written as not estimable)")
if not HAVE_LOGS:
    print("server logs not mounted: Gate T, is_finished, censoring, HTTP lead and harness check are "
          "NOT TESTED (written as not estimable)")

# ---------------------------------------------------------------------------
# MFP hash gate (plan 1.6)
# ---------------------------------------------------------------------------
hash_from_file = 1
hashes = {}
for name in [VA_NAME + "_mfp.txt", VR_NAME + "_mfp.txt"]:
    found = [x for x in prm_members if base_of(x[1]) == name]
    if len(found) >= 1:
        hashes[name] = hashlib.sha256(found[0][2]()).hexdigest()
    else:
        hash_from_file = 0
        hashes[name] = RECORD_MFP_HASH.get(name, "")
print(f"MFP prompt hashes (from file = {hash_from_file}): {hashes}")
R["mfp_hash_ok"] = int(all(h.startswith(MFP_HASH_PREFIX) for h in hashes.values()))
R["mfp_hash_from_file"] = hash_from_file
SETUP["mfp_hashes"] = hashes

# ---------------------------------------------------------------------------
# Reward (plan 10.1, section 19 step i)
# ---------------------------------------------------------------------------
PRUN = recs.groupby("problem")["run"].first().to_dict()
if recs.groupby("problem")["run"].nunique().max() != 1:
    raise RuntimeError("a problem maps to more than one run value")
TRAJ_ENV = {}
for (v, m, mod, p), r in TRAJ_ALL.items():
    if r.S >= 1:
        TRAJ_ENV[(v, m, mod, PRUN[p], PENV[p])] = p
matches = {}
res_rows_total = 0
rows_per_env_max = []
unmatched_res = 0
SETUP["results_files"] = []
for disp, inner, load in res_members:
    gv, gm, gmod, grun = path_groups(inner)
    df = pd.read_csv(io.BytesIO(load()), dtype=str, keep_default_na=False, na_filter=False)
    map_columns(["Environment", "Reward"], list(df.columns), disp)
    res_rows_total += len(df)
    mx = int(df.groupby("Environment").size().max()) if len(df) else 0
    rows_per_env_max.append(mx)
    SETUP["results_files"].append(dict(path=disp, variant=gv, vendor=gm, model=gmod, run=grun,
                                       rows=len(df), rows_per_env_max=mx))
    for env_val, rew in zip(df["Environment"], df["Reward"]):
        p = TRAJ_ENV.get((gv, gm, gmod, grun, env_val))
        if p is None:
            unmatched_res += 1
            continue
        try:
            rv = float(rew)
        except ValueError:
            rv = NAN
        matches.setdefault((gv, gm, p), []).append(rv)
print(f"results.csv files: {len(res_members)}, rows: {res_rows_total}")
R["n_results_files"] = len(res_members) if HAVE_RES else NAN
R["n_results_rows"] = res_rows_total if HAVE_RES else NAN
R["results_rows_per_env_run_max"] = max(rows_per_env_max) if rows_per_env_max else NAN
R["results_one_to_many"] = (int(max(rows_per_env_max) > 1) if rows_per_env_max else NAN)
R["n_join_unmatched_results"] = unmatched_res if HAVE_RES else NAN
n_unm = 0
REWARD = {}
for (vc, m, p), tr in TR.items():
    if not tr["present"]:
        continue
    lst = matches.get((VNAME[vc], m, p), [])
    if len(lst) != 1:
        n_unm += 1
        continue
    if R["results_one_to_many"] == 0 and fin(lst[0]):
        REWARD[(vc, m, p)] = lst[0]
R["n_join_unmatched_problems"] = n_unm if HAVE_RES else NAN
if R["results_one_to_many"] == 1:
    print("results.csv is one-to-many per (Environment, run): no Reward used until the lab head decides")

# ---------------------------------------------------------------------------
# Server logs (sections 6, 1.5, 19 steps ii and iii, Gate T, R7)
# ---------------------------------------------------------------------------
DEC = json.JSONDecoder()


def json_parts(line):
    parts, i = [], line.find("{")
    while i != -1:
        try:
            obj, end = DEC.raw_decode(line, i)
        except json.JSONDecodeError:
            i = line.find("{", i + 1)
            continue
        if isinstance(obj, dict):
            parts.append(obj)
        i = line.find("{", end)
    return parts


def find_key(obj, key):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                yield v
            yield from find_key(v, key)
    elif isinstance(obj, list):
        for v in obj:
            yield from find_key(v, key)


def line_env(line):
    codes = [c for c in ENV_CODES if c in line]
    return codes[0] if len(codes) == 1 else None


LOGS = []   # parsed logs of analysed variants
TOK_IN, TOK_OUT, TOK_SUM = {}, {}, {}
unassign_usage = {m: 0 for m in VENDORS}
SETUP["server_logs"] = []
for disp, inner, load in log_members:
    gv, gm, gmod, grun = path_groups(inner)
    SETUP["server_logs"].append(dict(path=disp, variant=gv, vendor=gm, model=gmod, run=grun))
    if gv not in VCODE_OF or gm is None or grun is None:
        print(f"server log not analysed (variant or groups): {disp}")
        continue
    vc = VCODE_OF[gv]
    text = load().decode("utf-8", errors="replace")
    parts, http, hosts = [], 0, set()
    for line in text.splitlines():
        env = line_env(line)
        prob = RUNENV_TO_PROB.get((grun, env)) if env is not None else None
        if "action_took" in line or "is_finished" in line:
            for part in json_parts(line):
                has_a = any(True for _ in find_key(part, "action_took"))
                fins = list(find_key(part, "is_finished"))
                is_f = any(v is True or (isinstance(v, str) and v.lower() == "true") for v in fins)
                if has_a or fins:
                    parts.append((prob, has_a, is_f))
        if USAGE_RE.search(line):
            if prob is None:
                unassign_usage[gm] += 1
            else:
                k = (vc, gm, prob)
                ins = [int(x[1]) for x in TOK_IN_RE.findall(line)]
                outs = [int(x[1]) for x in TOK_OUT_RE.findall(line)]
                if ins:
                    TOK_IN[k] = True
                if outs:
                    TOK_OUT[k] = True
                TOK_SUM[k] = TOK_SUM.get(k, 0) + sum(ins) + sum(outs)
        mh = HTTP_RE.search(line)
        if mh:
            http += 1
            hosts.add(mh.group(3))
    LOGS.append(dict(vc=vc, vendor=gm, run=grun, path=disp, parts=parts, http=http, hosts=sorted(hosts)))
    print(f"log {disp}: parts {len(parts)}, action parts {sum(1 for x in parts if x[1])}, "
          f"is_finished true {sum(1 for x in parts if x[2])}, http lines {http}, hosts {sorted(hosts)}")

# Gate T content scan (every content field of analysed trajectories)
an_recs = recs[recs["variant"].isin([VA_NAME, VR_NAME])]
for (v, m, p), sub in an_recs.groupby(["variant", "vendor", "problem"]):
    k = (VCODE_OF[v], m, p)
    for c in sub["content"]:
        if not USAGE_RE.search(c):
            continue
        ins = [int(x[1]) for x in TOK_IN_RE.findall(c)]
        outs = [int(x[1]) for x in TOK_OUT_RE.findall(c)]
        if ins:
            TOK_IN[k] = True
        if outs:
            TOK_OUT[k] = True
        TOK_SUM[k] = TOK_SUM.get(k, 0) + sum(ins) + sum(outs)

# Gate T is tested only if server logs are mounted (lab head r20261114101909-659f0c).
# Without logs: "Gate T not tested", every Gate T number is not estimable, and the
# decision 144 branch ("no billed tokens") must not fire.
R["gate_t_tested"] = int(HAVE_LOGS)
R["n_gate_t_unassignable_lines"] = sum(unassign_usage.values()) if HAVE_LOGS else NAN
gate_vendor = {}
for m in VENDORS:
    R[f"n_gate_t_unassignable_lines_{m}"] = unassign_usage[m] if HAVE_LOGS else NAN
    keys = [k for k, tr in TR.items() if k[1] == m and tr["present"]]
    if HAVE_LOGS:
        gate_vendor[m] = int(len(keys) > 0 and all(TOK_IN.get(k) and TOK_OUT.get(k) for k in keys)
                             and unassign_usage[m] == 0)
    else:
        gate_vendor[m] = NAN
    R[f"gate_t_pass_{m}"] = gate_vendor[m]
R["gate_t_pass"] = int(all(v == 1 for v in gate_vendor.values())) if HAVE_LOGS else NAN
R["n_gate_t_content_usage_trajectories"] = len(TOK_SUM)   # descriptive: content-field scan hits
print(f"Gate T {'tested' if HAVE_LOGS else 'NOT TESTED (raw store members not mounted)'}; "
      f"per vendor: {gate_vendor}; unassignable usage lines: {unassign_usage}")

# episodes (step ii)
ep_counts = []
for lg in LOGS:
    per = {}
    for prob, a, f in lg["parts"]:
        if prob is not None:
            per[prob] = per.get(prob, 0) + int(f)
    ep_counts += list(per.values())
R["n_is_finished_parts_per_episode_max"] = max(ep_counts) if ep_counts else NAN

# split per problem for va anthropic and openai
va_ao_logs = [lg for lg in LOGS if lg["vc"] == "va" and lg["vendor"] in ("anthropic", "openai")]
act_parts_all = [x for lg in va_ao_logs for x in lg["parts"] if x[1]]
SPLIT = (all(any(lg["vendor"] == m for lg in va_ao_logs) for m in ("anthropic", "openai"))
         and len(act_parts_all) > 0 and all(x[0] is not None for x in act_parts_all))
R["harness_split_per_problem"] = int(SPLIT) if HAVE_LOGS else NAN
print(f"server log split per problem: {SPLIT}")
A_PROB = {}
A_RUN = {}
for lg in va_ao_logs:
    A_RUN[lg["vendor"]] = A_RUN.get(lg["vendor"], 0) + sum(1 for x in lg["parts"] if x[1])
    for prob, a, f in lg["parts"]:
        if a and prob is not None:
            A_PROB[(lg["vendor"], prob)] = A_PROB.get((lg["vendor"], prob), 0) + 1

# censoring (plan 1.5)
CENS = set()          # per-trajectory censored flags (split case)
cens_run_type = {}    # (vendor, type) -> run-level count
for m in ("anthropic", "openai"):
    logs_m = [lg for lg in va_ao_logs if lg["vendor"] == m]
    if SPLIT:
        last = {}
        for lg in sorted(logs_m, key=lambda z: z["path"]):
            for prob, a, f in lg["parts"]:
                if prob is not None:
                    last[prob] = f
        n_c = 0
        for p in PROBS:
            if TR[("va", m, p)]["present"] and not last.get(p, False):
                CENS.add(("va", m, p))
                n_c += 1
        R[f"n_censored_{m}_va"] = n_c
    else:
        valid = not (fin(R["n_is_finished_parts_per_episode_max"]) and R["n_is_finished_parts_per_episode_max"] > 1)
        total, ok = 0, valid and len(logs_m) > 0
        for t in TYPES:
            lt = [lg for lg in logs_m if type_of(lg["run"]) == t]
            if not lt:
                ok = False
                continue
            n_ne = sum(1 for p in PROBS_T[t] if TR[("va", m, p)]["present"])
            n_f = sum(1 for lg in lt for x in lg["parts"] if x[2])
            cens_run_type[(m, t)] = max(n_ne - n_f, 0)
            total += cens_run_type[(m, t)]
        R[f"n_censored_{m}_va"] = total if ok else NAN
        if not ok:
            cens_run_type = {k: v for k, v in cens_run_type.items() if k[0] != m}
print(f"censored (va): anthropic {R['n_censored_anthropic_va']}, openai {R['n_censored_openai_va']} "
      f"({'per problem' if SPLIT else 'run level or not checkable'})")

# cap pile-up
PILE = set()
for m in VENDORS:
    for vc in VCODES:
        ks = [(vc, m, p) for p in PROBS if TR[(vc, m, p)]["present"]]
        if not ks:
            continue
        mx = max(TR[k]["S"] for k in ks)
        top = [k for k in ks if TR[k]["S"] == mx]
        if len(top) >= 3:
            PILE.update(top)
R["n_cap_pileup"] = len(PILE)

# cells with more than half censored (vendor x variant x type): no ratio
DROP_PRIMARY = set()
n_cells_dropped = 0
for m in VENDORS:
    for vc in VCODES:
        for t in TYPES:
            ks = [(vc, m, p) for p in PROBS_T[t] if TR[(vc, m, p)]["present"]]
            if not ks:
                continue
            flagged = sum(1 for k in ks if k in CENS or k in PILE)
            run_level = cens_run_type.get((m, t), 0) if (vc == "va" and not SPLIT) else 0
            n_cens = max(flagged, run_level)
            if n_cens > len(ks) / 2:
                DROP_PRIMARY.update(ks)
                n_cells_dropped += 1
R["n_cells_dropped_censored"] = n_cells_dropped
print(f"vendor x variant x type cells with more than half censored (no ratio): {n_cells_dropped}")

# truncation (plan 1.4)
TRUNC = set()
for m in VENDORS:
    for vc in VCODES:
        a = (m, vc) in TRUNC_RULE_A
        b = R[f"s_nearzero_share_{m}_{vc}"] > 0.25
        c = any(sum(1 for p in PROBS_T[t] if TR[(vc, m, p)]["present"]) < 6 for t in TYPES)
        if a or b or c:
            TRUNC.add((m, vc))
        print(f"truncation {m} {vc}: rule a {a}, rule b {b}, rule c {c}")
R["n_truncated_cells"] = len(TRUNC)
SETUP["truncated_cells"] = sorted(f"{m}|{vc}" for m, vc in TRUNC)

# ---------------------------------------------------------------------------
# Helpers: log tables, pair values, summaries
# ---------------------------------------------------------------------------


def build_L(value="S", drop=frozenset(), log1p=False):
    L = {}
    for k, tr in TR.items():
        v = tr[value]
        if k in drop:
            L[k] = NAN
        elif log1p:
            L[k] = float(np.log1p(v))
        else:
            L[k] = float(np.log(v)) if v > 0 else NAN
    return L


def lr_pv(L, X, Y, vc, probs):
    out = {}
    for p in probs:
        a, b = L[(vc, X, p)], L[(vc, Y, p)]
        if fin(a) and fin(b):
            out[p] = a - b
    return out


def dp(L, X, Y, probs, variants=VCODES):
    out = {}
    for p in probs:
        vals = [L[(vc, X, p)] - L[(vc, Y, p)] for vc in variants
                if fin(L[(vc, X, p)]) and fin(L[(vc, Y, p)])]
        if vals:
            out[p] = float(np.mean(vals))
    return out


def env_means(vals):
    groups = {}
    for p, x in vals.items():
        groups.setdefault(PENV[p], []).append(x)
    return np.array([np.mean(groups[e]) for e in sorted(groups)], dtype=float)


def walsh(x):
    n = len(x)
    return np.sort(np.array([(x[i] + x[j]) / 2.0 for i in range(n) for j in range(i, n)]))


def exact_c(n, tail):
    counts = np.zeros(n * (n + 1) // 2 + 1)
    counts[0] = 1.0
    for r in range(1, n + 1):
        new = counts.copy()
        new[r:] += counts[:-r]
        counts = new
    cdf = np.cumsum(counts) / 2.0 ** n
    c = 0
    while c + 1 <= len(cdf) and cdf[c] <= tail:   # P(T <= (c+1)-1) <= tail
        c += 1
    return c


def summary(x, plain_t=False):
    """Plan section 4: t on the values, or exact Wilcoxon / HL / Walsh CI on fallback."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    out = dict(n=n, point=NAN, lo95=NAN, hi95=NAN, lo90=NAN, hi90=NAN, p=NAN, method=NAN,
               shapiro_p=NAN, max_abs_z=NAN)
    if n < 3:
        if n >= 1:
            out["point"] = float(np.mean(x)) if plain_t else NAN
        return out
    sd = float(np.std(x, ddof=1))
    if sd == 0:
        out["point"], out["method"] = float(np.mean(x)), 0
        return out
    out["shapiro_p"] = float(stats.shapiro(x).pvalue)
    out["max_abs_z"] = float(np.max(np.abs(x - x.mean()) / sd))
    fail = (out["shapiro_p"] < 0.05 or out["max_abs_z"] > 3) and not plain_t
    if not fail:
        m, se = float(np.mean(x)), sd / np.sqrt(n)
        q95, q90 = stats.t.ppf(0.975, n - 1), stats.t.ppf(0.95, n - 1)
        out.update(point=m, lo95=m - q95 * se, hi95=m + q95 * se, lo90=m - q90 * se, hi90=m + q90 * se,
                   p=float(2 * stats.t.sf(abs(m / se), n - 1)), method=0)
    else:
        w = walsh(x)
        N = len(w)
        out["point"], out["method"] = float(np.median(w)), 1
        c95, c90 = exact_c(n, 0.025), exact_c(n, 0.05)
        if c95 >= 1:
            out["lo95"], out["hi95"] = float(w[c95 - 1]), float(w[N - c95])
        if c90 >= 1:
            out["lo90"], out["hi90"] = float(w[c90 - 1]), float(w[N - c90])
        try:
            out["p"] = float(stats.wilcoxon(x, zero_method="wilcox", method="exact").pvalue)
        except ValueError as e:
            print(f"wilcoxon failed: {e}")
    return out


def bh(ps):
    ps = np.asarray(ps, dtype=float)
    out = np.full(len(ps), NAN)
    ok = np.isfinite(ps)
    p = ps[ok]
    m = len(p)
    if m == 0:
        return out
    order = np.argsort(p)
    ranked = p[order] * m / np.arange(1, m + 1)
    adj = np.minimum(np.minimum.accumulate(ranked[::-1])[::-1], 1.0)
    res = np.empty(m)
    res[order] = adj
    out[ok] = res
    return out


def holm(ps):
    ps = np.asarray(ps, dtype=float)
    out = np.full(len(ps), NAN)
    ok = np.isfinite(ps)
    p = ps[ok]
    m = len(p)
    if m == 0:
        return out
    order = np.argsort(p)
    adj = np.minimum(np.maximum.accumulate(p[order] * (m - np.arange(m))), 1.0)
    res = np.empty(m)
    res[order] = adj
    out[ok] = res
    return out


L_PRIM = build_L("S", DROP_PRIMARY)

# ---------------------------------------------------------------------------
# 4. Null model first (plan section 5)
# ---------------------------------------------------------------------------
dp_ao = dp(L_PRIM, "anthropic", "openai", PROBS)
em_ao = env_means(dp_ao)
n_em = len(em_ao)
if n_em >= 1:
    obs = abs(float(np.mean(em_ao)))
    if ENV_OK:
        signs = np.array(list(itertools.product([1.0, -1.0], repeat=n_em)))
        flips = np.abs(signs @ em_ao / n_em)
        R["h1_null_p_signflip"] = float(np.mean(flips >= obs - 1e-12))
    else:
        rng = np.random.default_rng(SEED)
        signs = rng.choice([-1.0, 1.0], size=(N_PERM, n_em))
        cnt = int(np.sum(np.abs(signs @ em_ao / n_em) >= obs - 1e-12))
        R["h1_null_p_signflip"] = (1 + cnt) / (1 + N_PERM)
else:
    R["h1_null_p_signflip"] = NAN

if np.isfinite(SANDBOX_S) and time.time() - T0 > SANDBOX_S - 120:
    raise RuntimeError("not enough sandbox time left for the permutation null; stopping before it")
omni = []
for p in PROBS:
    for vc in VCODES:
        row = [L_PRIM[(vc, m, p)] for m in VENDORS]
        if all(fin(x) for x in row):
            omni.append(row)
omni = np.array(omni, dtype=float)
R["n_omnibus_cells"] = len(omni)
if len(omni) >= 2:
    stat_obs = float(np.var(omni.mean(axis=0)))
    rng = np.random.default_rng(SEED)
    idx = np.argsort(rng.random((N_PERM, len(omni), 3)), axis=2)
    perm = np.take_along_axis(np.broadcast_to(omni, (N_PERM, len(omni), 3)), idx, axis=2)
    stat_perm = perm.mean(axis=1).var(axis=1)
    R["h1_omnibus_perm_p"] = (1 + int(np.sum(stat_perm >= stat_obs - 1e-12))) / (1 + N_PERM)
else:
    R["h1_omnibus_perm_p"] = NAN

fr_cols = [[], [], []]
for p in PROBS:
    vcs = [vc for vc in VCODES if all(fin(L_PRIM[(vc, m, p)]) for m in VENDORS)]
    if vcs:
        for i, m in enumerate(VENDORS):
            fr_cols[i].append(float(np.mean([L_PRIM[(vc, m, p)] for vc in vcs])))
R["n_friedman_blocks"] = len(fr_cols[0])
R["h1_friedman_p"] = (float(stats.friedmanchisquare(*fr_cols).pvalue) if len(fr_cols[0]) >= 2 else NAN)

null_out = {k: R[k] for k in ["h1_null_p_signflip", "h1_omnibus_perm_p", "h1_friedman_p"]}
with open(os.path.join(OUT, "null_model.json"), "w") as fh:
    json.dump({k: (v if fin(v) else None) for k, v in null_out.items()}, fh, indent=2)
print("null model:", null_out)

# ---------------------------------------------------------------------------
# 5-6. Main tests: H1 pooled (F1), falsification
# ---------------------------------------------------------------------------
R["n_h1_pairs"] = len(dp_ao)
R["n_h1_clusters"] = n_em
pooled = {}
for code, (X, Y) in PAIRS.items():
    pooled[code] = summary(env_means(dp(L_PRIM, X, Y, PROBS)))
s = pooled["ao"]
R["h1_log_ratio_ao"] = s["point"]
R["h1_ratio_ao"] = float(np.exp(s["point"])) if fin(s["point"]) else NAN
R["h1_ci_low"], R["h1_ci_high"] = s["lo95"], s["hi95"]
R["h1_ci90_low"], R["h1_ci90_high"] = s["lo90"], s["hi90"]
R["h1_p"] = s["p"]
R["h1_method"] = s["method"]
R["h1_shapiro_p"], R["h1_max_abs_z"] = s["shapiro_p"], s["max_abs_z"]
R["h1_log_ratio_ao_problem_mean"] = float(np.mean(list(dp_ao.values()))) if dp_ao else NAN
for code in ("ag", "go"):
    s = pooled[code]
    R[f"h1_log_ratio_{code}"] = s["point"]
    R[f"h1_{code}_ci_low"], R[f"h1_{code}_ci_high"] = s["lo95"], s["hi95"]
    R[f"h1_{code}_p"], R[f"h1_{code}_method"] = s["p"], s["method"]
    R[f"h1_{code}_shapiro_p"], R[f"h1_{code}_max_abs_z"] = s["shapiro_p"], s["max_abs_z"]
    R[f"h1_{code}_n_clusters"] = s["n"]
f1 = [pooled[c]["p"] for c in ("ao", "ag", "go")]
f1_bh, f1_holm = bh(f1), holm(f1)
R["h1_p_adj"], R["h1_ag_p_adj"], R["h1_go_p_adj"] = (float(x) for x in f1_bh)
R["h1_p_holm"], R["h1_ag_p_holm"], R["h1_go_p_holm"] = (float(x) for x in f1_holm)
if fin(R["h1_ci90_low"]) and fin(R["h1_ci90_high"]):
    R["falsification_stat"] = max(abs(R["h1_ci90_low"]), abs(R["h1_ci90_high"]))
    R["h1_falsified"] = int(R["falsification_stat"] < BOUND)
else:
    R["falsification_stat"], R["h1_falsified"] = NAN, NAN

vals = np.array(list(dp_ao.values()), dtype=float)
R["h1_ao_dp_q25"] = float(np.percentile(vals, 25)) if len(vals) else NAN
R["h1_ao_dp_median"] = float(np.median(vals)) if len(vals) else NAN
R["h1_ao_dp_q75"] = float(np.percentile(vals, 75)) if len(vals) else NAN
R["h1_ao_share_pos"] = float(np.mean(vals > 0)) if len(vals) else NAN

# ---------------------------------------------------------------------------
# Per type (F2), per variant (F3), heterogeneity (F4), H3
# ---------------------------------------------------------------------------
f2_names, f2_p = [], []
for code, (X, Y) in PAIRS.items():
    for t in TYPES:
        s = summary(list(dp(L_PRIM, X, Y, PROBS_T[t]).values()))
        nm = f"h1_{code}_{t}"
        R[f"{nm}_log_ratio"], R[f"{nm}_ci_low"], R[f"{nm}_ci_high"] = s["point"], s["lo95"], s["hi95"]
        R[f"{nm}_p"], R[f"{nm}_method"], R[f"{nm}_n"] = s["p"], s["method"], s["n"]
        f2_names.append(nm)
        f2_p.append(s["p"])
for nm, a in zip(f2_names, bh(f2_p)):
    R[f"{nm}_p_adj"] = float(a)

f3_names, f3_p = [], []
for code, (X, Y) in PAIRS.items():
    for vc in VCODES:
        s = summary(env_means(lr_pv(L_PRIM, X, Y, vc, PROBS)))
        nm = f"h1_{code}_{vc}"
        R[f"{nm}_log_ratio"], R[f"{nm}_ci_low"], R[f"{nm}_ci_high"] = s["point"], s["lo95"], s["hi95"]
        R[f"{nm}_p"], R[f"{nm}_method"], R[f"{nm}_n"] = s["p"], s["method"], s["n"]
        f3_names.append(nm)
        f3_p.append(s["p"])
for nm, a in zip(f3_names, bh(f3_p)):
    R[f"{nm}_p_adj"] = float(a)


def het_type(L, X, Y):
    d = dp(L, X, Y, PROBS)
    out = dict(p=NAN, method=NAN, shapiro=NAN, sph=NAN)
    if ENV_OK:
        rows = []
        for e in ENVS:
            vv = {PTYPE[p]: d[p] for p in PROBS if PENV[p] == e and p in d}
            if len(vv) == 3:
                rows.append([vv[t] for t in TYPES])
        if len(rows) < 3:
            return out
        M = np.array(rows, dtype=float)
        resid = M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()
        out["shapiro"] = float(stats.shapiro(resid.ravel()).pvalue)
        vs = [np.var(M[:, i] - M[:, j], ddof=1) for i, j in [(0, 1), (0, 2), (1, 2)]]
        out["sph"] = float(max(vs) / min(vs)) if min(vs) > 0 else float("inf")
        if out["shapiro"] >= 0.05 and out["sph"] <= 4:
            from statsmodels.stats.anova import AnovaRM
            long = pd.DataFrame([dict(env=i, ctype=t, d=M[i, j]) for i in range(len(M))
                                 for j, t in enumerate(TYPES)])
            res = AnovaRM(long, depvar="d", subject="env", within=["ctype"]).fit()
            out["p"], out["method"] = float(res.anova_table["Pr > F"].iloc[0]), 0
        else:
            out["p"], out["method"] = float(stats.friedmanchisquare(M[:, 0], M[:, 1], M[:, 2]).pvalue), 1
    else:
        grp = [np.array([d[p] for p in PROBS_T[t] if p in d]) for t in TYPES]
        if min(len(x) for x in grp) < 2:
            return out
        resid = np.concatenate([x - x.mean() for x in grp])
        out["shapiro"] = float(stats.shapiro(resid).pvalue)
        lev = float(stats.levene(*grp).pvalue)
        if out["shapiro"] >= 0.05 and lev >= 0.05:
            out["p"], out["method"] = float(stats.f_oneway(*grp).pvalue), 0
        else:
            out["p"], out["method"] = float(stats.kruskal(*grp).pvalue), 1
    return out


def e_vals(L, X, Y, probs):
    a, b = lr_pv(L, X, Y, "va", probs), lr_pv(L, X, Y, "vr", probs)
    return {p: a[p] - b[p] for p in probs if p in a and p in b}


f4_names, f4_p = [], []
for code, (X, Y) in PAIRS.items():
    h = het_type(L_PRIM, X, Y)
    R[f"h1_{code}_het_type_p"], R[f"h1_{code}_het_type_method"] = h["p"], h["method"]
    R[f"h1_{code}_het_type_shapiro_p"] = h["shapiro"]
    R[f"h1_{code}_het_type_sphericity_ratio"] = h["sph"] if fin(h["sph"]) else NAN
    s = summary(env_means(e_vals(L_PRIM, X, Y, PROBS)))
    R[f"h1_{code}_het_variant_p"], R[f"h1_{code}_het_variant_method"] = s["p"], s["method"]
    R[f"h3_{code}_var_diff"] = s["point"]
    R[f"h3_{code}_var_diff_ci90_low"], R[f"h3_{code}_var_diff_ci90_high"] = s["lo90"], s["hi90"]
    R[f"h3_{code}_var_diff_ci_low"], R[f"h3_{code}_var_diff_ci_high"] = s["lo95"], s["hi95"]
    R[f"h3_{code}_n_clusters"] = s["n"]
    R[f"h3_{code}_holds"] = (int(abs(s["lo90"]) < BOUND and abs(s["hi90"]) < BOUND)
                             if fin(s["lo90"]) and fin(s["hi90"]) else NAN)
    f4_names += [f"h1_{code}_het_type_p", f"h1_{code}_het_variant_p"]
    f4_p += [h["p"], s["p"]]
f4_adj = bh(f4_p)
for nm, a in zip(f4_names, f4_adj):
    R[f"{nm}_adj"] = float(a)
R["h1_het_p_adj_max"] = float(np.nanmax(f4_adj)) if np.isfinite(f4_adj).any() else NAN

# ---------------------------------------------------------------------------
# Noise floor (plan section 9)
# ---------------------------------------------------------------------------
rep = {m: [] for m in VENDORS}
if R["mfp_hash_ok"] == 1:
    L_raw = build_L("S")
    for m in VENDORS:
        for p in PROBS_T["mfp"]:
            a, b = L_raw[("va", m, p)], L_raw[("vr", m, p)]
            if fin(a) and fin(b):
                rep[m].append(a - b)
allrep = np.array([x for m in VENDORS for x in rep[m]], dtype=float)
R["rep_n_pairs"] = len(allrep) if R["mfp_hash_ok"] == 1 else NAN
if R["mfp_hash_ok"] == 1 and len(allrep) >= 1:
    n = len(allrep)
    rms = float(np.sqrt(np.mean(allrep ** 2)))
    R["rep_rms_log"] = rms
    R["rep_rms_log_ci_low"] = float(np.sqrt(n * rms ** 2 / stats.chi2.ppf(0.975, n)))
    R["rep_rms_log_ci_high"] = float(np.sqrt(n * rms ** 2 / stats.chi2.ppf(0.025, n)))
    for m in VENDORS:
        R[f"rep_rms_log_{m}"] = float(np.sqrt(np.mean(np.square(rep[m])))) if rep[m] else NAN
    R["noise_floor_hw_pooled"] = (1.96 * rms / np.sqrt(2 * R["n_h1_pairs"])) if R["n_h1_pairs"] else NAN
    R["noise_floor_hw_type"] = 1.96 * rms / np.sqrt(2 * 8)
    R["noise_floor_hw_variant"] = (1.96 * rms / np.sqrt(R["n_h1_pairs"])) if R["n_h1_pairs"] else NAN
else:
    for k in ["rep_rms_log", "rep_rms_log_ci_low", "rep_rms_log_ci_high", "rep_rms_log_anthropic",
              "rep_rms_log_google", "rep_rms_log_openai", "noise_floor_hw_pooled",
              "noise_floor_hw_type", "noise_floor_hw_variant"]:
        R[k] = NAN

# ---------------------------------------------------------------------------
# Harness check, artefact rule, H4 (plan sections 6 and 7)
# ---------------------------------------------------------------------------
logs_exist = {m: any(lg["vendor"] == m for lg in va_ao_logs) for m in ("anthropic", "openai")}
ne_set = {m: {p for p in PROBS if TR[("va", m, p)]["present"]} for m in ("anthropic", "openai")}
if SPLIT:
    comp = sorted(ne_set["anthropic"] & ne_set["openai"])
    A = {m: sum(A_PROB.get((m, p), 0) for p in comp) for m in ("anthropic", "openai")}
    T = {m: sum(TR[("va", m, p)]["S"] for p in comp) for m in ("anthropic", "openai")}
    ntr = {m: len(comp) for m in ("anthropic", "openai")}
    coverage_differs = 0
else:
    A = {m: (A_RUN.get(m, 0) if logs_exist[m] else NAN) for m in ("anthropic", "openai")}
    T = {m: sum(TR[("va", m, p)]["S"] for p in ne_set[m]) for m in ("anthropic", "openai")}
    ntr = {m: len(ne_set[m]) for m in ("anthropic", "openai")}
    coverage_differs = int(ne_set["anthropic"] != ne_set["openai"])
R["artefact_coverage_differs"] = coverage_differs if all(logs_exist.values()) else NAN
for m in ("anthropic", "openai"):
    R[f"harness_n_traj_{m}_va"] = ntr[m]
    R[f"harness_actions_total_{m}_va"] = A[m]
    R[f"act_per_asst_{m}_va"] = (A[m] / T[m]) if (fin(A[m]) and T[m] > 0) else NAN
ok_tot = all(fin(A[m]) and A[m] > 0 and T[m] > 0 for m in ("anthropic", "openai"))
R["act_total_log_ratio_ao_va"] = float(np.log(A["anthropic"] / A["openai"])) if ok_tot else NAN
R["asst_total_log_ratio_ao_va"] = float(np.log(T["anthropic"] / T["openai"])) if ok_tot else NAN
R["act_ratio_ao_va"] = (float(np.exp(R["act_total_log_ratio_ao_va"] - R["asst_total_log_ratio_ao_va"]))
                        if ok_tot else NAN)
if ok_tot and coverage_differs == 0:
    R["artefact_flag"] = int(abs(R["act_total_log_ratio_ao_va"]) <= ART_CUT
                             and abs(R["asst_total_log_ratio_ao_va"]) > ART_CUT)
else:
    R["artefact_flag"] = NAN   # not computable, or "coverage differs, not interpretable"

q = {}
n_q_left_out = 0
if SPLIT:
    for p in sorted(ne_set["anthropic"] & ne_set["openai"]):
        aa, ao_ = A_PROB.get(("anthropic", p), 0), A_PROB.get(("openai", p), 0)
        if aa > 0 and ao_ > 0:
            q[p] = (np.log(aa / TR[("va", "anthropic", p)]["S"])
                    - np.log(ao_ / TR[("va", "openai", p)]["S"]))
        else:
            n_q_left_out += 1
R["h4_n_problems_left_out_zero_actions"] = n_q_left_out if SPLIT else NAN
qe = env_means(q) if q else np.array([])
# Plan: 0 if the log cannot be split per problem; not estimable if no log is mounted.
R["h4_n_clusters"] = len(qe) if HAVE_LOGS else NAN
s4 = summary(qe)
R["h4_log_act_per_asst_ao"] = s4["point"]
R["h4_ci90_low"], R["h4_ci90_high"] = s4["lo90"], s4["hi90"]
R["h4_method"] = s4["method"]
R["h4_holds"] = (int(abs(s4["lo90"]) < BOUND and abs(s4["hi90"]) < BOUND)
                 if fin(s4["lo90"]) and fin(s4["hi90"]) else NAN)

# ---------------------------------------------------------------------------
# Reward branch: LOTO labels, H2 (F5), score gaps (plan 10.1 to 10.3)
# ---------------------------------------------------------------------------
reward_types = []
for t in TYPES:
    if all(sum(1 for p in PROBS_T[t] if (vc, m, p) in REWARD) >= 6 for m in VENDORS for vc in VCODES):
        reward_types.append(t)
R["n_reward_types"] = len(reward_types) if HAVE_RES else NAN
print(f"types with Reward: {reward_types} (Branch A); others Branch B")
REWARD_P = {}
for m in VENDORS:
    for p in PROBS:
        rv = [REWARD[(vc, m, p)] for vc in VCODES if (vc, m, p) in REWARD]
        if rv:
            REWARD_P[(m, p)] = float(np.mean(rv))
thr = (5.0 if any(v > 1 for v in REWARD.values()) else 0.05) if REWARD else NAN
R["reward_tie_threshold"] = thr


def loto(t, drop_env=None):
    means = {}
    for m in VENDORS:
        vv = [REWARD_P[(m, p)] for tt in TYPES if tt != t for p in PROBS_T[tt]
              if (m, p) in REWARD_P and PENV[p] != drop_env]
        means[m] = float(np.mean(vv)) if vv else NAN
    return means


def label(means):
    if not all(fin(v) for v in means.values()):
        return None
    lo = min(VENDORS, key=lambda m: means[m])
    hi = max(VENDORS, key=lambda m: means[m])
    weak = lo if all(means[o] - means[lo] >= thr for o in VENDORS if o != lo) else None
    strong = hi if all(means[hi] - means[o] >= thr for o in VENDORS if o != hi) else None
    if weak is None or strong is None:
        return None
    return (weak, strong)


stable = {}
for t in TYPES:
    full = loto(t) if t in reward_types else None
    for m in VENDORS:
        R[f"loto_reward_{m}_{t}"] = full[m] if full else NAN
    if full is None:
        continue
    lab = label(full)
    if lab is not None and all(label(loto(t, e)) == lab for e in ENVS):
        stable[t] = lab
R["n_h2_stable_types"] = len(stable) if reward_types else NAN
print(f"H2 stable labels: {stable}")
f5_names, f5_p = [], []
for t in TYPES:
    if t in stable:
        w, st = stable[t]
        s = summary(list(dp(L_PRIM, w, st, PROBS_T[t]).values()))
        f5_names.append(f"h2_{t}")
        f5_p.append(s["p"])
    else:
        s = summary([])
    R[f"h2_log_ratio_ws_{t}"], R[f"h2_{t}_ci_low"], R[f"h2_{t}_ci_high"] = s["point"], s["lo95"], s["hi95"]
    R[f"h2_{t}_p"] = s["p"]
labs = set(stable.values())
if len(stable) >= 2 and len(labs) == 1:
    w, st = labs.pop()
    probs = [p for t in stable for p in PROBS_T[t]]
    s = summary(env_means(dp(L_PRIM, w, st, probs)))
    f5_names.append("h2_pooled")
    f5_p.append(s["p"])
else:
    s = summary([])
R["h2_log_ratio_ws"], R["h2_ci_low"], R["h2_ci_high"], R["h2_p"] = s["point"], s["lo95"], s["hi95"], s["p"]
adj5 = dict(zip(f5_names, bh(f5_p)))
for t in TYPES:
    R[f"h2_{t}_p_adj"] = float(adj5.get(f"h2_{t}", NAN))
R["h2_p_adj"] = float(adj5.get("h2_pooled", NAN))

for code, (X, Y) in PAIRS.items():
    probs = [p for t in reward_types for p in PROBS_T[t]]
    diff = {p: REWARD_P[(X, p)] - REWARD_P[(Y, p)] for p in probs if (X, p) in REWARD_P and (Y, p) in REWARD_P}
    s = summary(env_means(diff), plain_t=True) if diff else summary([])
    R[f"gap_{code}_reward"], R[f"gap_{code}_reward_ci_low"], R[f"gap_{code}_reward_ci_high"] = \
        s["point"], s["lo95"], s["hi95"]
    for t in TYPES:
        dd = [diff[p] for p in PROBS_T[t] if p in diff] if t in reward_types else []
        R[f"gap_{code}_{t}"] = float(np.mean(dd)) if dd else NAN

# ---------------------------------------------------------------------------
# Gate T branch (plan 10.4)
# ---------------------------------------------------------------------------
if R["gate_t_pass"] == 1:
    TR_TOK = {k: TOK_SUM.get(k, 0) for k in TR}
    L_tok = {k: (float(np.log(v)) if v > 0 and TR[k]["present"] else NAN) for k, v in TR_TOK.items()}
    s = summary(env_means(dp(L_tok, "anthropic", "openai", PROBS)))
    R["t_log_ratio_ao_tokens"], R["t_ci_low"], R["t_ci_high"] = s["point"], s["lo95"], s["hi95"]
else:
    R["t_log_ratio_ao_tokens"], R["t_ci_low"], R["t_ci_high"] = NAN, NAN, NAN
for m in VENDORS:
    R[f"cost_median_{m}"] = NAN   # dated official prices are not in the sandbox (see deviations)

# ---------------------------------------------------------------------------
# 9. Robustness R1 to R10
# ---------------------------------------------------------------------------
# R1 MixedLM
import statsmodels.formula.api as smf
rows = [dict(problem=p, vendor=m, variant=vc, ctype=PTYPE[p], y=L_PRIM[(vc, m, p)])
        for (vc, m, p) in TR if fin(L_PRIM[(vc, m, p)])]
dfm = pd.DataFrame(rows)
R["rob_mixedlm_ao"] = R["rob_mixedlm_ao_ci_low"] = R["rob_mixedlm_ao_ci_high"] = NAN
R["rob_mixedlm_converged"] = 0
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = smf.mixedlm("y ~ C(vendor)*C(variant) + C(ctype)", dfm, groups=dfm["problem"]).fit(reml=True)
    R["rob_mixedlm_converged"] = int(bool(fit.converged))
    if fit.converged:
        fe = fit.fe_params
        cov = fit.cov_params().loc[fe.index, fe.index]
        c = pd.Series(0.0, index=fe.index)
        c["C(vendor)[T.openai]"] = -1.0
        c["C(vendor)[T.openai]:C(variant)[T.vr]"] = -0.5
        est = float(c @ fe)
        se = float(np.sqrt(c.values @ cov.values @ c.values))
        R["rob_mixedlm_ao"] = est
        R["rob_mixedlm_ao_ci_low"], R["rob_mixedlm_ao_ci_high"] = est - 1.959963984540054 * se, est + 1.959963984540054 * se
    else:
        print("R1 MixedLM did not converge: no number")
except (np.linalg.LinAlgError, ValueError) as e:
    print(f"R1 MixedLM failed: {e}")

# R2 ln(S+1), empties kept as 0
em = env_means(dp(build_L("S", DROP_PRIMARY, log1p=True), "anthropic", "openai", PROBS))
R["rob_log1p_ao"] = float(np.mean(em)) if len(em) else NAN

# R3 drop truncated cells
drop3 = set(DROP_PRIMARY) | {k for k in TR if (k[1], k[0]) in TRUNC}
L3 = build_L("S", frozenset(drop3))
for code in ("ag", "go"):
    X, Y = PAIRS[code]
    R[f"rob_no_trunc_{code}"] = summary(env_means(dp(L3, X, Y, PROBS)))["point"]

# R4 drop censored and cap pile-up
L4 = build_L("S", frozenset(set(DROP_PRIMARY) | CENS | PILE))
R["rob_no_censored_ao"] = summary(env_means(dp(L4, "anthropic", "openai", PROBS)))["point"]
R["rob_no_censored_per_problem_known"] = int(SPLIT) if HAVE_LOGS else NAN

# R5 problems as units
s5 = summary(list(dp_ao.values()), plain_t=True)
R["rob_problem_cluster_ao_ci_low"], R["rob_problem_cluster_ao_ci_high"] = s5["lo95"], s5["hi95"]

# R6 visible text proxy
em = env_means(dp(build_L("CH", DROP_PRIMARY), "anthropic", "openai", PROBS))
R["rob_chars_log_ratio_ao"] = float(np.mean(em)) if len(em) else NAN

# R7 HTTP request lines
http = {}
for lg in LOGS:
    http.setdefault((lg["vc"], lg["vendor"], lg["run"]), 0)
    http[(lg["vc"], lg["vendor"], lg["run"])] += lg["http"]
lr7 = []
for vc in VCODES:
    for rv in RUN_VALUES:
        a, o = http.get((vc, "anthropic", rv)), http.get((vc, "openai", rv))
        if a and o:
            lr7.append(np.log(a / o))
R["rob_http_log_ratio_ao"] = float(np.mean(lr7)) if lr7 else NAN
R["rob_http_n_runs"] = len(lr7) if HAVE_LOGS else NAN
all_hosts = sorted({h for lg in LOGS for h in lg["hosts"]})
R["rob_http_n_hosts"] = len(all_hosts) if HAVE_LOGS else NAN
SETUP["http_hosts"] = all_hosts
for m in VENDORS:
    keys_m = [k for k in http if k[1] == m]
    lines = sum(http[k] for k in keys_m)
    asst = sum(TR[(vc, m, p)]["S"] for (vc, mm, rv) in keys_m for p in PROBS
               if RUNENV_TO_PROB.get((rv, PENV[p])) == p)
    R[f"rob_http_lines_per_asst_{m}"] = (lines / asst) if (keys_m and asst > 0) else NAN
    R[f"rob_http_retries_{m}"] = (lines - asst) if keys_m else NAN

# R8 actions.json
ACT = {}
for disp, inner, load in act_members:
    gv, gm, gmod, grun = path_groups(inner)
    if gv not in VCODE_OF or gm is None:
        continue
    d = "/" + inner.rsplit("/", 1)[0]
    probs = [p for p in PROBS if d.endswith("/" + p)]
    if len(probs) != 1:
        continue
    try:
        obj = json.loads(load().decode("utf-8", errors="replace"))
    except json.JSONDecodeError:
        continue
    if isinstance(obj, list):
        ACT.setdefault((VCODE_OF[gv], gm, probs[0]), []).append(len(obj))
cells_with = {(k[1], k[0]) for k in ACT}
R8_OK = all((m, vc) in cells_with for m in VENDORS for vc in VCODES)
R["rob_actions_json_cells"] = len(cells_with) if HAVE_ACT else NAN
if R8_OK:
    L8 = {k: (float(np.log(np.mean(ACT[k]))) if k in ACT and np.mean(ACT[k]) > 0 and k not in DROP_PRIMARY
              else NAN) for k in TR}
    em = env_means(dp(L8, "anthropic", "openai", PROBS))
    R["rob_actions_json_log_ratio_ao"] = float(np.mean(em)) if len(em) else NAN
    for m in VENDORS:
        ks = [k for k in TR if k[1] == m and k in ACT and TR[k]["present"]]
        x = [np.mean(ACT[k]) for k in ks]
        y = [TR[k]["S"] for k in ks]
        R[f"rob_actions_json_rho_{m}"] = (float(stats.spearmanr(x, y).statistic)
                                         if len(ks) >= 3 and np.std(x) > 0 and np.std(y) > 0 else NAN)
else:
    R["rob_actions_json_log_ratio_ao"] = NAN
    for m in VENDORS:
        R[f"rob_actions_json_rho_{m}"] = NAN

# R9 variant agreement, non-MFP types
s9 = summary(env_means(e_vals(L_PRIM, "anthropic", "openai", PROBS_T["planning"] + PROBS_T["cd"])))
R["rob_nonmfp_ao_var_diff"] = s9["point"]

# R10 non-turn rows removed
L10 = build_L("S_turn", DROP_PRIMARY)
for code, (X, Y) in PAIRS.items():
    R[f"rob_nonturn_{code}"] = summary(env_means(dp(L10, X, Y, PROBS)))["point"]

# ---------------------------------------------------------------------------
# 10. Figure
# ---------------------------------------------------------------------------
fig_vals = [float(v) for v in dp_ao.values()]
if fig_vals:
    factoryplot.figure("h1_dp_ao_hist", "hist", x=fig_vals, labels=("Log step ratio per problem",),
                       n_inferential="n_h1_pairs",
                       title="anthropic/openai, per-problem ln ratio of assistant-message count "
                             "(harness artefacts not excluded), exploratory")

# ---------------------------------------------------------------------------
# 11. Results
# ---------------------------------------------------------------------------
PLAN_NAMES = ["n_units", "n_env", "n_traj", "n_traj_empty", "n_traj_near_zero", "n_nonturn_rows"]
PLAN_NAMES += [f"n_nonturn_{m}_{vc}" for m in VENDORS for vc in VCODES]
PLAN_NAMES += ["n_results_files", "n_results_rows", "results_rows_per_env_run_max", "results_one_to_many",
               "n_join_unmatched_results", "n_join_unmatched_problems", "n_reward_types",
               "n_is_finished_parts_per_episode_max", "n_gate_t_unassignable_lines", "gate_t_pass",
               "mfp_hash_ok", "n_truncated_cells", "n_h1_pairs", "n_h1_clusters", "h1_null_p_signflip",
               "h1_omnibus_perm_p", "h1_friedman_p", "h1_log_ratio_ao", "h1_log_ratio_ao_problem_mean",
               "h1_ratio_ao", "h1_ci_low", "h1_ci_high", "h1_ci90_low", "h1_ci90_high", "h1_p", "h1_p_adj",
               "h1_method", "falsification_stat", "h1_log_ratio_ag", "h1_ag_ci_low", "h1_ag_ci_high",
               "h1_ag_p_adj", "h1_log_ratio_go", "h1_go_ci_low", "h1_go_ci_high", "h1_go_p_adj",
               "h1_ao_dp_q25", "h1_ao_dp_median", "h1_ao_dp_q75", "h1_ao_share_pos"]
PLAN_NAMES += [f"s_median_{m}_{vc}" for m in VENDORS for vc in VCODES]
PLAN_NAMES += [f"s_nearzero_share_{m}_{vc}" for m in VENDORS for vc in VCODES]
PLAN_NAMES += [f"h1_{c}_{g}_{s}" for c in PAIRS for g in TYPES + VCODES
               for s in ("log_ratio", "ci_low", "ci_high", "p_adj")]
PLAN_NAMES += [f"h1_{c}_het_{k}_p" for c in PAIRS for k in ("type", "variant")] + ["h1_het_p_adj_max"]
PLAN_NAMES += [f"h3_{c}_var_diff{s}" for c in PAIRS for s in ("", "_ci90_low", "_ci90_high")]
PLAN_NAMES += ["rep_n_pairs", "rep_rms_log", "rep_rms_log_ci_low", "rep_rms_log_ci_high",
               "rep_rms_log_anthropic", "rep_rms_log_google", "rep_rms_log_openai", "noise_floor_hw_pooled",
               "noise_floor_hw_type", "noise_floor_hw_variant", "act_per_asst_anthropic_va",
               "act_per_asst_openai_va", "act_total_log_ratio_ao_va", "asst_total_log_ratio_ao_va",
               "act_ratio_ao_va", "artefact_flag", "h4_n_clusters", "h4_log_act_per_asst_ao", "h4_ci90_low",
               "h4_ci90_high", "n_censored_anthropic_va", "n_censored_openai_va", "n_cap_pileup"]
PLAN_NAMES += [f"loto_reward_{m}_{t}" for m in VENDORS for t in TYPES] + ["n_h2_stable_types"]
for t in TYPES:
    PLAN_NAMES += [f"h2_log_ratio_ws_{t}", f"h2_{t}_ci_low", f"h2_{t}_ci_high", f"h2_{t}_p_adj"]
PLAN_NAMES += ["h2_log_ratio_ws", "h2_ci_low", "h2_ci_high", "h2_p_adj"]
PLAN_NAMES += [f"gap_{c}_reward{s}" for c in PAIRS for s in ("", "_ci_low", "_ci_high")]
PLAN_NAMES += [f"gap_{c}_{t}" for c in PAIRS for t in TYPES]
PLAN_NAMES += ["t_log_ratio_ao_tokens", "t_ci_low", "t_ci_high", "cost_median_anthropic", "cost_median_google",
               "cost_median_openai", "rob_mixedlm_ao", "rob_mixedlm_ao_ci_low", "rob_mixedlm_ao_ci_high",
               "rob_log1p_ao", "rob_no_trunc_ag", "rob_no_trunc_go", "rob_no_censored_ao",
               "rob_problem_cluster_ao_ci_low", "rob_problem_cluster_ao_ci_high", "rob_chars_log_ratio_ao",
               "rob_http_log_ratio_ao", "rob_actions_json_log_ratio_ao", "rob_nonmfp_ao_var_diff",
               "rob_nonturn_ao", "rob_nonturn_ag", "rob_nonturn_go"]
missing = [k for k in PLAN_NAMES if k not in R]
if missing:
    raise RuntimeError(f"bug: planned numbers not computed: {missing}")

final = {}
for k, v in R.items():
    if v is None:
        final[k] = None
        continue
    v = float(v)
    if not np.isfinite(v):
        if np.isinf(v):
            print(f"note: {k} is infinite, written as not estimable")
        final[k] = None
    else:
        final[k] = v
with open(os.path.join(OUT, "setup_tables.json"), "w") as fh:
    json.dump(SETUP, fh, indent=1, default=str)
print(f"primary h1_log_ratio_ao = {final['h1_log_ratio_ao']}")
print(f"elapsed {time.time() - T0:.1f} s")
factoryplot.results(final)
