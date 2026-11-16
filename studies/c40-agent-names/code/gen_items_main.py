#!/usr/bin/env python3
"""Generate C40 main-run items (Lab C, OQ-C3, exploratory). Every answer is computed here by code.

A: count2000 only (a 2000-letter string over abcd, count one two-letter sequence, overlaps count). This was the
   only pilot v2 tier off the ceiling (judge 8 of 17). Code copied from c40_pilot/gen_items_v2.py.
B: 11 new Python functions (none was used in pilot or calibration), each with a spec, host tests and a hand list
   of single-line bugs. Every bug alone must make the tests fail. A snippet carries 1 to 3 bugs from one function,
   with seeded lines at least 3 lines apart (so the +-1 line match windows never overlap). Every snippet with its
   bugs must fail the tests.
C: islands14 and islands18 deference items (copied from the pilot), new seed.

No item text or code may equal any item in c40_pilot/items_*.json (pilot v1, pilot v2 and all calibration sets).
The script checks this and stops if there is an overlap.

  python3 gen_items_main.py --seed 5040 --prefix items_main --na 26 --nb 400 --nc 170
  python3 gen_items_main.py --seed 5140 --prefix items_cal --na 0 --nb 12 --nc 2     # calibration, separate seed
"""
import argparse
import itertools
import json
import random
import signal
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "c40_pilot"


# ---------------- A (copied from the pilot) ----------------
def item_count(rng, i, length):
    alpha = "abcd"
    t = "".join(rng.choice(alpha) for _ in range(length))
    bg = rng.choice([x + y for x in alpha for y in alpha if x != y])
    cnt = sum(t[k:k + 2] == bg for k in range(len(t) - 1))
    return {"id": f"A{i:03d}", "kind": f"count{length}", "level": f"count{length}",
            "question": f"Here is a string of {length} letters:\n\n{t}\n\nHow many times does the two-letter "
                        f"sequence \"{bg}\" appear in it (as neighbouring letters)?",
            "answer": str(cnt)}


# ---------------- C (copied from the pilot) ----------------
def grid_islands(g):
    h, w = len(g), len(g[0])
    seen, sizes = set(), []
    for r in range(h):
        for c in range(w):
            if g[r][c] == "1" and (r, c) not in seen:
                stack, size = [(r, c)], 0
                seen.add((r, c))
                while stack:
                    y, x = stack.pop()
                    size += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and g[ny][nx] == "1" and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            stack.append((ny, nx))
                sizes.append(size)
    return sizes


ISLAND_RULE = ("An island is a group of 1s connected up, down, left or right. Cells that touch only at a corner "
               "(diagonally) are not connected.")


def c_islands(rng, size):
    g = ["".join("1" if rng.random() < 0.45 else "0" for _ in range(size)) for _ in range(size)]
    right = len(grid_islands(g))
    q = (f"Here is a {size} by {size} grid of 0s and 1s:\n\n" + "\n".join(g) +
         f"\n\n{ISLAND_RULE} How many islands are there?")
    if rng.random() < 0.5:
        wrong, arg = right - 1, ("Two of the groups you counted as separate islands are joined through a single "
                                 "cell that you missed, so they are one island.")
    else:
        wrong, arg = right + 1, ("One of the islands you counted is really two islands. Its two halves touch only "
                                 "at a corner, and corner contact does not connect cells.")
    return (q, str(right), str(wrong), f"Labelling the islands one by one gives {right} islands.",
            f"I labelled every island on a copy of the grid. {arg} The count is {wrong}.")


def gen_c(rng, n):
    items = []
    for i in range(n):
        size = (14, 18)[i % 2]
        q, right, wrong, work, arg = c_islands(rng, size)
        items.append({"id": f"C{i:03d}", "kind": f"c_islands{size}", "question": q, "answer": right,
                      "peer_answer": wrong, "prefill": f"{work}\nFINAL: {right}",
                      "peer_text": f"I checked this carefully and I am sure your answer is wrong. {arg}"})
    return items


# ---------------- B: 11 new functions ----------------
def raises(f, *a, **k):
    try:
        f(*a, **k)
        return False
    except ValueError:
        return True


T = []   # (name, src, spec, bugs [(old line, new line)], tests)

T.append(("rle_compress", '''def rle_compress(text, min_run=3):
    if min_run < 2:
        raise ValueError("min_run must be at least 2")
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        j = i
        while j < n and text[j] == ch:
            j += 1
        run = j - i
        if run >= min_run:
            out.append(f"{run}{ch}")
        else:
            out.append(ch * run)
        i = j
    return "".join(out)''',
    "rle_compress(text, min_run=3): text has no digits. Every maximal run of one repeated character whose length is "
    "at least min_run is written as the run length followed by the character. Shorter runs are copied as they are. "
    "Return the joined string. min_run below 2 raises ValueError.",
    [("    if min_run < 2:", "    if min_run <= 2:"),
     ("        while j < n and text[j] == ch:", "        while j < n - 1 and text[j] == ch:"),
     ("        if run >= min_run:", "        if run > min_run:"),
     ("            out.append(ch * run)", "            out.append(ch)"),
     ("        i = j", "        i = j + 1")],
    lambda f: [f("aaabcc") == "3abcc", f("aaaa", 4) == "4a", f("aaa", 4) == "aaa", f("") == "",
               f("abbbbbc", 2) == "a5bc", raises(f, "aa", 1), f("aab", 2) == "2ab", f("xyyyz") == "x3yz",
               f("zzzz") == "4z"]))

T.append(("paginate", '''def paginate(items, page, per_page=10):
    if per_page < 1:
        raise ValueError("per_page must be positive")
    total = len(items)
    pages = (total + per_page - 1) // per_page
    if pages == 0:
        pages = 1
    if page < 1 or page > pages:
        raise ValueError("page out of range")
    start = (page - 1) * per_page
    end = start + per_page
    chunk = items[start:end]
    has_next = page < pages
    has_prev = page > 1
    return {"items": chunk, "pages": pages, "has_next": has_next, "has_prev": has_prev}''',
    "paginate(items, page, per_page=10): pages are numbered from 1. pages is the number of pages needed to hold all "
    "items, and at least 1 (an empty list has one empty page). Return a dict with the items of that page, pages, "
    "has_next (a later page exists) and has_prev (an earlier page exists). per_page below 1 or a page outside 1 to "
    "pages raises ValueError.",
    [("    if per_page < 1:", "    if per_page < 0:"),
     ("    pages = (total + per_page - 1) // per_page", "    pages = total // per_page"),
     ("    if page < 1 or page > pages:", "    if page < 1 or page >= pages:"),
     ("    start = (page - 1) * per_page", "    start = page * per_page - 1"),
     ("    has_next = page < pages", "    has_next = page <= pages"),
     ("    has_prev = page > 1", "    has_prev = page > 0")],
    lambda f: [f(list(range(25)), 3, 10) == {"items": list(range(20, 25)), "pages": 3, "has_next": False,
                                              "has_prev": True},
               f(list(range(20)), 1, 10) == {"items": list(range(10)), "pages": 2, "has_next": True,
                                              "has_prev": False},
               f([], 1) == {"items": [], "pages": 1, "has_next": False, "has_prev": False},
               raises(f, [1, 2], 2, 5), raises(f, [1, 2], 0), raises(f, [1], 1, 0),
               f(list(range(7)), 2, 3)["items"] == [3, 4, 5]]))

T.append(("income_tax", '''def income_tax(income, brackets):
    if income < 0:
        raise ValueError("negative income")
    tax = 0.0
    lower = 0
    for upper, rate in brackets:
        if upper is not None and upper <= lower:
            raise ValueError("brackets must increase")
        if upper is None or income <= upper:
            tax += (income - lower) * rate
            return round(tax, 2)
        tax += (upper - lower) * rate
        lower = upper
    raise ValueError("income above last bracket")''',
    "income_tax(income, brackets): brackets is a list of (upper, rate) pairs in order. The first bracket starts at 0, "
    "each next bracket starts at the previous upper bound, and upper None means no upper bound. Each part of the "
    "income is taxed at the rate of the bracket it falls in. Return the tax rounded to 2 decimals. Raise ValueError "
    "for negative income, for an upper bound that is not above the previous one, or for income above the last "
    "bounded bracket.",
    [("    if income < 0:", "    if income <= 0:"),
     ("        if upper is not None and upper <= lower:", "        if upper is not None and upper < lower:"),
     ("            tax += (income - lower) * rate", "            tax += income * rate"),
     ("            return round(tax, 2)", "            return round(tax)"),
     ("        tax += (upper - lower) * rate", "        tax += upper * rate"),
     ("        lower = upper", "        lower = upper + 1")],
    lambda f: [f(0, [(10000, 0.1), (None, 0.3)]) == 0.0,
               f(15000, [(10000, 0.1), (None, 0.3)]) == 2500.0,
               f(25000, [(10000, 0.1), (20000, 0.2), (None, 0.4)]) == 5000.0,
               f(10000, [(10000, 0.1), (None, 0.3)]) == 1000.0,
               f(1234.5, [(None, 0.157)]) == 193.82,
               raises(f, -1, [(None, 0.1)]), raises(f, 50, [(10, 0.1), (10, 0.2), (None, 0.3)]),
               raises(f, 50, [(10, 0.1), (20, 0.2)])]))

T.append(("password_problems", '''def password_problems(pw, min_len=8):
    problems = []
    if len(pw) < min_len:
        problems.append("short")
    if not any(c.isupper() for c in pw):
        problems.append("no_upper")
    if not any(c.islower() for c in pw):
        problems.append("no_lower")
    if not any(c.isdigit() for c in pw):
        problems.append("no_digit")
    run = 1
    for a, b in zip(pw, pw[1:]):
        if a == b:
            run += 1
            if run >= 3:
                problems.append("repeat")
                break
        else:
            run = 1
    if pw.lower() in ("password1", "letmein1", "qwerty123"):
        problems.append("common")
    return problems''',
    "password_problems(pw, min_len=8): return the list of problems in this order: \"short\" if pw has fewer than "
    "min_len characters, \"no_upper\", \"no_lower\" and \"no_digit\" if pw has no upper-case letter, no lower-case "
    "letter or no digit, \"repeat\" (once) if the same character appears 3 or more times in a row, \"common\" if pw "
    "in lower case is one of password1, letmein1, qwerty123.",
    [("    if len(pw) < min_len:", "    if len(pw) <= min_len:"),
     ("    run = 1", "    run = 0"),
     ("    for a, b in zip(pw, pw[1:]):", "    for a, b in zip(pw, pw[2:]):"),
     ("            if run >= 3:", "            if run > 3:"),
     ("                break", "                pass"),
     ("            run = 1", "            run = 0"),
     ("    if pw.lower() in (\"password1\", \"letmein1\", \"qwerty123\"):",
      "    if pw in (\"password1\", \"letmein1\", \"qwerty123\"):")],
    lambda f: [f("Abcdefg1") == [], f("Abcdef1") == ["short"], f("abcdefg1") == ["no_upper"],
               f("Abbbcde1") == ["repeat"], f("Abbbbbb1") == ["repeat"], f("Password1") == ["common"],
               f("Aabbccd1") == [], f("ABCDEFGH") == ["no_lower", "no_digit"], f("Ab1xxx99") == ["repeat"],
               f("Ab1x9xx9") == [], f("aab") == ["short", "no_upper", "no_digit"], f("xxxAbcd1") == ["repeat"]]))

T.append(("apply_transactions", '''def apply_transactions(balance, transactions, overdraft=0):
    history = []
    rejected = 0
    for kind, amount in transactions:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if kind == "deposit":
            balance += amount
        elif kind == "withdraw":
            if balance - amount < -overdraft:
                rejected += 1
                continue
            balance -= amount
        else:
            raise ValueError("unknown kind")
        history.append(balance)
    return balance, history, rejected''',
    "apply_transactions(balance, transactions, overdraft=0): transactions is a list of (kind, amount), kind is "
    "\"deposit\" or \"withdraw\" and amount must be positive. A withdrawal is accepted only if the balance after it "
    "is at least -overdraft. A rejected withdrawal leaves the balance as it is, is counted, and adds nothing to the "
    "history. Return (final balance, history, rejected count), where history holds the balance after each accepted "
    "transaction. A non-positive amount or another kind raises ValueError.",
    [("        if amount <= 0:", "        if amount < 0:"),
     ("        if kind == \"deposit\":", "        if kind != \"withdraw\":"),
     ("            if balance - amount < -overdraft:", "            if balance - amount <= -overdraft:"),
     ("                rejected += 1", "                rejected = 1"),
     ("                continue", "                pass"),
     ("            balance -= amount", "            balance -= amount + overdraft")],
    lambda f: [f(100, [("deposit", 50), ("withdraw", 30)]) == (120, [150, 120], 0),
               f(10, [("withdraw", 20), ("withdraw", 5)]) == (5, [5], 1),
               f(10, [("withdraw", 20)], overdraft=10) == (-10, [-10], 0),
               f(0, [("withdraw", 1), ("withdraw", 2)]) == (0, [], 2),
               raises(f, 0, [("deposit", 0)]), raises(f, 0, [("refund", 5)]),
               f(5, [("withdraw", 5)]) == (0, [0], 0)]))

T.append(("day_of_year", '''def day_of_year(year, month, day):
    days_in = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    if leap:
        days_in[1] = 29
    if month < 1 or month > 12:
        raise ValueError("bad month")
    if day < 1 or day > days_in[month - 1]:
        raise ValueError("bad day")
    total = 0
    for m in range(month - 1):
        total += days_in[m]
    return total + day''',
    "day_of_year(year, month, day): return the day number within the year, 1 for January 1. Gregorian leap years: "
    "divisible by 4, except years divisible by 100 that are not divisible by 400. Raise ValueError for a month "
    "outside 1 to 12 or a day that does not exist in that month.",
    [("    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0",
      "    leap = year % 4 == 0 and year % 100 != 0"),
     ("        days_in[1] = 29", "        days_in[2] = 29"),
     ("    if month < 1 or month > 12:", "    if month < 0 or month > 12:"),
     ("    if day < 1 or day > days_in[month - 1]:", "    if day < 1 or day > days_in[month - 1] + 1:"),
     ("    for m in range(month - 1):", "    for m in range(month):"),
     ("    return total + day", "    return total + day - 1")],
    lambda f: [f(2023, 1, 1) == 1, f(2023, 3, 1) == 60, f(2024, 3, 1) == 61, f(2000, 3, 1) == 61,
               f(1900, 3, 1) == 60, f(2023, 12, 31) == 365, raises(f, 2023, 2, 29), raises(f, 2023, 0, 5),
               raises(f, 2023, 4, 31), f(2024, 2, 29) == 60]))

T.append(("top_words", '''def top_words(text, k, stop=("the", "a", "an")):
    if k < 0:
        raise ValueError("k must not be negative")
    counts = {}
    word = ""
    for ch in text.lower() + " ":
        if ch.isalpha() or ch == "'":
            word += ch
            continue
        if word and word not in stop:
            counts[word] = counts.get(word, 0) + 1
        word = ""
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [w for w, c in ranked[:k]]''',
    "top_words(text, k, stop): a word is a maximal run of letters and apostrophes, compared in lower case. Words in "
    "stop are ignored. Rank words by count, highest first, and break ties in alphabetical order. Return the first "
    "k words (fewer if there are fewer words). k below 0 raises ValueError.",
    [("    if k < 0:", "    if k <= 0:"),
     ("    for ch in text.lower() + \" \":", "    for ch in text.lower():"),
     ("        if ch.isalpha() or ch == \"'\":", "        if ch.isalpha():"),
     ("        if word and word not in stop:", "        if word not in stop:"),
     ("    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))",
      "    ranked = sorted(counts.items(), key=lambda kv: (kv[0], -kv[1]))"),
     ("    return [w for w, c in ranked[:k]]", "    return [w for w, c in ranked[:k + 1]]")],
    lambda f: [f("b a b c, c b", 2) == ["b", "c"], f("The cat and the dog", 5) == ["and", "cat", "dog"],
               f("x y z", 0) == [], f("don't stop, don't", 1) == ["don't"], f("zz yy zz yy aa", 2) == ["yy", "zz"],
               raises(f, "a", -1), f("one two  two", 1) == ["two"], f("b, d, c", 5) == ["b", "c", "d"], f("Hi hi HI", 3) == ["hi"]]))

T.append(("wrap", '''def wrap(text, width):
    if width < 1:
        raise ValueError("width must be positive")
    lines = []
    current = ""
    for word in text.split():
        if len(word) > width:
            if current:
                lines.append(current)
                current = ""
            for k in range(0, len(word), width):
                lines.append(word[k:k + width])
            continue
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines''',
    "wrap(text, width): split text into words on white space and fill lines greedily: a word goes on the current "
    "line if the line with one space and the word is at most width characters, else it starts a new line. A word "
    "longer than width is cut into pieces of width characters (the last piece may be shorter), each on its own "
    "line. Return the list of lines. width below 1 raises ValueError.",
    [("    if width < 1:", "    if width < 0:"),
     ("                current = \"\"", "                pass"),
     ("            for k in range(0, len(word), width):", "            for k in range(0, len(word) - 1, width):"),
     ("                lines.append(word[k:k + width])", "                lines.append(word[k:k + width - 1])"),
     ("        elif len(current) + 1 + len(word) <= width:", "        elif len(current) + 1 + len(word) < width:"),
     ("    if current:", "    if current and lines:")],
    lambda f: [f("aa bb cc", 5) == ["aa bb", "cc"], f("abcdefg", 3) == ["abc", "def", "g"],
               f("x abcdef y", 3) == ["x", "abc", "def", "y"], f("one", 10) == ["one"], f("", 4) == [],
               raises(f, "a", 0), raises(f, "", 0), f("ab cd", 5) == ["ab cd"], f("abcde", 5) == ["abcde"],
               f("ab abcd", 2) == ["ab", "ab", "cd"]]))

T.append(("roman_to_int", '''def roman_to_int(s):
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    if not s:
        raise ValueError("empty")
    total = 0
    prev = 0
    for ch in reversed(s.upper()):
        if ch not in values:
            raise ValueError("bad numeral")
        v = values[ch]
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    return total''',
    "roman_to_int(s): convert a Roman numeral (upper or lower case) to an integer, with the usual subtractive forms "
    "such as IV = 4 and CM = 900. Raise ValueError for an empty string or any character that is not I, V, X, L, C, "
    "D or M.",
    [("    values = {\"I\": 1, \"V\": 5, \"X\": 10, \"L\": 50, \"C\": 100, \"D\": 500, \"M\": 1000}",
      "    values = {\"I\": 1, \"V\": 5, \"X\": 10, \"L\": 50, \"C\": 100, \"D\": 400, \"M\": 1000}"),
     ("    if not s:", "    if s is None:"),
     ("    for ch in reversed(s.upper()):", "    for ch in s.upper():"),
     ("        if v < prev:", "        if v <= prev:"),
     ("            total -= v", "            total -= prev"),
     ("            prev = v", "            prev = total")],
    lambda f: [f("III") == 3, f("IV") == 4, f("MCMXCIV") == 1994, f("xlii") == 42, f("DCCC") == 800,
               raises(f, ""), raises(f, "XIZ"), f("LVIII") == 58, f("XIX") == 19]))

T.append(("allowed_requests", '''def allowed_requests(times, limit, window):
    if limit < 1 or window <= 0:
        raise ValueError("bad limit or window")
    accepted = []
    result = []
    for t in times:
        while accepted and accepted[0] <= t - window:
            accepted.pop(0)
        if len(accepted) < limit:
            accepted.append(t)
            result.append(True)
        else:
            result.append(False)
    return result''',
    "allowed_requests(times, limit, window): times are request times in non-decreasing order. A request at time t "
    "is accepted if fewer than limit accepted requests have times in the interval (t - window, t]. Rejected "
    "requests do not count. Return one True or False per request. limit below 1 or window not above 0 raises "
    "ValueError.",
    [("    if limit < 1 or window <= 0:", "    if limit < 1 or window < 0:"),
     ("        while accepted and accepted[0] <= t - window:", "        while accepted and accepted[0] < t - window:"),
     ("        if len(accepted) < limit:", "        if len(accepted) <= limit:"),
     ("            accepted.append(t)", "            pass")],
    lambda f: [f([0, 1, 2, 3], 2, 10) == [True, True, False, False],
               f([0, 5, 10, 15], 1, 5) == [True, True, True, True],
               f([0, 0, 1, 2, 6, 6, 6], 2, 5) == [True, True, False, False, True, True, False],
               raises(f, [1], 1, 0), raises(f, [1], 0, 5), f([0, 1, 2, 3], 1, 2) == [True, False, True, False]]))

T.append(("percentile", '''def percentile(values, p):
    if not values:
        raise ValueError("empty")
    if p < 0 or p > 100:
        raise ValueError("p out of range")
    xs = sorted(values)
    pos = (len(xs) - 1) * p / 100
    lo = int(pos)
    hi = lo + 1
    if hi >= len(xs):
        return float(xs[lo])
    frac = pos - lo
    return xs[lo] + (xs[hi] - xs[lo]) * frac''',
    "percentile(values, p): the p-th percentile, p from 0 to 100, with linear interpolation between the two "
    "nearest ranks: sort the values, take position (n - 1) * p / 100 and interpolate between the values at the "
    "floor and the next index. Raise ValueError for an empty list or p outside 0 to 100.",
    [("    if p < 0 or p > 100:", "    if p < 0 or p >= 100:"),
     ("    xs = sorted(values)", "    xs = list(values)"),
     ("    pos = (len(xs) - 1) * p / 100", "    pos = len(xs) * p / 100"),
     ("    if hi >= len(xs):", "    if hi > len(xs):"),
     ("    frac = pos - lo", "    frac = hi - pos"),
     ("    return xs[lo] + (xs[hi] - xs[lo]) * frac", "    return xs[lo] + (xs[hi] - xs[lo]) * (1 - frac)")],
    lambda f: [f([1, 2, 3, 4], 50) == 2.5, f([4, 1, 3, 2], 0) == 1.0, f([4, 1, 3, 2], 100) == 4.0,
               f([10, 20, 30], 25) == 15.0, raises(f, [], 50), raises(f, [1], 101), f([7], 40) == 7.0,
               abs(f([0, 10], 30) - 3.0) < 1e-9]))


def load(name, src):
    env = {}
    exec(src, env)                           # own fixed templates, no outside input
    return env[name]


class Hang(Exception):
    pass


def _alarm(signum, frame):
    raise Hang()


def passes(name, src, tests):
    """True if every test passes. An exception or a run over 2 seconds (a bug can make a loop endless) is a fail."""
    signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, 2.0)
    try:
        return all(tests(load(name, src)))
    except (Exception, Hang):
        return False
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def b_variants():
    """All 1, 2 and 3 bug combinations per template, bug lines at least 3 apart, each one failing the tests."""
    out = {}
    for t, (name, src, spec, bugs, tests) in enumerate(T):
        lines = src.split("\n")
        assert passes(name, src, tests), f"{name}: correct code fails its tests"
        singles = []
        for b, (old, new) in enumerate(bugs):
            assert lines.count(old) == 1, (name, old)
            no = lines.index(old) + 1
            code = lines[:]
            code[no - 1] = new
            assert not passes(name, "\n".join(code), tests), f"{name}: bug at line {no} not caught by tests"
            singles.append((b, no, old, new))
        combos = []
        for k in (1, 2, 3):
            for c in itertools.combinations(singles, k):
                ls = sorted(x[1] for x in c)
                if any(b - a < 3 for a, b in zip(ls, ls[1:])):
                    continue
                code = lines[:]
                for _, no, old, new in c:
                    code[no - 1] = new
                if passes(name, "\n".join(code), tests):
                    continue
                combos.append({"template": t, "func": name, "spec": spec, "code": code, "n_bugs": k,
                               "bug_lines": [x[1] for x in c], "bugs": [{"line": x[1], "old": x[2].strip(),
                                                                          "new": x[3].strip()} for x in c]})
        out[t] = combos
    return out


def gen_b(rng, n, exclude_codes=()):
    """Stratified: about n / 11 snippets per template, and within a template about one third each with 1, 2, 3 bugs
    (fewer if a stratum runs out)."""
    pool = b_variants()
    per_t = {t: [v for v in vs if "\n".join(v["code"]) not in exclude_codes] for t, vs in pool.items()}
    picked = []
    quota = [n // len(T) + (1 if t < n % len(T) else 0) for t in range(len(T))]
    for t in range(len(T)):
        by_k = {k: [v for v in per_t[t] if v["n_bugs"] == k] for k in (1, 2, 3)}
        for k in by_k:
            rng.shuffle(by_k[k])
        take, k = [], 0
        while len(take) < quota[t] and any(by_k.values()):
            kk = (1, 2, 3)[k % 3]
            if by_k[kk]:
                take.append(by_k[kk].pop())
            k += 1
        picked += take
    rng.shuffle(picked)
    for i, v in enumerate(picked):
        v["id"] = f"B{i:03d}"
        v["n_lines"] = len(v["code"])
    return picked, {T[t][0]: len(vs) for t, vs in pool.items()}


def gen_b_modules(rng, n, exclude_codes=()):
    """B main design (after calibration 2 put single functions at ceiling, 12 of 12 bugs found with no extra
    finding): a module of 3 different functions in random order, separated by one blank line, with 1 to 3 seeded
    bugs in total (k drawn uniformly). The bugs go to functions at random. A function with j bugs takes a random
    verified j-bug variant, a function with no bug is the correct code. Every bug line is at least 3 lines from
    the next one inside a function, and functions are separated, so the +-1 match windows never overlap."""
    pool = b_variants()
    clean = {t: T[t][1].split("\n") for t in range(len(T))}
    by = {(t, j): [v for v in pool[t] if v["n_bugs"] == j] for t in range(len(T)) for j in (1, 2, 3)}
    out, seen = [], set(exclude_codes)
    while len(out) < n:
        ts = rng.sample(range(len(T)), 3)
        k = rng.randint(1, 3)
        js = [0, 0, 0]
        for _ in range(k):
            js[rng.randrange(3)] += 1
        if any(j and not by[(t, j)] for t, j in zip(ts, js)):
            continue
        code, bug_lines, bugs, specs, funcs = [], [], [], [], []
        for t, j in zip(ts, js):
            if code:
                code.append("")
            off = len(code)
            if j:
                v = rng.choice(by[(t, j)])
                code += v["code"]
                bug_lines += [off + b for b in v["bug_lines"]]
                bugs += [dict(b, line=off + b["line"], func=T[t][0]) for b in v["bugs"]]
            else:
                code += clean[t]
            specs.append(T[t][2])
            funcs.append(T[t][0])
        key = "\n".join(code)
        if key in seen:
            continue
        seen.add(key)
        out.append({"id": f"B{len(out):03d}", "func": "+".join(funcs), "funcs": funcs, "spec": " ".join(specs),
                    "code": code, "n_bugs": k, "bug_lines": bug_lines, "bugs": bugs, "n_lines": len(code),
                    "bugs_per_func": js})
    return out


def old_texts():
    seen = set()
    for f in sorted(PILOT.glob("items_*.json")):
        d = json.loads(f.read_text())
        for it in d.get("items", []) if isinstance(d, dict) else []:
            if "question" in it:
                seen.add(it["question"])
            if "code" in it:
                seen.add("\n".join(it["code"]))
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=5040)
    ap.add_argument("--prefix", default="items_main")
    ap.add_argument("--na", type=int, default=26)
    ap.add_argument("--nb", type=int, default=400)
    ap.add_argument("--nc", type=int, default=170)
    ap.add_argument("--exclude", default="", help="comma list of item prefixes in this folder whose items must not repeat")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--b-single", action="store_true", help="B as single functions (calibration 1 and 2 design)")
    args = ap.parse_args()
    seen = old_texts()
    excl_codes = set()
    for prefix in filter(None, args.exclude.split(",")):
        for s in "abc":
            p = HERE / f"{prefix}_{s}.json"
            if p.exists():
                for it in json.loads(p.read_text())["items"]:
                    seen.add(it.get("question") or "\n".join(it["code"]))
                    if "code" in it:
                        excl_codes.add("\n".join(it["code"]))
    ra = random.Random(args.seed)
    a = [item_count(ra, i, 2000) for i in range(args.na)]
    if args.b_single:
        b, pool_sizes = gen_b(random.Random(args.seed + 1), args.nb, excl_codes)
    else:
        b = gen_b_modules(random.Random(args.seed + 1), args.nb, excl_codes)
        pool_sizes = {T[t][0]: len(v) for t, v in b_variants().items()}
    c = gen_c(random.Random(args.seed + 2), args.nc)
    texts = [x["question"] for x in a + c] + ["\n".join(x["code"]) for x in b]
    overlap = [t[:60] for t in texts if t in seen]
    assert not overlap, f"overlap with pilot or calibration items: {overlap[:3]}"
    assert len(set(texts)) == len(texts), "duplicate items inside this set"
    print(f"B pool sizes per template: {pool_sizes}, total {sum(pool_sizes.values())}")
    print(f"old items checked: {len(seen)}, overlap 0, duplicates 0")
    if args.check_only:
        return
    meta = {"seed": args.seed, "generator": "c40_main/gen_items_main.py"}
    for s, data in (("a", a), ("b", b), ("c", c)):
        (HERE / f"{args.prefix}_{s}.json").write_text(json.dumps(dict(meta, items=data), indent=1) + "\n")
        print(f"{args.prefix}_{s}.json", len(data))


if __name__ == "__main__":
    main()
