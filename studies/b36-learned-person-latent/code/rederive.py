"""Blind re-derivation, task 1624, project labB-b36 (exploratory). Fix round.

Fix: the previous script crashed on designVersion stored as a list string
('[1, 1, 1, 1]'). Every per-play field is now parsed by one tolerant parser
and the first-play element (timesPlayed == 1) is picked, as plan 2.2 says.

Route:
  1. Find the raw GBE exploration table under /data/gbe, apply the plan 2.1
     inclusion rule, the hash splits (plan 2.4) and the derived variables
     (plan 2.2) independently.
  2. Check the analyst's dump files (sha256, shape, id set and order, and every
     column recomputable from raw: ratings, cursor start, design version,
     design stratum, rater flag, hurdle class, device code). Any mismatch stops.
  3. From the per-target log scores and the PIT edges, recompute gains,
     bootstrap CIs (own gather route on an index matrix), tests, BH, readings,
     calibration (own PIT uniform stream), strata, S2 and descriptive numbers.
No network is retrained (budget); numbers that need a retrained network, a
refit on another split, predicted masses or synthetic data are not derived.
"""
import ast
import hashlib
import json
import math
import os
import re
import time

import numpy as np
import pandas as pd
from scipy import stats

import factoryplot

T0 = time.time()
SANDBOX_S = float(os.environ.get("FACTORY_SANDBOX_S", "1800"))
DATA = "/data/gbe"
DUMP = "/data/analyst_out"
B = 2000
BOOT_SEED = 22024
DELTA = 0.02
N_EXPECTED = 10159
DEVICE_LEVELS = ["android", "iPad", "iPhone", "iPod", "unknown"]

MANIFEST = {
    "dump_cursor_start_scaled.npy": ((10159, 12), "2ed98d599a9057c80a02e9395dc8ae60b2d8ecaf3d984246790b0d3d0b8533b0"),
    "dump_design_stratum.npy": ((10159,), "b76291bb60e6ffeeb7d50b6f6455779994d617faac34bfdf12cad670f874461d"),
    "dump_design_version.npy": ((10159,), "81c48a59b9152d6a2f5f112403d57cef0df31e6ebddafd628a6b88df20673b11"),
    "dump_device_code.npy": ((10159,), "ece1cde6a7d3486d4dc4f9314c67e488661a1d6c3feea97c881e8dc973888c0f"),
    "dump_hurdle_class.npy": ((10159, 12), "f23ed27a67711b199b5abdb366dd238f3c1f89b48f845cd3bba133a232ca7a27"),
    "dump_ids.npy": ((10159,), "ba9d9897c922433c2f2c80b7c7cf0560499d4a70e4536c2b6159ecd0dcac3d2b"),
    "dump_logscore_CF_mean.npy": ((10159, 12), "4d3901d60a89d3f5036e33b18ab1c9941d08acb43a02b0eb5560d2dfd72e5e3d"),
    "dump_logscore_CF_s0.npy": ((10159, 12), "d5450cbbd79159649f2027bbd356a7f907a6eab11120d4701b8bca381005d140"),
    "dump_logscore_CF_s1.npy": ((10159, 12), "9a6f2a7b305ad0ba3cd6c0d0b461012fb18aa8db3407da7a5b460aa3e0b2be51"),
    "dump_logscore_CF_s2.npy": ((10159, 12), "403a502a21ae77014113b9cf28b9dd7b80422d74b2527b71d64be9ed49a3c973"),
    "dump_logscore_CF_s3.npy": ((10159, 12), "553a293a656f3e6dfd59fa2b44e217a9f25abd4a71025f98a2948f04e318bfc8"),
    "dump_logscore_CF_s4.npy": ((10159, 12), "b897941e2e2a408c07808ff4bdc3c152243644b8cc4d5376782340e5624a0d3b"),
    "dump_logscore_C_mean.npy": ((10159, 12), "eab473cf781b31fa331b3add8dc35b3558addf132adaab1f41d5e44ab60dd9eb"),
    "dump_logscore_C_s0.npy": ((10159, 12), "29656c0208ec22a2077932b19c7b1a2ea8db0e5c638283e1962e6a73765e8d3d"),
    "dump_logscore_C_s1.npy": ((10159, 12), "0f6bd10191985b1a9865ff0a345657970f82fe21a6c3b376f3dc6c7cbf4e383b"),
    "dump_logscore_C_s2.npy": ((10159, 12), "edfc2f814a3c522d2afc5cf23a41e8bb11532fe9b3ef71da53454922790d48e0"),
    "dump_logscore_C_s3.npy": ((10159, 12), "45a9044241345dfce1fc38c2dbf409c8bcaefbc9bba802db8c3cb0d4292f0f49"),
    "dump_logscore_C_s4.npy": ((10159, 12), "a8989758605e3856c3449650836dd9f2e434d4cb4e00fd344b6487a34b89059d"),
    "dump_logscore_F.npy": ((10159, 12), "93bb286601964a92a5ab67c486490d4e4d38cf3fe89bf2c104ce9bc26e178535"),
    "dump_logscore_H.npy": ((10159, 12), "9a2fcee8de0a7d85a5e89c3c641431fc50b592e8b8c53a149c0b3e317fc9183f"),
    "dump_logscore_JF_mean.npy": ((10159, 12), "7386404cd9b08989e2db1267779e6356a44dcd2c5bd0d797dd688cf1f3940a21"),
    "dump_logscore_JF_s0.npy": ((10159, 12), "ee20a2c9db718c64ba313903a55b4e5ded66241c74103b76d5780ddd0ba70cef"),
    "dump_logscore_JF_s1.npy": ((10159, 12), "22507cbd3da76e86e89f914c57defb2db7ba480706a7fbd4e6fce06673764631"),
    "dump_logscore_JF_s2.npy": ((10159, 12), "e983c9d44912b807bded80a14757441ddba728ec025ae41e5e4692aaa27310c7"),
    "dump_logscore_JF_s3.npy": ((10159, 12), "b4b36465d6f5b1d7579d8637f552c36c3a66178495f79d34d5173c65586f4cbc"),
    "dump_logscore_JF_s4.npy": ((10159, 12), "cf26d9e604cce99d071f19b6ee1a10c723ec8046ecc2c9560786543ef62a369d"),
    "dump_logscore_J_mean.npy": ((10159, 12), "238bf479f67d18b097fb6f24565193343e5e062d0f4440cb3fab5469309b60d8"),
    "dump_logscore_J_s0.npy": ((10159, 12), "9ccbaa7d6aa8aa6a08b0c87d170c7f62a6210d5dac372809907a7f28cf880d2e"),
    "dump_logscore_J_s1.npy": ((10159, 12), "c8bb611812eeeb9e62faa005f78247c63451cb9e927c2a7c80cd0c0fa996cb8e"),
    "dump_logscore_J_s2.npy": ((10159, 12), "aa54dd667c02bc09b72f2e33536608eaee15635009197c3f777ab287530e0234"),
    "dump_logscore_J_s3.npy": ((10159, 12), "040d284b1bccc771b7caef00d0b6bff645a5b3d383fd011596e8819b48f3521d"),
    "dump_logscore_J_s4.npy": ((10159, 12), "aa2d781dfd1aebb09cb0d199fd98c8464793c8450d1c9c8b81d00d960c46d948"),
    "dump_logscore_P.npy": ((10159, 12), "fdd75957f1b11e3e71e2387200eea4c76b6ff148e79874872f03c6a34a933c42"),
    "dump_logscore_R.npy": ((10159, 12), "5dfaccf04336f8f8f1cc3d7d17d195d4331b3dea09168c8fdd40802e2735bc10"),
    "dump_pit_H_Fl_k1to11.npy": ((10159, 11), "7a9085a4d46845d59097e180060704b254cf6e3ff8d6cb1d1114a99983997f20"),
    "dump_pit_H_Fu_k1to11.npy": ((10159, 11), "fdd6583492c133000479d055a42da06957293075b052ea6dee51a94b1c98d52c"),
    "dump_pit_J_Fl_k1to11.npy": ((10159, 11), "da22a635071def3e41462cf728547eaf6343904734bd19d243067840221aba01"),
    "dump_pit_J_Fu_k1to11.npy": ((10159, 11), "1c8339bee1891fc5204be4577add724ef1cd827143fa43a3b031bf312b085f32"),
    "dump_pit_uniform_k1to11.npy": ((10159, 11), "13468550c9d42b82225f5f8c3b10e986275a8b0886ce1c05e97f624be500e49f"),
    "dump_rater_noninteger.npy": ((10159,), "d119c406e11989221db50054e5133ae8fe5ff966ae8e2bab3bee6445288a37ff"),
    "dump_rating_scaled.npy": ((10159, 12), "a8557a3e09d11f2569fef236ceb2727b0893305baf7aea0e8714b96f7c354616"),
}

REQUIRED_COLS = ["id", "data", "designVersion", "deviceType", "timesPlayed",
                 "age", "isFemale", "education", "location", "nativeLanguage",
                 "lifeSatisfaction"]
PROFILE_COLS = ["age", "isFemale", "education", "location", "nativeLanguage",
                "lifeSatisfaction", "deviceType"]


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


def check_time(stage):
    if time.time() - T0 > 0.9 * SANDBOX_S:
        raise RuntimeError(f"time budget nearly used up at stage {stage}; stopping before more work")


# ----------------------------------------------------------------------------
# Tolerant cell parser
# ----------------------------------------------------------------------------
NA_TOK = {"", "na", "nan", "none", "null", "[]", "<na>", "n/a"}
_TOK_RE = re.compile(r"(?<![A-Za-z_'\"])(-?inf|-?Inf|-?Infinity|nan|NaN|NAN|None|null)(?![A-Za-z_'\"])")
_WS_RE = re.compile(r"(?<=[0-9.\]nNfy])\s+(?=[-+0-9.\[nNIi])")


def _tok(m):
    t = m.group(1)
    tl = t.lower()
    if "inf" in tl:
        return "-Infinity" if t.startswith("-") else "Infinity"
    return "NaN"


def is_missing(v):
    if v is None:
        return True
    if isinstance(v, float) and math.isnan(v):
        return True
    if isinstance(v, str) and v.strip().lower() in NA_TOK:
        return True
    if isinstance(v, (list, tuple)) and len(v) == 0:
        return True
    return False


def parse_cell(v):
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, tuple):
        return list(v)
    if not isinstance(v, str):
        return v
    s = v.strip()
    if s.lower() in NA_TOK:
        return None
    if s[0] in "[(":
        s2 = s.replace("(", "[").replace(")", "]")
        s3 = _TOK_RE.sub(_tok, s2)
        try:
            return json.loads(s3)
        except Exception:
            pass
        try:
            return ast.literal_eval(s2)
        except Exception:
            pass
        try:
            s4 = _WS_RE.sub(",", s3)
            s4 = re.sub(r"\]\s*\[", "],[", s4)
            return json.loads(s4)
        except Exception:
            pass
        return s
    try:
        return float(s)
    except Exception:
        return s


def to_float(x):
    if isinstance(x, (list, tuple)):
        if len(x) == 1:
            return to_float(x[0])
        return float("nan")
    if x is None:
        return float("nan")
    try:
        return float(x)
    except Exception:
        return float("nan")


def depth(x):
    d = 0
    while isinstance(x, list) and len(x) > 0:
        x = x[0]
        d += 1
    return d


def pick(v, pidx, nplays):
    v = parse_cell(v)
    if isinstance(v, list):
        if len(v) == 0:
            return None
        if len(v) == nplays:
            return v[pidx]
        return v[0]
    return v


def norm_id(v):
    v = parse_cell(v)
    if isinstance(v, list) and len(v) == 1:
        v = v[0]
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        if not math.isfinite(v):
            return None
        if float(v).is_integer():
            return str(int(v))
        return repr(float(v))
    if v is None:
        return None
    s = str(v).strip()
    return s if s else None


def hfrac(salt, sid):
    h = hashlib.sha256((salt + sid).encode("utf-8")).hexdigest()
    return int(h, 16) / 16 ** 64


# ----------------------------------------------------------------------------
# 1. Raw data
# ----------------------------------------------------------------------------
def find_tables():
    out = []
    for root, _dirs, files in os.walk(DATA):
        for f in sorted(files):
            low = f.lower()
            if low.endswith((".csv", ".csv.gz", ".tsv", ".tsv.gz", ".jsonl", ".jsonl.gz",
                             ".ndjson", ".json", ".json.gz", ".parquet", ".pq", ".txt")):
                out.append(os.path.join(root, f))
    return sorted(out)


def load_table(p):
    low = p.lower()
    if low.endswith((".parquet", ".pq")):
        return pd.read_parquet(p)
    if ".jsonl" in low or ".ndjson" in low:
        return pd.read_json(p, lines=True, dtype=False, convert_dates=False)
    if ".json" in low:
        try:
            return pd.read_json(p, dtype=False, convert_dates=False)
        except ValueError:
            return pd.read_json(p, lines=True, dtype=False, convert_dates=False)
    sep = "\t" if ".tsv" in low else ","
    return pd.read_csv(p, sep=sep, dtype=str, keep_default_na=False, na_filter=False)


tables = find_tables()
log("candidate files:", [os.path.relpath(t, DATA) for t in tables])
frames = []
for t in tables:
    try:
        df = load_table(t)
    except Exception as e:  # noqa: BLE001
        log("skip (cannot read)", os.path.relpath(t, DATA), type(e).__name__)
        continue
    if "id" in df.columns and "data" in df.columns:
        frames.append(df)
        log("table", os.path.relpath(t, DATA), df.shape)
if not frames:
    raise RuntimeError(f"no table with columns 'id' and 'data' found under {DATA}; files: {tables}")
raw = pd.concat(frames, ignore_index=True)
missing_cols = [c for c in REQUIRED_COLS if c not in raw.columns]
if missing_cols:
    raise RuntimeError(f"integrity failure: planned columns missing from raw table: {missing_cols}; have {list(raw.columns)}")

cols = {c: raw[c].tolist() for c in REQUIRED_COLS}
nrow = len(raw)
del raw, frames

all_ids = set()
rec = {}  # id -> dict for the first row that gives an included first play
reasons = {}
first_shape_info = None


def bump(r):
    reasons[r] = reasons.get(r, 0) + 1


for i in range(nrow):
    sid = norm_id(cols["id"][i])
    if sid is None:
        bump("no_id")
        continue
    all_ids.add(sid)
    if sid in rec:
        continue
    tp = parse_cell(cols["timesPlayed"][i])
    if isinstance(tp, list):
        flat = [to_float(x) for x in tp]
        nplays = len(flat)
        cand = [j for j, x in enumerate(flat) if x == 1.0]
        pidx = cand[0] if cand else None
    else:
        nplays = 1
        pidx = 0 if to_float(tp) == 1.0 else None
    if pidx is None:
        bump("no_first_play")
        continue
    d = parse_cell(cols["data"][i])
    if not isinstance(d, list) or len(d) == 0:
        bump("data_unparsed")
        if first_shape_info is None:
            first_shape_info = f"data cell type {type(cols['data'][i]).__name__} parsed to {type(d).__name__}"
        continue
    dep = depth(d)
    play = None
    if dep >= 3:
        if len(d) == nplays:
            play = d[pidx]
        elif nplays == 1 and len(d) == 1:
            play = d[0]
    elif dep == 2 and nplays == 1:
        play = d
    if play is None:
        bump(f"play_struct_depth{dep}_n{nplays}_len{len(d)}")
        continue
    try:
        M = np.array(play, dtype=float)
    except Exception:  # noqa: BLE001
        bump("play_not_numeric")
        continue
    if M.ndim != 2 or M.shape[0] != 30 or M.shape[1] < 11:
        bump(f"play_shape_{M.shape}")
        continue
    rr_all = M[:, 9]
    rows = np.where(~np.isnan(rr_all))[0]
    if len(rows) != 12:
        bump("not_12_ratings")
        continue
    rr = rr_all[rows]
    if np.any(rr < 0) or np.any(rr > 100):
        bump("rating_out_of_range")
        continue
    cur = M[rows, 10]
    dv = to_float(pick(cols["designVersion"][i], pidx, nplays))
    dev = pick(cols["deviceType"][i], pidx, nplays)
    if not math.isfinite(dv):
        bump("no_designVersion")
        continue
    if is_missing(dev):
        bump("no_deviceType")
        continue
    age = to_float(pick(cols["age"][i], pidx, nplays))
    isf = to_float(pick(cols["isFemale"][i], pidx, nplays))
    pkey = "|".join("NA" if is_missing(cols[c][i]) else repr(cols[c][i]) for c in PROFILE_COLS)
    rec[sid] = dict(rr=rr, cur=cur, dv=int(dv), dev=str(dev).strip(), age=age, isf=isf, pkey=pkey)

log("rows", nrow, "distinct ids", len(all_ids), "included", len(rec), "exclusion reasons", reasons)
if first_shape_info:
    log("first unparsed data cell:", first_shape_info)

n_ids_explore = len(all_ids)
n_ids_excluded = n_ids_explore - len(rec)

train_ids, held_ids = [], []
for sid in rec:
    (train_ids if hfrac("b22-dev-v1:", sid) < 0.6 else held_ids).append(sid)
val_ids = [s for s in train_ids if hfrac("b36-val-v1:", s) < 0.2]
fit_ids = [s for s in train_ids if hfrac("b36-val-v1:", s) >= 0.2]
log("train", len(train_ids), "fit", len(fit_ids), "val", len(val_ids), "held", len(held_ids))
check_time("raw")

# ----------------------------------------------------------------------------
# 2. Dump files: verify before use
# ----------------------------------------------------------------------------
def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


DM = {}
for fn, (shape, sha) in MANIFEST.items():
    p = os.path.join(DUMP, fn)
    if not os.path.exists(p):
        raise RuntimeError(f"dump check: {fn} missing from {DUMP}")
    got = sha256_file(p)
    if got != sha:
        raise RuntimeError(f"dump check: sha256 of {fn} differs from the manifest")
    a = np.load(p, allow_pickle=False)
    if tuple(a.shape) != shape:
        raise RuntimeError(f"dump check: shape of {fn} is {a.shape}, manifest says {shape}")
    DM[fn[5:-4]] = a
log("dump sha256 and shapes ok")

dump_ids = [str(int(x)) for x in DM["ids"]]
if len(set(dump_ids)) != len(dump_ids):
    raise RuntimeError("dump check: dump_ids has duplicates")
if set(dump_ids) != set(held_ids):
    only_d = len(set(dump_ids) - set(held_ids))
    only_m = len(set(held_ids) - set(dump_ids))
    raise RuntimeError(f"dump check: held-out id sets differ (in dump only {only_d}, in raw only {only_m}, "
                       f"raw held-out {len(held_ids)}, dump {len(dump_ids)}); exclusion reasons {reasons}")
ids = dump_ids
n = len(ids)
RR = np.array([rec[s]["rr"] for s in ids])
CUR = np.array([rec[s]["cur"] for s in ids])
DV = np.array([rec[s]["dv"] for s in ids])
DEV = [rec[s]["dev"] for s in ids]
RS = RR / 100.0
RNI = (np.abs(RR - np.round(RR)) > 1e-9).any(axis=1).astype(int)
END = (RS <= 0.005) | (RS >= 0.995)
HC = np.where(RS <= 0.005, 0, np.where(RS >= 0.995, 1, np.where(np.abs(RR - CUR) < 0.5, 2, 3)))  # lo hi cs int
DV12 = np.isin(DV, [1, 2])
DV345 = np.isin(DV, [3, 4, 5])

if not np.allclose(DM["rating_scaled"], RS, atol=1e-9, rtol=0):
    raise RuntimeError("dump check: dump_rating_scaled differs from raw data column 10 / 100")
if not np.allclose(DM["cursor_start_scaled"], CUR / 100.0, atol=1e-9, rtol=0, equal_nan=True):
    raise RuntimeError("dump check: dump_cursor_start_scaled differs from raw data column 11 / 100 at rating rows")
if not np.array_equal(DM["design_version"].astype(int), DV):
    raise RuntimeError("dump check: dump_design_version differs from raw first-play designVersion")
if not np.array_equal(DM["rater_noninteger"].astype(int), RNI):
    raise RuntimeError("dump check: dump_rater_noninteger differs from raw rule (plan 2.2)")


def bijective(mine, theirs, label):
    mine = np.asarray(mine).ravel()
    theirs = np.asarray(theirs).ravel()
    pairs = set(zip(mine.tolist(), theirs.tolist()))
    a = {}
    b = {}
    for x, y in pairs:
        a.setdefault(x, set()).add(y)
        b.setdefault(y, set()).add(x)
    if any(len(v) > 1 for v in a.values()) or any(len(v) > 1 for v in b.values()):
        raise RuntimeError(f"dump check: {label} is not a one-to-one recoding of the raw-derived value")


bijective(HC, DM["hurdle_class"], "dump_hurdle_class")
bijective(DV12.astype(int), DM["design_stratum"], "dump_design_stratum")
dev_known = np.array([d in DEVICE_LEVELS for d in DEV])
dev_code_mine = np.array([DEVICE_LEVELS.index(d) if d in DEVICE_LEVELS else -1 for d in DEV])
if not np.array_equal(dev_code_mine[dev_known], DM["device_code"][dev_known].astype(int)):
    raise RuntimeError("dump check: dump_device_code differs from raw deviceType for ids with a listed level")
log("raw-recomputable dump columns ok; ids with unlisted device level:", int((~dev_known).sum()))

LS = {k: DM["logscore_" + k] for k in ["P", "H", "F", "R", "J_mean", "C_mean", "JF_mean", "CF_mean"]}
SEEDS = {m: np.stack([DM[f"logscore_{m}_s{s}"] for s in range(5)]) for m in ["J", "C", "JF", "CF"]}
for m in ["J", "C", "JF", "CF"]:
    if not np.allclose(SEEDS[m].mean(0), LS[m + "_mean"], atol=1e-9, rtol=0):
        raise RuntimeError(f"dump check: dump_logscore_{m}_mean is not the mean of its 5 seed files")
for k, a in LS.items():
    if not np.all(np.isfinite(a)):
        raise RuntimeError(f"dump check: non-finite values in dump_logscore_{k}")
nonint = HC != 3
for m in ["JF_mean", "CF_mean"]:
    dif = np.abs(LS[m] - LS["F"])[nonint].max() if nonint.any() else 0.0
    if dif > 1e-9:
        log(f"WARNING: {m} differs from F on lo/hi/cs targets (plan 3.3 says equal); max abs diff logged only")
for nm in ["J", "H"]:
    Fl, Fu = DM[f"pit_{nm}_Fl_k1to11"], DM[f"pit_{nm}_Fu_k1to11"]
    if not (np.all(Fl <= Fu + 1e-12) and np.all(Fl >= -1e-12) and np.all(Fu <= 1 + 1e-12)):
        log(f"WARNING: PIT edges for {nm} not ordered inside [0, 1]")
check_time("dump checks")

# ----------------------------------------------------------------------------
# 3. Bootstrap machinery (own gather route on the index matrix)
# ----------------------------------------------------------------------------
rng = np.random.default_rng(BOOT_SEED)
IDX = np.empty((B, n), dtype=np.int32)
for b in range(B):
    IDX[b] = rng.integers(0, n, n)
CH = 100


def boot_mean(g, sub=None):
    g = np.asarray(g, float)
    out = np.empty(B)
    if sub is None:
        for s in range(0, B, CH):
            out[s:s + CH] = g[IDX[s:s + CH]].mean(1)
    else:
        gz = np.where(sub, np.nan_to_num(g), 0.0)
        w = sub.astype(float)
        for s in range(0, B, CH):
            I = IDX[s:s + CH]
            den = w[I].sum(1)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[s:s + CH] = np.where(den > 0, gz[I].sum(1) / np.where(den > 0, den, 1), np.nan)
    return out


def boot_mean_sd(g):
    m = np.empty(B)
    sd = np.empty(B)
    for s in range(0, B, CH):
        x = g[IDX[s:s + CH]]
        m[s:s + CH] = x.mean(1)
        sd[s:s + CH] = x.std(1, ddof=1)
    return m, sd


def ci(bm):
    bm = bm[np.isfinite(bm)]
    if len(bm) == 0:
        return float("nan"), float("nan")
    lo, hi = np.percentile(bm, [2.5, 97.5])
    return float(lo), float(hi)


def gain(A, Bm, k0=1, k1=12):
    return (A[:, k0:k1] - Bm[:, k0:k1]).mean(1)


def reading(lo, hi):
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return float("nan")
    if lo > DELTA:
        return 2
    if lo > 0 and hi >= DELTA:
        return 1
    if lo > -DELTA and hi < DELTA:
        return 0
    if hi < 0 and lo <= -DELTA:
        return -2
    return -1


def pval(g):
    g = np.asarray(g, float)
    m = g.mean()
    sd = g.std(ddof=1)
    nn = len(g)
    if not sd > 0:
        return float("nan"), -1
    sk = stats.skew(g, bias=False)
    ku = stats.kurtosis(g, fisher=True, bias=False)
    t_obs = m / (sd / math.sqrt(nn))
    if abs(sk) <= 2 and ku <= 7:
        return float(2 * stats.t.sf(abs(t_obs), nn - 1)), 0
    bm, bsd = boot_mean_sd(g)
    tstar = (bm - m) / (bsd / math.sqrt(nn))
    return float((1 + np.sum(np.abs(tstar) >= abs(t_obs))) / (B + 1)), 1


def bh(p):
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    adj = p[order] * m / np.arange(1, m + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(adj, 1.0)
    return out


R = {}

# ----------------------------------------------------------------------------
# 4. Counts
# ----------------------------------------------------------------------------
R["n_ids_explore"] = n_ids_explore
R["n_ids_excluded"] = n_ids_excluded
R["n_ids_train"] = len(train_ids)
R["n_ids_fit"] = len(fit_ids)
R["n_ids_val"] = len(val_ids)
R["n_ids_heldout"] = n

J, H, P, F, Rr = LS["J_mean"], LS["H"], LS["P"], LS["F"], LS["R"]
C, JF, CF = LS["C_mean"], LS["JF_mean"], LS["CF_mean"]

# ----------------------------------------------------------------------------
# 5. Anchor and main contrasts
# ----------------------------------------------------------------------------
g_HP = gain(H, P)
R["anchor_HP_gain"] = g_HP.mean()
lo, hi = ci(boot_mean(g_HP))
R["anchor_HP_gain_ci_low"], R["anchor_HP_gain_ci_high"] = lo, hi
R["anchor_secondary_ok"] = int(abs(lo - 0.604) <= 0.003 and abs(hi - 0.631) <= 0.003)

kk = np.arange(1, 12, dtype=float)
kc = kk - kk.mean()
d_JH = J[:, 1:12] - H[:, 1:12]
slope = (d_JH * kc).sum(1) / (kc ** 2).sum()

contr = {
    "h1": ("h1_gain_JP", gain(J, P)),
    "h2": ("h2_gain_JH", gain(J, H)),
    "h3": ("h3_gain_JC", gain(J, C)),
    "h4": ("h4_gain_CH", gain(C, H)),
    "h5": ("h5_gain_JFF", gain(JF, F)),
    "h6": ("h6_slope_JH", slope),
    "h7": ("h7_gain_JR", gain(J, Rr)),
    "h9": ("h9_gain_CFF", gain(CF, F)),
}
praw = []
CIS = {}
for key in ["h1", "h2", "h3", "h4", "h5", "h6", "h7", "h9"]:
    name, g = contr[key]
    bm = boot_mean(g)
    lo, hi = ci(bm)
    R[name] = g.mean()
    R[name + "_ci_low"], R[name + "_ci_high"] = lo, hi
    CIS[key] = (lo, hi)
    p, used = pval(g)
    log(f"{key}: test_used {used}")
    praw.append(p)
padj = bh(praw)
for key, p in zip(["h1", "h2", "h3", "h4", "h5", "h6", "h7", "h9"], padj):
    R[f"{key}_p_adj"] = p
for key in ["h2", "h3", "h4", "h5", "h9"]:
    R[f"{key}_reading"] = reading(*CIS[key])
lo, hi = CIS["h2"]
R["h2_near_boundary"] = int(any(abs(e - t) <= 0.01 for e in (lo, hi) for t in (-DELTA, 0.0, DELTA)))
R["falsification_stat"] = hi

# simultaneous max-t band over k
est_k = d_JH.mean(0)
bk = np.stack([boot_mean(d_JH[:, j]) for j in range(11)], axis=1)
se_k = bk.std(0, ddof=1)
R["h2_band_crit"] = float(np.quantile(np.max(np.abs(bk - est_k) / se_k, axis=1), 0.95))
check_time("main contrasts")

# ----------------------------------------------------------------------------
# 6. Format and descriptive
# ----------------------------------------------------------------------------
R["desc_gain_JF"] = gain(J, F).mean()
g_FH = gain(F, H)
R["fmt_gain_FH"] = g_FH.mean()
R["fmt_gain_FH_ci_low"], R["fmt_gain_FH_ci_high"] = ci(boot_mean(g_FH))

g_JH = contr["h2"][1]
g_JFF = contr["h5"][1]
R["spread_JH_p10"], R["spread_JH_p50"], R["spread_JH_p90"] = np.percentile(g_JH, [10, 50, 90])
R["share_J_above_H"] = float(np.mean(g_JH > 0))
R["share_JF_above_F"] = float(np.mean(g_JFF > 0))

E = END[:, 1:12]
CS = HC[:, 1:12] == 2
R["endmass_obs"] = float(E.mean())
R["csmass_obs"] = float(CS.mean())

for lab, mask in [("endbins", E), ("interior", ~E)]:
    cnt = mask.sum(1)
    sub = cnt > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        gg = np.where(sub, (d_JH * mask).sum(1) / np.where(sub, cnt, 1), np.nan)
    R[f"gain_JH_{lab}"] = float(np.mean(gg[sub])) if sub.any() else float("nan")
    R[f"gain_JH_{lab}_ci_low"], R[f"gain_JH_{lab}_ci_high"] = ci(boot_mean(gg, sub)) if sub.any() else (float("nan"),) * 2
    R[f"n_ids_{lab}"] = int(sub.sum())

R["gain_JH_k0"] = float((J[:, 0] - H[:, 0]).mean())
R["gain_JP_k0"] = float((J[:, 0] - P[:, 0]).mean())

seed_JH = [gain(SEEDS["J"][s], H).mean() for s in range(5)]
seed_JFF = [gain(SEEDS["JF"][s], F).mean() for s in range(5)]
R["seed_sd_JH"] = float(np.std(seed_JH, ddof=1))
R["seed_sd_JFF"] = float(np.std(seed_JFF, ddof=1))

Sj = SEEDS["J"]
mx = Sj.max(0)
ens = mx + np.log(np.exp(Sj - mx).mean(0))
R["sec_gain_JensH"] = gain(ens, H).mean()

# ----------------------------------------------------------------------------
# 7. Strata and heterogeneity
# ----------------------------------------------------------------------------
het_p = {}


def stratum(prefix, g, sub):
    est = float(g[sub].mean()) if sub.any() else float("nan")
    bm = boot_mean(g, sub)
    lo, hi = ci(bm)
    return est, lo, hi, float(np.nanstd(bm, ddof=1))


R["n_ids_dv12"] = int(DV12.sum())
R["n_ids_dv345"] = int(DV345.sum())
for tag, g in [("JH", g_JH), ("JFF", g_JFF)]:
    e1, l1, h1, s1 = stratum("dv12", g, DV12)
    e2, l2, h2, s2 = stratum("dv345", g, DV345)
    R[f"gain_{tag}_dv12"], R[f"gain_{tag}_dv12_ci_low"], R[f"gain_{tag}_dv12_ci_high"] = e1, l1, h1
    R[f"gain_{tag}_dv345"], R[f"gain_{tag}_dv345_ci_low"], R[f"gain_{tag}_dv345_ci_high"] = e2, l2, h2
    z = (e1 - e2) / math.sqrt(s1 ** 2 + s2 ** 2)
    R[f"het_dv_{tag}_z"] = z
    het_p[f"het_dv_{tag}"] = 2 * stats.norm.sf(abs(z))

rint = RNI == 0
rnon = RNI == 1
R["n_ids_rint"] = int(rint.sum())
R["n_ids_rnonint"] = int(rnon.sum())
if rint.sum() >= 200 and rnon.sum() >= 200:
    e1, l1, h1, s1 = stratum("rint", g_JH, rint)
    e2, l2, h2, s2 = stratum("rnon", g_JH, rnon)
    R["gain_JH_rint"], R["gain_JH_rint_ci_low"], R["gain_JH_rint_ci_high"] = e1, l1, h1
    R["gain_JH_rnonint"], R["gain_JH_rnonint_ci_low"], R["gain_JH_rnonint_ci_high"] = e2, l2, h2
    z = (e1 - e2) / math.sqrt(s1 ** 2 + s2 ** 2)
    R["het_rater_JH_z"] = z
    het_p["het_rater_JH"] = 2 * stats.norm.sf(abs(z))
else:
    for nm in ["gain_JH_rint", "gain_JH_rint_ci_low", "gain_JH_rint_ci_high", "gain_JH_rnonint",
               "gain_JH_rnonint_ci_low", "gain_JH_rnonint_ci_high", "het_rater_JH_z", "het_rater_JH_p_adj"]:
        R[nm] = float("nan")
keys = list(het_p)
adjB = bh([het_p[k] for k in keys])
for k, p in zip(keys, adjB):
    R[k + "_p_adj"] = p
check_time("strata")

# ----------------------------------------------------------------------------
# 8. Calibration (own PIT uniform stream, default_rng(22024) reserved for PIT)
# ----------------------------------------------------------------------------
Vrng = np.random.default_rng(BOOT_SEED)
V = Vrng.random((n, 11))
log("own PIT stream equals dump_pit_uniform:", bool(np.allclose(V, DM["pit_uniform_k1to11"])))


def pit_block(nm):
    Fl, Fu = DM[f"pit_{nm}_Fl_k1to11"], DM[f"pit_{nm}_Fu_k1to11"]
    u = Fl + V * (Fu - Fl)
    c90 = ((u >= 0.05) & (u <= 0.95)).astype(float)
    c50 = ((u >= 0.25) & (u <= 0.75)).astype(float)
    bins = np.minimum(np.floor(10 * u).astype(int), 9)
    bins = np.maximum(bins, 0)
    counts = np.zeros((n, 10))
    for j in range(10):
        counts[:, j] = (bins == j).sum(1)
    return c90, c50, counts


def maxdev_boot(counts):
    md = np.empty(B)
    for b in range(B):
        c = counts[IDX[b]].sum(0)
        md[b] = np.max(np.abs(c / c.sum() - 0.1))
    return md


c90, c50, cntJ = pit_block("J")
R["cal_J_cov90"] = float(c90.mean())
R["cal_J_cov90_ci_low"], R["cal_J_cov90_ci_high"] = ci(boot_mean(c90.mean(1)))
R["cal_J_cov50"] = float(c50.mean())
R["cal_J_cov50_ci_low"], R["cal_J_cov50_ci_high"] = ci(boot_mean(c50.mean(1)))
tot = cntJ.sum(0)
R["cal_J_pit_maxdev"] = float(np.max(np.abs(tot / tot.sum() - 0.1)))
mdJ = maxdev_boot(cntJ)
R["cal_J_pit_maxdev_lb"], R["cal_J_pit_maxdev_ub"] = ci(mdJ)
R["cal_J_cov90_sd_ratio"] = float(np.std(c90.mean(1), ddof=1) / 0.0905)
l90, h90 = R["cal_J_cov90_ci_low"], R["cal_J_cov90_ci_high"]
l50, h50 = R["cal_J_cov50_ci_low"], R["cal_J_cov50_ci_high"]
ok = (l90 >= 0.88 and h90 <= 0.92 and l50 >= 0.48 and h50 <= 0.52 and R["cal_J_pit_maxdev_ub"] <= 0.01)
bad = (h90 < 0.88 or l90 > 0.92 or h50 < 0.48 or l50 > 0.52 or R["cal_J_pit_maxdev_lb"] > 0.01)
R["cal_J_reading"] = 1 if ok else (-1 if bad else 0)

h90c, h50c, cntH = pit_block("H")
R["cal_H_cov90"] = float(h90c.mean())
R["cal_H_cov50"] = float(h50c.mean())
R["cal_H_pit_maxdev_ub"] = ci(maxdev_boot(cntH))[1]
check_time("calibration")

# ----------------------------------------------------------------------------
# 9. S2 drop-duplicates (profile_key from raw) and post-stratified S2
# ----------------------------------------------------------------------------
train_keys = {rec[s]["pkey"] for s in train_ids}
S2 = np.array([rec[s]["pkey"] not in train_keys for s in ids])
R["n_ids_s2"] = int(S2.sum())
if S2.any():
    R["s2_gain_JH"] = float(g_JH[S2].mean())
    for tag, g, base in [("JH", g_JH, "h2_gain_JH"), ("JFF", g_JFF, "h5_gain_JFF")]:
        dif = boot_mean(g) - boot_mean(g, S2)
        R[f"diff_prim_s2_{tag}"] = float(g.mean() - g[S2].mean())
        R[f"diff_prim_s2_{tag}_ci_low"], R[f"diff_prim_s2_{tag}_ci_high"] = ci(dif)

    ages_tr = np.array([rec[s]["age"] for s in train_ids], float)
    ages_tr = ages_tr[np.isfinite(ages_tr)]
    c1, c2 = np.quantile(ages_tr, [1 / 3, 2 / 3])

    def cell(s):
        r = rec[s]
        a = r["age"]
        t = "NA" if not math.isfinite(a) else ("0" if a <= c1 else ("1" if a <= c2 else "2"))
        f = "NA" if not math.isfinite(r["isf"]) else repr(float(r["isf"]))
        st = "dv12" if r["dv"] in (1, 2) else "dv345"
        return f"{st}|{r['dev']}|{f}|{t}"

    cells = np.array([cell(s) for s in ids])
    s2cells, s2cnt = np.unique(cells[S2], return_counts=True)
    small = set(s2cells[s2cnt < 20].tolist())
    big = set(s2cells[s2cnt >= 20].tolist())
    pooled = np.array([c if c in big else "other" for c in cells])
    num = 0.0
    wsum = 0.0
    for c in np.unique(pooled):
        m2 = S2 & (pooled == c)
        if not m2.any():
            continue
        w = float(np.mean(pooled == c))
        num += w * g_JH[m2].mean()
        wsum += w
    R["s2w_gain_JH"] = num / wsum if wsum > 0 else float("nan")
else:
    for nm in ["s2_gain_JH", "diff_prim_s2_JH", "diff_prim_s2_JH_ci_low", "diff_prim_s2_JH_ci_high",
               "diff_prim_s2_JFF", "diff_prim_s2_JFF_ci_low", "diff_prim_s2_JFF_ci_high", "s2w_gain_JH"]:
        R[nm] = float("nan")

# ----------------------------------------------------------------------------
# 10. Write
# ----------------------------------------------------------------------------
out = {}
for k, v in R.items():
    if v is None:
        out[k] = None
        continue
    fv = float(v)
    out[k] = fv if math.isfinite(fv) else None
log("writing", len(out), "numbers")
factoryplot.results(out)
log("done")
