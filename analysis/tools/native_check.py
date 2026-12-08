"""The native check, ready for when a Logos build exists (builds wait for the build VM):
run experiments in NetLogo 7.0.4 and on Logos's native engine and compare every value, bit for
bit (the generator probe included).

    LOGOS_BIN=/path/to/logos python tools/native_check.py [EXPERIMENT ...]

Default experiments: determinism (the six named rules, seed 42: every value of the series, the
alphas, the shuffle scores and the probe) and validation (the DFA on series of known color,
fGn included, which uses `^`). Tables go to native-check/ beside the model (not committed).
Exits 1 if any value differs.
"""
import os
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here / "tools"))
import nlrun  # noqa: E402


def main():
    logos = os.environ.get("LOGOS_BIN", "logos")
    out = here / "native-check"
    out.mkdir(exist_ok=True)
    bad = 0
    for name in sys.argv[1:] or ["determinism", "validation"]:
        nl = out / f"{name}-netlogo.csv"
        r = nlrun.run(str(here / "conversation-noise.nlogox"), name, str(nl))
        if r.returncode:
            print(name, "NetLogo failed", r.stdout[-1000:], r.stderr[-1000:])
            return 1
        native = out / f"{name}-native"
        subprocess.run([logos, "run", name, str(here), "--engine", "native", "--out", str(native)], check=True)
        c = subprocess.run([sys.executable, str(here / "tools" / "same_numbers.py"), str(nl), str(native / "table.csv")])
        print(name, "same numbers" if c.returncode == 0 else "DIFFER")
        bad |= c.returncode
    return bad


if __name__ == "__main__":
    sys.exit(main())
