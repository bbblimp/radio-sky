# When the bright signal changes frequency

On four Arecibo recordings we added 448 bursts, varied the bright
foreground and asked the search to report each burst's time, frequency
and drift. Our two-report baseline located **64**. Choosing when to
follow a moving peak raised that to **93**. Allowing a third report
when the first two peaks were strong brought the total to **122**.
All 64 original matches survived. The 224 controls generated four
more reports for review.

![Burst recoveries by foreground and duration](../results/foreground-switch.svg)

These are controlled tests of our experimental search. The historical
SETI@home client is unchanged. The recordings provide the signs of
the original samples. We simulate amplitudes conditional on those
signs, add carriers and quantise again. We know which signals we
added. The original analogue waveforms and the frequency of these
conditions across the archive are unknown.

## F74 · The transfer check

We specified the [transfer test](switch-protocol.md) at `d737820`
after the experiments below. We used [PG0009, PG0395, PG0444 and
PG1327](fields.md), separate from the FG and TW recordings used to
develop these rules. PG has appeared in earlier work. Each supplied
eight new placements, seven foregrounds, two burst lengths and one
shared control per placement and foreground. A control has the same
background and bright signal or signals with the target absent.

The target sits 6–18 bins from the main line at burst centre and
differs in drift by 0.02–0.065 Hz/s, with either sign. The estimator
still tries only two- and four-segment windows. The bursts here
last **one or three** segments. The same secondary or third peak must
match the true frequency within half a bin at the actual burst centre,
the drift within 0.01 Hz/s and the centre time within one segment
(6.71 s). Only scoring uses the true parameters. No control matched
the target at the midpoint or true centre under any policy. Such
a coincidence would disqualify the placement for all policies.

| Mask | Slots | Joint matches / 448 | Gained / lost vs original two | Extra searches on injections | Second / third reports on 224 controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 2 | 64 | 0 / 0 | 0 | 65 / 0 |
| Original | 3 | 93 | 29 / 0 | 91 | 65 / 0 |
| Anchored | 2 | 52 | 30 / 42 | 0 | 160 / 0 |
| Anchored | 3 | 109 | 64 / 19 | 158 | 160 / 2 |
| Five-bin choice | 2 | 93 | 29 / 0 | 0 | 69 / 0 |
| Five-bin choice | 3 | **122** | **58 / 0** | **90** | **69 / 0** |

The two changes each added 29 matches in different places. The
mask choice recovered 28 gap bursts and one by a steady line. The
third search recovered 22 alongside parallel lines and seven at
crossings. It ran 45 more times on controls. The four extra control
reports were all second peaks on changing slopes. A second bright
component can be a genuine signal, so these counts measure work
for review. The runs did not equalise that workload. Mask choice
uses two saved replays and an offline power measurement here. Search
counts do not predict end-to-end runtime.

| Background | Original two / 112 | Combined / 112 |
| --- | ---: | ---: |
| PG0009 | 15 | 30 |
| PG0395 | 12 | 24 |
| PG0444 | 21 | 39 |
| PG1327 | 16 | 29 |

### Where short bursts still disappear

| Duration | Trials | Any later report | Frequency alone at true centre | Plus drift | Plus estimated time | Original joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6.71 s | 224 | 135 | 66 | 14 | 14 | 4 |
| 20.13 s | 224 | 166 | 108 | 108 | 108 | 60 |

The first four outcome columns describe the combined search. In a
follow-up breakdown, 89 short trials had no later report, 69 had
reports away from the injected frequency, and 52 came within half
a bin but missed the drift tolerance. A frequency coincidence alone
does not establish target identity. Of the 122 matches with the
right frequency and drift, all met the timing tolerance. Evaluating
frequency and drift at the workunit midpoint yielded just 78.
These differences motivate a test of how much drift a short burst
can constrain. The result also depends on a timing tolerance as
long as the shortest burst itself.

[Scores](../results/blind-scores.csv) · [Estimated times and mask
inputs](../results/blind-times.csv) · [Every arm, recording and
duration](../results/blind-summary.csv) · [Test](../tests/findings/test_f74_blind.py)

## F69 and F71 · A gap and a jump need different masks

In [F68](gap-bursts.md) a filter followed a weak burst during a
gap in a brighter line and erased it. Anchoring the filter near
the usual location of the main line helped. If the main line
really moved, the newly exposed peak might be the same bright
signal at another frequency.

We tested ten FG recordings at four placements each and six TW
recordings at eight each. Each placement contributed seven
foregrounds with a control, a continuous target and two bursts
lasting two or four of 16 FFT segments. This made 2,464 inputs.
Each segment contains 65,536 complex samples. The target has
energy 128 before quantisation regardless of duration. The main
line has 16 times that energy. A second simultaneous line, when
present, has four times the target energy. See the [exact paths,
phases and scoring protocol](switch-protocol.md).

The table pools the two burst lengths on TW. Each recovery column
counts matches in 96 injections using **known** active time. The
rightmost column counts secondary reports on the 48 unique
foreground-only controls, shared across the two durations.

| Bright foreground | Original | Anchored | Five-bin choice | Control reports in the same order |
| --- | ---: | ---: | ---: | ---: |
| Steady | 55 | 57 | 57 | 0 / 0 / 0 |
| Gap | 0 | 59 | 59 | 0 / 0 / 0 |
| Jump and return | 63 | 0 | 63 | 0 / 48 / 0 |
| Two hops | 25 | 0 | 25 | 0 / 48 / 0 |
| Changing slope | 17 | 0 | 16 | 0 / 48 / 7 |
| Parallel lines | 5 | 5 | 5 | 48 / 48 / 48 |
| Crossing lines | 11 | 11 | 11 | 48 / 48 / 48 |

F69 found that all 48 anchored second peaks on jump controls
matched the shifted line. For two hops, 46 of 48 matched a hop.
The new peak can occupy the only available secondary slot.

F71 uses the strongest peak within ±96 bins of the primary track
in each segment. At least ten segments must be within one bin
and above power 12 to consider anchoring. Sum the five bins
around each displaced peak more than two bins away and above
peak power 8. Divide their total by the median five-bin power
around aligned peaks. At a ratio of two or more we allow the
original mask to follow the displacement. Below two we use F67
anchoring. Compute the choice separately on each input, including
every control. Both masks use the [F58 pooled cuts](mixture.md).

The choice was developed on these same cases. Using only peak
power left 48/48 TW slope controls with a second report. Five
bins reduced this to seven. On FG the five-bin choice still
produced 13/40 slope control reports and lost six of the original
16 slope matches across the two durations.

[Original](../results/switch-scores.csv) · [Anchored](../results/anchor-switch-scores.csv)
· [F69 comparison](../results/switch-summary.csv) · [Power ratios](../results/displaced.csv)
· [F71 comparison](../results/displaced-summary.csv)

## F70 · Estimate time from the reported peak

We reconstructed the 16 contributing powers of all 2,040 anchored
secondary reports, including zeros where the mask excluded a segment.
A window of width `w` scores `(sum − w) / sqrt(w)`. Return the
centre of the highest scoring window, preferring shorter then earlier
on ties. We tested a fixed width of two and a choice of two or four.
A steady carrier also has a strongest window. Timing alone cannot
classify a burst.

On 192 TW injections by steady or gapped lines, assigning every report
to the midpoint gave 18 joint matches. The fixed pair gave 110 and
the two-width estimate gave 116. With frequency and drift evaluated
at the assigned time and no timing requirement, the midpoint gave
84. The estimator cannot restore a peak already lost to a bright
jump. [Powers](../results/switch-powers.csv) · [All timing
criteria](../results/burst-time.csv)

## F72 · Make room for a third track

The optional CUDA search starts only when both the primary and
the selected secondary score **above 200**. It excludes both
measured straight tracks with a margin of three bins, allowing
for drift during each segment. A third peak must exceed the
pooled first secondary cut of 72.73371887. We verified the first
two searches were unchanged. Across all 2,464 anchored inputs the
third search ran 874 times.

On TW with two bright lines and a burst, known-centre recovery
rose from 16 to 86 out of 192. Parallel lines improved from 5 to 55,
crossing lines from 11 to 31. All 96 controls already had a secondary
report and none added a third. On two-hop controls, two of 48 did
add a third. On FG with two bright lines, recovery rose from 21 to
90 out of 160.

[Third peaks](../results/third-slot-scores.csv) · [Paired results](../results/third-slot-summary.csv)
· [CPU checks](../results/third-slot-reference.csv)

## Reproduce

The [protocol](switch-protocol.md) records the sequence of decisions.
Commits `2ddf62d`, `8a0fbc2` and `d737820` fixed F69–70, F71–73 and
F74 respectively. The [impact table](impact.md) includes both gains
and losses. F69, F71 and F72 accept any qualifying peak. F70 times
only the secondary. F74 excludes primaries. Shared placements and
controls make trials dependent. No population interval or historical
miss count follows from this sample.

Run the summaries and tests offline with Python and NumPy.

```sh
set -e
mkdir -p out
python3 -m experiments.switch > out/switch-summary.csv
python3 -m experiments.burst_time > out/burst-time.csv
python3 -m experiments.displaced > out/displaced-summary.csv
python3 -m experiments.third_slot summary > out/third-slot-summary.csv
python3 -m experiments.blind > out/blind-summary.csv
python3 -m experiments.switch_plot > out/foreground-switch.svg
for f in switch-summary.csv burst-time.csv displaced-summary.csv third-slot-summary.csv blind-summary.csv foreground-switch.svg
do
    cmp "out/$f" "results/$f"
done
python3 -m unittest tests.findings.test_f69_switch tests.findings.test_f70_time tests.findings.test_f71_displaced tests.findings.test_f72_third tests.findings.test_f74_blind
```

For the full replay prepare the [FG and TW files](transfer.md#reproduce),
[PG workunits](fields.md#reproduce) and [CUDA and FFTW tools](refined-search.md#reproduce).
Allow 784 MiB for packed inputs plus logs. We ran this on an RTX 4060.
Some commands use checked-in scores, so verify each new table before
continuing. Independent NumPy searches checked coarse and fine ticks
and bins on [seven cases](../results/switch-reference.csv) with
[both masks](../results/anchor-switch-reference.csv) and ten third
searches. Power checks use an absolute tolerance of 0.002. Last
digits can differ on another GPU.

```sh
set -e
make -f scripts/dual.mk out/refine-search
for name in switch blind
do
    python3 -m "experiments.${name}_inputs"
    python3 -m "experiments.${name}_inputs" --verify
    python3 -c 'from experiments.switch import rules; print(*rules().cuts)' > "out/$name/cuts.txt"
    out/refine-search "$name"
    out/refine-search "$name" anchor
    out/refine-search "$name" third
done
out/refine-search blind plain-third
python3 -m experiments.switch_power baseline > out/switch-scores.csv
python3 -m experiments.switch_power anchor > out/anchor-switch-scores.csv
cmp out/switch-scores.csv results/switch-scores.csv
cmp out/anchor-switch-scores.csv results/anchor-switch-scores.csv
python3 -m experiments.transfer_reference --switch > out/switch-reference.csv
python3 -m experiments.transfer_reference --switch --anchor > out/anchor-switch-reference.csv
python3 -m experiments.switch_power powers --jobs 5 > out/switch-powers.csv
python3 -m experiments.displaced --measure --jobs 5 > out/displaced.csv
python3 -m experiments.third_slot scores > out/third-slot-scores.csv
cmp out/third-slot-scores.csv results/third-slot-scores.csv
python3 -m experiments.third_slot reference > out/third-slot-reference.csv
python3 -m experiments.blind_measure > out/blind-scores.csv
cmp out/blind-scores.csv results/blind-scores.csv
python3 -m experiments.blind_measure --times --jobs 5 > out/blind-times.csv
for f in switch-reference anchor-switch-reference switch-powers displaced third-slot-reference blind-times
do
    cmp "out/$f.csv" "results/$f.csv"
done
```
