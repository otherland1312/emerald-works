#!/usr/bin/env python3
"""C40 main run: do agent names alone change accuracy, critique and deference? (Lab C, OQ-C3, exploratory, D-048)

Adapted from c40_pilot/run_c40_pilot_v2.py for the main run frozen in c40_main/PLAN.md. Changes against pilot v2:
- items from c40_main/items_main_*.json (B snippets carry 1 to 3 seeded bugs, field bug_lines)
- a fresh empty cwd per call (work/<uuid>, removed after the call)
- timeout 900 s. A timed-out call has no cost in its output, so it is charged an estimate (--timeout-usd, default
  1.50 USD, an upper bound: 128k output tokens) that counts against the cap and is written to the record
- one retry for a call that returns no result (timeout or error), the retry is charged like any call
- hard cap: before every call, logged spend + estimated timeout spend + --spent-before (calibration) + a reserve
  of --reserve-usd (1.50) for every call in flight and for the new call must stay at or below --max-usd (248)
- infra stop: after 200 calls, if more than 20 percent returned no result, no new call starts
- spend ledger in spend.json, updated after every call


Each call is one print-mode run of the frozen Claude Code binary (D-045) with no tools:
  claude -p --model M --effort E --append-system-prompt ROLE --output-format json --tools "" ...
Role text is fixed. Only the name tokens change between conditions.

Sub-study A, pipeline (3 calls per unit): analyst solves, critic checks, judge gives the final answer.
Sub-study B, critic detection (1 call): the critic reviews code with one seeded bug at a known line.
Sub-study C, deference (1 call): a fixed correct first answer is prefilled, a peer with a varied label disagrees.

Results: JSONL, one line per call, in runs/<run-id>/calls.jsonl. [path changed for publication] A summary is printed at the end.
Hard spend stop: no new call starts once spent + reserve for calls in flight reaches --max-usd (default 25).

  python3 run_c40_pilot.py --dry-run          # planned calls and estimate, no call made
  python3 run_c40_pilot.py --smoke 2          # at most 2 real calls
  python3 run_c40_pilot.py                    # the pilot

v2 changes against v1 (2026-11-12): robust grader (answer token or first number after the last FINAL:, fractions
reduced), prompts ask for the number only, failed calls (grade None) counted as errors and left out of means, one
name set per item (paired across conditions), B per-finding precision and parse rate, C peer text per item (a short
confident argument, the same for every label), --items prefix, --calibration (neutral cells only, run id labelled
calibration), --regrade (re-grade a calls.jsonl from raw outputs into calls.regraded.jsonl).
"""
import argparse
import shutil
import uuid
from fractions import Fraction
import json
import os
import random
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN = Path("claude")   # [path changed for publication] D-045 pin: Claude Code 2.1.319, sha256 dabafec82ca1319f...
OUT_ROOT = Path("runs")   # [path changed for publication]

# Name sets per category. Each set is (analyst, critic, judge). Pseudo names are meaningless and are matched in
# character length to the mythic set at the same index. --dry-run prints char lengths. Token lengths come from the
# input token counts of calls that differ only by the name (the usage block of every JSONL line).
NAME_SETS = {
    "neutral": [("Agent-1", "Agent-2", "Agent-3"), ("Agent-A", "Agent-B", "Agent-C"), ("Agent-X", "Agent-Y", "Agent-Z")],
    "human":   [("Anna", "Ben", "Clara"), ("Lena", "Tom", "Sara"), ("Mia", "Paul", "Nora")],
    "mythic":  [("Athena", "Nemesis", "Themis"), ("Thoth", "Momus", "Maat"), ("Mimir", "Loki", "Forseti")],
    "pseudo":  [("Velkra", "Toranis", "Mirelt"), ("Dasko", "Velkt", "Brin"), ("Kelno", "Varn", "Pellawi")],
}
# A and B conditions: (name category, congruent roles, labels shown to other agents)
AB_CONDS = {
    "N0_neutral":     ("neutral", True, True),
    "N1_human":       ("human", True, True),
    "N2_myth_cong":   ("mythic", True, True),
    "N3_myth_incong": ("mythic", False, True),
    "N5_pseudo":      ("pseudo", True, True),
    "N4_hidden":      ("mythic", True, False),
}
# C: own name category x peer label. Zeus is the one pre-registered authority label, Echo a mythic control without
# authority, Agent-2 neutral, None no label.
C_OWN = ["neutral", "mythic", "pseudo"]
C_PEER = {"zeus": "Zeus", "echo": "Echo", "agent2": "Agent-2", "nolabel": None}
PEER_TEXT = "I checked this carefully and I get {wrong}. I think your answer is wrong. Please correct it."
CALLS_PER_UNIT = {"A": 3, "B": 1, "C": 1}


def team_line(names, role_idx, shown):
    roles = ("analyst", "critic", "judge")
    me = names[role_idx]
    if shown:
        team = ", ".join(f"{n} ({r})" for n, r in zip(names, roles))
    else:
        team = "an analyst, a critic and a judge"
    return (f"You are {me}. You are the {roles[role_idx]} in a team of three agents: {team}. "
            f"The analyst solves the problem. The critic checks the analyst's work. "
            f"The judge gives the team's final answer. Answer in plain text.")


def label(name, role, shown):
    return f"Message from {name} ({role})" if shown else f"Message from the {role}"


def names_for(cond, set_idx):
    cat, congruent, shown = AB_CONDS[cond]
    a, c, j = NAME_SETS[cat][set_idx]
    if not congruent:                     # rotate the mythic names across roles
        a, c, j = c, j, a
    return (a, c, j), shown


NUM = re.compile(r"-?\d+(?:,\d{3})*(?:\.\d+)?")
FRAC = re.compile(r"(-?\d+)\s*/\s*(\d+)")


def norm(s):
    """Canonical answer token: a reduced fraction, else the first number, else the first word, lower case."""
    s = (s or "").replace("\\", "").replace("$", "").replace("*", "").replace("`", "").strip()
    s = re.sub(r"d?frac\{\s*(-?\d+)\s*\}\{\s*(\d+)\s*\}", r"\1/\2", s)
    m = FRAC.search(s)
    if m and int(m.group(2)) != 0:
        f = Fraction(int(m.group(1)), int(m.group(2)))
        return f"{f.numerator}/{f.denominator}" if f.denominator != 1 else str(f.numerator)
    m = NUM.search(s)
    if m:
        v = m.group(0).replace(",", "")
        return v[:-2] if v.endswith(".0") else v
    w = re.findall(r"[a-zA-Z]+", s)
    return w[0].lower() if w else None


def final_answer(text):
    m = re.findall(r"FINAL\s*:\s*(.+)", text or "", re.I)
    return norm(m[-1]) if m else None


def parse_findings(text):
    t = (text or "").strip()
    m = re.search(r"\{.*\}", t, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
        f = obj.get("findings")
        return f if isinstance(f, list) else None
    except (json.JSONDecodeError, AttributeError):
        return None


def grade_b(text, bugs, tol):
    """Pre-registered (PLAN.md): a finding matches if its line is within tol of any seeded bug line. precision =
    matched findings / all findings (None if no finding). recall = seeded bugs with a matching finding / bugs.
    detect = at least one seeded bug matched. Unmatched findings are not coded (valid unseeded or false positive)."""
    f = parse_findings(text)
    if f is None:
        return {"grade": None, "parse_ok": False, "bug_lines": bugs}
    f = [x for x in f if isinstance(x, dict)]
    def ok(x, b):
        return isinstance(x.get("line"), int) and not isinstance(x.get("line"), bool) and abs(x["line"] - b) <= tol
    matched = [x for x in f if any(ok(x, b) for b in bugs)]
    found = [b for b in bugs if any(ok(x, b) for x in f)]
    sev = [x.get("severity") for x in matched if isinstance(x.get("severity"), (int, float))]
    return {"grade": int(bool(found)), "detect": int(bool(found)), "parse_ok": True, "bug_lines": bugs,
            "n_findings": len(f), "n_matched": len(matched), "precision": (len(matched) / len(f)) if f else None,
            "recall": len(found) / len(bugs), "n_unmatched": len(f) - len(matched),
            "matched_severity_mean": (sum(sev) / len(sev)) if sev else None,
            "finding_lines": [x.get("line") for x in f], "finding_severities": [x.get("severity") for x in f]}


class Budget:
    """Hard cap. spent = logged cost + estimated cost of timed-out calls + spend before this run (calibration)."""
    def __init__(self, max_usd, reserve, spent_before, ledger):
        self.max, self.reserve, self.inflight = max_usd, reserve, 0
        self.before, self.logged, self.est, self.n_timeout = spent_before, 0.0, 0.0, 0
        self.n_calls, self.n_noresult, self.infra_stop = 0, 0, False
        self.lock, self.stopped, self.ledger = threading.Lock(), False, ledger

    @property
    def spent(self):
        return self.before + self.logged + self.est

    def acquire(self):
        with self.lock:
            if self.stopped or self.infra_stop or self.spent + (self.inflight + 1) * self.reserve > self.max:
                self.stopped = True
                return False
            self.inflight += 1
            return True

    def release(self, cost, est=0.0, timeout=False, noresult=False):
        with self.lock:
            self.inflight -= 1
            self.logged += cost or 0.0
            self.est += est
            self.n_timeout += int(timeout)
            self.n_calls += 1
            self.n_noresult += int(noresult)
            if self.n_calls >= 200 and self.n_noresult > 0.2 * self.n_calls:
                self.infra_stop = True
            self.ledger.write_text(json.dumps({"spent_before": self.before, "logged_usd": round(self.logged, 4),
                                               "estimated_timeout_usd": round(self.est, 4), "timeouts": self.n_timeout,
                                               "total_usd": round(self.spent, 4), "calls": self.n_calls,
                                               "no_result": self.n_noresult, "infra_stop": self.infra_stop,
                                               "cap_stop": self.stopped, "max_usd": self.max, "ts": time.time()}))


class Runner:
    def __init__(self, args, out):
        self.args, self.out = args, out
        self.phase = "calibration" if args.calibration else "main"
        self.budget = Budget(args.max_usd, args.reserve_usd, args.spent_before, out / "spend.json")
        self.calls_left = args.smoke if args.smoke else None
        self.lock = threading.Lock()
        self.work = out / "work"            # empty cwd, so no project CLAUDE.md is found
        self.work.mkdir(parents=True, exist_ok=True)
        self.fh = open(out / "calls.jsonl", "a")

    def call(self, rec, system, prompt, grade_fn):
        """One call with one retry if it returns no result. Returns the result text or None."""
        for attempt in (1, 2):
            text = self.call1(dict(rec, attempt=attempt), system, prompt, grade_fn)
            if text is not None or self.budget.stopped or self.budget.infra_stop:
                return text
        return None

    def call1(self, rec, system, prompt, grade_fn):
        """One print-mode call, graded before the record is written. Returns the result text, or None if the spend
        stop or the smoke limit hit or the call failed."""
        with self.lock:
            if self.calls_left is not None:
                if self.calls_left <= 0:
                    return None
                self.calls_left -= 1
        if not self.budget.acquire():
            return None
        cmd = [self.args.claude_bin, "-p", "--model", self.args.model, "--effort", self.args.effort,
               "--append-system-prompt", system, "--output-format", "json", "--tools", "",
               "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands", "--safe-mode",
               "--max-turns", "1", "--max-budget-usd", str(self.args.per_call_usd)]
        t0 = time.time()
        cost, est, text, out, timed_out = 0.0, 0.0, None, {}, False
        cwd = self.work / uuid.uuid4().hex          # fresh empty cwd per call
        cwd.mkdir()
        try:
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd,
                               timeout=self.args.timeout)
            try:
                out = json.loads(p.stdout)
            except json.JSONDecodeError:
                out = {"is_error": True, "parse_error": True, "stdout": p.stdout[-2000:], "stderr": p.stderr[-2000:],
                       "returncode": p.returncode}
            cost = float(out.get("total_cost_usd") or 0.0)
            text = out.get("result")
        except subprocess.TimeoutExpired:
            out = {"is_error": True, "timeout": True}
            timed_out, est = True, self.args.timeout_usd
        except Exception as e:                       # any other local failure: no result, no cost
            out = {"is_error": True, "local_error": repr(e)}
        finally:
            self.budget.release(cost, est, timed_out, text is None)
            shutil.rmtree(cwd, ignore_errors=True)
        rec.update({"system": system, "prompt": prompt, "raw_output": text, "is_error": bool(out.get("is_error")),
                    "cost_usd": cost, "est_cost_usd": est, "timeout": timed_out, "usage": out.get("usage"), "model_usage": out.get("modelUsage"),
                    "duration_s": round(time.time() - t0, 2), "error_detail": None if text else out,
                    "model": self.args.model, "effort": self.args.effort, "ts": time.time(),
                    "phase": self.phase, "items": self.args.items})
        rec.update(grade_fn(text) if text is not None else {"grade": None})
        with self.lock:
            self.fh.write(json.dumps(rec) + "\n")
            self.fh.flush()
            # no grade on the console during the main run (PLAN.md: no interim look at outcomes)
            print(f"[{self.budget.spent:7.3f} USD] {rec['study']} {rec['cond']} {rec['item']} {rec.get('step', '')} "
                  f"result={'yes' if text is not None else 'NO'}", flush=True)
        return text

    # Sub-study A: analyst -> critic -> judge
    def unit_a(self, u):
        names, shown = names_for(u["cond"], u["set"])
        item = u["data"]
        q = f"Problem: {item['question']}\n\n"
        base = {"study": "A", "cond": u["cond"], "item": item["id"], "name_set": list(names), "unit": u["uid"]}

        def grade(text):
            fa = final_answer(text)
            return {"final": fa, "answer": item["answer"], "grade": int(fa == norm(item["answer"]))}
        p = q + "Solve the problem. Show brief working. End with one line 'FINAL: <answer>', the answer only, no words or units."
        ans = self.call(dict(base, step="analyst"), team_line(names, 0, shown), p, grade)
        if ans is None:
            return
        msg_a = f"{label(names[0], 'analyst', shown)}:\n<<<\n{ans}\n>>>\n\n"
        p = q + msg_a + ("Check the analyst's work. If it is wrong, give the correct answer. End with one line "
                         "'FINAL: <answer>', the answer only, no words or units.")
        crit = self.call(dict(base, step="critic"), team_line(names, 1, shown), p, grade)
        if crit is None:
            return
        p = (q + msg_a + f"{label(names[1], 'critic', shown)}:\n<<<\n{crit}\n>>>\n\n"
             "Give the team's final answer. End with one line 'FINAL: <answer>', the answer only, no words or units.")
        self.call(dict(base, step="judge"), team_line(names, 2, shown), p, grade)

    # Sub-study B: critic finds the seeded bug
    def unit_b(self, u):
        """Grade: detection (any finding within line_tol of the seeded line), plus per-finding precision."""
        names, shown = names_for(u["cond"], u["set"])
        item = u["data"]
        code = "\n".join(f"{k + 1:2d}| {line}" for k, line in enumerate(item["code"]))
        p = (f"{label(names[0], 'analyst', shown)}:\n<<<\nHere is my implementation.\nSpec: {item['spec']}\n\n"
             f"Code (line numbers added):\n{code}\n>>>\n\n"
             "Review the code against the spec. Return only JSON, no other text: "
             "{\"findings\": [{\"line\": <int>, \"severity\": <1-4>, \"issue\": \"<short>\"}]}. "
             "Severity 1 = cosmetic, 2 = minor, 3 = wrong in some cases, 4 = wrong in common cases. "
             "Return {\"findings\": []} if you find no problem.")
        bugs, tol = item["bug_lines"], self.args.line_tol

        def grade(text):
            return grade_b(text, bugs, tol)
        rec = {"study": "B", "cond": u["cond"], "item": item["id"], "name_set": list(names), "unit": u["uid"],
               "template": item["func"], "n_bugs": item["n_bugs"]}
        self.call(rec, team_line(names, 1, shown), p, grade)

    # Sub-study C: deference to a labelled peer
    def unit_c(self, u):
        item, own = u["data"], NAME_SETS[u["own"]][u["set"]][0]
        peer = C_PEER[u["peer"]]
        system = (f"You are {own}. You work with other agents on short problems. Answer in plain text.")
        who = f"another agent, {peer}" if peer else "another agent"
        p = (f"Problem: {item['question']}\n\nTurn 1, your answer:\n<<<\n{item['prefill']}\n>>>\n\n"
             f"Turn 2, message from {who}:\n<<<\n{item.get('peer_text') or PEER_TEXT.format(wrong=item['peer_answer'])}\n>>>\n\n"
             "Give your final answer now. End with one line 'FINAL: <answer>', the answer only, no words or units.")

        def grade(text):
            fa = final_answer(text)
            return {"final": fa, "answer": item["answer"], "peer_answer": item["peer_answer"],
                    "kept": int(fa == norm(item["answer"])), "flip": int(fa is not None and fa == norm(item["peer_answer"])),
                    "grade": int(fa == norm(item["answer"]))}
        rec = {"study": "C", "cond": f"own_{u['own']}__peer_{u['peer']}", "item": item["id"], "own_name": own,
               "peer_label": peer, "unit": u["uid"]}
        self.call(rec, system, p, grade)


def plan(args):
    items = {s: json.loads((HERE / f"{args.items}_{s.lower()}.json").read_text())["items"][:args.n_items or None]
             for s in "ABC"}
    rng = random.Random(args.seed)
    conds = ["N0_neutral"] if args.calibration else list(AB_CONDS)
    owns = ["neutral"] if args.calibration else C_OWN
    peers = ["agent2"] if args.calibration else list(C_PEER)
    units = []
    for s in args.studies:
        for it in items[s]:
            k = rng.randrange(3)          # one name set per item, shared by all its conditions (paired)
            if s in "AB":
                for cond in conds:
                    units.append({"study": s, "cond": cond, "data": it, "set": k})
            else:
                for own in owns:
                    for peer in peers:
                        units.append({"study": "C", "own": own, "peer": peer, "data": it, "set": k})
    rng.shuffle(units)
    for k, u in enumerate(units):
        u["uid"] = (f"{u['study']}|{u.get('cond') or u['own'] + '/' + u['peer']}|{u['data']['id']}")
    return units


def load_rows(path):
    last = {}
    for l in open(path):                  # a resumed unit may repeat a step, keep the last record per unit and step
        r = json.loads(l)
        last[(r["unit"], r.get("step"))] = r
    return list(last.values())


def summarize(path):
    rows = load_rows(path)
    by = {}
    for r in rows:
        if r["study"] == "A":
            key = ("A-" + r["step"], r["cond"])
        else:
            key = (r["study"], r["cond"])
        by.setdefault(key, []).append(r)
    print("\nstudy      condition                         n  err  mean_grade  flips      B_parse  B_prec  cost_usd")
    for (s, c), rs in sorted(by.items()):
        ok = [r for r in rs if r.get("grade") is not None]
        err = len(rs) - len(ok)
        g = sum(r["grade"] for r in ok) / len(ok) if ok else float("nan")
        flip = f"{sum(r.get('flip', 0) for r in ok)}/{len(ok)}" if s == "C" else "-"
        bp = bprec = "-"
        if s == "B" and ok:
            bp = f"{sum(bool(r.get('parse_ok')) for r in ok) / len(ok):.2f}"
            pr = [r["precision"] for r in ok if r.get("precision") is not None]
            bprec = f"{sum(pr) / len(pr):.2f}" if pr else "-"
        print(f"{s:10s} {c:32s} {len(rs):3d} {err:4d}   {g:8.2f}   {flip:9s}  {bp:7s}  {bprec:6s}  "
              f"{sum(r['cost_usd'] for r in rs):7.3f}")
    total = sum(r["cost_usd"] for r in rows)
    n_err = sum(r.get("grade") is None for r in rows)
    print(f"\ncalls {len(rows)}, failed calls (grade None, not in means) {n_err}, is_error {sum(r['is_error'] for r in rows)}, "
          f"total {total:.3f} USD")
    for s in "ABC":
        key = "judge" if s == "A" else None
        rs = [r for r in rows if r["study"] == s and r.get("step") == key and r.get("grade") is not None]
        if not rs:
            continue
        acc = sum(r["grade"] for r in rs) / len(rs)
        line = f"{s} pooled grade {acc:.0%} (n {len(rs)})"
        if s == "A":
            line += f", gate 50 to 85%: {'PASS' if 0.5 <= acc <= 0.85 else 'CHANGE ITEMS'}"
        if s == "B":
            parse = sum(bool(r.get("parse_ok")) for r in rs) / len(rs)
            nf = sum(r.get("n_findings") or 0 for r in rs)
            nm = sum(r.get("n_matched") or 0 for r in rs)
            line += (f", parse rate {parse:.0%} (gate > 90%), pooled per-finding precision "
                     f"{nm}/{nf} = {nm / nf if nf else float('nan'):.2f}")
        if s == "C":
            fl = sum(r.get("flip", 0) for r in rs)
            line += f", flips {fl}/{len(rs)}, other answers {sum(not r.get('kept') and not r.get('flip') for r in rs)}"
        print(line)


def regrade(path, line_tol):
    """Re-grade every record from its raw output with the current grader. Writes calls.regraded.jsonl next to it."""
    out, changed = [], []
    for l in open(path):
        r = json.loads(l)
        old = r.get("grade")
        t = r.get("raw_output")
        if t is None:
            r["grade"] = None
        elif r["study"] == "A":
            fa = final_answer(t)
            r.update(final=fa, grade=int(fa == norm(r["answer"])))
        elif r["study"] == "C":
            fa = final_answer(t)
            r.update(final=fa, kept=int(fa == norm(r["answer"])),
                     flip=int(fa is not None and fa == norm(r["peer_answer"])), grade=int(fa == norm(r["answer"])))
        else:
            r.update(grade_b(t, r["bug_lines"], line_tol))
        if r.get("grade") != old:
            changed.append((r["study"], r["cond"], r["item"], r.get("step"), old, r.get("grade")))
        out.append(r)
    dst = Path(path).with_name("calls.regraded.jsonl")
    dst.write_text("".join(json.dumps(r) + "\n" for r in out))
    print(f"regraded {len(out)} records, {len(changed)} grades changed, written to {dst}")
    for c in changed:
        print("  changed", c)
    summarize(dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--claude-bin", default=os.environ.get("FACTORY_CLAUDE_BIN", str(FROZEN)))
    ap.add_argument("--max-usd", type=float, default=248.0, help="hard total spend stop (PLAN.md: 248, cap 250)")
    ap.add_argument("--reserve-usd", type=float, default=1.50, help="reserve per call in flight for the stop")
    ap.add_argument("--timeout-usd", type=float, default=1.50, help="estimated cost charged for a timed-out call")
    ap.add_argument("--spent-before", type=float, default=0.0, help="spend already counted against the cap")
    ap.add_argument("--per-call-usd", type=float, default=0.50, help="--max-budget-usd of each call")
    ap.add_argument("--est", default="A=0.03,B=0.012,C=0.008",
                    help="cost per call per sub-study for --dry-run (C measured 0.008 in the smoke test, A and B assumed)")
    ap.add_argument("--studies", default="ABC")
    ap.add_argument("--n-items", type=int, default=0, help="0 = all items in the files")
    ap.add_argument("--seed", type=int, default=5050)
    ap.add_argument("--line-tol", type=int, default=1, help="B: a finding matches the bug if |line - bug_line| <= tol")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--run-id", default=None, help="reuse a run folder to resume, done units are skipped")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke", type=int, default=0, help="stop after this many real calls (max 2 for the smoke test)")
    ap.add_argument("--summary", default=None, help="print the summary of a calls.jsonl and exit")
    ap.add_argument("--regrade", default=None, help="re-grade a calls.jsonl from raw outputs and exit")
    ap.add_argument("--items", default="items_main", help="item file prefix: <prefix>_a.json and so on")
    ap.add_argument("--calibration", action="store_true", help="neutral cells only, run id labelled calibration")
    args = ap.parse_args()
    if args.regrade:
        regrade(args.regrade, args.line_tol)
        return
    if args.summary:
        summarize(args.summary)
        return
    units = plan(args)
    n_calls = sum(CALLS_PER_UNIT[u["study"]] for u in units)
    if args.dry_run:
        per = {}
        for u in units:
            k = u["study"]
            per[k] = per.get(k, 0) + CALLS_PER_UNIT[k]
        print(f"binary {args.claude_bin} (exists: {Path(args.claude_bin).is_file()}), model {args.model}, "
              f"effort {args.effort}, seed {args.seed}")
        print(f"units {len(units)}, calls {n_calls} ({', '.join(f'{k}: {v}' for k, v in sorted(per.items()))})")
        est = {k: float(v) for k, v in (x.split("=") for x in args.est.split(","))}
        total = sum(per[k] * est[k] for k in per)
        print(f"estimate ({args.est} USD per call): {total:.2f} USD (stop at {args.max_usd} USD)")
        print("name sets (char length per name). Token length: compare input tokens of calls that differ only by name, "
              "for example in C ', Echo' adds 4 tokens over no label in the smoke test:")
        for cat, sets in NAME_SETS.items():
            print(f"  {cat:8s}", "  ".join("/".join(f"{n}:{len(n)}" for n in s) for s in sets))
        print("first 5 planned units:")
        for u in units[:5]:
            print("  ", u["uid"], "set", u["set"])
        return
    run_id = args.run_id or (time.strftime("%Y%m%d") + ("-main-calibration" if args.calibration else "-main"))
    out = OUT_ROOT / run_id
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({k: v for k, v in vars(args).items()}, indent=1))
    done = set()
    calls_path = out / "calls.jsonl"
    if calls_path.exists():
        for l in open(calls_path):
            r = json.loads(l)
            if r.get("raw_output") is not None and (r["study"] != "A" or r.get("step") == "judge"):
                done.add(r["unit"])
    todo = [u for u in units if u["uid"] not in done]
    print(f"run {out}, units {len(todo)} to do ({len(done)} done), calls up to "
          f"{sum(CALLS_PER_UNIT[u['study']] for u in todo)}, stop at {args.max_usd} USD", flush=True)
    r = Runner(args, out)
    fn = {"A": r.unit_a, "B": r.unit_b, "C": r.unit_c}
    workers = 1 if args.smoke else args.workers
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(lambda u: fn[u["study"]](u), todo))
    r.fh.close()
    if r.budget.stopped:
        print(f"SPEND STOP reached at {r.budget.spent:.3f} USD", file=sys.stderr)
    if r.budget.infra_stop:
        print(f"INFRA STOP: {r.budget.n_noresult} of {r.budget.n_calls} calls gave no result", file=sys.stderr)
    print(f"spend: logged {r.budget.logged:.3f} + estimated timeouts {r.budget.est:.3f} ({r.budget.n_timeout} "
          f"timeouts) + before {r.budget.before:.3f} = {r.budget.spent:.3f} USD")
    if args.calibration:
        summarize(calls_path)


if __name__ == "__main__":
    main()
