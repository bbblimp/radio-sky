# When the filter follows the weak signal

**A bright neighbour went quiet and our search lost the burst in
the gap.** The filter followed the next strongest peak and masked
the burst itself. Keeping the filter near a well-established track
recovered 452 of 864 injected gap bursts on six other recordings,
up from zero. Both methods issued zero additional reports on the
288 matching bright-only controls.

![Filter activity during a gap and measured burst recoveries](../results/gap-bursts.svg)

The left panel shows the actual injection windows and segment
activity of the first mask on FG00091, trial 23. The bright
neighbour and the weak signal were eight bins apart. The revised
secondary score rose from 45.81 to 87.60, clearing the 72.73 cut
at the injected bin. The right panel uses different recordings.
Its 432 controls include 144 without a gap.

This affects **our experimental search**. The historical SETI@home
client is unchanged. The injected bursts are known signals. These
tests cannot count missed objects in the archive.

## F66 · The distance penalty failed

The [F63 experiment](peak-neighbours.md) showed how a duplicate
penalty can remove parallel signals. On eight other FG backgrounds,
we tested seven distances at 64 placements each. A 16× neighbour
was either steady or silent for the central four of 16 segments.
An injected weak track was continuous or active for the middle two
segments. Both tracks shared the same random drift. Each used a
fractional frequency bin. Neighbour and target energies were held
constant across durations and signals were quantised to signs.

| Neighbour | Target | Pooled | Penalise within 12 bins | Penalise within 5 bins |
| --- | --- | ---: | ---: | ---: |
| Steady | Continuous | 137 | 56 | 137 |
| Steady | Burst | 219 | 125 | 219 |
| Central gap | Continuous | 101 | 40 | 101 |
| Central gap | Burst | 0 | 0 | 0 |

Each count is out of 448. The wider penalty cost 236 recoveries.
At three and five bins even the pooled rule missed every target.
At eight bins beside a steady neighbour it found 31 of 64 continuous
signals. The 12-bin penalty removed all 31. The five-bin penalty
preserved them but gave up the earlier workload saving on steep
crossings, returning to 55 extra reports on 1,400 F58 controls.

[Spacing scores](../results/spacing-scores.csv) ·
[All seven distances](../results/spacing-summary.csv) ·
[CPU checks](../results/spacing-reference.csv)

## F67 · Find the cause before changing the threshold

The normal [secondary search](interruptions.md) finds the strongest
peak within 96 bins of the first report in each segment. It masks
around each qualifying peak to look for a second signal. It compares
the segment power to 8 in the first pass and 12 in the fallback.
We refer to these as masks 8 and 12. The pooled final cuts of
72.73371887 and 124.7184143 apply to the summed scores. The
primary must first exceed 51.3457756.

An independent NumPy read of both burst segments in all 448 gap
placements showed what mask 8 followed. **896 of 896 peaks** lay
within one bin of the weak signal after correcting the primary drift.
None was within one bin of the bright line. With a steady neighbour
the corresponding counts were 16 near the burst and 880 near the
bright line. The [trace](../results/anchor-trace.csv) and
[summary](../results/anchor-trace-summary.csv) use the centre of
each segment and the measured primary drift.

The experimental `anchor` option changes one decision. If at least
ten of 16 local maxima exceed power 12 and lie within one bin of
the primary, both masks ignore maxima more than two bins away
from it. Otherwise the original search runs. The rule sees no
injection label, target position or gap timing. The original option
remains the default.

| FG test | Original | Anchored | Gained | Lost |
| --- | ---: | ---: | ---: | ---: |
| Steady neighbour, continuous target | 137 | 137 | 0 | 0 |
| Steady neighbour, burst | 219 | 225 | 6 | 0 |
| Gap, continuous target | 101 | 144 | 43 | 0 |
| Gap, burst | 0 | **297** | 297 | 0 |

Each row has 448 placements. Only one of the 896 gap burst segments
remained active in mask 8. The new search missed 151 bursts despite
the change. Both rules issued zero extras on the same 64 distinct
bright-only controls per neighbour type.

The F58 mixed-strength replay preserved 307 continuous hits on
1,400 trials, 48 burst hits on 800 trials and 55 extra reports on
1,400 controls. Recalibrating on the same 840 FG training controls
returned the original cuts. Short central bursts beside the curved
neighbour still scored zero of 200. This follow-up used the same
placements that exposed the problem.

[Parallel scores](../results/anchor-spacing-scores.csv) ·
[Mixed scores](../results/anchor-mixture-scores.csv) ·
[Counts and cuts](../results/anchor-summary.csv) ·
[CPU checks](../results/anchor-reference.csv)

## F68 · Does the change survive a different set of recordings?

We froze the mask and pooled cuts before changing to [TW1–6](transfer.md).
These backgrounds had been used elsewhere in the project. None entered
F66 or the development of the mask. For each workunit we drew eight
placements, each tested at 3, 8 and 16 bins and at three energy ratios.
A burst has energy 128 before quantisation. The gap spans four segments,
with the burst in the middle two. The early burst occupies segments
3 and 4 and the central one occupies 7 and 8, counting from zero.

| Neighbour | 4× | 16× | 64× | All strengths | Misses after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Steady | 0 → 58 | 65 → 66 | 65 → 65 | 130 → 189 | 243 |
| Central gap | 0 → 70 | 0 → 82 | 0 → 86 | 0 → 238 | 194 |
| Early gap | 0 → 81 | 0 → 73 | 0 → 60 | 0 → 214 | 218 |

Each arrow compares the same 144 trials per strength, or 432 across
strengths. A hit requires the reported midpoint frequency and drift
within half a bin and 0.01 Hz/s of the target. A placement already
matched on its corresponding control would be excluded from both
hit counts. There were no such coincidences and no lost hits.
Across both gap positions there were **452 gains and 412 remaining
misses**. Removing TW4 for the [padding check](transfer.md) left
198 central and 188 early recoveries out of 360 each.

A short burst provides little evidence about its frequency far
from its active time. Scoring the same early reports at the burst
centre instead of the workunit midpoint gave **378/432** with
anchoring and zero without. All 214 midpoint hits remained and
164 more met the frequency tolerance. This changes the question
asked of the same reports. The algorithm did not learn the burst
time or issue any new reports for that comparison.

The 48 placements per strength and arm share six workunits and
four recording dates. Three frequency separations reuse one
bright-only control. Zero additional reports in these specific
controls cannot establish the cost on a survey. A moving, fading
or intermittently hopping bright signal could escape the narrower
mask. Test those failure modes before recommending deployment.

[Baseline scores](../results/gap-scores.csv) ·
[Anchored scores](../results/anchor-gap-scores.csv) ·
[Per-recording results](../results/gap-summary.csv) ·
[Baseline CPU](../results/gap-reference.csv) ·
[Anchored CPU](../results/anchor-gap-reference.csv)

The [follow-up](switch.md) shows what happens if a bright carrier
jumps in frequency during the apparent gap. It also tests overlapping
carriers and estimates the burst time from measured powers.

## Reproduce

[Protocol](revisit-protocol.md) revisions `b95f6cf`, `4c6c34b` and
`8c5acf5` fixed F66, F67 and F68 respectively. For offline checks
from the repository root run the following.

```sh
mkdir -p out
python3 -m experiments.spacing > out/spacing-summary.csv
python3 -m experiments.anchor > out/anchor-summary.csv
python3 -m experiments.anchor_trace > out/anchor-trace-summary.csv
python3 -m experiments.gap > out/gap-summary.csv
python3 -m experiments.gap_plot > out/gap-bursts.svg
for f in spacing-summary.csv anchor-summary.csv anchor-trace-summary.csv gap-summary.csv gap-bursts.svg
do
    cmp results/"$f" out/"$f"
done
python3 -m unittest tests.findings.test_f66_spacing tests.findings.test_f67_anchor tests.findings.test_f68_gap
```

For full GPU replay use the [FG and TW archives](transfer.md#reproduce),
the [CUDA and FFTW setup](refined-search.md#reproduce) and an RTX 4060
or equivalent. The integrated tests ran on an RTX 4060. Timings are
excluded from the score tables. The NumPy checks compare bins and
ticks exactly and allow a power difference of 0.002. Different GPU
builds may differ in their last digits.

```sh
set -e
make -f scripts/dual.mk out/refine-search
for name in spacing mixture gap
do
    python3 -m "experiments.${name}_inputs"
    python3 -m "experiments.${name}_inputs" --verify
    out/refine-search "$name"
    out/refine-search "$name" anchor
    python3 -m experiments.anchor --scores "$name" > "out/anchor-$name-scores.csv"
    cmp "results/anchor-$name-scores.csv" "out/anchor-$name-scores.csv"
done
python3 -m experiments.spacing --scores > out/spacing-scores.csv
python3 -m experiments.mixture scores > out/mixture-scores.csv
python3 -m experiments.gap --scores > out/gap-scores.csv
python3 -m experiments.anchor_trace --trace > out/anchor-trace.csv
python3 -m experiments.transfer_reference --spacing > out/spacing-reference.csv
python3 -m experiments.transfer_reference --spacing --anchor > out/anchor-reference.csv
python3 -m experiments.transfer_reference --gap > out/gap-reference.csv
python3 -m experiments.transfer_reference --gap --anchor > out/anchor-gap-reference.csv
for f in spacing-scores mixture-scores gap-scores anchor-trace spacing-reference anchor-reference gap-reference anchor-gap-reference
do
    cmp results/"$f".csv out/"$f".csv
done
```

The generated `out/<name>/inputs.bin` files can be rebuilt from
the pinned sources. Keep them until the independent checks finish.
The CSV reports and raw recordings are separate.
