"""Draw the Info's explainer pictures into info/. No NetLogo needed.

    python tools/make_explainers.py

1. pink-noise-explained.png and .gif: white, pink and brown noise made here (numpy, fixed seed),
   each series beside its power spectrum on log-log axes (slopes 0, -1, -2) and its power per
   octave. The GIF steps through the octaves, from the slowest to the fastest, and draws the part
   of each series that lives in that octave.
2. two-speakers.gif and .png: two heads in profile taking turns, and under them the model's
   measured series growing one turn at a time (the first turns of the memory rule, seed 5, from
   research/conversation-noise/runs/media.csv).
3. color-by-time-scale.png: the local DFA slope at each time scale for four rules, seed 5 (from
   media.csv), with the white, pink and red levels: the same reading as the interface plot
   "Color at each time scale".
4. where-conversations-sit.png: alpha-short against alpha-long for every seed of six settings of
   the experiments (from the experiment tables in research/conversation-noise/runs/).

Only the example series of picture 1 are new random numbers, and they are drawn here, in Python,
not in the model. F(n) comes from tests/reference_dfa.py, which equals the model's bit for bit.
Needs numpy, matplotlib and Pillow.
"""
import math
import pathlib
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402
from matplotlib.patches import Arc, Polygon, Rectangle  # noqa: E402

here = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here / "tests"))
import netlogo  # noqa: E402
import reference_dfa as ref  # noqa: E402

runs = here.parents[1] / "research" / "conversation-noise" / "runs"
info = here / "info"
ORANGE, TEAL = "#f16a15", "#39aca9"
WHITE_C, PINK_C, BROWN_C = "#7d7d7d", "#d9478a", "#8b5a2b"
INK = "#222222"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# ---------------------------------------------------------------- 1. the three colors


def colored_noise(beta, n, rng):
    """A series whose power falls as 1 / f^beta, by shaping white noise in frequency."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    f = np.fft.rfftfreq(n)
    f[0] = f[1]
    spec *= f ** (-beta / 2)
    spec[0] = 0
    x = np.fft.irfft(spec, n)
    return (x - x.mean()) / x.std()


def welch(x, seg=1024):
    """Averaged periodogram (Hann window, half overlap): frequency in cycles per step, power."""
    w = np.hanning(seg)
    out = []
    for s in range(0, len(x) - seg + 1, seg // 2):
        p = x[s:s + seg] - x[s:s + seg].mean()
        out.append(np.abs(np.fft.rfft(p * w)) ** 2)
    f = np.fft.rfftfreq(seg)
    return f[1:], np.mean(out, axis=0)[1:]


SHOW = 512                                        # values shown in the series panels
OCTAVES = [(2.0 ** -(k + 1), 2.0 ** -k) for k in range(9, 0, -1)]   # 1/1024..1/512 up to 1/4..1/2


def band(x, lo, hi):
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x))
    spec[(f < lo) | (f >= hi)] = 0
    return np.fft.irfft(spec, len(x))


def three_colors_data():
    rng = np.random.default_rng(20261117)
    n = 1 << 15
    out = []
    for name, beta, c in (("white", 0, WHITE_C), ("pink", 1, PINK_C), ("brown", 2, BROWN_C)):
        x = colored_noise(beta, n, rng)
        f, p = welch(x)
        start = n // 2
        shown = x[start:start + SHOW]
        shown = (shown - shown.mean()) / shown.std()
        per_oct = np.array([p[(f >= lo) & (f < hi)].sum() for lo, hi in OCTAVES])
        parts = [band(x, lo, hi)[start:start + SHOW] / x[start:start + SHOW].std() for lo, hi in OCTAVES]
        out.append(dict(name=name, beta=beta, c=c, shown=shown, f=f, p=p, per_oct=per_oct / per_oct.max(), parts=parts))
    return out


def explainer(data, highlight=None):
    fig = plt.figure(figsize=(9.6, 7.6), dpi=100)
    gs = fig.add_gridspec(3, 3, width_ratios=[2.2, 1.3, 1.1], hspace=0.55, wspace=0.42,
                          left=0.07, right=0.98, top=0.86, bottom=0.08)
    words = {"white": "white noise: slope 0", "pink": "pink noise (1/f): slope -1", "brown": "brown (red) noise: slope -2"}
    for row, d in enumerate(data):
        ax = fig.add_subplot(gs[row, 0])
        ax.plot(d["shown"], color=d["c"], lw=0.9, alpha=0.45 if highlight is not None else 1)
        if highlight is not None:
            ax.plot(d["parts"][highlight], color=INK, lw=1.6)
        ax.set_xlim(0, SHOW)
        ax.set_ylim(-3.6, 3.6)
        ax.set_yticks([])
        ax.set_title(words[d["name"]], loc="left", color=d["c"], fontsize=12, fontweight="bold")
        if row == 2:
            ax.set_xlabel("time (steps)")
        # the spectrum
        sx = fig.add_subplot(gs[row, 1])
        lf, lp = np.log10(d["f"]), np.log10(d["p"])
        sx.plot(lf, lp, ".", color=d["c"], ms=2.2)
        x0, x1 = np.log10(OCTAVES[0][0]), np.log10(0.5)
        mid = (x0 + x1) / 2
        ymid = np.interp(mid, lf, lp)
        sx.plot([x0, x1], [ymid - d["beta"] * (x0 - mid), ymid - d["beta"] * (x1 - mid)], "-", color=INK, lw=1.4)
        sx.text(0.97, 0.92, f"slope {-d['beta'] if d['beta'] else 0}", transform=sx.transAxes, ha="right", va="top", fontsize=11)
        if highlight is not None:
            lo, hi = OCTAVES[highlight]
            sx.axvspan(np.log10(lo), np.log10(hi), color="#f2c14e", alpha=0.45, lw=0)
        sx.set_xlim(x0 - 0.1, x1 + 0.05)
        sx.set_ylim(ymid - 3.2, ymid + 3.2)    # the same span of decades in every row, so slopes compare
        sx.set_yticks([])
        sx.set_xticks([-3, -2, -1], ["1/1000", "1/100", "1/10"], fontsize=9)
        sx.set_ylabel("log power", fontsize=10)
        if row == 0:
            sx.set_title("power spectrum", loc="left", fontsize=11)
        if row == 2:
            sx.set_xlabel("frequency (log scale)", fontsize=10)
        # power per octave
        bx = fig.add_subplot(gs[row, 2])
        cols = [d["c"]] * len(OCTAVES)
        if highlight is not None:
            cols = ["#f2c14e" if k == highlight else d["c"] for k in range(len(OCTAVES))]
        bx.bar(range(len(OCTAVES)), d["per_oct"], color=cols, width=0.8)
        bx.set_ylim(0, 1.08)
        bx.set_yticks([])
        bx.set_xticks([0, len(OCTAVES) - 1], ["slow", "fast"], fontsize=9)
        if row == 0:
            bx.set_title("power per octave", loc="left", fontsize=11)
    title = "Three colors of noise: the same kind of wiggle, with power spread differently over time scales"
    fig.text(0.01, 0.97, title, fontsize=12.5, fontweight="bold", ha="left")
    if highlight is None:
        sub = "Left: a stretch of each series. Middle: power at each frequency, both axes log. Right: power summed over each octave."
    else:
        lo, hi = OCTAVES[highlight]
        sub = (f"Black: the part of each series that repeats every {int(round(1 / hi))} to {int(round(1 / lo))} steps "
               "(one octave, yellow). Pink keeps the same size in every octave.")
    fig.text(0.01, 0.935, sub, fontsize=10, ha="left", color="#444444")
    return fig


def make_explainer():
    data = three_colors_data()
    fig = explainer(data)
    fig.savefig(info / "pink-noise-explained.png")
    plt.close(fig)
    # the GIF: one frame per octave, slow to fast, then the plain figure
    import io
    from PIL import Image
    frames = list(range(len(OCTAVES))) + [None]
    imgs = []
    for k in frames:
        f = explainer(data, k)
        buf = io.BytesIO()
        f.savefig(buf, dpi=80)
        plt.close(f)
        buf.seek(0)
        imgs.append(Image.open(buf).convert("RGB").quantize(colors=64, method=Image.Quantize.MEDIANCUT))
    durations = [1600] * (len(frames) - 1) + [3000]
    imgs[0].save(info / "pink-noise-explained.gif", save_all=True, append_images=imgs[1:], duration=durations, loop=0,
                 optimize=True)


# ---------------------------------------------------------------- 2. two speakers


def chaikin(pts, rounds=3):
    p = np.asarray(pts, float)
    for _ in range(rounds):
        q = 0.75 * p + 0.25 * np.roll(p, -1, axis=0)
        r = 0.25 * p + 0.75 * np.roll(p, -1, axis=0)
        p = np.empty((2 * len(q), 2))
        p[0::2], p[1::2] = q, r
    return p


# a simple head in profile, facing right, drawn for this model (unit size, mouth near (1.0, -0.29))
HEAD = [(0.10, -1.15), (0.14, -0.62), (0.02, -0.34), (-0.06, 0.0), (-0.03, 0.32), (0.10, 0.56), (0.30, 0.73),
        (0.53, 0.77), (0.73, 0.69), (0.86, 0.52), (0.92, 0.32), (0.95, 0.17), (0.99, 0.08), (1.11, -0.06),
        (1.07, -0.12), (0.99, -0.14), (1.01, -0.22), (0.98, -0.27), (1.01, -0.32), (0.97, -0.39), (0.96, -0.50),
        (0.88, -0.59), (0.70, -0.63), (0.62, -0.76), (0.60, -1.15)]
MOUTH = np.array([1.04, -0.29])


def head(ax, cx, cy, scale, facing, color, alpha):
    p = chaikin(HEAD)
    p[:, 0] *= facing
    ax.add_patch(Polygon(p * scale + [cx, cy], closed=True, fc=color, ec="none", alpha=alpha))
    return np.array([cx + facing * MOUTH[0] * scale, cy + MOUTH[1] * scale])


def make_two_speakers():
    t = {r["rule"]: r for r in netlogo.read_table(runs / "media.csv")}
    series = netlogo.numbers(t["memory (several scales)"]["series"])
    turns, per = 12, 10                              # turns shown, frames per turn
    top = max(series[:turns]) * 1.15

    def draw(fig, frame):
        fig.clf()
        ax = fig.add_axes([0, 0.36, 1, 0.64])
        ax.set_xlim(0, 10)
        ax.set_ylim(-1.2, 2.2)
        ax.axis("off")
        turn, sub = divmod(frame, per)
        speaker = turn % 2                           # 0: A speaks, 1: B speaks
        ma = head(ax, 1.3, 0.55, 1.15, +1, ORANGE, 1 if speaker == 0 else 0.45)
        mb = head(ax, 8.7, 0.55, 1.15, -1, TEAL, 1 if speaker == 1 else 0.45)
        ax.text(1.6, -0.95, "A", color=ORANGE, fontsize=16, fontweight="bold", ha="center")
        ax.text(8.4, -0.95, "B", color=TEAL, fontsize=16, fontweight="bold", ha="center")
        start, end = (ma, mb) if speaker == 0 else (mb, ma)
        span = end[0] - start[0]
        heading = 0 if speaker == 0 else 180
        for w in range(3):                           # three wave fronts travel from mouth to ear
            prog = (sub + 1) / per - w * 0.15
            if 0 < prog <= 1:
                cx = start[0] + span * prog - (0.5 if speaker == 0 else -0.5)
                ax.add_patch(Arc((cx, start[1]), 1.0 + 0.5 * prog, 1.0 + 0.9 * prog, theta1=heading - 40,
                                 theta2=heading + 40, color=ORANGE if speaker == 0 else TEAL, lw=3,
                                 alpha=max(0.3, 1 - 0.6 * prog)))
        ax.text(5, 1.95, f"turn {turn + 1}: {'A' if speaker == 0 else 'B'} speaks", ha="center", fontsize=13, color=INK)
        # the series
        bx = fig.add_axes([0.06, 0.13, 0.9, 0.22])
        shown = turn + (1 if sub >= per - 3 else 0)    # the bar lands as the turn arrives
        for k in range(shown):
            bx.bar(k + 1, series[k], color=ORANGE if k % 2 == 0 else TEAL, width=0.7)
        bx.set_xlim(0.3, turns + 0.7)
        bx.set_ylim(0, top)
        bx.set_xticks(range(1, turns + 1))
        bx.set_yticks([])
        bx.set_xlabel("turn", fontsize=10)
        bx.set_title("the signal: how far each turn's meaning lands from the turn before (one bar per turn)",
                     loc="left", fontsize=10.5, color="#333333")

    fig = plt.figure(figsize=(8, 4.6), dpi=80)
    anim = FuncAnimation(fig, lambda k: draw(fig, k), frames=turns * per, interval=90)
    anim.save(info / "two-speakers.gif", writer=PillowWriter(fps=11))
    plt.close(fig)
    fig = plt.figure(figsize=(8, 4.6), dpi=100)
    draw(fig, (turns - 1) * per + per - 1)
    fig.savefig(info / "two-speakers.png")
    plt.close(fig)


# ---------------------------------------------------------------- 3. the color at each time scale


def local_slopes(xs):
    """The DFA slope over one octave of box sizes [n, 2n], at its middle: the reading the model's
    plot "Color at each time scale" draws (log2 of the time scale, the slope)."""
    pairs = ref.fluctuations(xs)
    top = pairs[-1][0]
    return [(math.log2(n) + 0.5, ref.fit(pairs, n, 2 * n)) for n, _ in pairs if 2 * n <= top]


def levels(ax, x0, x1, labels=True):
    ax.axhspan(0.8, 1.2, color="#fbe0ea", zorder=0, lw=0)
    for y, c, name in ((0.5, WHITE_C, "white"), (1.0, PINK_C, "pink"), (1.5, BROWN_C, "red (brown)")):
        ax.axhline(y, color=c, ls="--", lw=1.2, zorder=1)
        if labels:
            ax.text(x1 + 0.05, y, f" {name}", color=c, va="center", fontsize=10, fontweight="bold")


def make_color_by_time_scale():
    t = {r["rule"]: r for r in netlogo.read_table(runs / "media.csv")}
    fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=100)
    x0, x1 = 2.5, 6.5
    levels(ax, x0, x1)
    for rule, c, m in (("independent jumps", "#555555", "o"), ("align", "#2f7fbf", "s"),
                       ("memory (several scales)", PINK_C, "D"), ("drift", BROWN_C, "^")):
        pts = local_slopes(netlogo.numbers(t[rule]["series"]))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-" + m, color=c, ms=5, lw=1.6, label=rule)
    ax.set_xlim(x0 - 0.2, x1 + 0.2)
    ax.set_ylim(0.2, 1.9)
    ticks = [2, 3, 4, 5, 6, 7]
    ax.set_xticks(ticks, [str(2 ** k) for k in ticks])
    ax.set_xlabel("time scale (turns; each step to the right doubles it)")
    ax.set_ylabel("local slope (DFA alpha over one octave)")
    ax.set_title("Where each conversation sits at each time scale (seed 5, 512 turns)", loc="left", fontsize=11.5)
    ax.legend(frameon=False, fontsize=9, loc="upper left", ncol=2)
    fig.tight_layout()
    fig.savefig(info / "color-by-time-scale.png")
    plt.close(fig)


def pink_test(r):
    """The pink test of the experiments: alpha in [0.8, 1.2], the two slopes within 0.2, shuffle score above 1.96."""
    a, s, l, z = (float(r[k]) for k in ("alpha", "alpha-short", "alpha-long", "shuffle-score"))
    return 0.8 <= a <= 1.2 and abs(l - s) <= 0.2 and z > 1.96


def make_where_conversations_sit():
    e1 = netlogo.read_table(runs / "E1-baselines.csv")
    e2 = netlogo.read_table(runs / "E2-one-time-scale.csv")
    e3 = netlogo.read_table(runs / "E3a-how-many-scales.csv")
    e3c = netlogo.read_table(runs / "E3c-mixes.csv")
    e4 = netlogo.read_table(runs / "E4-metastable-topics.csv")
    groups = [
        ("independent jumps", "#555555", "o", [r for r in e1 if r["rule"] == "independent jumps"]),
        ("drift", BROWN_C, "^", [r for r in e1 if r["rule"] == "drift"]),
        ("align 0.2", "#2f7fbf", "s", [r for r in e2 if float(r["align"]) == 0.2 and float(r["topic-pull"]) == 0]),
        ("memory, 4 scales", PINK_C, "D", [r for r in e3 if float(r["scales"]) == 4]),
        ("memory 0.7, align 0.3, noise 0.75", "#7a2fa0", "P",
         [r for r in e3c if float(r["memory"]) == 0.7 and float(r["align"]) == 0.3 and float(r["topic-pull"]) == 0
          and float(r["noise"]) == 0.75]),
        ("hopping topics, tail 1.5", "#c08a00", "v",
         [r for r in e4 if r["topic-mode"] == "hops, long tails" and float(r["tail"]) == 1.5]),
    ]
    fig, ax = plt.subplots(figsize=(7.6, 7.4), dpi=100)
    lo, hi = 0.3, 1.8
    xs = np.linspace(lo, hi, 2)
    ax.fill_between(xs, xs - 0.2, xs + 0.2, color="#eeeeee", lw=0, zorder=0)
    ax.add_patch(Rectangle((0.8, 0.8), 0.4, 0.4, fc="#fbe0ea", ec=PINK_C, lw=1.2, zorder=0.5))
    ax.plot([lo, hi], [lo, hi], color="#bbbbbb", lw=1, zorder=0.6)
    for v, c, name in ((0.5, WHITE_C, "white"), (1.0, PINK_C, "pink"), (1.5, BROWN_C, "red (brown)")):
        ax.plot(v, v, "*", ms=22, color=c, mec="white", zorder=3)
        ax.annotate(name, (v, v), xytext=(-14, 12), textcoords="offset points", ha="right", color=c, fontsize=11, fontweight="bold")
    for name, c, m, rows in groups:
        assert len(rows) == 20, (name, len(rows))
        passed = sum(pink_test(r) for r in rows)
        ax.plot([float(r["alpha-short"]) for r in rows], [float(r["alpha-long"]) for r in rows], m, color=c, ms=6,
                alpha=0.85, label=f"{name}: {passed} of 20 pass the pink test", zorder=2)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal")
    ax.set_xlabel("alpha-short: slope at short time scales (4 to 16 turns)")
    ax.set_ylabel("alpha-long: slope at long time scales (16 to 128 turns)")
    ax.set_title("Each dot is one simulated conversation", loc="left", fontsize=11.5)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(-0.12, -0.11), ncol=2,
              columnspacing=1.0, handletextpad=0.3)
    ax.text(0.33, 1.78, "gray band: the two slopes within 0.2 (a straight line)\n"
            "pink square: both slopes between 0.8 and 1.2", fontsize=8.5, ha="left", va="top", color="#444444")
    fig.tight_layout()
    fig.savefig(info / "where-conversations-sit.png")
    plt.close(fig)


def main():
    make_explainer()
    make_two_speakers()
    make_color_by_time_scale()
    make_where_conversations_sit()
    for name in ("pink-noise-explained.png", "pink-noise-explained.gif", "two-speakers.gif", "two-speakers.png",
                 "color-by-time-scale.png", "where-conversations-sit.png"):
        print(name, (info / name).stat().st_size)


if __name__ == "__main__":
    main()
