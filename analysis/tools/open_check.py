"""The open check: opens conversation-noise.nlogox in NetLogo 7.0.4's real application, off screen,
through the shared AppOpen harness (examples/irrigation-game/tools/app_open.py, used in place, not
copied), and runs a short session in it.

    python tools/open_check.py [commands and ?reporters ...]
"""
import pathlib
import sys

here = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here.parent / "irrigation-game" / "tools"))
import app_open  # noqa: E402

DEFAULT = ["setup", "repeat 200 [ go ]", "?turn-no", "?length series", "?alpha", "?color-word",
           'set rule "memory (several scales)"', "setup", "repeat 512 [ go ]", "go", "?alpha", "?shuffle-score",
           'set known-color "random walk"', "try-known-color", "?alpha",
           # transcript mode, on the shipped sample, through the input box (never the file dialog)
           'set source "transcript"', 'set transcript-file "data/sample-euthyphro.csv"', "setup", "repeat 240 [ go ]",
           "?transcript-problem", "?transcript-turns", "?turn-no", "?alpha", "?shuffle-score", "?speaker-names",
           'set source "simulated speakers"', "setup", "go", "?turn-no"]

# --memory-repro: the default list's memory-rule part, with the inputs read back from the model's
# globals right before each run of `go` (what `setup` seeds from: `seed`, `fixed-seed?`, and the
# seed it used, `seed-used`), then the result and the generator probe
READBACK = "?(list rule source seed fixed-seed? seed-used align topic-pull memory scales theme-size noise topic-mode turns)"
MEMORY_REPRO = ["setup", READBACK, "repeat 200 [ go ]", "?alpha",
                'set rule "memory (several scales)"', "setup", READBACK, "repeat 512 [ go ]", READBACK, "go",
                "?alpha", "?shuffle-score", "?length series", "?probe"]

if __name__ == "__main__":
    app_open.MODEL = str(here / "conversation-noise.nlogox")
    if sys.argv[1:] == ["--memory-repro"]:
        sys.argv = sys.argv[:1] + MEMORY_REPRO
    sys.argv = [sys.argv[0]] + (sys.argv[1:] or DEFAULT)
    sys.exit(app_open.main())
