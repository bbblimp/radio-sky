# What if the signal changes during transmission?

A change in modulation rate and a change in carrier frequency call for
different tests. **We recovered a changing modulation rate most often
by keeping the carrier centre fixed.** When the carrier also moved,
constraining its displacement worked better than choosing two
independent peaks.

## F34 · Change the rate, the carrier or both

The [design](validation-protocol.md) at `791170f` and `a36692f` uses
the [F23 wide bank](persistence.md) on eight successive blocks. We try
three ways to combine the scores.

- **Fixed** sums evidence for one centre over all eight blocks.
- **Bounded** chooses the best pair of centres for the first and second
  halves with a maximum separation of four bins.
- **Free** chooses each half's best centre independently.

These searches use no target coordinates. A success requires the initial
and final centres to be correct, an alert above threshold and no matching
track in the same unmodified control. It does not require recovering the
modulation law. One block lasts about 26 ms. Each group is about 0.21 s.

The table uses an equal **112 control alerts per 7,168 groups** for each
method. We set these descriptive thresholds using the evaluation controls
themselves. Each row has 7,168 paired injections. The same backgrounds
are used across rows.

| Signal | Fixed | Bounded | Free |
| --- | ---: | ---: | ---: |
| Ordinary tone | 2,613 | 1,097 | 426 |
| Steady FM | 1,340 | 656 | 193 |
| FM rate changes from 3 to 3.5 cycles per block | 1,426 | 673 | 209 |
| FM rate ramps from 2.5 to 4 | 914 | 323 | 64 |
| Four-bin carrier step halfway, steady FM | 0 | 624 | 183 |
| Four-bin step and rate change halfway | 0 | 679 | 200 |
| Four-bin step after block 2 | 0 | 170 | 37 |
| Four-bin step after block 6 | 0 | 169 | 33 |
| Seven-bin step halfway | 0 | 0 | 214 |

The fixed model cannot represent a change of centre. A seven-bin jump
also exceeds the bounded model by design. The more informative comparison
is between two methods that **can** represent the track. For simultaneous
four-bin and rate changes, bounded gained 479 and lost zero against free.
When the change occurred early or late, recovery fell sharply.

A correct starting frequency alone would have counted 855 bounded matches
on the ordinary four-bin step, compared with 624 full tracks. The two
tests exclude their respective control coincidences separately. For a
plain tone the ordinary FFT at a fixed centre recovered 7,155, far above
the wide bank's 2,613. A wider hypothesis bank introduces competitors.

We also froze cuts on five separate FG recordings, allowing 40 triggers
per 2,560 calibration groups. On evaluation controls, fixed, bounded and
free then produced 85, 114 and 86 alerts. For the simultaneous step and
rate change the counts were 0, 680 and 186. On the separate 512-group
reference file they were 0, 47 and 18. All six method/bank combinations
are in the [per-stream scores](../results/changes.csv).

## F35 · How much evidence justifies a jump?

When the true FM centre stayed fixed, the F34 bounded search reported
1,295 steps among 2,108 alerts at equal load. A noise peak or sideband
can take over one half. A pair of strong peaks alone is weak evidence
that a transmitter changed frequency.

After inspecting F34 we fixed a [follow-up](validation-protocol.md)
at `30ade50` using fresh centres, phases, rates, jumps of one to four
bins and changes after blocks 2 through 6. The steady and changing
modulation rates are continuous draws between 2.4 and 4.1. The four
methods below use the wide bank. Two subtract a penalty only if the
centre moves. We chose the natural log of the number of possible nonzero
moves per starting bin as a heuristic. The midpoint search subtracts
ln(8). The variable-time search tries five split points and subtracts
ln(40). Each can keep the stationary solution.

| Outcome at equal control load | Fixed | Midpoint | Penalised midpoint | Penalised variable time |
| --- | ---: | ---: | ---: | ---: |
| Reported steps on steady FM | 0 | 1,303 | 733 | 779 |
| Correct tracks on steady FM | 933 | 332 | 616 | 628 |
| Correct tracks on rate switch alone | 952 | 329 | 621 | 665 |
| Correct tracks on a real midpoint jump | 0 | 349 | 265 | 232 |
| Correct tracks on a random-time jump | 0 | 210 | 159 | 178 |
| Both endpoints and exact block of random-time jump | 0 | 68 | 51 | 90 |

All rows again cover 7,168 groups. The midpoint penalty removed 570
spurious step reports in aggregate while losing 84 true midpoint track
matches. Searching more change times placed 90 random jumps correctly
in time and frequency, compared with 68 for the unpenalised midpoint
model. Its total endpoint count fell from 210 to 178, with 68 gains and
100 losses. A change in the objective changes which method looks best.

At frozen cuts the four methods had 85, 114, 116 and 91 control alerts
respectively. For random-time jumps, the corresponding endpoint counts
were 0, 210, 161 and 167. Full timing and endpoint counts were 0, 68,
51 and 82. [Full F35 scores](../results/change-penalty.csv) include
the reference stream, all thresholds and both directions of the changes.

## Scope and reproduction

We integrate frequency to maintain phase continuity through a switch.
Signals use index 2 for FM, energy 64 before sign quantisation and one
carrier in each block. The tests share [FG and PG recordings](persistence.md)
and the F23 split. They do not measure independent sky visits or identify
message content. A false step here is any reported displacement on a
fixed-centre injection, including reports that got both bins wrong.
Neither experiment establishes the cause of a real transient.

With the [pinned inputs](fg.md#reproduce), run the following commands.
Omit `--jobs` to reuse the per-group arrays. The last command works
offline with NumPy and the committed results.

```sh
mkdir -p out
python3 -m experiments.changing_signals --jobs 4 > out/changes.csv
cmp out/changes.csv results/changes.csv
python3 -m experiments.change_penalty --jobs 4 > out/change-penalty.csv
cmp out/change-penalty.csv results/change-penalty.csv
python3 -m unittest tests.findings.test_f34_changes tests.findings.test_f35_penalty
```
