"""Draw info/length-sweep.png from the two length tables (L1-length-validation, L2-length-rules).

    python tools/make_length_figure.py

Left: the DFA alpha of series of known color at 64 to 1024 values (mean and the range holding 95% of
100 series). Right: how many of 40 seeds pass the pink test for five rules at 128 to 1024 turns.
"""
import csv
import io
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

here = pathlib.Path(__file__).resolve().parents[1]
out = here.parent / "info" / "length-sweep.png"
WHITE_C, PINK_C, BROWN_C = "#7d7d7d", "#d9478a", "#8b5a2b"


def read_table(name):
    with open(here / "data" / f"{name}.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "[run number]")
    return [dict(zip(rows[h], r)) for r in rows[h + 1:] if r]


def nums(cell):
    return json.loads(cell.replace(" ", ","))


LENGTHS = [64, 128, 256, 320, 512, 1024]
TRUE = {"white": 0.5, "fgn75": 0.75, "walk": 1.5}
LABEL = {"white": "white noise", "fgn75": "fractional Gaussian noise (0.75)", "walk": "random walk"}
COLOR = {"white": WHITE_C, "fgn75": "#7a2fa0", "walk": BROWN_C}
row = read_table("L1-length-validation")[0]
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8))
for k in TRUE:
    xs = [np.array(nums(row[f'map [ s -> dfa-alpha validation-series "{k}" s {n} ] n-values 100 [ i -> 101 + i ]'])) for n in LENGTHS]
    a.fill_between(LENGTHS, [np.percentile(x, 2.5) for x in xs], [np.percentile(x, 97.5) for x in xs], color=COLOR[k], alpha=0.2)
    a.plot(LENGTHS, [x.mean() for x in xs], "o-", color=COLOR[k], label=LABEL[k])
    a.axhline(TRUE[k], color=COLOR[k], ls="--", lw=1)
a.set_xscale("log", base=2)
a.set_xticks(LENGTHS, [str(n) for n in LENGTHS])
a.set_xlabel("values in the series")
a.set_ylabel("alpha")
a.set_title("Series of known color: mean and 95% range\n(dashed: the true alpha)", loc="left", fontsize=9)
a.legend(fontsize=7, loc="center right")

rows = read_table("L2-length-rules")


def setting(r):
    if r["rule"] != "custom mix":
        return r["rule"]
    if float(r["align"]) > 0:
        return "align 0.2"
    return "memory, 1 scale" if r["scales"] == "1" else "memory, 4 scales"


def pink(r):
    return 0.8 <= float(r["alpha"]) <= 1.2 and abs(float(r["alpha-long"]) - float(r["alpha-short"])) <= 0.2 and float(r["shuffle-score"]) > 1.96


TURNS = [128, 256, 320, 512, 1024]
ORDER = ["independent jumps", "drift", "align 0.2", "memory, 1 scale", "memory, 4 scales"]
COLS = {"independent jumps": WHITE_C, "drift": BROWN_C, "align 0.2": "#1f77b4", "memory, 1 scale": "#7a2fa0", "memory, 4 scales": PINK_C}
for s in ORDER:
    counts = [sum(pink(r) for r in rows if setting(r) == s and int(r["turns"]) == n) for n in TURNS]
    b.plot(TURNS, counts, "o-", color=COLS[s], label=s)
b.set_xscale("log", base=2)
b.set_xticks(TURNS, [str(n) for n in TURNS])
b.set_xlabel("turns in the conversation")
b.set_ylabel("seeds passing the pink test (of 40)")
b.set_title("Five rules: the pink test at each length", loc="left", fontsize=9)
b.legend(fontsize=7)
for ax in (a, b):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
fig.tight_layout()
fig.savefig(out, dpi=110)
print("wrote", out)
