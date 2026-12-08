"""Run the model's experiments headless in NetLogo 7.0.4, one after another (never two at once),
into research/conversation-noise/runs/<experiment>.csv.

    python tools/run_experiments.py [EXPERIMENT ...]

With no names it runs E1 to E4. A table already there is kept (delete it to run again).
"""
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nlrun  # noqa: E402

here = pathlib.Path(__file__).resolve().parents[1]
model = here / "conversation-noise.nlogox"
out = here.parents[1] / "research" / "conversation-noise" / "runs"
# E4 first: the result that does not build 1/f in by hand
ALL = ["E1-baselines", "E4-metastable-topics", "E1-secondary", "E3a-how-many-scales", "E3b-turn-noise", "E2-one-time-scale", "E3c-mixes"]


def main():
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or ALL:
        table = out / f"{name}.csv"
        if table.exists():
            print("kept", table.name, flush=True)
            continue
        t = time.time()
        running = out / f"{name}.running.csv"   # renamed only when the whole experiment ran
        r = nlrun.run(str(model), name, str(running), timeout=8 * 3600)
        print(name, "exit", r.returncode, f"{time.time() - t:.0f} s", flush=True)
        if r.returncode == 0:
            running.replace(table)
        else:
            print(r.stdout[-2000:], r.stderr[-2000:])
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
