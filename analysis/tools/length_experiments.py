"""The two experiments of the sequence-length check (patch 1.0.1): how stable is the DFA `alpha`
at different conversation lengths, and which of the rule results hold at shorter lengths?

    python tools/length_experiments.py [MODEL.nlogox]

Adds L1-length-validation and L2-length-rules to the model's <experiments> (kept if already
there). The helper functions below are the ones that wrote the model's other experiments.

L1  Series of known color (white noise, fractional Gaussian noise with Hurst 0.75, a random walk)
    at 64, 128, 256, 320, 512 and 1024 values, 100 seeds each (101 to 200): the alpha of every
    series. One run of the model; the metrics are lists of 100 values.
L2  Five rules at 128, 256, 320, 512 and 1024 turns, 40 seeds each (1 to 40; seeds 1 to 20 at
    512 turns are the runs of E1 and E3a, with 100 instead of 200 shuffles for the first two):
    alpha, alpha-short, alpha-long and the shuffle score.
"""
import pathlib
import sys
from xml.sax.saxutils import escape, quoteattr

LENGTHS_L1 = [64, 128, 256, 320, 512, 1024]
LENGTHS_L2 = [128, 256, 320, 512, 1024]
KINDS = ["white", "fgn75", "walk"]


def q(s):
    return '"' + s + '"'


def value_set(var, values):
    vals = "".join(f"<value value={quoteattr(str(v))}></value>" for v in values)
    return f'          <enumeratedValueSet variable="{var}">{vals}</enumeratedValueSet>'


COMMON = [("source", q("simulated speakers")), ("fixed-seed?", "true"), ("animate?", "false"), ("turns", "512"), ("shuffles", "100"),
          ("noise", "1"), ("theme-size", "3"), ("scales", "4"), ("align", "0"), ("topic-pull", "0"), ("memory", "0"),
          ("topic-mode", q("fixed")), ("mean-dwell", "20"), ("tail", "1.5"), ("jump-size", "10"), ("rule", q("custom mix"))]
METRICS = ["alpha", "alpha-short", "alpha-long", "shuffle-score"]
SEEDS40 = '          <steppedValueSet variable="seed" first="1" step="1" last="40"></steppedValueSet>'


def experiment(name, subs, metrics, seeds):
    const = dict(COMMON)
    varied = {v for sub in subs for v, _ in sub}
    cs = "\n".join(
        f'        <enumeratedValueSet variable="{k}"><value value={quoteattr(v)}></value></enumeratedValueSet>'
        for k, v in const.items() if k not in varied and k != "seed"
    )

    def full(sub):
        named = {v for v, _ in sub}
        return list(sub) + [(v, [const[v]]) for v in sorted(varied - named)]

    sx = "\n".join(
        "        <subExperiment>\n" + "\n".join([seeds] + [value_set(v, vals) for v, vals in full(sub)]) + "\n        </subExperiment>"
        for sub in subs
    )
    ms = "\n".join(f"        <metric>{escape(m)}</metric>" for m in metrics + ["probe"])
    return (
        f'    <experiment name="{name}" repetitions="1" sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">\n'
        "      <setup>setup</setup>\n      <go>run-conversation</go>\n"
        f"      <metrics>\n{ms}\n      </metrics>\n      <constants>\n{cs}\n      </constants>\n"
        f"      <subExperiments>\n{sx}\n      </subExperiments>\n    </experiment>"
    )


def l1_experiment():
    metrics = [f'map [ s -> dfa-alpha validation-series "{k}" s {n} ] n-values 100 [ i -> 101 + i ]' for k in KINDS for n in LENGTHS_L1]
    ms = "\n".join(f"        <metric>{escape(m)}</metric>" for m in metrics + ["probe"])
    cs = "\n".join(
        f'        <enumeratedValueSet variable="{k}"><value value="{v}"></value></enumeratedValueSet>'
        for k, v in (("animate?", "false"), ("seed", "42"), ("fixed-seed?", "true"))
    )
    return (
        '    <experiment name="L1-length-validation" repetitions="1" sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">\n'
        f"      <setup>setup</setup>\n      <go>tick</go>\n      <metrics>\n{ms}\n      </metrics>\n"
        f"      <constants>\n{cs}\n      </constants>\n    </experiment>"
    )


def l2_experiment():
    t = ("turns", LENGTHS_L2)
    subs = [[("rule", [q("independent jumps")]), t],
            [("rule", [q("drift")]), t],
            [("memory", [1]), ("scales", [4]), t],
            [("memory", [1]), ("scales", [1]), t],
            [("align", [0.2]), t]]
    return experiment("L2-length-rules", subs, METRICS, SEEDS40)


def main(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    marker = '    <experiment name="determinism"'
    if "L1-length-validation" in text:
        print("already there")
        return
    new = l1_experiment() + "\n" + l2_experiment() + "\n"
    text = text.replace(marker, new + marker, 1)
    pathlib.Path(path).write_text(text, encoding="utf-8", newline="\n")
    print("added L1-length-validation and L2-length-rules to", path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[2] / "conversation-noise.nlogox"))
