## What is pink noise?

**Pink noise, also called 1/f noise, is a signal whose power falls off as one over frequency.**

![Three series, white, pink, and brown noise, each beside its power spectrum on log-log axes (slopes 0, -1, and -2) and its power summed over each octave. The animation steps through the octaves from slow to fast and draws in black the part of each series that lives in that octave: it grows for white, stays the same size for pink, and shrinks for brown. Drawn with Python (numpy and matplotlib); the three series are made for the picture with a fixed seed and are not model runs.](file:info/pink-noise-explained.gif)

*White, pink, and brown noise, made from one fixed seed (20261117) for this picture. Pink is the one whose power per octave stays level.*

Take any wiggling series of numbers and split it into slow and fast wiggles. How much power sits at each frequency `f` is its **power spectrum**, `S(f)`. For pink noise:

![latex: S(f) = \frac{C}{f^{\beta}}, \quad \beta \approx 1](file:info/eq-pink-spectrum.png)

```
S(f) = C / f      (more generally, C / f^beta, with beta close to 1)
```

Halve the frequency and the power doubles. Every octave (every doubling of frequency) carries the same power, so there is structure at every time scale at once: quick wiggles riding on slower swells riding on slower drifts, with no one scale in charge.

It sits between two other colors:

<table>
<tr><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Color</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Spectrum</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">DFA alpha</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">What the series looks like</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Heard as a sound</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">In this model's conversations</th></tr>
<tr><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;"><b>White</b></td><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;">power as 1, the same at every frequency (beta 0, slope 0)</td><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;">0.5</td><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;">jitter with no memory: each value has nothing to do with the last</td><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;">a hiss, like radio static</td><td style="background-color:#f2f2f2; color:#1a1a1a; padding:4px 8px;">how far a turn moves says nothing about how far the next one will</td></tr>
<tr><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;"><b>Pink</b></td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">power as 1/f (beta 1, slope -1)</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">1.0</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">quick wiggles on slow swells on slower drifts; every octave carries the same power</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">softer, like steady rain</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">close turns and big shifts come in runs, at every time scale at once</td></tr>
<tr><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;"><b>Brown</b> (also red or Brownian)</td><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;">power as 1/f squared (beta 2, slope -2)</td><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;">1.5</td><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;">a random walk: it wanders and does not come back</td><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;">a deep rumble, like distant surf</td><td style="background-color:#e3c9ad; color:#2e1a08; padding:4px 8px;">the gap between the speakers drifts and does not return</td></tr>
</table>

The slope is the slope of the spectrum when both axes are logarithmic, as in the picture above. The names borrow from light: white light has every color in equal measure, and pink and red lean toward the slow end. The model and the Info call the third color red, as the DFA literature often does; brown and red are the same color of noise.

**Where the idea comes from.** J. B. Johnson (1925) first reported a noise in vacuum tubes that grew stronger toward low frequencies, which he called the "flicker effect": the first 1/f noise. Voss and Clarke (1975) found 1/f spectra in the loudness of music and speech, a signal of sound. Hausdorff and Peng (1996) showed that adding up several processes, each running at its own time scale, gives 1/f noise, which is one reason it turns up so often in living systems. The full references are at the end.

## What is it?

**Two speakers, one conversation, and the color of its noise.**

![Two heads in profile, A in orange on the left and B in teal on the right, taking turns; sound waves travel from the speaker to the listener. Under them a bar is added at each turn: how far that turn's meaning lands from the turn before. The bars are the first 12 values of the memory (several scales) rule, seed 5. Drawn with matplotlib; the bars are from a run of the model in NetLogo 7.0.4.](file:info/two-speakers.gif)

*The sound carries the words; the signal the model measures is the row of bars. Bars: the first 12 turns of the "memory (several scales)" rule, seed 5, default settings.*

**Meaning, not sound.** The noise in this model is not in the voices. Nothing here is loud or quiet, high or low. The signal is a list of numbers, one per turn: how far each turn's meaning lands from the turn before it. Its color is the color of that list. "Pink noise" is only the name of the pattern, borrowed from acoustics.

Two speakers take turns. Each turn is a point in a space of meanings, and the model records how far each turn lands from the turn before it. That series of distances has a color: white, pink, or red, as above. The model asks a plain question: **which rules of interaction make the series white, pink, or red?**

It measures the color with detrended fluctuation analysis (DFA), which gives one number, `alpha`: about 0.5 for white, 1.0 for pink, and 1.5 for red. For this kind of series `alpha` = (`beta` + 1) / 2.

The model is **inspired by** O'Nell, Sanchez, and Finn (2026), a study of real conversations. They turned every turn of more than a thousand recorded conversations into a point in a high-dimensional space of meanings, took the distance between adjacent turns, and measured the color of that series with DFA. Most conversations came out pinker than white noise, and pinker conversations went with more enjoyment and connection. They also compared each conversation with shuffled copies of itself (a "pink noise robustness" score).

That paper has **no agent-based model** and proposes no mechanism. The speakers and their rules here are new. What is taken from the paper is the measure: the distance between adjacent turns, DFA, and the shuffle null. No data or code from the paper was used.

## How it works

**The space.** Each speaker has a position in a flat, endless 2D plane of meanings. Two dimensions are the fewest in which "move toward my partner" and "move back to the topic" are different moves, and they can be drawn. There are no walls, so a drifting conversation is never bounced back.

**Turns.** A and B alternate. On its turn the speaker moves to a new point, its utterance; the other stays where its last turn put it. The measured distance is from this turn to the last one, so it is **the distance between the two speakers** right after one of them speaks.

**The rule.** The speaker at `p` moves to

![latex: p' = p + \mathrm{align}\\,(q - p) + \mathrm{topic\text{-}pull}\\,(T - p) + \mathrm{memory}\\,(G - p) + \mathrm{noise}\\; e](file:info/eq-pink-rule.png)

```
p' = p + align (q - p) + topic-pull (T - p) + memory (G - p) + noise e
```

- `q` is the partner's last utterance, so `align` pulls toward the partner.

- `T` is the topic, so `topic-pull` pulls back to the subject.

- `G` is the speaker's own interests: the topic plus a few private **themes**, each drifting at its own pace (2, 8, 32, 128, and 512 turns; `scales` says how many). `memory` pulls toward them.

- `e` is random noise, sized by `noise`.

**The topic** can stay put or **hop**. A hop is a sudden jump of the topic `T` to a new place in the plane; from then on both speakers are pulled toward the new place instead of the old one.

- With "hops, even timing" a hop is equally likely on any turn.

- With "hops, long tails" most topics last a short while but a few last a very long time (a Pareto distribution with exponent `tail`), at the same average (`mean-dwell`).

**Named rules** (the values of `rule`) fill in the weights for you:

- "independent jumps": every turn is a fresh point near the topic.

- "drift": each speaker wanders at random and ignores the other.

- "align": each speaker moves partway toward the other.

- "topic pull": each speaker drifts but is pulled back to the topic.

- "memory (several scales)": each speaker follows its own themes.

- "metastable topics": a pull to a topic that hops after long-tailed waits.

- "custom mix": you set everything.

## More than two speakers

The study, and every experiment reported below, has two speakers. The model can also run a group of 3 to 6: set `n-speakers` (2 by default).

- **Speakers** are lettered A, B, C, and so on. Each one has its own private themes and its own interest ring, as A and B do.

- **The measure** is unchanged: the distance from each turn to the turn just before it, whoever said it. With two speakers that turn is always the partner's.

- **`align`** pulls the speaker toward the turn just before, whoever said it.

- **Who speaks next** is set by `turn-order`. A "fixed round" goes A, B, C, ..., A, B, C, with no random numbers. A "random next speaker" picks anyone but the one who just spoke, each equally likely. That draws one random number per turn, only with three or more speakers.

- **With two speakers**, both orders are plain alternation, and every number is what the two-speaker model gives. The run draws the same random numbers in the same order.

- `paired-measure` (every second distance) is meant for two speakers only. `own-score` works for any speaker, for example:

```
own-score item 2 speaker-list
```

### Where this departs from the study

- **The study had two people per conversation.** Its finding, that pinker conversations went with more enjoyment, comes from conversations between two people. Nothing in it says the same holds for groups.

- **The measure is the study's.** The distance between adjacent turns, DFA, and the shuffle null are the same, for any number of speakers.

- **The turn order and the target of `align` are assumptions of this model.** Neither comes from the study.

- **A fixed round adds a short cycle.** With N speakers in a fixed order, the same pair of speakers meets every N turns. That repeats with a period of N turns, which DFA picks up at the smallest box sizes (4 to 16 turns). It shows up in `alpha-short`, so part of the color can be the round itself and not the conversation. A random next speaker has no fixed cycle, but it adds randomness of its own. How either order changes the color has not been measured yet, so compare the two orders before reading the color of a group.

## What is measured

**DFA, in five steps.** Add up the series (minus its mean) into a running total. Cut that total into boxes of `n` turns. In each box, fit a straight line and measure how far the total strays from it. Average that over all boxes to get `F(n)`. Do it for box sizes from 4 turns up to a quarter of the run, and plot ln F(n) against ln n: the slope is `alpha`.

- `alpha` uses every box size; `alpha-short` uses 4 to 16 turns; `alpha-long` uses 16 turns and up. If the two differ a lot, the line is bent, and a single `alpha` near 1 can be an accident of averaging a bend.

- **The shuffle score.** The same distances in a random order keep their spread but lose their timing. The model shuffles the series `shuffles` times, measures each copy, and reports how many standard deviations the real `alpha` sits above the shuffled ones.

- **The color at each time scale.** The slope can also be read over one doubling of the box size at a time. That gives one color per time scale, and shows where a conversation is pink and where it is not.

![The local DFA slope at each time scale, from 4 to 128 turns, for four rules, seed 5, 512 turns, default settings: drift stays near 1.5 (red); memory (several scales) stays near 1 from about 10 to 40 turns; align falls from 1.4 at 6 turns to about 0.6 at 40; independent jumps falls from about 0.9 toward 0.5. Dashed lines mark white, pink, and red; the pink band is 0.8 to 1.2. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/color-by-time-scale.png)

*Seed 5, 512 turns, default settings: the same reading as the plot "Color at each time scale". The last few points, at 64 turns and more, rest on few boxes and wobble.*

- **The pink test** used in the experiments asks for all three: `alpha` between 0.8 and 1.2, `alpha-short` and `alpha-long` within 0.2 of each other, and a shuffle score above 1.96.

## How to use it

Start at the top left: pick a `rule`, press `setup`, then `go`. The run stops after `turns` turns and measures everything.

Under `rule`, two monitors say in a line each what the chosen rule does (`rule-note`) and what to expect from it (`rule-expect`). They change as soon as you pick another rule.

- **The view** has three panels. Read them left to right: where the turns land, the number each turn adds, and the color of those numbers.

![The three-panel world in the memory (several scales) rule at turn 300: the map of meanings at top left, the signal below it, and the color bar at the right.](file:info/world-memory-seed5.png)

*Rule memory (several scales), `seed` 5, the other settings at their defaults (align 0, topic-pull 0, memory 1), after 300 turns. Rendered by Logos modeling software.*

**The 3D view** (a 3D tab that NetLogo does not have) shows the conversation as it goes, as "Meaning over time": each turn is a ball placed by its two meaning axes, with time rising, colored by its speaker, and a thread joins consecutive turns. Hover a ball to read who spoke, the text (in transcript mode), and the distance the model measured for that turn. It only reads the run, and changes no number.

![The 3D view, Meaning over time, in the memory (several scales) rule, seed 5, at turn 300, showing the last 40 turns: each ball is a turn, placed by the two meaning axes with time rising; orange is A and teal is B; a thread joins consecutive turns. The newest turn is the large ball.](file:info/view-3d-meaning-over-time.png)

*The 3D view, Meaning over time, in the memory (several scales) rule, `seed` 5, at turn 300, showing the last 40 turns: each ball is a turn, placed by the two meaning axes with time rising; orange is A and teal is B; a thread joins consecutive turns. The newest turn is the large ball. Rendered by Logos modeling software.*

<table>
<tr><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Panel</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">What you see</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">What it is</th></tr>
<tr><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;"><b>1. Map of meanings</b> (top left)</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">speech bubbles, orange for A and teal for B (then violet, yellow, blue, and rose for C to F), fading with age</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">the last 20 turns, each placed by what it says: close bubbles say similar things. This is not sound, and the map's two directions have no names; only distances count.</td></tr>
<tr><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;"></td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">a gray flag</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">the topic, <code>T</code>; it jumps when the topic hops</td></tr>
<tr><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;"></td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">a ring in each speaker's color, joined to its speaker by a faint line</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">the speaker's own interests, <code>G</code>: the topic plus its private themes. It shows only when <code>memory</code> is above 0, and it is what makes the memory rule pink.</td></tr>
<tr><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;"></td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">a white ruler with a label "gap"</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">from the newest turn to the turn before it (the partner's, with two speakers): the one number the model measures for this turn</td></tr>
<tr><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;"></td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">a scale bar, bottom left</td><td style="background-color:#e4e8ef; color:#1a1f2b; padding:4px 8px;">the map's scale. It stays fixed and only doubles when the pair no longer fits; the map re-centers in one jump when a speaker nears the edge.</td></tr>
<tr><td style="background-color:#ececec; color:#1a1a1a; padding:4px 8px;"><b>2. The signal</b> (bottom left)</td><td style="background-color:#ececec; color:#1a1a1a; padding:4px 8px;">one bar per turn, newest on the right</td><td style="background-color:#ececec; color:#1a1a1a; padding:4px 8px;">the series itself: each bar is a ruler's length, colored by who spoke. The newest bar equals the ruler on the map.</td></tr>
<tr><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;"><b>3. Its color</b> (right)</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">a bar from white (0.5) through pink (1.0) to brown (1.5), with three arrows</td><td style="background-color:#f7d0de; color:#3d0f22; padding:4px 8px;">this run's <code>alpha</code>, <code>alpha-short</code>, and <code>alpha-long</code>. Two arrows far apart mean a bent DFA line. The arrows appear once the run has 128 turns, and they update every 32 turns.</td></tr>
</table>

- **Each bubble keeps the numbers of its turn.** In NetLogo, right-click a bubble and choose inspect. The numbers are:
  - `turn` and `said-by`;
  - its place, `mx` and `my`;
  - `gap`, the measured distance;
  - `to-topic` and `to-interest`, the distances to the topic and to the speaker's interests;
  - `step`, how far the speaker moved from its own previous turn;
  - how long each term of the rule was: `pull-partner`, `pull-topic`, `pull-interest`, and `noise-step`.
- **Distance between turns** is the series itself.

- **DFA** shows ln F(n) against ln n, with faint guide lines of slope 0.5, 1 and 1.5. Every 32 turns it updates.

- **Color at each time scale** reads the DFA line one doubling at a time: the slope from 4 to 8 turns, from 5 to 10, and so on up to a quarter of the run, plotted against the time scale (log2: 2 is 4 turns, 7 is 128). The guide lines are white (0.5), pink (1.0), and red (1.5). A pink conversation stays near 1 all the way across; a bent one slides from one color to another. It updates with the DFA plot.

- **Shuffle null** shows the shuffled copies' `alpha` and, in pink, this run's.

- `n-speakers` and `turn-order` set the size of the group and who speaks next (see "More than two speakers"). Leave them at 2 and "fixed round" for the study's case.

- `seed` and `fixed-seed?` make a run repeatable: the same seed gives the same conversation, number for number.

- `source` switches between the simulated speakers and a real conversation from a file (see "Try it on a real conversation").

- `try-known-color` (the button "try it") runs the DFA on a series whose color is known, chosen in `known-color`: white noise, a random walk, or fractional Gaussian noise with `alpha` 0.75. `validate-dfa` (the button "validate DFA") runs the checks below and prints the counts.

- **Control colors.** The sliders, switches, choosers, and input boxes are colored by what they do:

<table>
<tr><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Color</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">Controls</th><th style="background-color:#3b3b3b; color:#ffffff; padding:4px 8px;">What they set</th></tr>
<tr><td style="background-color:#dce6f7; color:#12264d; padding:4px 8px;"><b>Blue</b>: the conversation rule: who pulls on the speaker</td><td style="background-color:#dce6f7; color:#12264d; padding:4px 8px;"><code>rule</code>, <code>align</code>, <code>topic-pull</code>, <code>memory</code></td><td style="background-color:#dce6f7; color:#12264d; padding:4px 8px;">the named <code>rule</code> and the three weights it fills in</td></tr>
<tr><td style="background-color:#e6dcf5; color:#2d1a4d; padding:4px 8px;"><b>Violet</b>: memory and noise</td><td style="background-color:#e6dcf5; color:#2d1a4d; padding:4px 8px;"><code>scales</code>, <code>theme-size</code>, <code>noise</code></td><td style="background-color:#e6dcf5; color:#2d1a4d; padding:4px 8px;">the speakers' private themes and the random step</td></tr>
<tr><td style="background-color:#e2f3c6; color:#2a3d0a; padding:4px 8px;"><b>Lime</b>: the topic</td><td style="background-color:#e2f3c6; color:#2a3d0a; padding:4px 8px;"><code>topic-mode</code>, <code>mean-dwell</code>, <code>tail</code>, <code>jump-size</code></td><td style="background-color:#e2f3c6; color:#2a3d0a; padding:4px 8px;">whether and how the conversation changes subject</td></tr>
<tr><td style="background-color:#cdf0f5; color:#0b3a42; padding:4px 8px;"><b>Cyan</b>: who speaks</td><td style="background-color:#cdf0f5; color:#0b3a42; padding:4px 8px;"><code>n-speakers</code>, <code>turn-order</code></td><td style="background-color:#cdf0f5; color:#0b3a42; padding:4px 8px;">how many speakers there are and who speaks next</td></tr>
<tr><td style="background-color:#fbe0c4; color:#4d2a05; padding:4px 8px;"><b>Orange</b>: a real conversation from a file</td><td style="background-color:#fbe0c4; color:#4d2a05; padding:4px 8px;"><code>source</code>, <code>transcript-file</code>, <code>distance-from</code>, <code>embeddings-file</code></td><td style="background-color:#fbe0c4; color:#4d2a05; padding:4px 8px;">the transcript file and how turns are compared</td></tr>
<tr><td style="background-color:#e4e4e4; color:#222222; padding:4px 8px;"><b>Gray</b>: how the run is measured and shown</td><td style="background-color:#e4e4e4; color:#222222; padding:4px 8px;"><code>turns</code>, <code>shuffles</code>, <code>seed</code>, <code>fixed-seed?</code>, <code>known-color</code>, <code>animate?</code></td><td style="background-color:#e4e4e4; color:#222222; padding:4px 8px;">run length, shuffle count, seed, the known-color check, animation</td></tr>
</table>

## Things to notice

![Two speakers, A (orange) and B (teal), in the memory rule over 512 turns, seed 5. Left: the last 40 turns, with the distance being measured as a black line. Right: the DFA of the turns so far, with guide slopes for white, pink, and red. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/conversation.gif)

*The memory rule, seed 5. The dots near the pink guide line mean pink noise.*

![DFA of three rules, seed 5, 512 turns: independent jumps (gray, alpha 0.65), memory with several scales (pink, alpha 0.96) and drift (red, alpha 1.51). Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/three-colors.png)

*Three rules, three slopes. Steeper means redder.*

- **White, pink, red.** "independent jumps" gives the flattest line, "drift" the steepest, and "memory (several scales)" sits between them, near 1.

- **One time scale bends the line.** With the "align" rule the speakers stick together, so at short scales the distance drifts (steep), and at long scales it keeps returning (flat). A single number can land near 1 just by averaging the bend.

![DFA of the align rule, seed 5: a steep fit at short box sizes (alpha-short) and a flatter fit at long ones (alpha-long). Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/one-time-scale.png)

*The "align" rule (`align` 0.2), seed 5: two slopes, not one.*

- **Order matters.** Shuffle the same distances and the color drains out. The pink bar is the real conversation; the gray ones are its shuffles.

![Histogram of alpha for 200 shuffled copies of the memory rule's series, seed 5, with the real alpha marked far to the right. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/shuffle-null.png)

*The memory rule against 200 shuffles of itself.*

## What was found

Every experiment had its question and its pass marks written down before it ran: 20 seeds for each setting, 512 turns. A setting counts as **pink** when at least 16 of 20 seeds pass the pink test, **not pink** when 4 or fewer do, and **mixed** in between. The full counts are in the research notes that come with the model.

![Each dot is one conversation of the experiments, 512 turns: its slope at short time scales (4 to 16 turns) against its slope at long ones (16 to 128 turns). Stars mark white, pink, and red. Dots near the diagonal have a straight DFA line; the pink square holds conversations pink at both ends. Six settings, 20 seeds each: independent jumps, drift, align 0.2, memory with 4 scales, a mix of memory 0.7, align 0.3, and noise 0.75, and hopping topics with tail 1.5. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/where-conversations-sit.png)

*Where the experiments' conversations sit, short time scales across, long ones up. The legend gives how many of each setting's 20 seeds pass the pink test, which also asks for the shuffle score.*

### A white baseline that is not quite white

"drift" came out red, as expected: `alpha` between 1.3 and 1.7 in **20 of 20** seeds (median 1.50).

"independent jumps" did **not** come out white. Its `alpha` was between 0.4 and 0.6 in only **9 of 20** seeds (median 0.61), and its shuffle score stayed under 1.96 in only 9 of 20. That test failed, and it stays failed.

The reason is in the measure, not the speakers. Each turn is the end of one distance and the start of the next, so neighboring distances share a point. That adds **short-range correlation by construction**: `alpha-short` is 0.73, while `alpha-long` is 0.54, close to white. The paper's measure (the distance between adjacent turns) has the same overlap, so a "white" baseline measured that way would carry the same bias.

A **secondary measure**, added after this result and written down before it ran, keeps every second distance (B's reply to A, then the next reply), so each turn is used once. On it, "independent jumps" is white in **19 of 20** seeds (median 0.51) and "drift" red in 19 of 20. The secondary measure's shuffle score for "independent jumps" passed 16 of 20, short of the 18 asked.

### One time scale is not enough

`align` and `topic-pull`, alone or together, at four strengths each: **none of the 12 settings is pink**, as predicted. Many land near `alpha` 1, but the line is bent. For `align` 0.1, `alpha-short` is 1.25 and `alpha-long` 0.83.

### Several time scales: pink, but only with a partner

The memory rule **builds 1/f in on purpose**: each speaker's themes drift at time scales spread evenly from 2 to 128 turns, and such a sum is a known recipe for pink noise. So pink from it is not a discovery. The question is what survives once the speakers' own 1/f is turned into a distance between two people.

![Left: alpha for 1 to 5 time scales. Right: alpha as turn noise grows. Pink dots pass the pink test. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/scales-and-noise.png)

*Memory alone, 20 seeds per column. Pink dots pass the pink test.*

- With **one** time scale it is never pink (0 of 20).

- With **3, 4, or 5** scales `alpha` sits in the pink band in every seed, but the line is still bent by the short-range overlap: **mixed** (9, 7 and 11 of 20). On the secondary measure, 4 scales are pink (17 of 20).

- **Turn noise** helps here, oddly: with `noise` as large as `theme-size` the memory rule passes 16 of 20, because the noise whitens exactly the short scales the overlap had steepened.

- **Mixes:** of 22 mixes of memory, alignment, and topic pull, **6 are pink**, and every one of them includes `align` (0.3, or 0.15 with some topic pull and noise). Memory without a partner is never pink. Pulling toward the partner straightens the line.

### Topics that hop: not pinker (a negative result)

This is the one route where pink is **not** put in by hand. The topic hops after waits that are either even (equally likely any turn) or long-tailed (mostly short, a few very long), with the same average of 20 turns. Long-tailed waits are a known source of 1/f in other systems, so the prediction was that they would make the conversation pinker.

**They did not.** With `tail` 1.5, `alpha` beat even timing by more than 0.1 in **0 of 20** seeds (the median difference was -0.02). No setting passed the pink test: even timing 3 of 20, `tail` 1.2 7 of 20, `tail` 1.5 5 of 20, `tail` 1.8 2 of 20.

![Left: alpha-short (red) and alpha-long (gray) for each seed, for even waits and for long-tailed waits with tails 1.2, 1.5 and 1.8. Right: the DFA of one run with tail 1.5, steep at short box sizes and flatter at long ones. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/metastable-topics.png)

*Hopping topics, 20 seeds per setting: the same bend whatever the waits.*

What the runs do show is a **bent curve**: about **1.0 at short scales and 0.7 at long ones**, in every setting. The order of turns clearly matters (shuffle scores near 7), but the structure is not scale-free.

One possible reason, **not tested**: the distance between the speakers only feels a topic change for the few turns they take to settle around the new topic, so the long-tailed timing of the changes is mostly lost.

### The pair, not the speakers

In all 7 pink settings, the pair's shuffle score beat **both** speakers' own scores in **20 of 20** seeds (medians: the pair 8.6 to 11.0, each speaker under 1). The paper found something like this in real conversations. Here part of it is built in: a speaker's own steps are differences of its own position, which whitens slow movement.

## Is the measure right?

Before any experiment, the DFA was checked on series whose color is known, made inside the model with seeds 101 to 120, with pass marks written down first.

![alpha for 20 seeds each of white noise, fractional Gaussian noise with H = 0.75, and a random walk, each inside its shaded pass band. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/validation.png)

*The DFA on series of known color, seeds 101 to 120, 512 values.*

- **White noise:** `alpha` between 0.40 and 0.60 in **20 of 20** seeds (19 needed); mean 0.52.

- **Fractional Gaussian noise** with Hurst exponent 0.75 (a middle color): between 0.65 and 0.85 in **20 of 20** (19 needed); mean 0.76.

- **Random walk:** between 1.35 and 1.65 in **20 of 20** (19 needed); mean 1.49.

- **Shuffle score of white noise:** between -1.96 and 1.96 in **20 of 20** (18 needed).

- At **320 values**, the paper's average conversation length: white 19 of 20 and random walk 19 of 20 (18 needed).

**At other lengths.** The experiments above run 512 turns, and real conversations are often shorter (the study's mean is 320), so two more experiments ask how far the measure and the verdicts can be trusted at other lengths. The notebook (section 12) has the full tables.

![Left: alpha of white noise, fractional Gaussian noise, and a random walk at 64 to 1024 values, with the mean and the range holding 95% of 100 series. Right: how many of 40 seeds pass the pink test for five rules at 128 to 1024 turns. Drawn with matplotlib from runs of the model in NetLogo 7.0.4.](file:info/length-sweep.png)

*Left: series of known color, 100 seeds each. Right: five rules, 40 seeds each.*

- **The measure reads a little off, and wider on short series.** For white noise, `alpha` reads high by 0.09 at 64 values, 0.04 at 320, and 0.03 at 512; for a random walk it reads low by 0.04, 0.02, and 0.02. At 320 values 95% of white-noise series land between 0.44 and 0.61; at 64 values, between 0.37 and 0.80.

- **The baselines hold at every length.** "Independent jumps" stays near 0.6 (not white) and "drift" near 1.5 from 128 to 1,024 turns, so the result for independent jumps is not an artifact of 512 turns.

- **The memory rule with 4 scales is pink in about half the seeds from 256 turns up:** 19, 20, and 18 of 40 at 256, 320, and 512 turns, and 15 of 40 at 1,024. Its median `alpha` falls from 1.09 at 128 turns to 0.97 at 1,024.

- **Short runs can mislead.** At 128 turns the memory rule with one scale and `align` 0.2 pass the pink test in 7 and 14 of 40 seeds; at 512 turns they pass in 0 and 1. A short series lifts `alpha` toward the pink band while the gap between `alpha-short` and `alpha-long` stays near 0.4, and the straight-line part of the pink test is what rejects them at longer lengths. Do not read a verdict from conversations of 128 turns or fewer.

- An independent program in plain Python, written from the same description, gives the same `F(n)` as the model for fixed test series.

## Try it on a real conversation

The same measure works on any conversation you have as text. **Your transcript is read only on your computer**: the model opens the file and nothing is sent anywhere.

- Set `source` to `transcript`.

- Put the file's path in `transcript-file`, or press the button "choose a file". A sample is already there: `data/sample-euthyphro.csv`.

- Press `setup`, then `go`. The turns play into the plots one by one, and the measure runs at the end, as for the simulated speakers.

- **Speakers are found for you.** Every name in the `speaker` column is a speaker, in the order they first speak, however many there are. Each gets its own color, the same colors as the simulated speakers (orange, teal, violet, yellow, blue, rose, then round again), with its name always shown. `n-speakers` does not apply here: the transcript decides.

- **In the view**, each turn is a bubble on a **meaning map made from the text**, colored by its speaker, newest named, older ones fading. The places are a flattened picture of the word counts: the model takes the 60 words found in the most turns (a cap that keeps the work small), gives each turn its counts of those words over its length, and lays the turns out along the two directions in which they differ most (principal axes, found the same way every time). Close bubbles share words. The **topic** flag is the center of the last 10 turns, and each speaker's dashed **ring** is the center of that speaker's last 5 turns; both come from the text, not from a rule. The ruler joins the newest turn to the turn before, and its number is the **measured** gap (word overlap, or your embeddings), never the distance on the map: flattening thousands of word counts onto two directions keeps only part of the picture, and the note under the map says how much. The map is drawing only; it changes no number. The signal strip colors each bar by who spoke, and the color bar works as for the simulated speakers.

- **A second sample**, `data/sample-three-friends.csv`, is an invented talk of 210 turns among three friends who wander between a garden, a bike trip, a supper, and a street fair, and come back to each. On the map you can watch the topic move from one cluster of bubbles to the next.

**The transcript file** is a CSV (comma-separated) text file with a header row. Each row is one turn, in order:

```
speaker,text
Ann,"Did you see the game last night?"
Bo,"No, I was working. Was it good?"
```

- An optional first column `turn` is allowed (header `turn,speaker,text`).

- **Put the text in double quotes when it has commas in it.** A double quote inside quoted text is written twice (`""`). This row is one turn:

```
Bo,"No, I was working."
```

Without the quotes, this row is read as just "No": the text stops at the second comma and the rest is dropped without a message.

```
Bo,No, I was working.
```

- A row with only a speaker and no text cell is skipped and counted.

- A turn with no words in it (empty, or only punctuation) is **skipped and counted** (`skipped-turns`).

- A cell that looks like a number or `true` or `false` is read as one and turned back into text, so `3.50` would become `3.5`.

**How two turns are compared** (the setting `distance-from`):

- **"word overlap".** Each turn becomes a count of its words. A word is a run of letters A to Z and apostrophes; capitals count as lower case; everything else (digits, punctuation, accented letters) separates words. There is no list of words to ignore, so "the" and "and" count like any other. The distance is 1 minus the cosine similarity of the two counts: 0 when two turns use the same words in the same proportions, 1 when they share none. **This is much cruder than the paper's space of meanings**: "car" and "automobile" share nothing here, and "bank" is one word whatever it means.

- **"my embeddings".** For meaning, make an embedding of each turn yourself (with any sentence-embedding tool) and give it in `embeddings-file`: a CSV with a header row and one row per transcript turn, in the same order, skipped turns included. Columns: `turn,v1,v2,...`. The distance is the **cosine distance**, 1 minus the cosine similarity, as the paper used. If the number of rows doesn't match the transcript, the model stops and says so.

**What you get:** the same `alpha`, `alpha-short`, `alpha-long`, shuffle score, and plots, for the series of distances from each turn to the turn before it, whoever spoke. Each of the first two speakers' own series (each of their turns against their own previous turn) is measured too, by the reporter `own-score`; type these in the Command Center:

```
own-score speaker-a
own-score speaker-b
```

**Converting your own transcript.** Transcripts come in many shapes, so two helpers come with the model (the files are in its `tools/` folder):

- `convert_transcript.py` is a small Python program (standard library only) that converts plain "Speaker: text" lines, WebVTT or SRT subtitles with speaker labels, and CSV or TSV files with a speaker column and a text column. It quotes every text for you and says plainly what it cannot read. Run it as:

```
python -I tools/convert_transcript.py my-talk.vtt
```

- `transcript-to-model-format.prompt.md` is a prompt you can give a language model, with the format spelled out and an example.

⚠️ **Always check a converted transcript against the original.** Language models make mistakes: they can change a word, drop or merge a turn, invent text or give a turn to the wrong speaker. A converter program can also split turns where you would not. Read the converted file beside the original before you trust any number from it.

**The sample: Plato's Euthyphro.** Socrates and Euthyphro, in Benjamin Jowett's translation, 232 speeches (116 each), none skipped. It is a written dialogue, not a recorded one, so read it as an illustration. With word overlap, seed 1 and 1,000 shuffles:

- `alpha` **0.68**; `alpha-short` 0.86, `alpha-long` 0.51; shuffle score **2.46**.

- Euthyphro's own series (115 distances): `alpha` 0.49, shuffle score -0.68. Socrates's: `alpha` 0.64, shuffle score 1.10.

- The steep short end is partly the **overlap** described under "What was found": every turn sits in two neighboring distances. Beyond that, the order of the dialogue's turns carries a little structure that shuffling removes, and the pair's series carries more than either speaker's.

## Things to try

- Start with "drift", then "align". Watch the DFA line bend as the speakers start to stick together.

- In "memory (several scales)", lower `scales` to 1. Does the line stay straight?

- Turn `noise` up slowly in the memory rule. At what point does pink give way to white?

- In "metastable topics", move `tail` from 1.2 to 1.9, and compare with `topic-mode` "hops, even timing".

- Mix: a little `align` with `memory` (rule "custom mix"). Does talking to each other make the conversation pinker or whiter?

- Set `turns` to 320, the average length of the paper's conversations, and see how much `alpha` varies from seed to seed.

## Extending the model

<sup>*This model has several ways of being extended: a speaker of your own, more dimensions, a turn-taking rule, and the measure on its own. The code is in `src/code.nls` and the measure in `dfa.nls`.*</sup>

- **A different speaker.** Where a speaker goes next is decided in one reporter, `next-turn-position`. Replace it (for example with one that asks a language model for the next turn and places it in the space) and every measure, plot and experiment still works.

- **More dimensions.** Everything measured is a distance, so the space could have 8 or 64 dimensions; only the view needs two.

- **Turn-taking of its own.** `turn-order` offers a fixed round or a random next speaker. A model of who speaks next would be a different model, with its own experiments: people choosing themselves, or being addressed by name.

- **The measure by itself.** The DFA and the shuffle null live in their own file, `dfa.nls`, and take any list of numbers. Include it in another model to read the color of any series.

## NetLogo features

- `__includes` brings in `dfa.nls`, which uses no global of this model, and `transcript.nls`, the transcript mode.

- The bundled `csv` extension reads the transcript (`csv:from-file`), and `user-file` asks for a file.

- `with-local-randomness` keeps the drawing and the shuffle null from touching the model's random numbers, so they change no result. The null also uses `random-seed` inside it, so its shuffles depend only on the run's seed.

- Every sum in the DFA is an explicit loop in a fixed order, never `sum` or `mean`, so the floating-point result is the same wherever the model runs.

## How to cite

Tuoti, T. (2026). *Conversation noise* (version 1.0.1) [NetLogo model]. GitHub: https://github.com/well-noted/conversation-noise-abm.

Please also cite the study that inspired it:

O'Nell, K. C., Sanchez, K. L., and Finn, E. S. (2026). Pink noise in dyads' semantic similarity trajectories predicts conversation enjoyment. *Science Advances* 12, eaeb2684. doi:10.1126/sciadv.aeb2684

## Credits and references

**Sources for the model**

- O'Nell, K. C., Sanchez, K. L., and Finn, E. S. (2026). Pink noise in dyads' semantic similarity trajectories predicts conversation enjoyment. *Science Advances* 12, eaeb2684. doi:10.1126/sciadv.aeb2684 (CC BY 4.0). The inspiration and the measure.

- Johnson, J. B. (1925). The Schottky effect in low frequency circuits. *Physical Review* 26, 71-85. doi:10.1103/PhysRev.26.71 The first report of 1/f ("flicker") noise.

- Voss, R. F., and Clarke, J. (1975). "1/f noise" in music and speech. *Nature* 258, 317-318. doi:10.1038/258317a0

- Peng, C.-K., et al. (1994). Mosaic organization of DNA nucleotides. *Physical Review E* 49, 1685. doi:10.1103/PhysRevE.49.1685 The origin of DFA.

- Hausdorff, J. M., and Peng, C.-K. (1996). Multiscaled randomness: a possible source of 1/f noise in biology. *Physical Review E* 54, 2154. doi:10.1103/PhysRevE.54.2154 Several time scales summed give 1/f.

- Hosking, J. R. M. (1984). Modeling persistence in hydrological time series using fractional differencing. *Water Resources Research* 20, 1898. doi:10.1029/WR020i012p01898 The method for the known-color test series.

- Lowen, S. B., and Teich, M. C. (2005). *Fractal-Based Point Processes*. Wiley. Long-tailed waiting times and 1/f.

**Data**

- Plato, *Euthyphro*, translated by Benjamin Jowett. Project Gutenberg EBook #1642, https://www.gutenberg.org/ebooks/1642. Public domain in the United States. The sample transcript, `data/sample-euthyphro.csv`; its source, processing and license are in `data/sample-euthyphro.dictionary.toml`.

**Software**

- Wilensky, U. (1999). NetLogo. Center for Connected Learning and Computer-Based Modeling, Northwestern University. https://ccl.northwestern.edu/netlogo/ (version 7.0.4).

- Logos modeling software, for the pictures marked as rendered by it: https://github.com/well-noted/Logos

## Copyright and license

Copyright 2026 Thomas Tuoti.

This model is free software under the GNU General Public License, version 3 or (at your option) any later version. The sample transcript from Plato is in the public domain in the United States; `data/sample-three-friends.csv` was written for this model (by `tools/make_sample_three.py`) and is under the model's license.
