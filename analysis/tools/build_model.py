"""Build conversation-noise.nlogox from src/: code.nls, dfa.nls, info-body.md and the widget list
and experiments below. Copies dfa.nls beside the model (NetLogo finds includes there).
Run from anywhere: python tools/build_model.py
"""
import pathlib
import shutil
from xml.sax.saxutils import escape, quoteattr

here = pathlib.Path(__file__).resolve().parents[1]
src = here / "src"


def read(name):
    return (src / name).read_text(encoding="utf-8").replace("\r\n", "\n")


def argb(r, g, b):
    """A NetLogo widget color: opaque ARGB as a signed 32-bit integer."""
    return (0xFF << 24 | r << 16 | g << 8 | b) - (1 << 32)


def button(x, y, w, h, display, code, forever=False, until_ticks=False):
    return (
        f'    <button x="{x}" y="{y}" height="{h}" disableUntilTicks="{str(until_ticks).lower()}" '
        f'forever="{str(forever).lower()}" kind="Observer" width="{w}" display={quoteattr(display)}>'
        f"{escape(code)}</button>"
    )


def slider(x, y, var, lo, hi, default, step, w=310, units=None):
    u = f" units={quoteattr(units)}" if units else ""
    return (
        f'    <slider x="{x}" step="{step}" y="{y}" max="{hi}" width="{w}" display={quoteattr(var)} height="50" '
        f'min="{lo}" direction="Horizontal" default="{float(default)}" variable={quoteattr(var)}{u}></slider>'
    )


def chooser(x, y, var, choices, current=0, w=310):
    cs = "\n".join(f'      <choice type="string" value={quoteattr(c)}></choice>' for c in choices)
    return (
        f'    <chooser x="{x}" y="{y}" height="60" variable={quoteattr(var)} current="{current}" width="{w}" '
        f"display={quoteattr(var)}>\n{cs}\n    </chooser>"
    )


def switch(x, y, var, on, w=150):
    return (
        f'    <switch x="{x}" y="{y}" height="40" on="{str(on).lower()}" variable={quoteattr(var)} width="{w}" '
        f"display={quoteattr(var)}></switch>"
    )


def number_input(x, y, var, value, w=150, h=60):
    return (
        f'    <input x="{x}" y="{y}" height="{h}" variable={quoteattr(var)} multiline="false" width="{w}" '
        f'type="number">{value}</input>'
    )


def text_input(x, y, var, value, w=300, h=60):
    return (
        f'    <input x="{x}" y="{y}" height="{h}" variable={quoteattr(var)} multiline="false" width="{w}" '
        f'type="string">{escape(value)}</input>'
    )


def monitor(x, y, w, display, code, precision=3, h=60, size=11):
    return (
        f'    <monitor x="{x}" precision="{precision}" y="{y}" height="{h}" fontSize="{size}" width="{w}" '
        f"display={quoteattr(display)}>{escape(code)}</monitor>"
    )


def note(x, y, w, h, text, size=11):
    return (
        f'    <note x="{x}" y="{y}" backgroundDark="0" fontSize="{size}" width="{w}" markdown="false" height="{h}" '
        f'textColorDark="-1" textColorLight="-16777216" backgroundLight="0">{escape(text)}</note>'
    )


def pen(display, color, mode=0):
    return (
        f'      <pen interval="1.0" mode="{mode}" display={quoteattr(display)} color="{color}" legend="true">\n'
        "        <setup></setup>\n        <update></update>\n      </pen>"
    )


def plot(x, y, w, h, display, xaxis, yaxis, pens, legend=False, x_range=(0.0, 10.0), y_range=(0.0, 1.0)):
    return (
        f'    <plot x="{x}" autoPlotX="true" yMax="{y_range[1]}" autoPlotY="true" yAxis={quoteattr(yaxis)} y="{y}" xMin="{x_range[0]}" '
        f'height="{h}" legend="{str(legend).lower()}" xMax="{x_range[1]}" yMin="{y_range[0]}" width="{w}" xAxis={quoteattr(xaxis)} '
        f'display={quoteattr(display)}>\n      <setup></setup>\n      <update></update>\n' + "\n".join(pens) + "\n    </plot>"
    )


RULES = ["independent jumps", "drift", "align", "topic pull", "memory (several scales)", "metastable topics", "custom mix"]
TOPIC_MODES = ["fixed", "hops, even timing", "hops, long tails"]
KNOWN = ["white noise", "random walk", "fGn, H = 0.75"]
SOURCES = ["simulated speakers", "transcript"]
TURN_ORDERS = ["fixed round", "random next speaker"]
DISTANCES = ["word overlap", "my embeddings"]
ORANGE, TEAL = argb(241, 106, 21), argb(57, 172, 169)

L = 10       # left column
V = 330      # the view and the run controls under it
R = 1060     # plots (right of the 720-pixel view)
D = 35       # the run controls sit this much lower, under the view's note
T = 200      # the transcript row sits this much lower, under the speakers group

widgets = [
    note(L, 10, 310, 80,
         "START HERE: pick a rule, press setup, then go. Two speakers take turns in a space of meanings. "
         "Watch the DFA plot: a slope near 0.5 is white noise, 1 pink, 1.5 red.", 12),
    button(L, 95, 100, 40, "setup", "setup"),
    button(L + 105, 95, 100, 40, "go", "go", forever=True, until_ticks=True),
    button(L + 210, 95, 100, 40, "go 1 turn",
           "ifelse source = \"transcript\" [ go-transcript ] [ if turn-no < turns [ take-turn draw tick ] ]", until_ticks=True),
    note(L, 145, 310, 20, "THE RULE (each one fills in the settings below)"),
    chooser(L, 165, "rule", RULES, 0),
    # what the chosen rule does and what to expect: pure reporters, refreshed by NetLogo while idle
    monitor(L, 230, 310, "what this rule does", "rule-note", 0, h=45, size=10),
    monitor(L, 280, 310, "what to expect", "rule-expect", 0, h=45, size=10),
    note(L, 335, 310, 20, "WHO PULLS ON THE SPEAKER (weights; sum at most 1)"),
    slider(L, 355, "align", 0, 1, 0, 0.01),
    slider(L, 405, "topic-pull", 0, 1, 1, 0.01),
    slider(L, 455, "memory", 0, 1, 0, 0.01),
    note(L, 515, 310, 20, "MEMORY AND NOISE"),
    slider(L, 535, "scales", 1, 5, 4, 1, w=150),
    slider(L + 160, 535, "theme-size", 0, 10, 3, 0.1, w=150),
    slider(L, 590, "noise", 0, 5, 1, 0.05),
    note(L, 650, 310, 20, "THE TOPIC (does the conversation change subject?)"),
    chooser(L, 670, "topic-mode", TOPIC_MODES, 0),
    slider(L, 735, "mean-dwell", 2, 100, 20, 1, w=150, units="turns"),
    slider(L + 160, 735, "tail", 1.05, 1.95, 1.5, 0.05, w=150),
    slider(L, 790, "jump-size", 0, 30, 10, 0.5, w=150),
    switch(L + 160, 795, "animate?", True),
    # the world: three panels on 80 x 50 patches (map, signal strip, color bar); see "drawing" in the code
    '    <view x="330" wrappingAllowedX="false" y="10" frameRate="30.0" minPycor="0" height="450" '
    'showTickCounter="true" patchSize="9.0" fontSize="10" wrappingAllowedY="false" width="720" '
    'tickCounterLabel="turns" maxPycor="49" updateMode="1" maxPxcor="79" minPxcor="0"></view>',
    note(V, 465, 720, 50,
         "THE WORLD, read left to right. 1. Map of meanings (not sound): each bubble is a turn (orange A, teal B), the pin "
         "is the topic, a ring is a speaker's own interests (memory rule), and the white ruler is the gap the model "
         "measures. 2. The signal: that gap, one bar per turn. 3. Its color: alpha on a white-pink-brown bar. "
         "Right-click a bubble and inspect it for that turn's numbers."),
    note(V, 485 + D, 429, 20, "RUN AND MEASURE"),
    slider(V, 505 + D, "turns", 64, 2048, 512, 16, w=210),
    slider(V + 219, 505 + D, "shuffles", 0, 1000, 100, 10, w=210),
    number_input(V, 560 + D, "seed", 42, w=140),
    switch(V + 145, 570 + D, "fixed-seed?", True, w=140),
    button(V + 290, 570 + D, 139, 40, "measure now", "measure-with-null"),
    chooser(V, 625 + D, "known-color", KNOWN, 0, w=210),
    button(V + 219, 625 + D, 105, 40, "try it", "try-known-color"),
    button(V + 329, 625 + D, 100, 40, "validate DFA", "validate-dfa"),
    note(V, 690 + D, 429, 45,
         "\"try it\" runs the DFA on a series of known color; \"validate DFA\" runs the checks of the Info "
         "(20 seeds each; it takes a little while) and prints the counts in the Command Center."),
    plot(R, 10, 360, 170, "Distance between turns", "turn", "distance", [pen("distance", argb(70, 70, 70))]),
    plot(R, 185, 360, 230, "DFA", "ln n (box size)", "ln F(n)", [
        pen("white 0.5", argb(170, 170, 170)),
        pen("pink 1.0", argb(232, 120, 160)),
        pen("red 1.5", argb(200, 40, 40)),
        pen("F(n)", argb(20, 20, 20), mode=2),
    ], legend=True),
    plot(R, 420, 360, 170, "Shuffle null", "alpha", "count", [
        pen("shuffled", argb(150, 150, 190), mode=1),
        pen("this run", argb(232, 120, 160)),
    ], legend=True),
    plot(V + 440, 520, 280, 200, "Color at each time scale", "log2 time scale (2 = 4 turns, 7 = 128)", "local slope", [
        pen("white 0.5", argb(170, 170, 170)),
        pen("pink 1.0", argb(232, 120, 160)),
        pen("red 1.5", argb(200, 40, 40)),
        pen("this run", argb(20, 20, 20)),
    ], legend=True, x_range=(2.0, 7.0), y_range=(0.0, 2.0)),
    note(V + 440, 725, 280, 60,
         "COLOR AT EACH TIME SCALE: the DFA slope over one doubling of the time scale, short (left) to long. "
         "Pink stays near 1 all the way; a bent line slides between colors."),
    monitor(R, 595, 85, "alpha", "alpha"),
    monitor(R + 90, 595, 85, "alpha-short", "alpha-short"),
    monitor(R + 180, 595, 85, "alpha-long", "alpha-long"),
    monitor(R + 270, 595, 90, "shuffle score", "shuffle-score", 2),
    monitor(R, 660, 85, "color", "color-word", 0),
    monitor(R + 90, 660, 85, "turn", "turn-no", 0),
    note(R + 180, 660, 180, 75,
         "TRY: drift, then align, then memory. Turn noise up and watch the DFA line flatten toward 0.5."),
    note(L, 845, 310, 20, "HOW MANY SPEAKERS (2 is the study's case)"),
    slider(L, 865, "n-speakers", 2, 6, 2, 1, w=150),
    chooser(L + 160, 865, "turn-order", TURN_ORDERS, 0, w=150),
    note(L, 750 + T, 1130, 35,
         "TRY IT ON A REAL CONVERSATION: set source to transcript, give a CSV file (speaker,text per row; see the Info), "
         "then setup and go. Speakers come from the speaker column, any number, each colored automatically (n-speakers "
         "does not apply). A sample ships: Plato's Euthyphro. Your file is read only on your computer."),
    chooser(L, 790 + T, "source", SOURCES, 0, w=200),
    text_input(L + 210, 790 + T, "transcript-file", "data/sample-euthyphro.csv", w=330),
    button(L + 550, 800 + T, 120, 40, "choose a file", "let f user-file if f != false [ set transcript-file f ]"),
    chooser(L + 680, 790 + T, "distance-from", DISTANCES, 0, w=200),
    text_input(L + 890, 790 + T, "embeddings-file", "", w=250),
    monitor(L, 860 + T, 120, "turns read", "transcript-turns", 0),
    monitor(L + 125, 860 + T, 150, "skipped (no words)", "skipped-turns", 0),
    monitor(L + 280, 860 + T, 390, "speakers (A, B, ...)", "speaker-names", 0),
    note(L + 680, 860 + T, 460, 60,
         "Word overlap compares the words two turns share: much cruder than the meaning space of the paper. "
         "For meaning, give your own embeddings (one row per turn: turn,v1,v2,...) and choose my embeddings."),
]


# ---------------------------------------------------------------- experiments

def value_set(var, values):
    vals = "".join(f"<value value={quoteattr(str(v))}></value>" for v in values)
    return f'          <enumeratedValueSet variable="{var}">{vals}</enumeratedValueSet>'


def q(s):
    return '"' + s + '"'


SEEDS = '          <steppedValueSet variable="seed" first="1" step="1" last="20"></steppedValueSet>'
COMMON = [("source", q("simulated speakers")), ("fixed-seed?", "true"), ("animate?", "false"), ("turns", "512"), ("shuffles", "200"),
          ("noise", "1"), ("theme-size", "3"), ("scales", "4"), ("align", "0"), ("topic-pull", "0"), ("memory", "0"),
          ("topic-mode", q("fixed")), ("mean-dwell", "20"), ("tail", "1.5"), ("jump-size", "10"), ("rule", q("custom mix"))]
METRICS = ["alpha", "alpha-short", "alpha-long", "shuffle-score"]
PAIRED = ["paired-measure"]   # the secondary measure, added after E1 (design note, amendment A8)
OWN = ["own-score speaker-a", "own-score speaker-b"]


def experiment(name, subs, metrics, constants=(), seeds=SEEDS):
    """subs: a list of sub-experiments, each a list of (variable, values); every one also varies the seed."""
    const = dict(COMMON)
    const.update(dict(constants))
    varied = {v for sub in subs for v, _ in sub}
    cs = "\n".join(
        f'        <enumeratedValueSet variable="{k}"><value value={quoteattr(v)}></value></enumeratedValueSet>'
        for k, v in const.items() if k not in varied and k != "seed"
    )
    # a variable varied in any sub-experiment is given in every one (its common value where that
    # sub-experiment does not vary it), so no run falls back on a widget's default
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



def validation_experiment():
    metrics = ['validation-alphas "white" 512', 'validation-alphas "walk" 512', 'validation-alphas "fgn75" 512',
               "validation-white-scores 512 200", 'validation-alphas "white" 320', 'validation-alphas "walk" 320', "probe"]
    ms = "\n".join(f"        <metric>{escape(m)}</metric>" for m in metrics)
    cs = "\n".join(
        f'        <enumeratedValueSet variable="{k}"><value value="{v}"></value></enumeratedValueSet>'
        for k, v in (("animate?", "false"), ("seed", "42"), ("fixed-seed?", "true"))
    )
    return (
        '    <experiment name="validation" repetitions="1" sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">\n'
        f"      <setup>setup</setup>\n      <go>tick</go>\n      <metrics>\n{ms}\n      </metrics>\n"
        f"      <constants>\n{cs}\n      </constants>\n    </experiment>"
    )


W = [0.05, 0.1, 0.2, 0.4]
e3c = [[("memory", [m]), ("align", [a]), ("topic-pull", [c]), ("noise", [nz])]
       for m in (0.5, 0.7) for a in (0, 0.15, 0.3) for c in (0, 0.15) for nz in (0.75, 1.5)
       if m + a + c <= 1 + 1e-9]   # the model refuses a sum above 1 (memory 0.7, align 0.3, topic-pull 0.15)
S100 = [("shuffles", "100")]   # E2 to E4: 100 shuffles (design note, amendment A6, written before they ran)
experiments = [
    experiment("E1-baselines", [[("rule", [q("independent jumps")])], [("rule", [q("drift")])]], METRICS),
    # E1 again for the secondary measure only (A8): the same runs, so the same primary numbers
    experiment("E1-secondary", [[("rule", [q("independent jumps")])], [("rule", [q("drift")])]], METRICS + PAIRED,
               constants=S100),
    experiment("E2-one-time-scale", [[("align", W)], [("topic-pull", W)],
                                     *[[("align", [w]), ("topic-pull", [w])] for w in W]], METRICS + PAIRED, constants=S100),
    experiment("E3a-how-many-scales", [[("memory", [1]), ("scales", [1, 2, 3, 4, 5])]], METRICS + OWN + PAIRED, constants=S100),
    experiment("E3b-turn-noise", [[("memory", [1]), ("noise", [0, 0.75, 1.5, 3])]], METRICS + OWN + PAIRED, constants=S100),
    experiment("E3c-mixes", e3c, METRICS + OWN + PAIRED, constants=S100),
    experiment("E4-metastable-topics", [[("topic-mode", [q("hops, even timing")])],
                                        [("topic-mode", [q("hops, long tails")]), ("tail", [1.2, 1.5, 1.8])]],
               METRICS + OWN + PAIRED, constants=[("topic-pull", "0.3")] + S100),
    # the DFA validation of the design note (V1 to V4, and V6 at the paper's mean length)
    validation_experiment(),
    # determinism: the named rules, seed 42, every value of the series and the generator probe
    experiment("determinism", [[("rule", [q(r) for r in RULES[:-1]])]], METRICS + ["series"],
               constants=[("shuffles", "50")],
               seeds='          <enumeratedValueSet variable="seed"><value value="42"></value></enumeratedValueSet>'),
]

SHAPES = """    <shape name="default" rotatable="true" editableColorIndex="0">
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="150" y="5"></point><point x="40" y="250"></point><point x="150" y="205"></point><point x="260" y="250"></point>
      </polygon>
    </shape>
    <shape name="circle" rotatable="false" editableColorIndex="0">
      <circle x="0" y="0" marked="true" color="-1920102913" diameter="300" filled="true"></circle>
    </shape>
    <shape name="dot" rotatable="false" editableColorIndex="0">
      <circle x="90" y="90" marked="true" color="-1920102913" diameter="120" filled="true"></circle>
    </shape>
    <shape name="bubble" rotatable="false" editableColorIndex="0">
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="40" y="5"></point><point x="260" y="5"></point><point x="285" y="30"></point><point x="285" y="90"></point>
        <point x="260" y="115"></point><point x="175" y="115"></point><point x="150" y="150"></point><point x="132" y="115"></point>
        <point x="40" y="115"></point><point x="15" y="90"></point><point x="15" y="30"></point>
      </polygon>
    </shape>
    <shape name="flag" rotatable="false" editableColorIndex="0">
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="142" y="15"></point><point x="158" y="15"></point><point x="158" y="150"></point><point x="142" y="150"></point>
      </polygon>
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="158" y="15"></point><point x="270" y="45"></point><point x="158" y="75"></point>
      </polygon>
    </shape>
    <shape name="ring" rotatable="false" editableColorIndex="0">
      <circle x="30" y="30" marked="true" color="-1920102913" diameter="240" filled="false"></circle>
      <circle x="45" y="45" marked="true" color="-1920102913" diameter="210" filled="false"></circle>
    </shape>
    <shape name="blank" rotatable="false" editableColorIndex="0">
    </shape>
    <shape name="x" rotatable="false" editableColorIndex="0">
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="270" y="75"></point><point x="225" y="30"></point><point x="30" y="225"></point><point x="75" y="270"></point>
      </polygon>
      <polygon color="-1920102913" filled="true" marked="true">
        <point x="30" y="75"></point><point x="75" y="30"></point><point x="270" y="225"></point><point x="225" y="270"></point>
      </polygon>
    </shape>
"""
LINK = """    <shape name="default" curviness="0.0">
      <lines>
        <line x="0.0" visible="true">
          <dash value="1.0"></dash>
          <dash value="0.0"></dash>
        </line>
      </lines>
      <indicator>
        <shape name="link direction" rotatable="true" editableColorIndex="0">
          <line endX="90" startY="150" marked="true" color="-1920102913" endY="180" startX="150"></line>
        </shape>
      </indicator>
    </shape>
"""

doc = (
    '<?xml version="1.0" encoding="utf-8"?>\n<model version="NetLogo 7.0.4" snapToGrid="true">\n'
    "  <code><![CDATA[" + read("code.nls") + "]]></code>\n  <widgets>\n" + "\n".join(widgets) + "\n  </widgets>\n"
    "  <info><![CDATA[" + read("info-body.md") + "]]></info>\n  <turtleShapes>\n" + SHAPES + "  </turtleShapes>\n"
    "  <linkShapes>\n" + LINK + "  </linkShapes>\n"
    "  <experiments>\n" + "\n".join(experiments) + "\n  </experiments>\n</model>\n"
)
shutil.copyfile(src / "dfa.nls", here / "dfa.nls")
shutil.copyfile(src / "transcript.nls", here / "transcript.nls")
(here / "conversation-noise.nlogox").write_text(doc, encoding="utf-8", newline="\n")
print("wrote", here / "conversation-noise.nlogox", len(doc))
