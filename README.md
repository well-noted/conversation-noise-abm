# Conversation noise

**Two speakers take turns in a space of meanings, and the model asks which rules of interaction make the series of turn-to-turn distances white, pink, or red noise.**

Version v1.0.1 · GPL v3 or later · Thomas Tuoti

![Two speakers, A (orange) and B (teal), in the memory rule over 512 turns, seed 5. Left: the last 40 turns, with the distance being measured as a black line. Right: the DFA of the turns so far, with guide slopes for white, pink, and red.](info/conversation.gif)

<sup>*Two speakers, A (orange) and B (teal), in the memory rule over 512 turns, seed 5. Left: the last 40 turns, with the distance being measured as a black line. Right: the DFA of the turns so far, with guide slopes for white, pink, and red. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.*</sup>

## What it is

The noise in this model is not in the voices. The signal is a list of numbers, one per turn: how far each turn's meaning lands from the turn before it. Each turn is a point in a flat 2D plane of meanings, and that series of distances has a color: white, pink, or red. The model measures the color with detrended fluctuation analysis (DFA), which gives one number, `alpha`: about 0.5 for white, 1.0 for pink, and 1.5 for red.

![Two heads in profile, A in orange and B in teal, taking turns, with a bar added at each turn for how far that turn's meaning lands from the turn before.](info/two-speakers.gif)

<sup>*The sound carries the words; the signal the model measures is the row of bars. Bars: the first 12 turns of the "memory (several scales)" rule, seed 5, default settings. Drawn with matplotlib; the bars are from a run of the model in NetLogo 7.0.4.*</sup>

The question is plain: **which rules of interaction make the series white, pink, or red?**

The model is inspired by O'Nell, Sanchez, and Finn (2026), a study of real conversations that found most conversations pinker than white noise, and pinker conversations going with more enjoyment and connection. That paper has no agent-based model and proposes no mechanism. The speakers and their rules here are new; what is taken from the paper is the measure (the distance between adjacent turns, DFA, and a shuffle null). No data or code from the paper was used.

The model also runs with more than two speakers (`n-speakers`, 2 to 6), and it can measure a real conversation from a CSV file (`source` set to `transcript`).

## What it found

Each experiment had its question and its pass marks written down before it ran: 20 seeds for each setting, 512 turns. The Info tab (section "What was found") has the full account.

- "Independent jumps" did **not** come out white: `alpha` was between 0.4 and 0.6 in only 9 of 20 seeds. Neighboring distances share a turn, which adds short-range correlation by construction; on a secondary measure that uses each turn once, it is white in 19 of 20.

- With one time scale, `align` and `topic-pull`, alone or together, give **none of 12 settings pink**; the DFA line is bent.

- The memory rule builds 1/f in on purpose (themes drifting at several time scales). With one time scale it is never pink (0 of 20); of 22 mixes of memory, alignment, and topic pull, 6 are pink, and every one includes `align`.

- Topics that hop after long-tailed waits were predicted to be pinker and were **not**: with `tail` 1.5, `alpha` beat even timing by more than 0.1 in 0 of 20 seeds (a negative result).

- In all 7 pink settings, the pair's shuffle score beat both speakers' own scores in 20 of 20 seeds. Part of that is built in (a speaker's own steps whiten slow movement).

- At other lengths: the measure reads a little high on short series (0.04 for white noise at 320 values), and the verdicts hold from 256 to 1,024 turns, but at 128 turns two rules that are not pink pass the pink test in 7 and 14 of 40 seeds. See the Info ("Is the measure right?") and section 12 of the notebook.

![Each dot is one conversation of the experiments, 512 turns: its slope at short time scales against its slope at long ones.](info/where-conversations-sit.png)

<sup>*Where the experiments' conversations sit, short time scales across, long ones up. Six settings, 20 seeds each. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.*</sup>

## Run it

You need [NetLogo](https://ccl.northwestern.edu/netlogo/) 7.0.4 (free) or the [Logos app](https://github.com/well-noted/Logos). Open `conversation-noise.nlogox`, pick a `rule`, press `setup`, then `go`. The run stops after `turns` turns and measures everything. The Info tab is inside the model file.

![The three-panel world in the memory (several scales) rule at turn 300: the map of meanings, the signal, and the color bar.](info/world-memory-seed5.png)

<sup>*Rule memory (several scales), `seed` 5, the other settings at their defaults (align 0, topic-pull 0, memory 1), after 300 turns. Rendered by Logos modeling software.*</sup>

The model reads `dfa.nls` and `transcript.nls`, which sit beside it in this folder. The sample transcript is `data/sample-euthyphro.csv`.

![The 3D view, Meaning over time: balls for the turns, time rising](info/view-3d-meaning-over-time.png)

<sup>*The 3D view, Meaning over time, in the memory (several scales) rule, `seed` 5, at turn 300, showing the last 40 turns: each ball is a turn, placed by the two meaning axes with time rising; orange is A and teal is B; a thread joins consecutive turns. The newest turn is the large ball. Rendered by Logos modeling software.*</sup>

Settings to try first (from "Things to try" in the Info):

- Start with the rule "drift", then "align", and watch the DFA line bend as the speakers start to stick together.

- In "memory (several scales)", lower `scales` to 1. Does the line stay straight?

- Turn `noise` up slowly in the memory rule. At what point does pink give way to white?

- In "metastable topics", move `tail` from 1.2 to 1.9 and compare with `topic-mode` "hops, even timing".

## Analysis notebook

`analysis/conversation-noise-analysis.ipynb` recomputes the numbers in the Info from the shipped run tables. It opens in Jupyter or in the Notebooks tab of the [Logos app](https://github.com/well-noted/Logos). The data are in `analysis/data/`, each table with a dictionary (`*.dictionary.toml`).

## Data and credits

| File | What it is | Source and license |
|---|---|---|
| `data/sample-euthyphro.csv` | Sample transcript, one row per speech | Plato, *Euthyphro*, translated by Benjamin Jowett; Project Gutenberg EBook #1642; public domain in the United States |
| `data/sample-three-friends.csv` | An invented three-speaker talk of 210 turns | Written for this model; model's license |
| `analysis/data/*.csv` | Run tables of the experiments | Made by this model; model's license |

The model is inspired by O'Nell, K. C., Sanchez, K. L., and Finn, E. S. (2026). Pink noise in dyads' semantic similarity trajectories predicts conversation enjoyment. *Science Advances* 12, eaeb2684. CC BY 4.0. The full list of sources is in the References below and in the Info under "Credits and references".

## References

### Sources for the model

- O'Nell, K. C., Sanchez, K. L., and Finn, E. S. (2026). Pink noise in dyads' semantic similarity trajectories predicts conversation enjoyment. *Science Advances* 12, eaeb2684. [doi:10.1126/sciadv.aeb2684](https://doi.org/10.1126/sciadv.aeb2684)
- Johnson, J. B. (1925). The Schottky effect in low frequency circuits. *Physical Review* 26, 71-85. [doi:10.1103/PhysRev.26.71](https://doi.org/10.1103/PhysRev.26.71)
- Voss, R. F., and Clarke, J. (1975). "1/f noise" in music and speech. *Nature* 258, 317-318. [doi:10.1038/258317a0](https://doi.org/10.1038/258317a0)
- Peng, C.-K., et al. (1994). Mosaic organization of DNA nucleotides. *Physical Review E* 49, 1685. [doi:10.1103/PhysRevE.49.1685](https://doi.org/10.1103/PhysRevE.49.1685)
- Hausdorff, J. M., and Peng, C.-K. (1996). Multiscaled randomness: a possible source of 1/f noise in biology. *Physical Review E* 54, 2154. [doi:10.1103/PhysRevE.54.2154](https://doi.org/10.1103/PhysRevE.54.2154)
- Hosking, J. R. M. (1984). Modeling persistence in hydrological time series using fractional differencing. *Water Resources Research* 20, 1898. [doi:10.1029/WR020i012p01898](https://doi.org/10.1029/WR020i012p01898)
- Lowen, S. B., and Teich, M. C. (2005). *Fractal-Based Point Processes.* Wiley.

### Data

- Plato, *Euthyphro*, translated by Benjamin Jowett. Project Gutenberg EBook #1642. Public domain in the United States. [https://www.gutenberg.org/ebooks/1642](https://www.gutenberg.org/ebooks/1642)

### Software

- NetLogo 7.0.4. Wilensky, U. (1999). NetLogo. Center for Connected Learning and Computer-Based Modeling, Northwestern University. [https://ccl.northwestern.edu/netlogo/](https://ccl.northwestern.edu/netlogo/)
- Logos modeling software, for renderings: [https://github.com/well-noted/Logos](https://github.com/well-noted/Logos)

## Cite this model

```
Tuoti, T. (2026). Conversation noise (version 1.0.1) [NetLogo model]. GitHub: https://github.com/well-noted/conversation-noise-abm.
```

Please also cite the study that inspired it:

O'Nell, K. C., Sanchez, K. L., and Finn, E. S. (2026). Pink noise in dyads' semantic similarity trajectories predicts conversation enjoyment. *Science Advances* 12, eaeb2684. [doi:10.1126/sciadv.aeb2684](https://doi.org/10.1126/sciadv.aeb2684)

## License

Copyright 2026 Thomas Tuoti. The model (its code, its Info tab, its notes, its pictures, and its documentation) is free software under the GNU General Public License, version 3 or (at your option) any later version; see `LICENSE.md`. The sample transcript from Plato is in the public domain in the United States.

## Contact and issues

Questions and bug reports: [github.com/well-noted/conversation-noise-abm/issues](https://github.com/well-noted/conversation-noise-abm/issues).
