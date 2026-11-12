"""The one plotting helper for analysis scripts (mounted read-only at /factorylib in the sandbox).

figure() draws, saves /out/figures/<name>.png and writes the figure's facts next to it:
its labels (each must be in /job/vocabulary.csv) and the plotted n. n_inferential names the
number in results() that holds the n of the inference, and the runner checks that it equals the
plotted n.

unit() keeps the value of one finished unit of work (a fold, a bootstrap block, a model) in /ckpt, so a run
that was killed resumes from its finished units (D-024, K2). /ckpt is never a result: only /out counts.
"""
import json
import math
import os
import re
import secrets


def figure(name, kind, x, y=None, labels=(), n_inferential="", title=""):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs("/out/figures", exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 4))
    if kind == "scatter":
        ax.scatter(x, y, s=8)
        n = len(x)
    elif kind == "bar":
        ax.bar(range(len(x)), y)
        ax.set_xticks(range(len(x)), x)
        n = len(x)
    elif kind == "hist":
        ax.hist(x, bins=30)
        n = len(x)
    elif kind == "line":
        ax.plot(x, y)
        n = len(x)
    else:
        raise ValueError(f"figure kind {kind!r} is not supported")
    labels = list(labels)
    if labels:
        ax.set_xlabel(labels[0])
    if len(labels) > 1:
        ax.set_ylabel(labels[1])
    if title:
        ax.set_title(title)
    fig.tight_layout()
    fig.savefig(f"/out/figures/{name}.png", dpi=120)
    plt.close(fig)
    with open(f"/out/figures/{name}.json", "w") as f:
        json.dump({"name": name, "kind": kind, "labels": labels, "n_plotted": n, "n_inferential": n_inferential}, f)


def _not_estimable(name, v):
    """True for None or NaN: a planned number the data cannot estimate (too few rows, zero variance, k = 0).
    An infinite value is an error. Anything else is left for the runner's check."""
    if v is None:
        return True
    if isinstance(v, bool) or not (isinstance(v, (int, float)) or type(v).__module__ == "numpy"):
        return False
    try:
        f = float(v)
    except (TypeError, ValueError):
        return False
    if math.isinf(f):
        raise ValueError(f"number {name} is infinite ({f}): write NaN or None for a number the data cannot estimate")
    return math.isnan(f)


def results(numbers, measurements=(), **extra):
    """Write /out/results.json. numbers: {name: value} or {name: {"value": v, "tolerance": t}}.
    A value of NaN or None means "not estimable" (the data cannot give this planned number): it is written as
    {"value": null, "not_estimable": true}. Never write a sentinel value instead. An infinite value is an error.
    measurements: the names of numbers that measure the run itself, not the data (a CPU time, a wall time). They are
    registered, and `factory reproduce` reports them without comparing them. A key number of the plan is never one."""
    measurements = set(measurements)
    unknown = sorted(measurements - set(numbers))
    if unknown:
        raise ValueError(f"measurements not in numbers: {unknown}")
    out = {}
    for name, v in numbers.items():
        if isinstance(v, dict) and "value" in v and _not_estimable(name, v["value"]):
            v = dict(v, value=None, not_estimable=True)
        elif not isinstance(v, dict) and _not_estimable(name, v):
            v = {"value": None, "not_estimable": True}
        if name in measurements:
            v = dict(v, measurement=True) if isinstance(v, dict) else {"value": v, "measurement": True}
        out[name] = v
    os.makedirs("/out", exist_ok=True)
    with open("/out/results.json", "w") as f:
        json.dump({"numbers": out, **extra}, f, indent=2)


UNIT_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,119}")
USED = set()   # unit names called in this process: one name is one computation


def _plain(v):
    """A number or a (nested) list of numbers as plain Python values, else TypeError. No pickle, no objects."""
    if isinstance(v, bool):
        raise TypeError("a unit value is a number, an array or a list of numbers, not a bool")
    if isinstance(v, (int, float)):
        return v
    if type(v).__module__ == "numpy" and hasattr(v, "item") and getattr(v, "ndim", None) == 0:   # a numpy scalar
        return _plain(v.item())
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    raise TypeError(f"a unit value is a number, an array or a list of numbers, not {type(v).__name__}")


def _load(base):
    if os.path.isfile(base + ".npy"):
        import numpy
        return numpy.load(base + ".npy", allow_pickle=False)
    if os.path.isfile(base + ".json"):
        with open(base + ".json") as f:
            return json.load(f)["value"]
    return None


def _claim(d, name):
    """One name, one unit across all processes of one sandbox run (a multiprocessing pool, a child script): an O_EXCL
    marker in /ckpt/.units/<run>/, where <run> is FACTORY_CKPT_RUN, the same for every process of the run. A fresh
    key starts without markers. A resume of the same key is a new run with its own marker folder, so the names of the
    killed run are accepted again and their stored units are used."""
    run = os.environ.get("FACTORY_CKPT_RUN")
    if not run:
        return
    folder = os.path.join(d, ".units", run)
    os.makedirs(folder, exist_ok=True)
    try:
        os.close(os.open(os.path.join(folder, name), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except FileExistsError:
        raise ValueError(f"unit name used twice in one run (by another process of this run): {name!r}") from None


def unit(name, compute):
    """The stored value of unit `name` if a finished one is in /ckpt, else compute(), stored atomically (a temporary
    file, fsync, then rename) and returned as read back, so a fresh and a resumed run get the very same value.
    Values: a number, a numpy array of numbers (.npy) or a list of numbers (JSON). A half-written unit is a hidden
    temporary file and is never read. Without /ckpt (a confirmatory run, or outside the factory) it only computes."""
    if not isinstance(name, str) or not UNIT_NAME.fullmatch(name):
        raise ValueError(f"unit name {name!r} must be letters, digits, _ . - (up to 120), not starting with . or -")
    if name in USED:   # else the second computation would silently get the first one's value
        raise ValueError(f"unit name used twice in one run: {name!r}")
    USED.add(name)
    d = os.environ.get("FACTORY_CKPT")
    if not d:
        return compute()
    _claim(d, name)
    base = os.path.join(d, name)
    try:
        v = _load(base)
        if v is not None:
            return v
    except (OSError, ValueError, KeyError, TypeError) as e:   # only a damaged disk gets here: compute the unit again
        print(f"factoryplot.unit: stored unit {name} cannot be read ({type(e).__name__}), computing it again", flush=True)
    value = compute()
    if type(value).__module__ == "numpy" and getattr(value, "ndim", 0) > 0:
        if value.dtype.kind not in "biuf":
            raise TypeError(f"unit {name}: an array of numbers only, not dtype {value.dtype}")
        ext = ".npy"
    else:
        value, ext = _plain(value), ".json"
    tmp = os.path.join(d, f".tmp-{name}.{secrets.token_hex(8)}")   # the runner removes stale ones before a run
    with open(tmp, "wb") as f:
        if ext == ".npy":
            import numpy
            numpy.save(f, value, allow_pickle=False)
        else:
            f.write(json.dumps({"value": value}).encode())
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, base + ext)
    fd = os.open(d, os.O_RDONLY)
    try:
        os.fsync(fd)   # the rename itself survives a power cut
    finally:
        os.close(fd)
    return _load(base)
