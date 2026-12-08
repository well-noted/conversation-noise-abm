"""Draw the Info pictures into info/ from seeded runs of the model.

    python tools/make_media.py

1. Runs the model headless in NetLogo 7.0.4 (seed 5, 512 turns, 200 shuffles) for five named
   rules and keeps the table at research/conversation-noise/runs/media.csv (kept if there).
2. Draws, from that table and from the experiment tables in research/conversation-noise/runs/:
   conversation.gif, three-colors.png, one-time-scale.png, shuffle-null.png, validation.png,
   scales-and-noise.png, metastable-topics.png.
F(n) for the pictures comes from tests/reference_dfa.py, which equals the model's bit for bit
(tests/test_dfa.py). Needs numpy, matplotlib and Pillow.
"""
import math
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402

here = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here / "tests"))
import netlogo  # noqa: E402
import reference_dfa as ref  # noqa: E402

runs = here.parents[1] / "research" / "conversation-noise" / "runs"
info = here / "info"
SEED = 5
RULES = ["independent jumps", "drift", "align", "memory (several scales)", "metastable topics"]
ORANGE, TEAL = "#f16a15", "#39aca9"
PINK, RED, GRAY = "#e878a0", "#c82828", "#aaaaaa"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def media_table():
    table = runs / "media.csv"
    if not table.exists():
        vals = "".join(f'<value value="&quot;{r}&quot;"></value>' for r in RULES)
        xml = (
            '<experiments>\n  <experiment name="media" repetitions="1" sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">\n'
            "    <setup>setup</setup>\n    <go>run-conversation</go>\n    <metrics>\n"
            + "".join(f"      <metric>{m}</metric>\n" for m in
                      ["alpha", "alpha-short", "alpha-long", "shuffle-score", "series", "turn-log", "null-alphas", "probe"])
            + "    </metrics>\n    <constants>\n"
            + "".join(f'      <enumeratedValueSet variable="{k}"><value value="{v}"></value></enumeratedValueSet>\n'
                      for k, v in (("animate?", "false"), ("seed", SEED), ("fixed-seed?", "true"), ("turns", 512), ("shuffles", 200),
                                   ("noise", 1), ("theme-size", 3), ("scales", 4)))
            + "    </constants>\n    <subExperiments><subExperiment>\n"
            f'      <enumeratedValueSet variable="rule">{vals}</enumeratedValueSet>\n'
            "    </subExperiment></subExperiments>\n  </experiment>\n</experiments>\n"
        )
        rows = netlogo.run("media", xml)
        import csv
        with open(table, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    import csv
    with open(table, encoding="utf-8", newline="") as f:
        return {r["rule"]: r for r in csv.DictReader(f)}


def loglog(ax, xs, label=None, color="black", fits=True):
    pairs = ref.fluctuations(xs)
    lx = [math.log(n) for n, _ in pairs]
    ly = [math.log(f) for _, f in pairs]
    ax.plot(lx, ly, "o", color=color, ms=4, label=label)
    if fits:
        a = ref.fit(pairs, 4, len(xs) / 4)
        b = (sum(ly) - a * sum(lx)) / len(lx)
        ax.plot([lx[0], lx[-1]], [a * lx[0] + b, a * lx[-1] + b], "-", color=color, lw=1.2)
    return pairs, lx, ly


def references(ax, x0, y0, x1):
    for s, c, name in ((0.5, GRAY, "white 0.5"), (1.0, PINK, "pink 1.0"), (1.5, RED, "red 1.5")):
        ax.plot([x0, x1], [y0, y0 + s * (x1 - x0)], "--", color=c, lw=1, label=name)


def three_colors(t):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for rule, c in (("independent jumps", "#555555"), ("memory (several scales)", PINK), ("drift", RED)):
        xs = netlogo.numbers(t[rule]["series"])
        loglog(ax, [x - 0 for x in xs], f"{rule}: alpha {float(t[rule]['alpha']):.2f}", c)
    ax.set_xlabel("ln n (box size, turns)")
    ax.set_ylabel("ln F(n)")
    ax.set_title(f"Three rules, one seed ({SEED}), 512 turns", loc="left")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(info / "three-colors.png", dpi=110)
    plt.close(fig)


def one_time_scale(t):
    xs = netlogo.numbers(t["align"]["series"])
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    pairs, lx, ly = loglog(ax, xs, "align 0.2", "#444444", fits=False)
    for lo, hi, c, name in ((4, 16, RED, "alpha-short"), (16, 128, GRAY, "alpha-long")):
        sel = [(x, y) for (n, _), x, y in zip(pairs, lx, ly) if lo <= n <= hi]
        a = ref.fit(pairs, lo, hi)
        b = (sum(y for _, y in sel) - a * sum(x for x, _ in sel)) / len(sel)
        ax.plot([sel[0][0], sel[-1][0]], [a * sel[0][0] + b, a * sel[-1][0] + b], "-", color=c, lw=2,
                label=f"{name} {a:.2f} (n {lo} to {hi})")
    ax.set_xlabel("ln n (box size, turns)")
    ax.set_ylabel("ln F(n)")
    ax.set_title(f"align: one time scale bends the line (alpha {float(t['align']['alpha']):.2f})", loc="left")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(info / "one-time-scale.png", dpi=110)
    plt.close(fig)


def shuffle_null(t):
    r = t["memory (several scales)"]
    nulls = netlogo.numbers(r["null-alphas"])
    a = float(r["alpha"])
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.hist(nulls, bins=20, color="#9696be")
    ax.axvline(a, color=PINK, lw=2.5)
    ax.text(a, ax.get_ylim()[1] * 0.9, f"  this run: alpha {a:.2f}\n  shuffle score {float(r['shuffle-score']):.1f}",
            color="#a03060", va="top")
    ax.set_xlabel("alpha of a shuffled copy")
    ax.set_ylabel("copies")
    ax.set_title("memory rule: the same distances in 200 random orders", loc="left")
    fig.tight_layout()
    fig.savefig(info / "shuffle-null.png", dpi=110)
    plt.close(fig)


def validation():
    row = netlogo.read_table(runs / "validation.csv")[0]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, (m, lo, hi, name) in enumerate([
        ('validation-alphas "white" 512', 0.40, 0.60, "white noise"),
        ('validation-alphas "fgn75" 512', 0.65, 0.85, "fGn, H = 0.75"),
        ('validation-alphas "walk" 512', 1.35, 1.65, "random walk"),
    ]):
        xs = netlogo.numbers(row[m])
        ax.fill_between([i - 0.35, i + 0.35], lo, hi, color="#e8eef6")
        ax.plot([i + (k - 9.5) * 0.03 for k in range(20)], xs, "o", color="#333333", ms=4)
        n = sum(lo <= v <= hi for v in xs)
        ax.text(i, hi + 0.04, f"{n} of 20 in [{lo}, {hi}]", ha="center", fontsize=9)
    ax.set_xticks([0, 1, 2], ["white noise", "fGn, H = 0.75", "random walk"])
    ax.set_ylabel("alpha")
    ax.set_ylim(0.3, 1.85)
    ax.set_title("The DFA on series of known color (seeds 101 to 120, 512 values)", loc="left")
    fig.tight_layout()
    fig.savefig(info / "validation.png", dpi=110)
    plt.close(fig)


def pink_pass(r):
    a, s, l, z = (float(r[k]) for k in ("alpha", "alpha-short", "alpha-long", "shuffle-score"))
    return 0.8 <= a <= 1.2 and abs(l - s) <= 0.2 and z > 1.96


def scales_and_noise():
    a = netlogo.read_table(runs / "E3a-how-many-scales.csv")
    b = netlogo.read_table(runs / "E3b-turn-noise.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.6), sharey=True)
    for ax, rows, key, label in ((axes[0], a, "scales", "time scales K"), (axes[1], b, "noise", "turn noise (theme size 3)")):
        vals = sorted({float(r[key]) for r in rows})
        for i, v in enumerate(vals):
            sel = [r for r in rows if float(r[key]) == v]
            ys = [float(r["alpha"]) for r in sel]
            ax.plot([i + (k - 9.5) * 0.025 for k in range(len(ys))], ys, "o", ms=3.5,
                    color=PINK if pink_pass(sel[0]) or False else "#444444", alpha=0)
            for k, r in enumerate(sel):
                ax.plot(i + (k - 9.5) * 0.025, float(r["alpha"]), "o", ms=3.5,
                        color=PINK if pink_pass(r) else "#555555")
            ax.text(i, 1.62, f"{sum(pink_pass(r) for r in sel)}/20", ha="center", fontsize=8)
        ax.axhspan(0.8, 1.2, color="#fbe6ee", zorder=0)
        ax.set_xticks(range(len(vals)), [f"{v:g}" for v in vals])
        ax.set_xlabel(label)
    axes[0].set_ylabel("alpha (pink dots pass the pink test)")
    axes[0].set_ylim(0.3, 1.7)
    fig.suptitle("Memory rule: how many scales, and how much noise", x=0.02, ha="left")
    fig.tight_layout()
    fig.savefig(info / "scales-and-noise.png", dpi=110)
    plt.close(fig)


def metastable(t):
    rows = netlogo.read_table(runs / "E4-metastable-topics.csv")
    groups = [("even\ntiming", lambda r: r["topic-mode"] == "hops, even timing")] + [
        (f"long tails\n{tl}", (lambda tl: lambda r: r["topic-mode"] == "hops, long tails" and float(r["tail"]) == tl)(tl))
        for tl in (1.2, 1.5, 1.8)]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.2, 3.9), gridspec_kw={"width_ratios": [1.25, 1]})
    for i, (name, f) in enumerate(groups):
        sel = sorted([r for r in rows if f(r)], key=lambda r: int(r["seed"]))
        for k, r in enumerate(sel):
            x = i + (k - 9.5) * 0.02
            ax.plot([x - 0.12, x + 0.12], [float(r["alpha-short"]), float(r["alpha-long"])], "-", color="#cccccc", lw=0.6)
        ax.plot([i - 0.12 + (k - 9.5) * 0.02 for k in range(len(sel))], [float(r["alpha-short"]) for r in sel], "o", ms=3, color=RED)
        ax.plot([i + 0.12 + (k - 9.5) * 0.02 for k in range(len(sel))], [float(r["alpha-long"]) for r in sel], "o", ms=3, color=GRAY)
        ax.text(i, 1.42, f"pink test\n{sum(pink_pass(r) for r in sel)}/20", ha="center", fontsize=8)
    ax.plot([], [], "o", color=RED, label="alpha-short (4 to 16 turns)")
    ax.plot([], [], "o", color=GRAY, label="alpha-long (16 to 128 turns)")
    ax.axhspan(0.8, 1.2, color="#fbe6ee", zorder=0)
    ax.set_xticks(range(len(groups)), [g for g, _ in groups], fontsize=9)
    ax.set_ylabel("alpha")
    ax.set_ylim(0.4, 1.55)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.set_title("20 seeds each: the line bends the same way", loc="left", fontsize=10)
    xs = netlogo.numbers(t["metastable topics"]["series"])
    pairs = ref.fluctuations(xs)
    lx = [math.log(n) for n, _ in pairs]
    ly = [math.log(f) for _, f in pairs]
    references(bx, lx[0], ly[0], lx[-1])
    bx.plot(lx, ly, "o", color="#222222", ms=4)
    bx.set_xlabel("ln n (box size, turns)")
    bx.set_ylabel("ln F(n)")
    bx.legend(frameon=False, fontsize=8, loc="upper left")
    bx.set_title(f"seed {SEED}, tail 1.5: steep, then flatter", loc="left", fontsize=10)
    fig.suptitle("Topics that hop after long-tailed waits are not pinker than even waits", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(info / "metastable-topics.png", dpi=110)
    plt.close(fig)


def gif(t, rule="memory (several scales)", name="conversation.gif", step=4):
    r = t[rule]
    log = netlogo.numbers(r["turn-log"])
    series = netlogo.numbers(r["series"])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.4, 4.0), gridspec_kw={"width_ratios": [1, 1.05]})
    frames = list(range(step, len(log) + 1, step))
    xs_all = [p[1] for p in log]
    ys_all = [p[2] for p in log]

    def draw(k):
        ax.clear()
        bx.clear()
        lo = max(0, k - 40)
        recent = log[lo:k]
        cx = sum(p[1] for p in recent) / len(recent)
        cy = sum(p[2] for p in recent) / len(recent)
        reach = max(6, max(max(abs(p[1] - cx), abs(p[2] - cy)) for p in recent) * 1.15)
        for j, p in enumerate(recent):
            age = len(recent) - j
            ax.plot(p[1], p[2], "o", ms=4, color=ORANGE if p[0] == 0 else TEAL, alpha=max(0.12, 1 - age / 40))
        last, prev = log[k - 1], log[k - 2] if k >= 2 else None
        if prev:
            ax.plot([prev[1], last[1]], [prev[2], last[2]], "-", color="#222222", lw=1.4)
        a_now = [p for p in log[:k] if p[0] == 0][-1]
        b_now = [p for p in log[:k] if p[0] == 1][-1]
        ax.plot(a_now[1], a_now[2], "o", ms=13, color=ORANGE)
        ax.plot(b_now[1], b_now[2], "o", ms=13, color=TEAL)
        ax.text(a_now[1], a_now[2], "A", ha="center", va="center", color="white", fontsize=8, weight="bold")
        ax.text(b_now[1], b_now[2], "B", ha="center", va="center", color="white", fontsize=8, weight="bold")
        ax.plot(last[3], last[4], "x", ms=9, color="#888888", mew=2)
        ax.set_xlim(cx - reach, cx + reach)
        ax.set_ylim(cy - reach, cy + reach)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(f"turn {k}: the line is the distance measured", loc="left", fontsize=9)
        if k >= 64:
            pairs = ref.fluctuations(series[:k])
            lx = [math.log(n) for n, _ in pairs]
            ly = [math.log(f) for _, f in pairs]
            references(bx, lx[0], ly[0], lx[-1])
            bx.plot(lx, ly, "o", color="#222222", ms=4)
            a = ref.fit(pairs, 4, k / 4)
            bx.set_title(f"DFA of the first {k} turns: alpha {a:.2f}", loc="left", fontsize=9)
            bx.legend(frameon=False, fontsize=8, loc="upper left")
        else:
            bx.set_title("DFA: starts at turn 64", loc="left", fontsize=9)
        bx.set_xlim(1.2, 5.0)
        bx.set_ylim(min(math.log(max(min(series), 1e-3)), 0) - 0.5, 6)
        bx.set_xlabel("ln n")
        bx.set_ylabel("ln F(n)")

    anim = FuncAnimation(fig, draw, frames=frames)
    anim.save(info / name, writer=PillowWriter(fps=10))
    plt.close(fig)
    del xs_all, ys_all


def main():
    info.mkdir(exist_ok=True)
    t = media_table()
    three_colors(t)
    one_time_scale(t)
    shuffle_null(t)
    validation()
    for f in (scales_and_noise, lambda: metastable(t)):
        try:
            f()
        except FileNotFoundError as e:
            print("skipped", f.__name__, e)
    gif(t)
    print("drew", sorted(p.name for p in info.iterdir()))


if __name__ == "__main__":
    main()
