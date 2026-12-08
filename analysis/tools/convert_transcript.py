"""Convert a transcript into the format the conversation-noise model reads.

The model reads a CSV with a header row and the columns turn,speaker,text (or speaker,text),
one row per turn, in order. This script converts three common kinds of transcript:

  lines    plain text, one turn per line, "Speaker: text". A line with no "Speaker:" label
           continues the turn before it.
  subtitles  WebVTT (.vtt) or SRT (.srt) with a speaker label in each cue: "<v Name>text" in
           WebVTT, or "Name: text" in either. A cue with no label continues the speaker of the
           cue before it, and neighboring cues by the same speaker join into one turn.
  csv      a CSV or TSV file with a speaker column and a text column (found by header name,
           or named with --speaker-col and --text-col).

Standard library only. Run it with isolated mode:

    python -I tools/convert_transcript.py my-talk.vtt -o my-talk.model.csv

It stops with a plain message when it cannot read the file. It never changes the input.
"""
import argparse
import csv
import io
import pathlib
import re
import sys

WARNING = (
    "⚠️  Check the result against the original transcript. A transcript converted "
    "by a language model (or by any program) can contain mistakes: wrong speakers, lost or "
    "merged turns, changed words."
)

MIN_TURNS = 17  # the model needs at least this many turns with words

SPEAKER_HEADERS = ("speaker", "name", "who", "participant", "talker", "person")
TEXT_HEADERS = ("text", "utterance", "content", "transcript", "message", "words", "speech", "line")


class ConvertError(Exception):
    """A problem the person can fix; the message says what to do."""


def read_text(path, encoding):
    try:
        raw = pathlib.Path(path).read_bytes()
    except OSError as e:
        raise ConvertError(f"Can't read {path}: {e.strerror or e}.")
    if not raw.strip():
        raise ConvertError(f"{path} is empty.")
    try:
        return raw.decode(encoding).lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n")
    except (UnicodeDecodeError, LookupError):
        raise ConvertError(
            f"{path} is not readable as {encoding}. Re-save it as UTF-8, or give its encoding "
            "with --encoding (for example --encoding cp1252)."
        )


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


# ---- plain lines -------------------------------------------------------------------------

LINE = re.compile(r"^\s*(?:\[?\(?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?\)?\]?\s*)?([^\s:][^:\n]{0,39}?)\s*:\s+(\S.*)$")


def parse_lines(text):
    turns = []
    for n, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        m = LINE.match(line)
        if m and not re.match(r"^(https?|ftp)$", m.group(1).strip(), re.I):
            turns.append([m.group(1).strip(), m.group(2)])
        elif turns:
            turns[-1][1] += " " + line  # a line with no label continues the turn before it
        else:
            raise ConvertError(
                f"Line {n} has no speaker label, and there is no earlier turn to continue. "
                'Each turn should start "Speaker: text".'
            )
    if not turns:
        raise ConvertError('No "Speaker: text" lines found.')
    return turns


# ---- WebVTT and SRT ----------------------------------------------------------------------

TIME = re.compile(r"\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3}\s*-->\s*\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3}")
VOICE = re.compile(r"^<v(?:\.[^\s>]*)?\s+([^>]+)>", re.I)
LABEL = re.compile(r"^\s*-?\s*([^\s:<>][^:<>\n]{0,39}?)\s*:\s+(\S.*)$", re.S)


def parse_subtitles(text):
    blocks = re.split(r"\n\s*\n", text.strip())
    cues = []
    for b in blocks:
        lines = b.split("\n")
        i = next((k for k, l in enumerate(lines) if TIME.search(l)), None)
        if i is None:
            continue  # the WEBVTT header, NOTE and STYLE blocks, or a stray block
        cues.append("\n".join(lines[i + 1:]).strip())
    if not cues:
        raise ConvertError("No subtitle cues (lines like 00:00:01.000 --> 00:00:03.000) found.")
    turns = []
    for k, cue in enumerate(cues, 1):
        speaker = None
        body = cue
        m = VOICE.match(body)
        if m:
            speaker = clean(m.group(1))
            body = body[m.end():]
        body = re.sub(r"</?[a-zA-Z][^>]*>|<\d{1,2}:\d{2}[^>]*>", "", body)  # <i>, </v>, <c.x>, <00:01.000>
        body = re.sub(r"\{[^}]*\}", "", body)
        if speaker is None:
            m = LABEL.match(clean(body))
            if m:
                speaker, body = m.group(1).strip(), m.group(2)
        body = clean(body)
        if not body:
            continue
        if speaker is None:
            if not turns:
                raise ConvertError(
                    f"Cue {k} has no speaker label, and neither has an earlier one. This reader "
                    'needs the speaker named in the cue: "<v Name>text" or "Name: text".'
                )
            turns[-1][1] += " " + body
        elif turns and turns[-1][0] == speaker:
            turns[-1][1] += " " + body
        else:
            turns.append([speaker, body])
    if not turns:
        raise ConvertError("The subtitle cues have no text.")
    return turns


# ---- CSV and TSV -------------------------------------------------------------------------

def parse_table(text, delimiter, speaker_col, text_col):
    if delimiter is None:
        first = text.split("\n", 1)[0]
        delimiter = max(",;\t", key=first.count)
        if first.count(delimiter) == 0:
            raise ConvertError("The first line has no comma, semicolon or tab, so it is not a table with a header row.")
    rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    header = [h.strip() for h in rows[0]]
    low = [h.lower() for h in header]

    def find(wanted, names, what):
        if wanted is not None:
            if wanted.lower() in low:
                return low.index(wanted.lower())
            raise ConvertError(f'There is no column "{wanted}". The columns are: {", ".join(header)}.')
        for n in names:
            if n in low:
                return low.index(n)
        raise ConvertError(
            f"Can't tell which column is the {what}. The columns are: {', '.join(header)}. "
            f"Name it with --{what}-col, or rename it in the file (for example to {names[0]})."
        )

    s = find(speaker_col, SPEAKER_HEADERS, "speaker")
    t = find(text_col, TEXT_HEADERS, "text")
    turns = []
    for n, r in enumerate(rows[1:], 2):
        if not any(c.strip() for c in r):
            continue
        if len(r) <= max(s, t):
            raise ConvertError(f"Row {n} has {len(r)} cells; the speaker and text columns need {max(s, t) + 1}.")
        turns.append([r[s].strip(), r[t]])
    if not turns:
        raise ConvertError("The table has a header row and nothing after it.")
    return turns


# ---- putting it together -----------------------------------------------------------------

def detect(path, text):
    ext = pathlib.Path(path).suffix.lower()
    if ext in (".vtt", ".srt") or text.lstrip().startswith("WEBVTT") or TIME.search(text):
        return "subtitles"
    if ext in (".csv", ".tsv"):
        return "csv"
    return "lines"


def convert(text, fmt, delimiter=None, speaker_col=None, text_col=None):
    """Return the model's CSV text and the list of [speaker, text] turns."""
    if fmt == "lines":
        turns = parse_lines(text)
    elif fmt == "subtitles":
        turns = parse_subtitles(text)
    else:
        turns = parse_table(text, delimiter, speaker_col, text_col)
    out = []
    for spk, body in turns:
        spk, body = clean(spk), clean(body)
        if not spk:
            raise ConvertError("A turn has an empty speaker. Every turn needs a speaker name.")
        if body:
            out.append((spk, body))
    if not out:
        raise ConvertError("No turns with text were found.")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n", quoting=csv.QUOTE_ALL)
    w.writerow(["turn", "speaker", "text"])
    for i, (spk, body) in enumerate(out, 1):
        w.writerow([i, spk, body])
    return buf.getvalue(), out


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Convert a transcript into the conversation-noise model's CSV.")
    ap.add_argument("input", help="the transcript: .txt lines, .vtt, .srt, .csv or .tsv")
    ap.add_argument("-o", "--output", help="where to write (default: the input's name with .model.csv)")
    ap.add_argument("--format", choices=("auto", "lines", "subtitles", "csv"), default="auto")
    ap.add_argument("--encoding", default="utf-8", help="the input's text encoding (default utf-8)")
    ap.add_argument("--delimiter", help="for a table: , ; or a tab (default: found from the header)")
    ap.add_argument("--speaker-col", help="for a table: the speaker column's header")
    ap.add_argument("--text-col", help="for a table: the text column's header")
    ap.add_argument("--force", action="store_true", help="overwrite the output if it exists")
    a = ap.parse_args(argv)
    try:
        src = pathlib.Path(a.input)
        text = read_text(src, a.encoding)
        fmt = detect(src, text) if a.format == "auto" else a.format
        delim = "\t" if a.delimiter in ("\\t", "tab") else a.delimiter
        result, turns = convert(text, fmt, delim, a.speaker_col, a.text_col)
        dest = pathlib.Path(a.output) if a.output else src.with_suffix(".model.csv")
        if dest.resolve() == src.resolve():
            raise ConvertError("The output would overwrite the input. Give a different name with -o.")
        if dest.exists() and not a.force:
            raise ConvertError(f"{dest} already exists. Use --force to overwrite it, or give another name with -o.")
        dest.write_text(result, encoding="utf-8", newline="")
    except ConvertError as e:
        print(f"Can't convert: {e}", file=sys.stderr)
        return 1
    speakers = []
    for s, _ in turns:
        if s not in speakers:
            speakers.append(s)
    print(f"Read {fmt}; wrote {len(turns)} turns by {len(speakers)} speakers to {dest}.")
    print("Speakers: " + ", ".join(speakers[:8]) + (", ..." if len(speakers) > 8 else ""))
    if len(speakers) > 2:
        print("Note: the model's two speakers are the first two names; every turn still counts toward the pair's series.")
    if len(turns) < MIN_TURNS:
        print(f"Note: the model needs at least {MIN_TURNS} turns with words; this has {len(turns)}.")
    print(WARNING)
    return 0


if __name__ == "__main__":
    sys.exit(main())
