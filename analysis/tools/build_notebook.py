"""Build analysis/conversation-noise-analysis.ipynb (without outputs); run it with _coord nbrun.py afterwards."""
import pathlib

import nbformat as nbf

out = pathlib.Path(__file__).resolve().parents[1] / "conversation-noise-analysis.ipynb"
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md(r"""
# Conversation noise: analysis of the experiments

## What this notebook does

The model asks whether two simulated speakers can make a conversation whose "color" is pink, the way real conversations were found to be, and how a color is measured. Its Info reports one measure check, six experiments (E1 to E5) and one negative result, each with pass marks written down before the runs: 20 seeds per setting, 512 turns.

This notebook reads the saved run tables and recomputes every count and median the Info quotes. It also rebuilds the measure itself (detrended fluctuation analysis, DFA) in plain Python and checks it against the model's own numbers. It does not run the model. The last section compares each computed number with the one written in the Info.

**The pink test** used throughout asks for all three: $\alpha$ between 0.8 and 1.2, `alpha-short` and `alpha-long` within 0.2 of each other, and a shuffle score above 1.96. A setting is **pink** if at least 16 of 20 seeds pass, **not pink** if 4 or fewer do, and **mixed** in between.
""")

md(r"""
## Data

All files are in `data/`, with a data dictionary (`.dictionary.toml`) beside each.

| File | What it is |
|---|---|
| `E1-baselines.csv`, `E1-secondary.csv` | the two baseline rules, with the secondary measure in the second |
| `E2-one-time-scale.csv` | `align` and `topic-pull`, alone and together |
| `E3a-how-many-scales.csv`, `E3b-turn-noise.csv`, `E3c-mixes.csv` | the memory rule: scales, turn noise, mixes |
| `E4-metastable-topics.csv` | topics that hop after even or long-tailed waits |
| `validation.csv` | the measure on series of known color, seeds 101 to 120 |
| `L1-length-validation.csv` | the measure on series of known color at 64 to 1024 values, 100 seeds each |
| `L2-length-rules.csv` | five rules at 128 to 1024 turns, 40 seeds each |
| `media.csv` | one run per rule at seed 5 (the series behind the Info's pictures) |
| `sample-euthyphro.csv` | one run on the sample transcript |

Source: headless BehaviorSpace runs of the model in NetLogo 7.0.4. License: GPL-3.0-or-later, the model's own. The Euthyphro run holds only numbers; the text it read (Plato, translated by Jowett) is public domain in the United States. No other outside data.
""")

code(r"""
import csv, json, math, statistics
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ORANGE, TEAL = "#f16a15", "#39aca9"
WHITE_C, PINK_C, BROWN_C = "#7d7d7d", "#d9478a", "#8b5a2b"
plt.rcParams.update({"figure.dpi": 100, "axes.spines.top": False, "axes.spines.right": False})

def read_table(name):
    with open(f"data/{name}.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "[run number]")
    return [dict(zip(rows[h], r)) for r in rows[h + 1:] if r]

def nums(cell):
    return json.loads(cell.replace(" ", ","))

def table(name):
    d = pd.DataFrame(read_table(name))
    for c in d.columns:
        try:
            d[c] = pd.to_numeric(d[c])
        except (ValueError, TypeError):
            pass
    return d

def pink_test(df):
    return (df["alpha"].between(0.8, 1.2) & ((df["alpha-long"] - df["alpha-short"]).abs() <= 0.2) & (df["shuffle-score"] > 1.96))

def verdict(n):
    return "pink" if n >= 16 else ("not pink" if n <= 4 else "mixed")

def paired(df):
    # the secondary measure (every second distance): the paired-measure list in the primary columns
    p = df["paired-measure"].map(nums)
    q = df.copy()
    for i, c in enumerate(["alpha", "alpha-short", "alpha-long", "shuffle-score"]):
        q[c] = p.map(lambda v: v[i])
    return q

def summarize(df, keys):
    # one row per setting: pink-test count, verdict, medians
    out = []
    for key, g in df.groupby(keys, sort=False):
        key = key if isinstance(key, tuple) else (key,)
        n = int(pink_test(g).sum())
        out.append(dict(zip(keys, key), seeds=len(g), pink_test=n, verdict=verdict(n),
                        alpha_in_band=int(g["alpha"].between(0.8, 1.2).sum()),
                        straight=int(((g["alpha-long"] - g["alpha-short"]).abs() <= 0.2).sum()),
                        score_over_1_96=int((g["shuffle-score"] > 1.96).sum()),
                        median_alpha=round(g["alpha"].median(), 3), median_short=round(g["alpha-short"].median(), 3),
                        median_long=round(g["alpha-long"].median(), 3), median_score=round(g["shuffle-score"].median(), 2)))
    return pd.DataFrame(out)

e1, e1s = table("E1-baselines"), table("E1-secondary")
e2, e3a, e3b, e3c, e4 = (table(n) for n in ["E2-one-time-scale", "E3a-how-many-scales", "E3b-turn-noise", "E3c-mixes", "E4-metastable-topics"])
media = {r["rule"]: r for r in read_table("media")}
print({n: len(d) for n, d in dict(E1=e1, E1s=e1s, E2=e2, E3a=e3a, E3b=e3b, E3c=e3c, E4=e4).items()}, "rows;", len(media), "media runs")
""")

# ---------------------------------------------------------------- 1
md(r"""
## 1. Colors of noise and the DFA slope

**Claim.** White, pink and brown (red) noise have power spectra $S(f) = C / f^{\beta}$ with $\beta$ = 0, 1 and 2, and DFA slopes $\alpha$ of 0.5, 1.0 and 1.5. The Info's picture was made from series with a fixed seed that are not model runs; this section makes three new series of the same kind to show the link between the spectrum slope and the DFA slope.
""")
code(r"""
def box_sizes(n_len):
    out, b = [], 4
    while b <= n_len / 4:
        for s in (b, b * 5 / 4, b * 6 / 4, b * 7 / 4):
            if s <= n_len / 4:
                out.append(int(s))
        b *= 2
    return out

def profile(xs):
    xs = np.asarray(xs, dtype=float)
    return np.cumsum(xs - xs.mean())

def box_variance(box):
    n = len(box)
    i = np.arange(1, n + 1)
    slope, icpt = np.polyfit(i, box, 1)
    return float(np.mean((box - (icpt + slope * i)) ** 2))

def fluctuations(xs):
    # F(n): boxes from the start, then again from the end; root of the mean box variance
    ys = profile(xs)
    n_len = len(ys)
    out = []
    for n in box_sizes(n_len):
        boxes = n_len // n
        tot = sum(box_variance(ys[k * n:k * n + n]) for k in range(boxes))
        tot += sum(box_variance(ys[n_len - k * n:n_len - k * n + n]) for k in range(1, boxes + 1))
        out.append((n, math.sqrt(tot / (2 * boxes))))
    return out

def fit(pairs, lo, hi):
    sel = [(math.log(n), math.log(f)) for n, f in pairs if lo <= n <= hi]
    if len(sel) < 2:
        return 0.0
    x, y = np.array(sel).T
    return float(np.polyfit(x, y, 1)[0])

def alpha_of(xs):
    return fit(fluctuations(xs), 4, len(xs) / 4)

def colored_noise(beta, n, rng):
    # shape white noise in the frequency domain so that power falls as 1 / f**beta
    f = np.fft.rfftfreq(n)
    f[0] = f[1]
    spec = (rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) / f ** (beta / 2)
    spec[0] = 0
    return np.fft.irfft(spec, n)

def spectrum_slope(xs):
    p = np.abs(np.fft.rfft(xs - np.mean(xs))) ** 2
    f = np.fft.rfftfreq(len(xs))
    m = (f > 0) & (f <= 0.25)
    return float(np.polyfit(np.log(f[m]), np.log(p[m]), 1)[0])

rng = np.random.default_rng(20261117)
N = 4096
series = {"white": colored_noise(0, N, rng), "pink": colored_noise(1, N, rng), "brown": colored_noise(2, N, rng)}
color_alpha = {k: alpha_of(v) for k, v in series.items()}
color_slope = {k: spectrum_slope(v) for k, v in series.items()}
c1 = pd.DataFrame({"spectrum slope (log-log)": color_slope, "DFA alpha": color_alpha}).round(2)
c1.index.name = "color"
c1
""")
code(r"""
fig, axes = plt.subplots(1, 3, figsize=(10, 2.9))
for ax, (k, c) in zip(axes, (("white", WHITE_C), ("pink", PINK_C), ("brown", BROWN_C))):
    ax.plot(series[k][:600], color=c, lw=0.6)
    ax.set_title(f"{k}: slope {color_slope[k]:.1f}, alpha {color_alpha[k]:.2f}", fontsize=10)
    ax.set_xlabel("Step"); ax.set_yticks([])
fig.tight_layout()
""")
md(r"Spectrum slopes near 0, -1 and -2 go with DFA slopes near 0.5, 1.0 and 1.5: the table at the top of the Info, read from new series made for this notebook.")

# ---------------------------------------------------------------- 2
md(r"""
## 2. The DFA, rebuilt, agrees with the model

**Claim.** An independent program written from the same description gives the same $F(n)$ as the model. Here the notebook's own DFA is run on the five series recorded at seed 5 and compared with the $\alpha$ the model reported. (Python's logarithm may differ from the model's in the last bit, so equality is checked to 9 decimals.)
""")
code(r"""
rows = []
for rule, r in media.items():
    xs = nums(r["series"])
    a, s, l = alpha_of(xs), fit(fluctuations(xs), 4, 16), fit(fluctuations(xs), 16, len(xs) / 4)
    rows.append({"rule": rule, "turns": len(xs), "alpha, model": round(float(r["alpha"]), 6), "alpha, here": round(a, 6),
                 "short, model": round(float(r["alpha-short"]), 6), "short, here": round(s, 6),
                 "long, model": round(float(r["alpha-long"]), 6), "long, here": round(l, 6),
                 "same to 9 decimals": all(abs(x - y) < 1e-9 for x, y in ((float(r["alpha"]), a), (float(r["alpha-short"]), s), (float(r["alpha-long"]), l)))})
agree = pd.DataFrame(rows).set_index("rule")
agree
""")
code(r"""
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for rule, c in (("independent jumps", "#555555"), ("memory (several scales)", PINK_C), ("drift", BROWN_C)):
    pairs = fluctuations(nums(media[rule]["series"]))
    lx = [math.log(n) for n, _ in pairs]; ly = [math.log(f) for _, f in pairs]
    a = fit(pairs, 4, 128)
    b = (sum(ly) - a * sum(lx)) / len(lx)
    ax.plot(lx, ly, "o", color=c, ms=4, label=f"{rule}: alpha {a:.2f}")
    ax.plot([lx[0], lx[-1]], [a * lx[0] + b, a * lx[-1] + b], "-", color=c, lw=1.2)
ax.set_xlabel("ln n (box size, turns)"); ax.set_ylabel("ln F(n)")
ax.set_title("Three rules, one seed (5), 512 turns", loc="left"); ax.legend(frameon=False, fontsize=9)
fig.tight_layout()
""")
md(r"The slope of $\ln F(n)$ against $\ln n$ is $\alpha$: flattest for independent jumps, steepest for drift, with the memory rule between them.")

# ---------------------------------------------------------------- 3
md(r"""
## 3. Is the measure right? (validation)

**Claim.** Before any experiment, the DFA was run on series of known color made inside the model (seeds 101 to 120, pass bands written first): white noise ($\alpha$ 0.40 to 0.60), fractional Gaussian noise with Hurst exponent 0.75 (0.65 to 0.85) and a random walk (1.35 to 1.65), all 20 of 20 at 512 values; white and the walk also at 320 values (19 of 20 each).
""")
code(r"""
v = read_table("validation")[0]
val = {k: np.array(nums(v[c])) for k, c in {"white 512": 'validation-alphas "white" 512', "fGn 0.75, 512": 'validation-alphas "fgn75" 512',
                                           "walk 512": 'validation-alphas "walk" 512', "white 320": 'validation-alphas "white" 320',
                                           "walk 320": 'validation-alphas "walk" 320', "white scores": "validation-white-scores 512 200"}.items()}
bands = {"white 512": (0.40, 0.60), "fGn 0.75, 512": (0.65, 0.85), "walk 512": (1.35, 1.65), "white 320": (0.40, 0.60),
         "walk 320": (1.35, 1.65), "white scores": (-1.96, 1.96)}
vt = pd.DataFrame({k: {"band": f"{bands[k][0]} to {bands[k][1]}", "in band (of 20)": int(((val[k] >= bands[k][0]) & (val[k] <= bands[k][1])).sum()),
                       "mean": round(float(val[k].mean()), 2)} for k in val}).T
vt
""")
code(r"""
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for i, (k, c) in enumerate((("white 512", WHITE_C), ("fGn 0.75, 512", "#7a2fa0"), ("walk 512", BROWN_C))):
    lo, hi = bands[k]
    ax.axhspan(lo, hi, xmin=i / 3 + 0.02, xmax=(i + 1) / 3 - 0.02, color=c, alpha=0.15)
    ax.plot([i + (j - 9.5) * 0.02 for j in range(20)], val[k], "o", ms=4, color=c)
ax.set_xticks([0, 1, 2], ["white noise", "fGn, H = 0.75", "random walk"]); ax.set_ylabel("alpha"); ax.set_xlim(-0.5, 2.5)
ax.set_title("The DFA on series of known color, seeds 101 to 120, 512 values", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"Each color lands inside its band in all 20 seeds: the measure tells the colors apart before it is used on conversations.")

# ---------------------------------------------------------------- 4
md(r"""
## 4. A white baseline that is not quite white (E1)

**Claim.** "drift" came out red: $\alpha$ between 1.3 and 1.7 in 20 of 20 seeds (median 1.50). "Independent jumps" did **not** come out white: $\alpha$ between 0.4 and 0.6 in only 9 of 20 seeds (median 0.61), shuffle score under 1.96 in only 9 of 20, with `alpha-short` 0.73 and `alpha-long` 0.54. The cause is the measure: neighboring distances share a turn. The secondary measure (every second distance) makes "independent jumps" white in 19 of 20 seeds (median 0.51) and "drift" red in 19 of 20; its shuffle score passed 16 of 20.
""")
code(r"""
def band_count(s, lo, hi):
    return int(s.between(lo, hi).sum())
jumps, drift = e1[e1["rule"] == "independent jumps"], e1[e1["rule"] == "drift"]
sec = paired(e1s)
jumps_s, drift_s = sec[sec["rule"] == "independent jumps"], sec[sec["rule"] == "drift"]
e1t = pd.DataFrame({
    "alpha in pass band (of 20)": [band_count(jumps["alpha"], .4, .6), band_count(drift["alpha"], 1.3, 1.7),
                                   band_count(jumps_s["alpha"], .4, .6), band_count(drift_s["alpha"], 1.3, 1.7)],
    "median alpha": [jumps["alpha"].median(), drift["alpha"].median(), jumps_s["alpha"].median(), drift_s["alpha"].median()],
    "median alpha-short": [jumps["alpha-short"].median(), drift["alpha-short"].median(), jumps_s["alpha-short"].median(), drift_s["alpha-short"].median()],
    "median alpha-long": [jumps["alpha-long"].median(), drift["alpha-long"].median(), jumps_s["alpha-long"].median(), drift_s["alpha-long"].median()],
}, index=["independent jumps, primary", "drift, primary", "independent jumps, secondary", "drift, secondary"]).round(3)
print("shuffle score of independent jumps inside -1.96..1.96: primary", band_count(jumps["shuffle-score"], -1.96, 1.96),
      "of 20, secondary", band_count(jumps_s["shuffle-score"], -1.96, 1.96), "of 20")
e1t
""")
code(r"""
fig, ax = plt.subplots(figsize=(6.4, 3.4))
for i, (lab, d) in enumerate((("independent jumps\nprimary", jumps), ("independent jumps\nsecondary", jumps_s), ("drift\nprimary", drift), ("drift\nsecondary", drift_s))):
    ys = d.sort_values("seed")["alpha"].values
    ax.plot([i + (j - 9.5) * 0.025 for j in range(20)], ys, "o", ms=4, color=WHITE_C if "jumps" in lab else BROWN_C)
    ax.plot([i - 0.3, i + 0.3], [np.median(ys)] * 2, color="#333333")
for y, c in ((0.5, WHITE_C), (1.5, BROWN_C)):
    ax.axhline(y, color=c, ls="--", lw=1)
ax.set_xticks(range(4), ["independent jumps\nprimary", "independent jumps\nsecondary", "drift\nprimary", "drift\nsecondary"], fontsize=8)
ax.set_ylabel("alpha"); ax.set_title("Baselines, 20 seeds each (dashed: white 0.5, red 1.5)", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"The primary measure lifts the white baseline above 0.5; the secondary measure, which uses each turn once, brings it back.")

# ---------------------------------------------------------------- 5
md(r"""
## 5. One time scale is not enough (E2)

**Claim.** `align` and `topic-pull`, alone or together, at four strengths each: none of the 12 settings is pink. Many land near $\alpha$ = 1 but the line is bent: for `align` 0.1, `alpha-short` is 1.25 and `alpha-long` 0.83.
""")
code(r"""
s2 = summarize(e2, ["align", "topic-pull"])
s2
""")
code(r"""
fig, ax = plt.subplots(figsize=(6.4, 4.2))
for _, r in s2.iterrows():
    ax.plot(r["median_short"], r["median_long"], "o", color=PINK_C if r["verdict"] == "pink" else "#555555", ms=7)
    ax.annotate(f'a{r["align"]:g}/t{r["topic-pull"]:g}', (r["median_short"], r["median_long"]), fontsize=7, xytext=(4, 3), textcoords="offset points")
ax.plot([0.4, 1.5], [0.4, 1.5], color="#bbbbbb")
ax.add_patch(Rectangle((0.8, 0.8), 0.4, 0.4, fc="#fbe0ea", ec=PINK_C, zorder=0))
ax.set_xlabel("Median alpha-short (4 to 16 turns)"); ax.set_ylabel("Median alpha-long (16 turns and up)")
ax.set_title("E2: 12 settings, medians (a = align, t = topic-pull)", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"Every setting sits above the diagonal (short slope steeper than long): the bend. None reaches the pink square with a straight line.")

# ---------------------------------------------------------------- 6
md(r"""
## 6. Several time scales: pink, but only with a partner (E3)

**Claims.** One time scale is never pink (0 of 20). With 3, 4 or 5 scales $\alpha$ sits in the pink band in every seed but the line stays bent: mixed (9, 7 and 11 of 20); on the secondary measure 4 scales are pink (17 of 20). With turn noise as large as `theme-size`, the memory rule passes 16 of 20. Of 22 mixes of memory, alignment and topic pull, 6 are pink, and every one includes `align`; memory without a partner is never pink.
""")
code(r"""
s3a, s3b = summarize(e3a, ["scales"]), summarize(e3b, ["noise"])
s3a_sec = summarize(paired(e3a), ["scales"])
print("E3a, primary measure"); print(s3a.to_string(index=False))
print("\nE3a, secondary measure"); print(s3a_sec.to_string(index=False))
print("\nE3b, turn noise (theme-size 3)"); print(s3b.to_string(index=False))
""")
code(r"""
def pink_dots(ax, df, key, label):
    vals = sorted(df[key].unique())
    for i, val_ in enumerate(vals):
        g = df[df[key] == val_].sort_values("seed")
        ok = pink_test(g).values
        for j, (a, p) in enumerate(zip(g["alpha"].values, ok)):
            ax.plot(i + (j - 9.5) * 0.025, a, "o", ms=3.5, color=PINK_C if p else "#555555")
        ax.text(i, 1.62, f"{int(ok.sum())}/20", ha="center", fontsize=8)
    ax.axhspan(0.8, 1.2, color="#fbe6ee", zorder=0)
    ax.set_xticks(range(len(vals)), [f"{x:g}" for x in vals]); ax.set_xlabel(label)

fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.6), sharey=True)
pink_dots(axes[0], e3a, "scales", "time scales")
pink_dots(axes[1], e3b, "noise", "turn noise (theme size 3)")
axes[0].set_ylabel("alpha (pink dots pass the pink test)"); axes[0].set_ylim(0.3, 1.7)
fig.suptitle("Memory rule: how many scales, and how much noise", x=0.02, ha="left", fontsize=10)
fig.tight_layout()
""")
code(r"""
s3c = summarize(e3c, ["memory", "align", "topic-pull", "noise"])
s3c["has_align"] = s3c["align"] > 0
print("settings:", len(s3c), "| pink:", int((s3c["verdict"] == "pink").sum()), "| pink with align:", int(((s3c["verdict"] == "pink") & s3c["has_align"]).sum()),
      "| settings without align that are pink:", int(((s3c["verdict"] == "pink") & ~s3c["has_align"]).sum()))
s3c[["memory", "align", "topic-pull", "noise", "pink_test", "verdict", "median_alpha", "median_short", "median_long"]]
""")
md(r"Each pink setting has `align` above 0. Pulling toward the partner straightens the line that the short-range overlap bends; turn noise whitens exactly the short scales the overlap had steepened.")

# ---------------------------------------------------------------- 7
md(r"""
## 7. Topics that hop: not pinker (E4)

**Claims.** With `tail` 1.5, $\alpha$ beat even timing by more than 0.1 in 0 of 20 seeds (median difference -0.02). No setting passed: even timing 3 of 20, `tail` 1.2 7 of 20, `tail` 1.5 5 of 20, `tail` 1.8 2 of 20. The curve is bent in every setting: about 1.0 at short scales and 0.7 at long ones; shuffle scores are near 7.
""")
code(r"""
e4 = e4.copy()
e4["tail"] = np.where(e4["topic-mode"] == "hops, even timing", np.nan, e4["tail"])
s4 = summarize(e4.assign(tail=e4["tail"].fillna(-1)), ["topic-mode", "tail"])
s4
""")
code(r"""
even = e4[e4["topic-mode"] == "hops, even timing"].set_index("seed")["alpha"]
diffs = {}
for t in (1.2, 1.5, 1.8):
    g = e4[(e4["topic-mode"] == "hops, long tails") & (e4["tail"] == t)].set_index("seed")["alpha"]
    diffs[t] = g - even
d4 = pd.DataFrame({"seeds with alpha - alpha(even) > 0.1": {t: int((d > 0.1).sum()) for t, d in diffs.items()},
                   "median difference": {t: round(d.median(), 3) for t, d in diffs.items()},
                   "range": {t: f"{d.min():.3f} to {d.max():.3f}" for t, d in diffs.items()}})
d4.index.name = "tail"
d4
""")
code(r"""
groups = [("even\ntiming", e4[e4["topic-mode"] == "hops, even timing"])] + [(f"long tails\n{t}", e4[(e4["topic-mode"] == "hops, long tails") & (e4["tail"] == t)]) for t in (1.2, 1.5, 1.8)]
fig, ax = plt.subplots(figsize=(6.6, 3.7))
for i, (name, g) in enumerate(groups):
    g = g.sort_values("seed")
    k = np.arange(len(g))
    ax.plot(i - 0.12 + (k - 9.5) * 0.02, g["alpha-short"], "o", ms=3, color="#c82828")
    ax.plot(i + 0.12 + (k - 9.5) * 0.02, g["alpha-long"], "o", ms=3, color="#aaaaaa")
    ax.text(i, 1.42, f"pink test\n{int(pink_test(g).sum())}/20", ha="center", fontsize=8)
ax.plot([], [], "o", color="#c82828", label="alpha-short (4 to 16 turns)"); ax.plot([], [], "o", color="#aaaaaa", label="alpha-long (16 to 128 turns)")
ax.set_xticks(range(4), [n for n, _ in groups], fontsize=8); ax.set_ylim(0.3, 1.6); ax.set_ylabel("alpha"); ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.set_title("Hopping topics, 20 seeds per setting", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"Long-tailed waits do not make the conversation pinker; every setting shows the same bend, short slopes near 1.0 and long ones near 0.7.")

# ---------------------------------------------------------------- 8
md(r"""
## 8. The pair, not the speakers (E5)

**Claim.** In all 7 pink settings, the pair's shuffle score beat both speakers' own scores in 20 of 20 seeds (medians: the pair 8.6 to 11.0, each speaker under 1).
""")
code(r"""
pinks = []
for name, df, keys in (("E3a", e3a, ["scales"]), ("E3b", e3b, ["noise"]), ("E3c", e3c, ["memory", "align", "topic-pull", "noise"]),
                       ("E4", e4.assign(tail=e4["tail"].fillna(-1)), ["topic-mode", "tail"])):
    for key, g in df.groupby(keys, sort=False):
        if int(pink_test(g).sum()) >= 16:
            pinks.append((name, key, g))
rows = []
for name, key, g in pinks:
    above = int((g["shuffle-score"] > g[["own-score speaker-a", "own-score speaker-b"]].max(axis=1)).sum())
    rows.append({"experiment": name, "setting": str(key if isinstance(key, tuple) else (key,)), "pair above both (of 20)": above,
                 "median pair score": round(g["shuffle-score"].median(), 2),
                 "median speaker A": round(g["own-score speaker-a"].median(), 2), "median speaker B": round(g["own-score speaker-b"].median(), 2)})
e5 = pd.DataFrame(rows)
print("pink settings in E3 and E4 (primary measure):", len(e5))
e5
""")
code(r"""
fig, ax = plt.subplots(figsize=(6.6, 3.4))
x = np.arange(len(e5))
ax.bar(x - 0.27, e5["median pair score"], 0.27, color=PINK_C, label="the pair")
ax.bar(x, e5["median speaker A"], 0.27, color=ORANGE, label="speaker A alone")
ax.bar(x + 0.27, e5["median speaker B"], 0.27, color=TEAL, label="speaker B alone")
ax.set_xticks(x, [f"{r.experiment}\n#{i + 1}" for i, r in e5.iterrows()], fontsize=8); ax.set_ylabel("Median shuffle score")
ax.legend(frameon=False, fontsize=8); ax.set_title("The pink settings: the pair against each speaker", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"The pair's order effect is large and each speaker's own is near zero. The Info notes that part of this is built in: a speaker's own steps are differences of its own position, which whitens slow movement.")

# ---------------------------------------------------------------- 9
md(r"""
## 9. Where the experiments' conversations sit

**Picture in the Info.** Each dot is one conversation: its slope at short time scales against its slope at long ones. Dots near the diagonal have a straight line; the pink square holds conversations pink at both ends. Six settings, 20 seeds each.
""")
code(r"""
def sel(df, **kw):
    m = pd.Series(True, index=df.index)
    for k, v in kw.items():
        m &= (df[k] == v)
    return df[m]

groups = [
    ("independent jumps", "#555555", "o", sel(e1, rule="independent jumps")),
    ("drift", BROWN_C, "^", sel(e1, rule="drift")),
    ("align 0.2", "#2f7fbf", "s", sel(e2, align=0.2, **{"topic-pull": 0.0})),
    ("memory, 4 scales", PINK_C, "D", sel(e3a, scales=4)),
    ("memory 0.7, align 0.3, noise 0.75", "#7a2fa0", "P", sel(e3c, memory=0.7, align=0.3, **{"topic-pull": 0.0, "noise": 0.75})),
    ("hopping topics, tail 1.5", "#c08a00", "v", sel(e4, **{"topic-mode": "hops, long tails", "tail": 1.5})),
]
sit = {}
fig, ax = plt.subplots(figsize=(6.6, 6.4))
lo, hi = 0.3, 1.8
xs = np.linspace(lo, hi, 2)
ax.fill_between(xs, xs - 0.2, xs + 0.2, color="#eeeeee", lw=0, zorder=0)
ax.add_patch(Rectangle((0.8, 0.8), 0.4, 0.4, fc="#fbe0ea", ec=PINK_C, lw=1.2, zorder=0.5))
ax.plot([lo, hi], [lo, hi], color="#bbbbbb", lw=1)
for v, c, name in ((0.5, WHITE_C, "white"), (1.0, PINK_C, "pink"), (1.5, BROWN_C, "red")):
    ax.plot(v, v, "*", ms=20, color=c, mec="white", zorder=3)
for name, c, m, g in groups:
    n = int(pink_test(g).sum()); sit[name] = (len(g), n)
    ax.plot(g["alpha-short"], g["alpha-long"], m, color=c, ms=6, alpha=0.85, label=f"{name}: {n} of 20 pass", zorder=2)
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
ax.set_xlabel("alpha-short (4 to 16 turns)"); ax.set_ylabel("alpha-long (16 turns and up)")
ax.legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout()
""")
code(r"""
pd.DataFrame({"conversations": {k: v[0] for k, v in sit.items()}, "pass the pink test": {k: v[1] for k, v in sit.items()}})
""")
md(r"Only the settings that combine several scales with a partner reach the pink square; the single-scale rules sit on one side of the diagonal.")

# ---------------------------------------------------------------- 10
md(r"""
## 10. The color at each time scale, and the shuffle null

**Claims.** The local DFA slope (the slope over one doubling of box size) for four rules, seed 5, 512 turns: drift stays near 1.5; memory stays near 1 from about 10 to 40 turns; align falls from 1.4 at 6 turns to about 0.6 at 40; independent jumps falls from about 0.9 toward 0.5. The memory rule's alpha lies far to the right of 200 shuffled copies of its own series.
""")
code(r"""
def local_slopes(xs):
    pairs = fluctuations(xs)
    top = pairs[-1][0]
    return [(math.log2(n) + 0.5, fit(pairs, n, 2 * n)) for n, _ in pairs if 2 * n <= top]

rules = [("independent jumps", "#555555", "o"), ("align", "#2f7fbf", "s"), ("memory (several scales)", PINK_C, "D"), ("drift", BROWN_C, "^")]
loc = {rule: local_slopes(nums(media[rule]["series"])) for rule, _, _ in rules}
fig, ax = plt.subplots(figsize=(7.2, 4.4))
ax.axhspan(0.8, 1.2, color="#fbe0ea", zorder=0, lw=0)
for y, c in ((0.5, WHITE_C), (1.0, PINK_C), (1.5, BROWN_C)):
    ax.axhline(y, color=c, ls="--", lw=1.2)
for rule, c, m in rules:
    p = loc[rule]
    ax.plot([a for a, _ in p], [b for _, b in p], "-" + m, color=c, ms=5, lw=1.6, label=rule)
ticks = [2, 3, 4, 5, 6, 7]
ax.set_xticks(ticks, [str(2 ** k) for k in ticks]); ax.set_ylim(0.2, 1.9)
ax.set_xlabel("Time scale (turns; each step right doubles it)"); ax.set_ylabel("Local slope (alpha over one octave)")
ax.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
ax.set_title("Seed 5, 512 turns (dashed: white, pink, red; band: pink)", loc="left", fontsize=10)
fig.tight_layout()
""")
code(r"""
def at_turns(rule, turns):
    p = loc[rule]
    return float(np.interp(math.log2(turns), [a for a, _ in p], [b for _, b in p]))

mem = media["memory (several scales)"]
nulls = np.array(nums(mem["null-alphas"]))
print("memory rule: alpha", round(float(mem["alpha"]), 3), "| shuffled alphas: mean", round(nulls.mean(), 3), "sd", round(nulls.std(ddof=1), 3),
      "max", round(nulls.max(), 3), "| shuffle score", round(float(mem["shuffle-score"]), 2))
fig, ax = plt.subplots(figsize=(6.4, 3.2))
ax.hist(nulls, bins=20, color="#9696be")
ax.axvline(float(mem["alpha"]), color=PINK_C, lw=2.5)
ax.text(float(mem["alpha"]), ax.get_ylim()[1] * 0.9, f"  this run: alpha {float(mem['alpha']):.2f}", color="#a03060", va="top")
ax.set_xlabel("alpha of a shuffled copy"); ax.set_ylabel("Copies"); ax.set_title("Memory rule: the same distances in 200 random orders", loc="left", fontsize=10)
fig.tight_layout()
""")
md(r"The memory rule keeps its slope near 1 over the middle scales while align and independent jumps fall toward the white line. Shuffling the same distances removes the color, so the order of turns is what carries it.")

# ---------------------------------------------------------------- 11
md(r"""
## 11. A real conversation: Plato's Euthyphro

The Info offers a sample transcript so the measure can be tried on real text. This table is the model's saved run on it (word-overlap distance, 1000 shuffles). The Info states no numbers for it, so nothing is checked here; it is shown as an example of what the transcript mode reports.
""")
code(r"""
s = read_table("sample-euthyphro")[0]
pd.DataFrame({"value": {"turns read": s["transcript-turns"], "turns skipped": s["skipped-turns"], "speakers": s["speaker-names"],
                        "distances in the series": s["length series"], "alpha": round(float(s["alpha"]), 3), "alpha-short": round(float(s["alpha-short"]), 3),
                        "alpha-long": round(float(s["alpha-long"]), 3), "shuffle score": round(float(s["shuffle-score"]), 2),
                        "own score, Euthyphro": round(float(s["own-score speaker-a"]), 2), "own score, Socrates": round(float(s["own-score speaker-b"]), 2)}})
""")

# ---------------------------------------------------------------- 12 length
md(r"""
## 12. How stable is alpha at short conversation lengths? (L1 and L2)

**Claim.** The experiments above all run 512 turns. Real conversations are often shorter (the study's mean is 320), and DFA on a short series is biased and noisy. Two further experiments check whether the rule verdicts survive shorter and longer runs. **L1** runs the DFA on series of known color (white noise, fractional Gaussian noise with Hurst 0.75, a random walk) at 64, 128, 256, 320, 512 and 1024 values, 100 seeds each (101 to 200). **L2** runs five rules at 128, 256, 320, 512 and 1024 turns, 40 seeds each (1 to 40); its seeds 1 to 20 at 512 turns are the runs of E1 and E3a.
""")
code(r"""
LENGTHS = [64, 128, 256, 320, 512, 1024]
TRUE_ALPHA = {"white": 0.5, "fgn75": 0.75, "walk": 1.5}
L1row = read_table("L1-length-validation")[0]
l1 = {(k, n): np.array(nums(L1row[f'map [ s -> dfa-alpha validation-series "{k}" s {n} ] n-values 100 [ i -> 101 + i ]']))
      for k in TRUE_ALPHA for n in LENGTHS}
lt = pd.DataFrame([{"series": k, "values": n, "true alpha": TRUE_ALPHA[k], "mean": xs.mean(), "bias": xs.mean() - TRUE_ALPHA[k],
                    "sd": xs.std(ddof=1), "2.5%": np.percentile(xs, 2.5), "97.5%": np.percentile(xs, 97.5)} for (k, n), xs in l1.items()]).round(3)
lt
""")
code(r"""
fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.2), sharex=True)
for ax, (k, title, c) in zip(axes, (("white", "white noise", WHITE_C), ("fgn75", "fractional Gaussian noise, H = 0.75", "#7a2fa0"), ("walk", "random walk", BROWN_C))):
    sub = lt[lt["series"] == k]
    ax.fill_between(sub["values"], sub["2.5%"], sub["97.5%"], color=c, alpha=0.2, label="95% of series")
    ax.plot(sub["values"], sub["mean"], "o-", color=c, label="mean")
    ax.axhline(TRUE_ALPHA[k], color="#333333", ls="--", lw=1, label="true alpha")
    ax.set_xscale("log", base=2); ax.set_xticks(LENGTHS, [str(n) for n in LENGTHS], fontsize=7)
    ax.set_title(title, fontsize=9); ax.set_xlabel("values in the series")
axes[0].set_ylabel("alpha"); axes[0].legend(fontsize=7, loc="upper right")
fig.tight_layout()
""")
md(r"The bias is upward for white noise and fractional Gaussian noise and slightly downward for the walk, and it shrinks as the series grows. The spread shrinks more slowly: at 320 values 95% of white-noise series land within about 0.1 of the mean, and at 64 values within about 0.2.")
code(r"""
l2 = table("L2-length-rules")
def setting(r):
    if r["rule"] != "custom mix":
        return r["rule"]
    return "align 0.2" if r["align"] > 0 else f"memory, {int(r['scales'])} scale" + ("s" if r["scales"] > 1 else "")
l2["setting"] = l2.apply(setting, axis=1)
ORDER = ["independent jumps", "drift", "align 0.2", "memory, 1 scale", "memory, 4 scales"]
TURNS = [128, 256, 320, 512, 1024]
rows = []
for s in ORDER:
    for n in TURNS:
        g = l2[(l2["setting"] == s) & (l2["turns"] == n)]
        rows.append({"setting": s, "turns": n, "seeds": len(g), "pink test": int(pink_test(g).sum()),
                     "alpha in band": int(g["alpha"].between(0.8, 1.2).sum()), "straight line": int(((g["alpha-long"] - g["alpha-short"]).abs() <= 0.2).sum()),
                     "median alpha": g["alpha"].median(), "2.5%": g["alpha"].quantile(0.025), "97.5%": g["alpha"].quantile(0.975),
                     "median |short - long|": (g["alpha-long"] - g["alpha-short"]).abs().median()})
l2t = pd.DataFrame(rows).round(3)
l2t.pivot(index="setting", columns="turns", values="pink test").loc[ORDER]
""")
code(r"""
l2t
""")
code(r"""
fig, ax = plt.subplots(figsize=(7.2, 3.8))
cols = {"independent jumps": WHITE_C, "drift": BROWN_C, "align 0.2": "#1f77b4", "memory, 1 scale": "#7a2fa0", "memory, 4 scales": PINK_C}
for s in ORDER:
    sub = l2t[l2t["setting"] == s]
    ax.fill_between(sub["turns"], sub["2.5%"], sub["97.5%"], color=cols[s], alpha=0.15)
    ax.plot(sub["turns"], sub["median alpha"], "o-", color=cols[s], label=s)
ax.axhspan(0.8, 1.2, color=PINK_C, alpha=0.08)
ax.set_xscale("log", base=2); ax.set_xticks(TURNS, [str(n) for n in TURNS]); ax.set_xlabel("turns"); ax.set_ylabel("alpha")
ax.set_title("Median alpha and the 2.5 to 97.5% range over 40 seeds (pink band shaded)", loc="left", fontsize=9)
ax.legend(fontsize=7, ncol=2); fig.tight_layout()
""")
md(r"""
Three things follow.

- **The 512-turn verdicts are not finite-sample noise.** At 512 values the bias of the measure is 0.03 or less, and 95% of white-noise series land within about 0.08 of the mean, against a pink band 0.4 wide. Independent jumps stays near 0.6 and drift near 1.5 at every length from 128 to 1024.
- **"Memory, 4 scales" is pink in about half the seeds from 256 turns up** (18 to 20 of 40 from 256 to 512; 15 of 40 at 1024). Its median alpha falls with length, from 1.09 at 128 turns to 0.97 at 1024.
- **Short runs can mislead.** At 128 turns the one-scale memory rule and `align` 0.2 pass the pink test in 7 and 14 of 40 seeds; by 512 turns they pass in 0 and 1. Short series lift alpha toward the band while the gap between `alpha-short` and `alpha-long` stays near 0.4, so the straight-line check is what rejects them at longer lengths. A study of 128-turn conversations would not tell these from pink.
""")

# ---------------------------------------------------------------- check
md("## Check against the Info")
code(r"""
checks = []
def check(label, info, got, ok):
    checks.append((label, info, got, "OK" if ok else "DIFFERS"))
near = lambda x, y, tol: abs(x - y) <= tol

# 1 colors
check("Colors: white DFA alpha", "0.5", f"{color_alpha['white']:.2f}", near(color_alpha["white"], 0.5, 0.1))
check("Colors: pink DFA alpha", "1.0", f"{color_alpha['pink']:.2f}", near(color_alpha["pink"], 1.0, 0.1))
check("Colors: brown DFA alpha", "1.5", f"{color_alpha['brown']:.2f}", near(color_alpha["brown"], 1.5, 0.1))
check("Colors: spectrum slopes", "0, -1, -2", ", ".join(f"{color_slope[k]:.1f}" for k in ("white", "pink", "brown")),
      near(color_slope["white"], 0, 0.15) and near(color_slope["pink"], -1, 0.15) and near(color_slope["brown"], -2, 0.15))
# 2 rebuilt DFA
check("DFA rebuilt equals the model's alpha (5 series)", "same F(n)", f"{int(agree['same to 9 decimals'].sum())} of 5", bool(agree["same to 9 decimals"].all()))
# 3 validation
for k, label, need in (("white 512", "white, 512", 20), ("fGn 0.75, 512", "fGn 0.75, 512", 20), ("walk 512", "walk, 512", 20)):
    n = vt.loc[k, "in band (of 20)"]
    check(f"Validation: {label} in band", f"{need} of 20", f"{n} of 20", n == need)
for k, mean in (("white 512", 0.52), ("fGn 0.75, 512", 0.76), ("walk 512", 1.49)):
    check(f"Validation: mean alpha, {k}", f"{mean}", f"{vt.loc[k, 'mean']}", near(float(vt.loc[k, "mean"]), mean, 0.005))
check("Validation: white shuffle score in band", "20 of 20", f"{vt.loc['white scores', 'in band (of 20)']} of 20", vt.loc["white scores", "in band (of 20)"] == 20)
check("Validation: white at 320 values", "19 of 20", f"{vt.loc['white 320', 'in band (of 20)']} of 20", vt.loc["white 320", "in band (of 20)"] == 19)
check("Validation: walk at 320 values", "19 of 20", f"{vt.loc['walk 320', 'in band (of 20)']} of 20", vt.loc["walk 320", "in band (of 20)"] == 19)
# 4 E1
check("E1: drift alpha in 1.3 to 1.7", "20 of 20", f"{e1t.loc['drift, primary', 'alpha in pass band (of 20)']} of 20", e1t.loc["drift, primary", "alpha in pass band (of 20)"] == 20)
check("E1: drift median alpha", "1.50", f"{e1t.loc['drift, primary', 'median alpha']:.2f}", round(e1t.loc["drift, primary", "median alpha"], 2) == 1.50)
check("E1: jumps alpha in 0.4 to 0.6", "9 of 20", f"{e1t.loc['independent jumps, primary', 'alpha in pass band (of 20)']} of 20", e1t.loc["independent jumps, primary", "alpha in pass band (of 20)"] == 9)
check("E1: jumps median alpha", "0.61", f"{e1t.loc['independent jumps, primary', 'median alpha']:.2f}", round(e1t.loc["independent jumps, primary", "median alpha"], 2) == 0.61)
check("E1: jumps shuffle score under 1.96", "9 of 20", f"{band_count(jumps['shuffle-score'], -1.96, 1.96)} of 20", band_count(jumps["shuffle-score"], -1.96, 1.96) == 9)
check("E1: jumps alpha-short (median)", "0.73", f"{jumps['alpha-short'].median():.2f}", round(jumps["alpha-short"].median(), 2) == 0.73)
check("E1: jumps alpha-long (median)", "0.54", f"{jumps['alpha-long'].median():.2f}", round(jumps["alpha-long"].median(), 2) == 0.54)
check("E1 secondary: jumps white", "19 of 20", f"{e1t.loc['independent jumps, secondary', 'alpha in pass band (of 20)']} of 20", e1t.loc["independent jumps, secondary", "alpha in pass band (of 20)"] == 19)
check("E1 secondary: jumps median alpha", "0.51", f"{e1t.loc['independent jumps, secondary', 'median alpha']:.2f}", round(e1t.loc["independent jumps, secondary", "median alpha"], 2) == 0.51)
check("E1 secondary: drift red", "19 of 20", f"{e1t.loc['drift, secondary', 'alpha in pass band (of 20)']} of 20", e1t.loc["drift, secondary", "alpha in pass band (of 20)"] == 19)
check("E1 secondary: jumps shuffle score", "16 of 20", f"{band_count(jumps_s['shuffle-score'], -1.96, 1.96)} of 20", band_count(jumps_s["shuffle-score"], -1.96, 1.96) == 16)
# 5 E2
check("E2: settings", "12", f"{len(s2)}", len(s2) == 12)
check("E2: settings that are pink", "none of 12", f"{int((s2['verdict'] == 'pink').sum())} of 12", (s2["verdict"] != "pink").all())
a01 = s2[(s2["align"] == 0.1) & (s2["topic-pull"] == 0)].iloc[0]
check("E2: align 0.1 alpha-short", "1.25", f"{a01['median_short']:.2f}", near(a01["median_short"], 1.25, 0.006))
check("E2: align 0.1 alpha-long", "0.83", f"{a01['median_long']:.2f}", near(a01["median_long"], 0.83, 0.006))
# 6 E3
check("E3a: 1 scale pink test", "0 of 20", f"{s3a.loc[s3a['scales'] == 1, 'pink_test'].iloc[0]} of 20", s3a.loc[s3a["scales"] == 1, "pink_test"].iloc[0] == 0)
for sc, want in ((3, 9), (4, 7), (5, 11)):
    row = s3a[s3a["scales"] == sc].iloc[0]
    check(f"E3a: {sc} scales pink test", f"{want} of 20 (mixed)", f"{row['pink_test']} of 20 ({row['verdict']})", row["pink_test"] == want and row["verdict"] == "mixed")
    check(f"E3a: {sc} scales alpha in band", "every seed", f"{row['alpha_in_band']} of 20", row["alpha_in_band"] == 20)
check("E3a secondary: 4 scales pink", "17 of 20", f"{s3a_sec.loc[s3a_sec['scales'] == 4, 'pink_test'].iloc[0]} of 20", s3a_sec.loc[s3a_sec["scales"] == 4, "pink_test"].iloc[0] == 17)
check("E3b: noise 3 pink test", "16 of 20", f"{s3b.loc[s3b['noise'] == 3, 'pink_test'].iloc[0]} of 20", s3b.loc[s3b["noise"] == 3, "pink_test"].iloc[0] == 16)
check("E3c: number of mixes", "22", f"{len(s3c)}", len(s3c) == 22)
check("E3c: mixes that are pink", "6", f"{int((s3c['verdict'] == 'pink').sum())}", int((s3c["verdict"] == "pink").sum()) == 6)
check("E3c: every pink mix includes align", "all 6", f"{int(((s3c['verdict'] == 'pink') & s3c['has_align']).sum())} of 6", int(((s3c["verdict"] == "pink") & ~s3c["has_align"]).sum()) == 0)
check("E3c: align 0.3, or 0.15 with topic pull and noise", "the 6 pink mixes",
      "; ".join(f"{r.memory:g}/{r.align:g}/{r._3:g}/{r.noise:g}" for r in s3c[s3c["verdict"] == "pink"].rename(columns={"topic-pull": "_3"}).itertuples()),
      bool(((s3c[s3c["verdict"] == "pink"]["align"] == 0.3) | ((s3c[s3c["verdict"] == "pink"]["align"] == 0.15) & (s3c[s3c["verdict"] == "pink"]["topic-pull"] > 0) & (s3c[s3c["verdict"] == "pink"]["noise"] > 0))).all()))
check("E3: memory without a partner never pink", "none", f"{int(((s3c['verdict'] == 'pink') & (s3c['align'] == 0)).sum())} pink without align", int(((s3c["verdict"] == "pink") & (s3c["align"] == 0)).sum()) == 0)
# 7 E4
cnt = {r["topic-mode"] + str(r["tail"]): r["pink_test"] for _, r in s4.iterrows()}
for lab, key, want in (("even timing", "hops, even timing-1.0", 3), ("tail 1.2", "hops, long tails1.2", 7), ("tail 1.5", "hops, long tails1.5", 5), ("tail 1.8", "hops, long tails1.8", 2)):
    check(f"E4: {lab} pink test", f"{want} of 20", f"{cnt[key]} of 20", cnt[key] == want)
check("E4: tail 1.5 beats even by more than 0.1", "0 of 20", f"{int((diffs[1.5] > 0.1).sum())} of 20", int((diffs[1.5] > 0.1).sum()) == 0)
check("E4: tail 1.5 median difference", "-0.02", f"{diffs[1.5].median():.2f}", round(diffs[1.5].median(), 2) == -0.02)
check("E4: alpha-short about 1.0 (medians)", "about 1.0", f"{s4['median_short'].min():.2f} to {s4['median_short'].max():.2f}", s4["median_short"].between(0.9, 1.1).all())
check("E4: alpha-long about 0.7 (medians)", "about 0.7", f"{s4['median_long'].min():.2f} to {s4['median_long'].max():.2f}", s4["median_long"].between(0.6, 0.8).all())
check("E4: shuffle scores near 7 (medians)", "near 7", f"{s4['median_score'].min():.1f} to {s4['median_score'].max():.1f}", s4["median_score"].between(6.5, 8).all())
# 8 E5
check("E5: pink settings", "7", f"{len(e5)}", len(e5) == 7)
check("E5: pair above both speakers", "20 of 20 in each", f"{e5['pair above both (of 20)'].min()} to {e5['pair above both (of 20)'].max()}", (e5["pair above both (of 20)"] == 20).all())
check("E5: pair's median score range", "8.6 to 11.0", f"{e5['median pair score'].min():.1f} to {e5['median pair score'].max():.1f}",
      round(e5["median pair score"].min(), 1) == 8.6 and round(e5["median pair score"].max(), 1) == 11.0)
check("E5: each speaker under 1", "under 1", f"{max(e5['median speaker A'].max(), e5['median speaker B'].max()):.2f} at most", (e5[["median speaker A", "median speaker B"]].abs() < 1).all().all())
# 10 local slopes
dv = [b for _, b in loc["drift"]]
check("Local slope: drift stays near 1.5 (median within 0.1, every point within 0.3)", "about 1.5", f"median {np.median(dv):.2f}, range {min(dv):.2f} to {max(dv):.2f}",
      abs(np.median(dv) - 1.5) <= 0.1 and all(abs(b - 1.5) <= 0.3 for b in dv))
check("Local slope: memory near 1 from 10 to 40 turns", "about 1", f"{at_turns('memory (several scales)', 10):.2f} to {at_turns('memory (several scales)', 40):.2f}",
      all(0.8 <= at_turns("memory (several scales)", t) <= 1.2 for t in (10, 20, 40)))
check("Local slope: align at 6 turns", "1.4", f"{at_turns('align', 6):.2f}", near(at_turns("align", 6), 1.4, 0.15))
check("Local slope: align at 40 turns", "about 0.6", f"{at_turns('align', 40):.2f}", near(at_turns("align", 40), 0.6, 0.15))
check("Local slope: jumps at 6 turns", "about 0.9", f"{at_turns('independent jumps', 6):.2f}", near(at_turns("independent jumps", 6), 0.9, 0.15))
check("Local slope: jumps toward 0.5 at long scales", "toward 0.5", f"{at_turns('independent jumps', 40):.2f} at 40 turns", at_turns("independent jumps", 40) < 0.65)
check("Shuffle null: real alpha above every shuffled copy", "far to the right", f"alpha {float(mem['alpha']):.2f}, shuffled max {nulls.max():.2f}", float(mem["alpha"]) > nulls.max())
# 12 length
def lt_at(k, n, col):
    return float(lt[(lt["series"] == k) & (lt["values"] == n)][col].iloc[0])
def pk(s, n):
    return int(l2t[(l2t["setting"] == s) & (l2t["turns"] == n)]["pink test"].iloc[0])
check("Length: white-noise bias at 320 values", "+0.04", f"{lt_at('white', 320, 'bias'):+.3f}", near(lt_at("white", 320, "bias"), 0.04, 0.01))
check("Length: bias at 512 values, all three series", "0.03 or less", ", ".join(f"{lt_at(k, 512, 'bias'):+.3f}" for k in TRUE_ALPHA), all(abs(lt_at(k, 512, "bias")) <= 0.03 for k in TRUE_ALPHA))
check("Length: independent jumps stays near 0.6", "0.56 to 0.63", f"{l2t[l2t['setting'] == 'independent jumps']['median alpha'].min():.2f} to {l2t[l2t['setting'] == 'independent jumps']['median alpha'].max():.2f}",
      l2t[l2t["setting"] == "independent jumps"]["median alpha"].between(0.56, 0.63).all())
check("Length: drift stays near 1.5", "1.48 to 1.50", f"{l2t[l2t['setting'] == 'drift']['median alpha'].min():.2f} to {l2t[l2t['setting'] == 'drift']['median alpha'].max():.2f}",
      l2t[l2t["setting"] == "drift"]["median alpha"].between(1.47, 1.51).all())
check("Length: memory, 4 scales pink at 256, 320, 512", "18 to 20 of 40", f"{pk('memory, 4 scales', 256)}, {pk('memory, 4 scales', 320)}, {pk('memory, 4 scales', 512)}",
      all(18 <= pk("memory, 4 scales", n) <= 20 for n in (256, 320, 512)))
check("Length: memory, 4 scales pink at 1024", "15 of 40", f"{pk('memory, 4 scales', 1024)}", pk("memory, 4 scales", 1024) == 15)
check("Length: one-scale memory and align 0.2 pass at 128 turns", "7 and 14 of 40", f"{pk('memory, 1 scale', 128)} and {pk('align 0.2', 128)}", pk("memory, 1 scale", 128) == 7 and pk("align 0.2", 128) == 14)
check("Length: one-scale memory and align 0.2 pass at 512 turns", "0 and 1 of 40", f"{pk('memory, 1 scale', 512)} and {pk('align 0.2', 512)}", pk("memory, 1 scale", 512) == 0 and pk("align 0.2", 512) == 1)
sub20 = l2[(l2["setting"] == "memory, 4 scales") & (l2["turns"] == 512) & (l2["seed"] <= 20)]
e3a4 = e3a[e3a["scales"] == 4]
check("Length: L2 at 512 turns, seeds 1 to 20, equals E3a (4 scales)", "same alpha, seed by seed", f"max difference {float((sub20.sort_values('seed')['alpha'].values - e3a4.sort_values('seed')['alpha'].values).__abs__().max()):.1e}",
      bool(np.allclose(sub20.sort_values("seed")["alpha"].values, e3a4.sort_values("seed")["alpha"].values, atol=1e-9)))
res = pd.DataFrame(checks, columns=["Number", "Info says", "Computed", "Result"])
print(res["Result"].value_counts().to_dict())
res
""")

md(r"""
## Limits

- **Not a re-run.** The notebook reads saved runs. It cannot show that the model produces them; the model's tests do that.
- **No tick-by-tick views.** The conversation animation, the meaning map and the interface pictures come from live runs and are not reproduced.
- **Picture settings.** The Info's colors-of-noise picture was drawn from a fixed-seed series that is not a model run, so section 1 makes new series of the same kind rather than reproducing its exact curves.
- **Approximate statements.** Where the Info says "about" (local slopes, the bend of hopping topics) the check allows a tolerance, written in the check cell.
- **One transcript.** The sample run is one written dialogue; it says nothing general about spoken conversation.
- **Not shown.** The three-speaker mode, `turn-order` and the embeddings option have no saved experiments.

## How to run it

Run the cells from top to bottom. It reads only the files in `data/`, needs no network and no private paths, and takes well under a minute. It uses pandas, numpy and matplotlib.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
nbf.write(nb, out)
print("wrote", out)
