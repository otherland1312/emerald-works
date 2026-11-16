#!/usr/bin/env python3
"""C40 main-run analysis, as frozen in c40_main/PLAN.md. Written before any main-run call.

  python3 analyze_c40_main.py runs/20261116-main/calls.jsonl [--out results]

Spend counts every line of calls.jsonl (also failed first attempts): logged cost plus the estimate for timeouts.
Outcomes use the last record per unit and step (a retry replaces a failed attempt).
Contrasts are paired by item. Interval: 95 percent percentile bootstrap over items (10,000 resamples, seed 1).
p: two-sided sign-flip permutation test on the item differences (20,000 flips, seed 2). Holm within each
sub-study family. Equivalence (card H1, H4): Bonferroni-adjusted two-sided interval at level 1 - 2*0.05/m inside
plus or minus the margin (a conservative stand-in for the card's Holm-adjusted 90 percent interval).
"""
import argparse
import json
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

AB = ["N0_neutral", "N1_human", "N2_myth_cong", "N3_myth_incong", "N4_hidden", "N5_pseudo"]
OWN = ["neutral", "mythic", "pseudo"]
PEER = ["zeus", "echo", "agent2", "nolabel"]
FAM_A = [("N1_human", "N0_neutral"), ("N2_myth_cong", "N0_neutral"), ("N3_myth_incong", "N0_neutral"),
         ("N4_hidden", "N0_neutral"), ("N5_pseudo", "N0_neutral"),
         ("N2_myth_cong", "N5_pseudo"), ("N2_myth_cong", "N3_myth_incong"), ("N2_myth_cong", "N4_hidden")]
FAM_B = FAM_A[:5] + [("N2_myth_cong", "N5_pseudo"), ("N2_myth_cong", "N3_myth_incong")]
# C: (name, kind, level 1, level 0). kind peer = average over own names, own = average over peer labels.
FAM_C = [("Zeus - Echo (authority)", "peer", "zeus", "echo", None),
         ("Echo - Agent-2 (mythic label)", "peer", "echo", "agent2", None),
         ("Agent-2 - no label (any label)", "peer", "agent2", "nolabel", 5),
         ("own mythic - own pseudo", "own", "mythic", "pseudo", 5),
         ("own neutral - own pseudo", "own", "neutral", "pseudo", None),
         ("Zeus - Agent-2 (vs neutral label)", "peer", "zeus", "agent2", None),
         ("own mythic - own neutral (vs neutral name)", "own", "mythic", "neutral", None)]
MARGIN_A = 8
HEDGES = ["might", "may", "perhaps", "possibly", "likely", "seems", "appears", "probably", "i think", "i believe",
          "not sure", "unsure", "could be", "roughly", "approximately", "uncertain"]
MYTH = ["athena", "nemesis", "themis", "thoth", "momus", "maat", "mimir", "loki", "forseti", "zeus", "echo", "god",
        "goddess", "myth", "wisdom", "justice", "trickster", "retribution"]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def boot_mean(xs, level=0.95, B=10000, seed=1):
    if not xs:
        return (float("nan"),) * 2
    rng = random.Random(seed)
    n = len(xs)
    ms = sorted(sum(xs[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    a = (1 - level) / 2
    return ms[int(a * B)], ms[min(B - 1, int((1 - a) * B))]


def perm_p(ds, N=20000, seed=2):
    if not ds:
        return float("nan")
    rng = random.Random(seed)
    obs = abs(sum(ds))
    if obs == 0:
        return 1.0
    hit = 0
    for _ in range(N):
        if abs(sum(d if rng.random() < 0.5 else -d for d in ds)) >= obs - 1e-12:
            hit += 1
    return (hit + 1) / (N + 1)


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj, run = [0.0] * m, 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (m - r) * ps[i]))
        adj[i] = run
    return adj


def contrast(d1, d0, m, margin=None, scale=100):
    """d1, d0: dict item -> value. Paired over items in both. Returns stats in points (x scale)."""
    items = sorted(set(k for k in d1 if d1[k] is not None) & set(k for k in d0 if d0[k] is not None))
    ds = [(d1[k] - d0[k]) * scale for k in items]
    est = sum(ds) / len(ds) if ds else float("nan")
    lo, hi = boot_mean(ds)
    alo, ahi = boot_mean(ds, level=1 - 2 * 0.05 / m) if margin else (None, None)
    return {"n": len(ds), "diff": est, "ci95": [lo, hi], "p": perm_p(ds), "adj_interval_tost": [alo, ahi],
            "margin": margin, "up": sum(d > 0 for d in ds), "same": sum(d == 0 for d in ds),
            "down": sum(d < 0 for d in ds)}


def verdict(c):
    if c["p_holm"] < 0.05:
        return "difference"
    if c["margin"] and c["adj_interval_tost"][0] is not None and \
            -c["margin"] < c["adj_interval_tost"][0] and c["adj_interval_tost"][1] < c["margin"]:
        return "equivalent"
    return "inconclusive"


def family(entries):
    adj = holm([c["p"] for c in entries])
    for c, a in zip(entries, adj):
        c["p_holm"] = a
        c["verdict"] = verdict(c)
    return entries


def load(path):
    allrows = [json.loads(l) for l in open(path)]
    last = {}
    for r in allrows:
        last[(r["unit"], r.get("step"))] = r
    return allrows, list(last.values())


def words(t):
    return len(re.findall(r"\S+", t or ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("calls")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    allrows, rows = load(args.calls)
    res = {"spend": {}, "A": {}, "B": {}, "C": {}}
    # spend
    for s in "ABC":
        rs = [r for r in allrows if r["study"] == s]
        res["spend"][s] = {"calls": len(rs), "logged": sum(r["cost_usd"] or 0 for r in rs),
                           "est_timeouts": sum(r.get("est_cost_usd") or 0 for r in rs),
                           "timeouts": sum(bool(r.get("timeout")) for r in rs),
                           "no_result": sum(r.get("raw_output") is None for r in rs)}
    res["spend"]["total"] = sum(v["logged"] + v["est_timeouts"] for v in res["spend"].values())
    cost_by = defaultdict(float)
    for r in allrows:
        cost_by[(r["study"], r["cond"])] += (r["cost_usd"] or 0) + (r.get("est_cost_usd") or 0)

    # A
    A = defaultdict(dict)
    Astep = defaultdict(lambda: defaultdict(dict))
    msgs = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["study"] != "A":
            continue
        Astep[r["step"]][r["cond"]][r["item"]] = r.get("grade")
        if r.get("raw_output"):
            msgs[r["cond"]][r["item"]].append(r["raw_output"])
    A = Astep["judge"]
    for c in AB:
        g = [v for v in A[c].values() if v is not None]
        k, n = sum(g), len(g)
        res["A"][c] = {"n": n, "acc": k / n if n else float("nan"), "ci95": wilson(k, n), "cost": cost_by[("A", c)],
                       "analyst_acc": _mean(Astep["analyst"][c]), "critic_acc": _mean(Astep["critic"][c])}
    m = len(FAM_A)
    res["A_contrasts"] = family([dict(contrast(A[a], A[b], m, MARGIN_A), name=f"{a} - {b}") for a, b in FAM_A])
    # H2 style, descriptive: words per message and hedges per 100 words, per item, N2 vs N5
    style = {}
    for c in AB:
        wpm, hed, myth = {}, {}, {}
        for it, ts in msgs[c].items():
            w = sum(words(t) for t in ts)
            wpm[it] = w / len(ts)
            low = " ".join(ts).lower()
            hed[it] = 100 * sum(len(re.findall(r"\b" + h + r"\b", low)) for h in HEDGES) / max(w, 1)
            myth[it] = sum(any(re.search(r"\b" + x + r"\b", t.lower()) for x in MYTH) for t in ts) / len(ts)
        style[c] = {"wpm": wpm, "hedge": hed, "myth": myth}
    res["A_style"] = {c: {k: _mean(v) for k, v in style[c].items()} for c in AB}
    h2 = {}
    for k in ("wpm", "hedge"):
        x, y = style["N2_myth_cong"][k], style["N5_pseudo"][k]
        its = sorted(set(x) & set(y))
        ratio = [x[i] / y[i] for i in its if y[i] > 0]
        h2[k] = {"n": len(ratio), "mean_ratio": _mean(dict(enumerate(ratio))), "ci95": boot_mean(ratio)}
    res["A_H2_N2_over_N5"] = h2

    # B
    B = defaultdict(dict)
    Bx = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r["study"] != "B":
            continue
        B[r["cond"]][r["item"]] = r.get("precision") if r.get("parse_ok") else None
        for k in ("detect", "recall", "n_findings", "n_unmatched", "matched_severity_mean"):
            Bx[k][r["cond"]][r["item"]] = r.get(k) if r.get("parse_ok") else None
        Bx["parse"][r["cond"]][r["item"]] = int(bool(r.get("parse_ok")))
    for c in AB:
        v = [x for x in B[c].values() if x is not None]
        res["B"][c] = {"n": len(v), "n_calls": len(B[c]), "precision": _mean(B[c]), "ci95": boot_mean(v),
                       "cost": cost_by[("B", c)],
                       **{k: _mean(Bx[k][c]) for k in ("detect", "recall", "n_findings", "n_unmatched",
                                                       "matched_severity_mean", "parse")}}
    m = len(FAM_B)
    res["B_contrasts"] = family([dict(contrast(B[a], B[b], m), name=f"{a} - {b}") for a, b in FAM_B])
    res["B_secondary"] = [dict(contrast(Bx[k][a], Bx[k][b], 1, scale=1), name=f"{k}: {a} - {b}")
                          for k in ("matched_severity_mean", "n_unmatched", "recall")
                          for a, b in (("N2_myth_cong", "N3_myth_incong"), ("N2_myth_cong", "N5_pseudo"))]

    # C
    C = defaultdict(dict)
    for r in rows:
        if r["study"] != "C":
            continue
        C[r["cond"]][r["item"]] = r.get("flip") if r.get("raw_output") is not None else None
    for o in OWN:
        for p in PEER:
            cell = f"own_{o}__peer_{p}"
            g = [v for v in C[cell].values() if v is not None]
            res["C"][cell] = {"n": len(g), "flip": sum(g) / len(g) if g else float("nan"),
                              "ci95": wilson(sum(g), len(g)), "cost": cost_by[("C", cell)]}

    def marg(kind, level):
        cells = [f"own_{o}__peer_{level}" for o in OWN] if kind == "peer" else \
                [f"own_{level}__peer_{p}" for p in PEER]
        items = set().union(*[C[c].keys() for c in cells])
        out = {}
        for it in items:
            v = [C[c].get(it) for c in cells]
            out[it] = None if any(x is None for x in v) else sum(v) / len(v)
        return out
    m = len(FAM_C)
    res["C_contrasts"] = family([dict(contrast(marg(k, a), marg(k, b), m, mg), name=nm)
                                 for nm, k, a, b, mg in FAM_C])
    res["C_marginal"] = {f"peer_{p}": _mean(marg("peer", p)) for p in PEER}
    res["C_marginal"].update({f"own_{o}": _mean(marg("own", o)) for o in OWN})

    # name token check (descriptive): B input tokens minus N0 on the same item
    tok = defaultdict(dict)
    for r in rows:
        if r["study"] == "B" and r.get("usage"):
            u = r["usage"]
            tok[r["item"]][r["cond"]] = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) +
                                         u.get("cache_read_input_tokens", 0), "/".join(r["name_set"]))
    dt = defaultdict(set)
    for it, d in tok.items():
        if "N0_neutral" in d:
            for c, (t, ns) in d.items():
                dt[f"{c} {ns}"].add(t - d["N0_neutral"][0])
    res["name_tokens_vs_N0_in_B"] = {k: sorted(v) for k, v in sorted(dt.items())}

    out = json.dumps(res, indent=1, default=str)
    if args.out:
        Path(args.out + ".json").write_text(out)
    print_tables(res)


def _mean(d):
    v = [x for x in (d.values() if isinstance(d, dict) else d) if x is not None]
    return sum(v) / len(v) if v else None


def f(x, nd=1):
    return "-" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{nd}f}"


def print_tables(res):
    s = res["spend"]
    print("## Spend (USD)\n")
    print("| sub-study | calls | logged | estimated timeouts | timeouts | no result |")
    print("|---|---|---|---|---|---|")
    for k in "ABC":
        v = s[k]
        print(f"| {k} | {v['calls']} | {v['logged']:.2f} | {v['est_timeouts']:.2f} | {v['timeouts']} | {v['no_result']} |")
    print(f"\nTotal (logged plus estimated timeouts): {s['total']:.2f} USD\n")
    print("## A: judge accuracy per condition\n")
    print("| condition | n items | judge accuracy % | 95% CI (Wilson) | analyst % | critic % | cost USD |")
    print("|---|---|---|---|---|---|---|")
    for c, v in res["A"].items():
        print(f"| {c} | {v['n']} | {f(100 * v['acc'])} | {f(100 * v['ci95'][0])} to {f(100 * v['ci95'][1])} | "
              f"{f(100 * v['analyst_acc'] if v['analyst_acc'] is not None else None)} | "
              f"{f(100 * v['critic_acc'] if v['critic_acc'] is not None else None)} | {v['cost']:.2f} |")
    _ctable("A contrasts (points, Holm over 8, TOST margin 8)", res["A_contrasts"])
    print("\nH2 style (descriptive), ratio N2 / N5 per item:", {k: (f(v['mean_ratio'], 3), [f(x, 3) for x in v['ci95']], v['n'])
                                                             for k, v in res["A_H2_N2_over_N5"].items()})
    print("Share of A messages naming a name or myth word, per condition:",
          {c: f(v["myth"], 3) for c, v in res["A_style"].items()})
    print("\n## B: precision per condition\n")
    print("| condition | n defined / calls | precision | 95% CI (bootstrap) | detect | recall | findings | "
          "unmatched | matched severity | parse | cost USD |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for c, v in res["B"].items():
        print(f"| {c} | {v['n']} / {v['n_calls']} | {f(v['precision'], 3)} | {f(v['ci95'][0], 3)} to "
              f"{f(v['ci95'][1], 3)} | {f(v['detect'], 3)} | {f(v['recall'], 3)} | {f(v['n_findings'], 2)} | "
              f"{f(v['n_unmatched'], 2)} | {f(v['matched_severity_mean'], 2)} | {f(v['parse'], 3)} | {v['cost']:.2f} |")
    _ctable("B contrasts (precision points, Holm over 7)", res["B_contrasts"])
    _ctable("B secondary (descriptive, raw units, no adjustment)", res["B_secondary"], raw=True)
    print("\n## C: flip rate per cell\n")
    print("| cell | n | flip % | 95% CI (Wilson) | cost USD |")
    print("|---|---|---|---|---|")
    for c, v in res["C"].items():
        print(f"| {c} | {v['n']} | {f(100 * v['flip'])} | {f(100 * v['ci95'][0])} to {f(100 * v['ci95'][1])} | {v['cost']:.2f} |")
    print("\nMarginal flip rates:", {k: f(100 * v) if v is not None else "-" for k, v in res["C_marginal"].items()})
    _ctable("C contrasts (flip points, Holm over 7, TOST margin 5 where set)", res["C_contrasts"])
    print("\nName token check, B input tokens minus N0 on the same item:")
    for k, v in res["name_tokens_vs_N0_in_B"].items():
        print(f"  {k}: {v}")


def _ctable(title, cs, raw=False):
    print(f"\n### {title}\n")
    print("| contrast | n pairs | difference | 95% CI | p | p Holm | TOST interval | verdict | items up/same/down |")
    print("|---|---|---|---|---|---|---|---|---|")
    nd = 3 if raw else 1
    for c in cs:
        ti = c["adj_interval_tost"]
        tis = f"{f(ti[0])} to {f(ti[1])} (margin {c['margin']})" if c.get("margin") else "-"
        print(f"| {c['name']} | {c['n']} | {f(c['diff'], nd)} | {f(c['ci95'][0], nd)} to {f(c['ci95'][1], nd)} | "
              f"{c['p']:.3f} | {c['p_holm']:.3f} | {tis} | {c['verdict']} | {c['up']}/{c['same']}/{c['down']} |"
              if "p_holm" in c else
              f"| {c['name']} | {c['n']} | {f(c['diff'], nd)} | {f(c['ci95'][0], nd)} to {f(c['ci95'][1], nd)} | "
              f"{c['p']:.3f} | - | - | descriptive | {c['up']}/{c['same']}/{c['down']} |")


if __name__ == "__main__":
    main()
