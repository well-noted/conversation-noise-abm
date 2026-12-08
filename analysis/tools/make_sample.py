"""Make data/sample-euthyphro.csv from Project Gutenberg's plain text of Plato's Euthyphro
(ebook #1642, Benjamin Jowett's translation).

    python tools/make_sample.py PATH/TO/1642.txt

The file was downloaded once, from PGLAF's mirror (see data/sample-euthyphro.dictionary.toml),
and is not kept in the repository. The script checks the header names ebook #1642, Euthyphro and
Jowett; keeps only the dialogue (from "PERSONS OF THE DIALOGUE" to the end of the text, before
Gutenberg's footer and license); and writes one row per speech: turn, speaker, text. A paragraph
with no speaker tag continues the speech before it (two such paragraphs: a quoted verse and the
line after it). Line breaks inside a speech become spaces. Standard library only.
"""
import csv
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parents[1]
OUT = here / "data" / "sample-euthyphro.csv"
SPEAKERS = {"EUTHYPHRO": "Euthyphro", "SOCRATES": "Socrates"}


def turns(text):
    head = text[:text.index("*** START OF")]
    for needle in ("EBook #1642", "Euthyphro", "Benjamin Jowett"):
        if needle not in head:
            raise SystemExit(f"not ebook #1642 (Euthyphro, Jowett): the header lacks {needle!r}")
    body = text[text.index("PERSONS OF THE DIALOGUE"):text.index("End of the Project Gutenberg EBook")]
    out = []
    for para in (p.strip() for p in body.split("\n\n")):
        if not para or para.startswith(("PERSONS OF THE DIALOGUE", "SCENE:")):
            continue
        m = re.match(r"^(EUTHYPHRO|SOCRATES):\s*(.*)$", para, re.S)
        words = " ".join((m.group(2) if m else para).split())
        if m:
            out.append([SPEAKERS[m.group(1)], words])
        else:
            out[-1][1] += " " + words
    return out


def main():
    text = pathlib.Path(sys.argv[1]).read_text(encoding="ascii").replace("\r\n", "\n")
    rows = turns(text)
    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["turn", "speaker", "text"])
        for i, (who, said) in enumerate(rows, 1):
            w.writerow([i, who, said])
    print("wrote", OUT.name, len(rows), "turns")


if __name__ == "__main__":
    main()
