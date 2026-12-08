"""Read the experiment tables in research/conversation-noise/runs/ and print, per setting, the
counts the criteria of experiments.md ask for (Markdown, for pasting under "Results").

    python tools/analyze.py

Standard library only.
"""
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tests"))
import netlogo  # noqa: E402

runs = pathlib.Path(__file__).resolve().parents[3] / "research" / "conversation-noise" / "runs"


def f(r, k):
    return float(r[k])


def passes(r):
    return 0.8 <= f(r, "alpha") <= 1.2 and abs(f(r, "alpha-long") - f(r, "alpha-short")) <= 0.2 and f(r, "shuffle-score") > 1.96


def verdict(n):
    return "pink" if n >= 16 else ("not pink" if n <= 4 else "mixed")


def groups(rows, keys):
    out = {}
    for r in rows:
        out.setdefault(tuple(r[k] for k in keys), []).append(r)
    return out


def describe(rows, keys, title):
    print(f"\n### {title}\n")
    pinks = []
    for key, sel in groups(rows, keys).items():
        assert len(sel) == 20, (key, len(sel))
        n = sum(passes(r) for r in sel)
        a = [f(r, "alpha") for r in sel]
        s = [f(r, "alpha-short") for r in sel]
        lg = [f(r, "alpha-long") for r in sel]
        z = [f(r, "shuffle-score") for r in sel]
        band = sum(0.8 <= v <= 1.2 for v in a)
        straight = sum(abs(x - y) <= 0.2 for x, y in zip(lg, s))
        sig = sum(v > 1.96 for v in z)
        name = ", ".join(f"`{k}` {v}" for k, v in zip(keys, key))
        print(f"- {name}: **{verdict(n)}**, pink test {n}/20 (alpha in band {band}/20, straight {straight}/20, "
              f"score > 1.96 {sig}/20); median alpha {statistics.median(a):.3f}, short {statistics.median(s):.3f}, "
              f"long {statistics.median(lg):.3f}, score {statistics.median(z):.2f}\n")
        if n >= 16:
            pinks.append((title, name, sel))
    return pinks


def paired(rows):
    """The same rows with the secondary measure (A8) in the primary columns."""
    out = []
    for r in rows:
        a, sh, lg, z = netlogo.numbers(r["paired-measure"])
        out.append(dict(r, **{"alpha": a, "alpha-short": sh, "alpha-long": lg, "shuffle-score": z}))
    return out


def both(rows, keys, title):
    pinks = describe(rows, keys, title)
    if rows and "paired-measure" in rows[0]:
        describe(paired(rows), keys, title + ", secondary measure (paired series, A8)")
    return pinks


def secondary_e1():
    path = runs / "E1-secondary.csv"
    if not path.exists():
        print("\n### E1, secondary measure\n\n- not run\n")
        return
    rows = netlogo.read_table(path)
    e1 = {(r["rule"], r["seed"]): r["alpha"] for r in netlogo.read_table(runs / "E1-baselines.csv")}
    same = sum(e1[(r["rule"], r["seed"])] == r["alpha"] for r in rows)
    print(f"\n### E1, secondary measure (A8)\n\n- primary alpha equal to E1's in {same}/{len(rows)} runs (determinism)\n")
    pr = paired(rows)
    for rule, lo, hi, name in (("independent jumps", 0.40, 0.60, "S1"), ("drift", 1.30, 1.70, "S2")):
        sel = [r for r in pr if r["rule"] == rule]
        a = [r["alpha"] for r in sel]
        print(f"- {name} `{rule}`: paired alpha in [{lo}, {hi}] {sum(lo <= v <= hi for v in a)}/20 (needs 18); "
              f"median {statistics.median(a):.3f} (short {statistics.median(r['alpha-short'] for r in sel):.3f}, "
              f"long {statistics.median(r['alpha-long'] for r in sel):.3f}), range {min(a):.3f} to {max(a):.3f}\n")
    z = [r["shuffle-score"] for r in pr if r["rule"] == "independent jumps"]
    print(f"- S1 `independent jumps`: paired shuffle score in [-1.96, 1.96] {sum(-1.96 <= v <= 1.96 for v in z)}/20 "
          f"(needs 18); range {min(z):.2f} to {max(z):.2f}\n")


def main():
    e1 = netlogo.read_table(runs / "E1-baselines.csv")
    print("### E1\n")
    for rule, lo, hi in (("independent jumps", 0.40, 0.60), ("drift", 1.30, 1.70)):
        sel = [r for r in e1 if r["rule"] == rule]
        a = [f(r, "alpha") for r in sel]
        print(f"- `{rule}`: alpha in [{lo}, {hi}] {sum(lo <= v <= hi for v in a)}/20 (needs 18); "
              f"median {statistics.median(a):.3f}, range {min(a):.3f} to {max(a):.3f}\n")
    sel = [r for r in e1 if r["rule"] == "independent jumps"]
    z = [f(r, "shuffle-score") for r in sel]
    print(f"- `independent jumps`: shuffle score in [-1.96, 1.96] {sum(-1.96 <= v <= 1.96 for v in z)}/20 (needs 18); "
          f"range {min(z):.2f} to {max(z):.2f}\n")

    secondary_e1()
    e2 = netlogo.read_table(runs / "E2-one-time-scale.csv")
    both(e2, ["align", "topic-pull"], "E2")
    pinks = []
    pinks += both(netlogo.read_table(runs / "E3a-how-many-scales.csv"), ["scales"], "E3a")
    pinks += both(netlogo.read_table(runs / "E3b-turn-noise.csv"), ["noise"], "E3b")
    pinks += both(netlogo.read_table(runs / "E3c-mixes.csv"), ["memory", "align", "topic-pull", "noise"], "E3c")
    e4 = netlogo.read_table(runs / "E4-metastable-topics.csv")
    for r in e4:
        if r["topic-mode"] == "hops, even timing":
            r["tail"] = "-"
    pinks += both(e4, ["topic-mode", "tail"], "E4 (b)")
    even = {r["seed"]: f(r, "alpha") for r in e4 if r["topic-mode"] == "hops, even timing"}
    t15 = {r["seed"]: f(r, "alpha") for r in e4 if r["topic-mode"] == "hops, long tails" and float(r["tail"]) == 1.5}
    d = [t15[s] - even[s] for s in even]
    print(f"\n### E4 (a)\n\n- alpha (tail 1.5) - alpha (even timing) > 0.1 in {sum(v > 0.1 for v in d)}/20 seeds (needs 16); "
          f"median difference {statistics.median(d):.3f}, range {min(d):.3f} to {max(d):.3f}\n")
    for t in (1.2, 1.8):
        tt = {r["seed"]: f(r, "alpha") for r in e4 if r["topic-mode"] == "hops, long tails" and float(r["tail"]) == t}
        dd = [tt[s] - even[s] for s in even]
        print(f"- for reference, tail {t}: difference > 0.1 in {sum(v > 0.1 for v in dd)}/20, median {statistics.median(dd):.3f}\n")

    print("\n### E5\n")
    if not pinks:
        print("- No setting was pink in E3 or E4, so E5 has no settings.\n")
    for title, name, sel in pinks:
        n = sum(f(r, "shuffle-score") > max(f(r, "own-score speaker-a"), f(r, "own-score speaker-b")) for r in sel)
        za = statistics.median(f(r, "own-score speaker-a") for r in sel)
        zb = statistics.median(f(r, "own-score speaker-b") for r in sel)
        zd = statistics.median(f(r, "shuffle-score") for r in sel)
        print(f"- {title}, {name}: dyad above both speakers {n}/20 (needs 16): **{'met' if n >= 16 else 'not met'}**; "
              f"median scores dyad {zd:.2f}, A {za:.2f}, B {zb:.2f}\n")


if __name__ == "__main__":
    main()
