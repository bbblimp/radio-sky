# F14 · How close is too close?

We moved the weak tone nearer to a strong neighbour on **15 more Arecibo
benchmark streams**. At an initial separation of 18.25 Hz, grouped and
spread selection both retained a match in every case. At 8.25 Hz the
result depended on the width of the Fourier bins and where we placed
the frequency groups. A neighbouring signal could even pass the original
matching rule on its own.

## Samples and controls

Richard Haselgrove posted the [FG test archive](http://lunatics.kwsn.info/index.php?action=downloads;sa=view;down=466)
on 8 January 2016 for v8 benchmarking. We retrieved it on 29 December 2026.
The [manifest](../results/fg-sources.csv) lists the original workunit names,
header times, frequencies, angle ranges and digests of the consumed sample
bytes. The headers describe 14 dates from November 2006 to March 2010.
All streams have distinct, non-overlapping header times and distinct
sample hashes, also different from the earlier PG files and reference.
These are adapted benchmark inputs without independent tape provenance.

The [protocol](fg-protocol.md) was committed as `2a22a36` before running
either client. We used all 15 streams and six cases each. The 90 stock
runs produced 2,509,536 detections in total. Every paired spread run matched
the [offline C++ replay](../client/replay-retention.cpp) in exact output
record content and order. Inputs were regenerated and checked byte for
byte. The stock comparison uses the first 30 reports of a completed run.
We used eight peaks per spectrum, a short drift range of ±0.08 Hz/s and
the same simulated per-type counts as [F11](lab.md) throughout.

## What survived?

A match here requires a hit with the injection present and **no** hit
in the corresponding target-absent control under the same rule. Each row
uses 15 pairs. The two selections on the right change the origin of the
frequency groups while keeping the input and full detections fixed.

| Target | First 30 | Grouped | Spread | Spread +8.5 Hz | Spread +50 Hz |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18.25 Hz gap | 0 | 15 | 15 | 15 | 15 |
| 18.25 Hz gap plus periodic carrier | 0 | 15 | 15 | 15 | 15 |
| 8.25 Hz gap | 0 | 9 | 9 | 2 | 9 |
| 8.25 Hz gap, disjoint windows only | 0 | 6 | 6 | 0 | 6 |
| Periodic carrier alone with crowd | 13 | 13 | 13 | 13 | 13 |
| Periodic carrier with crowd and target | 13 | 13 | 13 | 13 | 13 |

**The apparent 15/15 in the full close search was ambiguous.** All 15
controls also matched. FG00091 alone had 157 matching reports with no
weak target. During a workunit the 8.25 Hz gap shrinks to about 2.02 Hz.
With a 2,048-point FFT each bin spans 4.77 Hz. The strong neighbour can
fall inside the weak target's tolerance. Spread selection retained ten
positive matches and two control matches, with one in common. That gives
nine positive-only pairs. A coincident control makes attribution uncertain
even if the injected signal was detectable.

**Exploratory check after seeing those controls.** Require the predicted
signals to be more than two bin widths apart at the report time, so their
one-bin matching intervals are disjoint. This uses the known interferer
for scoring only. All 15 full searches still matched, with zero control
matches. Just six survived spread selection. Shifting the origin by
8.5 Hz put the nominal close pair in one 10 Hz cell and lost all six.
Moving it by 50 Hz changes only the wider grouping and cost no cases.
The spread rule showed no recovery advantage over grouped on these inputs.

**Periodic trade-off.** Across the mixed cases, spreading retained 205
pulse reports versus 300 in the first 30. Matching reports fell from 270
to 182, yet the same 13 recordings retained at least one matching pulse.
FG53024 and FG76516 missed the period even in the full search.
The [pulse window replay](pulse-window.md) investigates those two losses.

**Background load.** The 15 unmodified streams cover 1,610.61 seconds
in total. They yielded three triplets, one in FG53024 and two in FG76516.
All methods retained all three. That is 6.71 reports per recorded hour on
this small selected set. None was an eligible tone match. The recordings
have no truth labels for real sources, so a survey false-alarm rate remains
unknown. On crowd-only controls, mean track coverage over 750–4,700 Hz
rose from 0.493% for the first 30 to 0.676% for spread.

[All counts](../results/fg-reports.csv) · [Paired controls](../results/fg-comparisons.csv)
· [Impact table](../results/impact.csv). In the counts, `close_pre` and
`near_pre` precede the simulated count limits. The full row has no limit.
Coverage is a fraction of the tested frequency interval. A positive-only
pair does not establish the source of a particular report.

## Reproduce

Start with the [pinned source and clients](lab.md#reproduce). The FG
archive needs 7-Zip. The site served this file over HTTP. The loader
checks the following SHA-256 before reading only named data files via
standard output. The digest pins the retrieved copy, without authenticating
the original publisher. Keep downloaded observations out of Git.

```sh
mkdir -p data/lunatics out
curl -fL --max-filesize 7000000 -o data/lunatics/V8_WU_FGset.7z 'http://lunatics.kwsn.info/index.php?action=downloads;sa=downfile&id=466'
echo 'f591114c96c2caafa2d15cfc47a6d4ba090478807dc38204651360a64e91dc64  data/lunatics/V8_WU_FGset.7z' | sha256sum -c -
python3 -m experiments.fg_scores --manifest > out/fg-sources.csv
```

For [F16](modulation.md) the source checkout and archive above suffice.
For F14, build the lab and stock clients, then allow about 1.3 GB of
additional space for fresh runs. The last command reads the committed
tables. To check a new replay, compare its CSV to the committed scores.

```sh
g++ -std=c++11 -O2 -Wall -Wextra -Iclient client/replay-retention.cpp -o out/replay-retention
python3 -m experiments.fg_trials --jobs 5
python3 -m experiments.fg_scores --jobs 3 > out/fg-reports.csv
cmp out/fg-reports.csv results/fg-reports.csv
python3 -m experiments.fg_summary client
```
