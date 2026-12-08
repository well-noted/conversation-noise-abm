# Transcript files

The model's transcript mode reads a CSV text file with a header row, UTF-8, one row per turn, in order. The header is `speaker,text` or `turn,speaker,text`. `sample-euthyphro.csv` is an example (its sources are in `sample-euthyphro.dictionary.toml`). `sample-three-friends.csv` is an invented three-speaker talk of 210 turns, made by `tools/make_sample_three.py`.

## How rows are read (checked headless in NetLogo 7.0.4)

The model reads the file with NetLogo's `csv:from-file`, then takes the speaker cell and the text cell of each row and ignores every other cell.

- **Text with commas must be in double quotes.** `Bo,"No, I was working."` is one text. A double quote inside quoted text is written twice (`""`).

- **An unquoted comma ends the text.** `Bo,No, I was working.` is read as the text `No`: everything after the second comma is dropped, silently. The row is not rejected and nothing is reported, so the turn is simply shorter than you meant. Rows with more commas than the header are accepted this way.

- **A row with too few cells has no text.** A row such as `Ann` alone (no text cell) is skipped and counted in `skipped-turns`.

- **A turn with no words is skipped and counted.** Empty text, or text with only digits and punctuation, is skipped; skipped rows still count as rows for an embeddings file (one embedding row per transcript row).

- **Numbers and `true`/`false`.** A text cell that looks like a number or `true`/`false` is read as one and turned back into text (`3.50` becomes `3.5`).

`tools/convert_transcript.py` quotes every text for you.

## Converting your own transcript

- `python -I tools/convert_transcript.py my-transcript.vtt` converts plain `Speaker: text` lines, WebVTT or SRT subtitles with speaker labels, and CSV or TSV files with a speaker column and a text column. Run it with `--help` for the options.

- `tools/transcript-to-model-format.prompt.md` is a prompt you can give a language model to do the same.

⚠️ **Check any converted transcript against the original.** Language models make mistakes: they can change a word, drop or merge a turn, or give a turn to the wrong speaker. A converter program can also split turns where you wouldn't.
