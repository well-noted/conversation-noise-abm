"""Write one .dictionary.toml beside each CSV in analysis/data/."""
import pathlib

data = pathlib.Path(__file__).resolve().parents[1] / "data"

COMMON = {
    "[run number]": "Run index within the experiment",
    "fixed-seed?": "true: the run used the seed in `seed`",
    "animate?": "false: runs without drawing",
    "turns": "Turns per conversation (512; 128 to 1024 in L2-length-rules)",
    "shuffles": "Shuffled copies used for the shuffle score",
    "noise": "Turn noise (the model's `noise` setting)",
    "theme-size": "Size of each speaker's themes (`theme-size`)",
    "scales": "Number of time scales in the memory rule (`scales`)",
    "align": "Strength of pull toward the previous turn (`align`)",
    "topic-pull": "Strength of pull toward the topic (`topic-pull`)",
    "memory": "Weight of the memory rule (`memory`)",
    "topic-mode": "How the topic moves (`topic-mode`)",
    "mean-dwell": "Mean turns between topic hops (20)",
    "tail": "Tail exponent of the long-tailed waits (`tail`)",
    "jump-size": "Size of a jump in the independent-jumps rule",
    "seed": "Random seed (1 to 20 for experiments; 1 to 40 in L2-length-rules; 42 in L1-length-validation, which makes its own series from seeds 101 to 200)",
    "rule": "Rule preset the run used",
    "source": "Where the conversation comes from ('simulated speakers': made by the model)",
    "[step]": "Steps run (the model runs its measure at setup)",
    "alpha": "DFA slope alpha over box sizes 4 to N/4 (N = number of distances)",
    "alpha-short": "DFA slope over box sizes 4 to 16 turns",
    "alpha-long": "DFA slope over box sizes 16 turns and up (to N/4)",
    "shuffle-score": "How many standard deviations the real alpha sits above the shuffled copies' alphas",
    "own-score speaker-a": "Shuffle score of speaker A's own series (each of A's turns against A's previous turn)",
    "own-score speaker-b": "Shuffle score of speaker B's own series",
    "paired-measure": "List [alpha, alpha-short, alpha-long, shuffle score] of the secondary measure (every second distance, each turn used once)",
    "probe": "Three draws from the random generator at the end, used to compare engines exactly",
    "series": "The series of distances the measure ran on, in order",
    "turn-log": "Per turn: speaker index, x and y on the meaning map, topic x and y",
    "null-alphas": "Alpha of each shuffled copy of the series",
}

FILES = {
    "E1-baselines": "Experiment E1: the two baseline rules, `independent jumps` and `drift`, seeds 1 to 20, 512 turns, 200 shuffles.",
    "E1-secondary": "Experiment E1 repeated with the secondary measure recorded as well (`paired-measure`), 100 shuffles.",
    "E2-one-time-scale": "Experiment E2: `align` and `topic-pull`, alone and together, at four strengths each (12 settings x 20 seeds).",
    "E3a-how-many-scales": "Experiment E3a: the memory rule with 1 to 5 time scales (5 settings x 20 seeds).",
    "E3b-turn-noise": "Experiment E3b: the memory rule with turn noise 0, 0.75, 1.5, 3 at theme size 3 (4 settings x 20 seeds).",
    "E3c-mixes": "Experiment E3c: 22 mixes of memory, `align`, `topic-pull` and `noise` (22 settings x 20 seeds).",
    "E4-metastable-topics": "Experiment E4: topics that hop after even or long-tailed waits (4 settings x 20 seeds).",
    "validation": "The DFA checked on series of known color made inside the model: white noise, fractional Gaussian noise (Hurst 0.75) and a random walk, seeds 101 to 120 (20 values per list).",
    "L1-length-validation": "the DFA on series of known color (white noise, fractional Gaussian noise with Hurst 0.75, a random walk) at 64, 128, 256, 320, 512 and 1024 values, 100 seeds each (101 to 200).",
    "L2-length-rules": "five rules at 128, 256, 320, 512 and 1024 turns, 40 seeds each (1 to 40): independent jumps, drift, memory with 4 scales, memory with 1 scale, align 0.2.",
    "media": "One run per rule at seed 5, 512 turns, 200 shuffles: the series, the turn log and the shuffled alphas that the Info's pictures were drawn from.",
    "sample-euthyphro": "One run of the model's transcript mode on `data/sample-euthyphro.csv` of the model folder (Plato's Euthyphro, Jowett's translation), word-overlap distance, 1000 shuffles.",
}

RUN_DATE = {"L1-length-validation": "2026-12-18", "L2-length-rules": "2026-12-18"}
L1_COLUMNS = {f'map [ s -> dfa-alpha validation-series "{k}" s {n} ] n-values 100 [ i -> 101 + i ]':
              f"Alpha of {d}, {n} values, one entry per seed 101 to 200"
              for k, d in (("white", "white noise"), ("fgn75", "fractional Gaussian noise with Hurst exponent 0.75"), ("walk", "a random walk"))
              for n in (64, 128, 256, 320, 512, 1024)}

EXTRA = {
    "L1-length-validation": L1_COLUMNS,
    "validation": {
        'validation-alphas "white" 512': "Alpha of white noise, 512 values, one entry per seed 101 to 120",
        'validation-alphas "walk" 512': "Alpha of a random walk, 512 values",
        'validation-alphas "fgn75" 512': "Alpha of fractional Gaussian noise with Hurst exponent 0.75, 512 values",
        "validation-white-scores 512 200": "Shuffle score of white noise, 512 values, 200 shuffles",
        'validation-alphas "white" 320': "Alpha of white noise, 320 values (the paper's average conversation length)",
        'validation-alphas "walk" 320': "Alpha of a random walk, 320 values",
    },
    "sample-euthyphro": {
        "transcript-file": "File the run read (path inside the model folder)",
        "embeddings-file": "Empty: word-overlap distance used",
        "distance-from": "How two turns are compared",
        "transcript-turns": "Turns read from the file",
        "skipped-turns": "Turns skipped (no words)",
        "speaker-names": "Speakers in order of first speech",
        "length series": "Number of distances in the series",
        "length own-series 0": "Length of speaker A's own series",
        "dfa-summary own-series 0": "[alpha, alpha-short, alpha-long] of speaker A's own series",
        "length own-series 1": "Length of speaker B's own series",
        "dfa-summary own-series 1": "[alpha, alpha-short, alpha-long] of speaker B's own series",
    },
}


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


import sys
ONLY = sys.argv[1:]
for name, what in FILES.items():
    if ONLY and name not in ONLY:
        continue
    import csv
    with open(data / f"{name}.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "[run number]")
    lines = [f"# Data dictionary for {name}.csv",
             f'description = "{esc(what)}"',
             f'source = "Headless BehaviorSpace runs of conversation-noise.nlogox in NetLogo 7.0.4 (run {RUN_DATE.get(name, "2026-11-15")})."',
             'license = "GPL-3.0-or-later, same as the model (Copyright 2026 Thomas Tuoti)."',
             'error = "Simulated, so there is no measurement error: the numbers are what the model computed. The spread over seeds is the variation the experiment reports."',
             "", "[sensitivity]", 'class = "public"', "indigenous = false", "",
             "[file]", f'name = "{name}.csv"', f'what = "{esc(what)}"',
             (f'made_by = "Copied unchanged from the headless run of the experiment {name} (analysis/tools/nlrun.py)"' if name in RUN_DATE else f'made_by = "Copied unchanged from research/conversation-noise/runs/{name}.csv"'),
             ]
    if name == "sample-euthyphro":
        lines.append('credit = "The transcript the run read is Plato, Euthyphro, translated by Benjamin Jowett (Project Gutenberg EBook #1642), public domain in the United States; see the model folder\'s data/sample-euthyphro.dictionary.toml. This table holds only the run\'s numbers."')
    else:
        lines.append('credit = "No outside data: every conversation is simulated by the model."')
    lines.append('format = "NetLogo BehaviorSpace table, version 2.0: six header lines, then a quoted CSV table whose header row starts with [run number]. List-valued cells are written [a b c]."')
    lines += ["", "[columns]"]
    for c in rows[h]:
        d = EXTRA.get(name, {}).get(c) or COMMON.get(c)
        if d is None:
            raise SystemExit(f"no description for {name}: {c}")
        lines.append(f'"{esc(c)}" = "{esc(d)}"')
    (data / f"{name}.dictionary.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", name)
