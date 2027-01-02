# Which recordings merit another search?

**Proposal for review · 2 January 2027 · No archive run or request sent**

Start with a single question. How often do two bright peaks occupy
both reports in real data, and what would it cost to look behind them?

## First enquiry

The [draft for Berkeley](berkeley-question.md) asks for an existing
sample or the right contact. [Korpela et al.](https://arxiv.org/html/2506.14718v1)
describe the raw archive at NERSC and the separate step that produced
workunits. [Anderson et al., section XI.2](https://arxiv.org/html/2506.14737v1)
discuss reprocessing the archived ALFA observations. We have yet
to confirm whether split workunits were retained or how independent
researchers can access them. The packed size below says little about
the work required to retrieve or regenerate files.

Use an existing convenience sample to check decoding, headers and
timing. Ask which dates, receiver channels and processing versions
it covers, how files were chosen and what reuse and credit terms apply.
Files selected for strong signals are useful stress tests. They cannot
tell us how often the extra search would run on ordinary observations.

For the feasibility decision, draw from a defined set of available
ALFA observations, independently of whether the old search reported
anything. Spread the draw across dates, frequencies, beams and scan
conditions. Record missing files and avoid counting overlapping samples
or duplicate workunits as independent visits. The limits below apply
to that planned sample only. A small hand-picked set cannot justify
the decision to shelve the method. Survey-wide rates would require
the separate [archive sampling plan](impact.md#a-first-archive-sample-for-workunit-comparisons).

## Why start with the third search?

The [F74 comparison](switch.md) already tested the changes separately.
These are paired injections on four Arecibo backgrounds.

| Prototype | Joint matches / 448 | Extra matches vs baseline | Second and third reports on 224 controls |
| --- | ---: | ---: | ---: |
| Original two reports | 64 | — | 65 |
| Original plus conditional third search | 93 | 29 | 65 |
| Adaptive mask, two reports | 93 | 29 | 69 |
| Both changes | 122 | 58 | 69 |

The third search gained 22 matches beside parallel lines and seven
at crossings. Mask selection gained 28 during gaps and one beside
a steady line. Their gains did not overlap. The third search already
runs conditionally on the GPU. The mask choice in F74 required two
saved replays and offline processing. Keep it for a separate decision.

**The most important unknown is how often we would use the extra
search.** None of the 25 unmodified workunits in our saved
[FG](../results/drift-fg.csv), [PG](../results/refinement-parity.csv)
and [TW](../results/transfer-scores.csv) comparisons passed even the
primary cut of 51.3457756. The highest primary score was 50.099.
These selected benchmarks cannot measure the rate in the archive.

## What the existing run cost

The [RTX 4060 stage timings](../results/pilot-timing.csv) come from
one F74 replay of the original mask with the third search enabled.
The extra search ran on 91 of 448 injected inputs and 45 of 224
controls. It issued 44 third reports on injections and zero on
controls. Only 29 of those 44 reports added a correct localisation.
Zero extra control reports here gives no guarantee on other data.

| Cost across 672 inputs | Time |
| --- | ---: |
| Primary, measurement and both secondary filters | 22.140 s |
| Third search, 136 calls | 1.286 s |
| Median per third search | 9.453 ms |

The extra stage added **5.81%** to the timed baseline. Under the
[F54 shortcut](transfer.md), 625 of the second filter calls could
have been skipped. Subtracting their 5.909 s gives an **estimated
7.92%** increment against that faster baseline. The combination
has yet to be timed end to end. These GPU-stage figures exclude
setup, file access, unpacking, offline timing of the bursts and
review. They describe a deliberately crowded test mix.

## A bounded first pass on fresh files

The following sizes and limits are proposed engineering choices.
They have not been applied to new data.

1. **Obtain a small sample.** Request up to 1,024 new Arecibo
   workunits across 16 dates, or permission to run the check where
   they reside. Draw 64 nonoverlapping time groups per date and
   one random subband per group, without selecting on detections.
   Include quiet and noisy periods. Preserve group IDs, UTC, pointing,
   beam, polarisation, frequency, sample rate, processing metadata
   and a digest of each payload. At two bits per complex sample,
   the packed samples alone total at most 256 MiB. We need the
   samples or equivalent local execution. A list of reported peaks
   cannot recover a third peak the search never returned.
2. **Read each input once.** Use the original F74 mask, drift grid
   and thresholds. Retain the two-report result for comparison.
   Only when both accepted scores exceed 200, exclude both fitted
   tracks and search once more. Record third peaks above 72.73371887
   separately. Verify any shortcut against the unoptimised winners
   before using it. This is a proposal for our experimental detector.
   It does not estimate what the historical client missed.
3. **Measure use and cost.** Report how many files were available,
   how many triggered each stage, the number of dates with triggers,
   third reports per input hour and incremental processing time.
   Measure setup, input access and output separately. Keep the
   extra reports out of the routine review queue during this check.
   A third report on an unlabelled file is an observation to check,
   with no presumption of a discovery or false alarm.
4. **Stop at the cap and decide.** If triggers occur on fewer than
   two dates, shelve a general rerun. If the extra processing exceeds
   a proposed 10% of baseline time, defer expansion. Otherwise use
   the observed trigger and report counts to decide if a single
   [independent validation](checkpoint.md) fits the available review
   budget. Incomplete sampling or missing cost information leaves
   the decision open. No automatic increase in sample size.

The pilot can establish feasibility. Only a separate, frozen comparison
on fresh dates with known injections, controls and equal review capacity
can test the recovery gain. Keep that comparison focused on the
conditional third search if it is the method selected. Unmodified
files alone do not reveal how many weak targets were present.

## Leave room for later passes

Retain a versioned run manifest and per-observation results, including
non-detections, thresholds, frequency frame, drift, time, uncertainty
where known and links to the input and code revision. Distinguish
unmodified data, controls and injections. Keep a stable observation
ID across runs so reprocessing one recording never counts as a new
visit. A future catalogue can associate reports across dates and
test [source motion](motion.md). No catalogue implementation is
needed for this decision.

## Check the estimates offline

```sh
python3 -m experiments.pilot_budget
python3 -m unittest tests.test_pilot_budget
```

With the [local F74 GPU logs](switch.md#reproduce), run
`python3 -m experiments.pilot_budget --extract > out/pilot-timing.csv`.
The extractor checks peaks, masks and trigger decisions before saving
the timers. Timings will vary between runs.
