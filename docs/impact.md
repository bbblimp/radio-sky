# How many observations could we be missing?

**The archive-wide count is open.** A workunit that stopped early, an
injected target that disappeared, and an astrophysical source that went
undiscovered are three different outcomes. We can measure the first with
historical logs, the second by paired replay, and only infer the third
with additional assumptions about what was actually present.

## What we can measure now

Run `python3 -m experiments.impact` to regenerate the [paired results](../results/impact.csv).
A gain is a baseline miss recovered by the alternative. A loss is the
reverse. The net change in recovery is (gains − losses) divided by the
number of paired trials. Counts below refer to their test conditions only.

| Trial | Pairs | Baseline misses | Alternative misses | Gained | Lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| F03 · two tones, first 30 to 10 Hz groups | 16 | 16 | 0 | 16 | 0 |
| F04 · 60 s bursts, separate to joined, localised | 40,000 | 21,339 | 17,733 | 3,842 | 236 |
| F07 · one to four peaks, before reporting | 24 | 8 | 0 | 8 | 0 |
| F08 · aligned gated tone, cap to completed search | 3 | 3 | 2 | 1 | 0 |
| F09 · continuous, whole to combined | 30,000 | 2,220 | 2,996 | 12 | 788 |
| F10 · remove added steady tone | 6 | 6 | 2 | 4 | 0 |
| F11 · near placements, grouped to spread | 18 | 6 | 1 | 5 | 0 |
| F64 · third visit, continued motion | 256 | 126 | 88 | 58 | 20 |
| F65 · require improvement, reversed motion | 256 | 128 | 151 | 3 | 26 |
| F67 · restrict the mask, central FG gap | 448 | 448 | 151 | 297 | 0 |
| F68 · transfer, TW gaps, midpoint | 864 | 864 | 412 | 452 | 0 |
| F68 · early TW gap, midpoint to active centre | 432 | 218 | 54 | 164 | 0 |
| F69 · TW two segments, jump, original to anchored | 48 | 20 | 48 | 0 | 28 |
| F70 · TW four segments, gap, midpoint to estimated time | 48 | 43 | 13 | 30 | 0 |
| F71 · TW four segments, slope, original to five-bin choice | 48 | 33 | 34 | 0 | 1 |
| F72 · TW four segments, parallel lines, add third slot | 48 | 46 | 18 | 28 | 0 |
| F73 · J1644−4559, omit both edges | 105 | 63 | 58 | 5 | 0 |
| F74 · PG joint matches, original to combined | 448 | 384 | 326 | 58 | 0 |

F04 pools the eight preset start times equally. Localisation requires the
correct frequency above threshold and onset within 10 seconds. F09 measures independent
simulated trials within a case. Other rows reuse selected backgrounds or
seeds. None samples the historical sky at random. The [finding register](findings.md)
specifies the denominator or alternative sampling procedure for every
finding, including audits that do not yet measure target recovery.
Never add overlapping effects from different rows.

## Reading the follow-up comparisons

- [F14](fg.md) counts positive-only pairs. A miss in this table includes
  an ambiguous match on both the injected recording and its control. The
  disjoint-window check was added after seeing the controls. The original
  [paired scores](../results/fg-comparisons.csv) retain all four outcomes.
- [F15 and F16](modulation.md) count correct centres at separately
  calibrated thresholds. In 40,960 sign blocks, the expanded single-FM
  comparison gained 5,940 and lost 11. On the ordinary tone it gained
  30 and lost 8,985. Blocks recur across tests. The exposure is ten
  evaluation streams over nine dates, with five other streams used for
  calibration. F14 and F16 draw on the same 15 recordings.
- [F17](pulse-window.md) compares the first 30 reports at four beam
  crossings. The two deliberately selected workunits originally used
  one crossing. No historical prevalence can be inferred from them.
- [F18](pulse-window.md) audits a configuration setting. Production
  exposure remains unknown. [F21](dual-search.md) verifies that all
  114,688 tested blocks gave identical threshold decisions and winning
  bins across implementations. Neither supplies an archive loss estimate.
- [F19](dual-search.md) reports both centre matches and positive-only
  matches after removing coincidences with unmodified blocks. On 16,384
  PG blocks, preserve reduced positive-only FM misses from 16,382 to
  14,905. The ordinary tone remained at 7,688 misses with one gain and
  one loss. The candidate load increased by 24 on controls.
- [F20 and F22](overlap.md) use disjoint frequency windows and count
  positive-only matches after the type limits. The 15 FG backgrounds
  recur across cases. The 12 PG pairs come from four backgrounds, three
  placements each. At origin zero, merging reduced PG misses from five
  to three with three gains and one loss. Changing the origin gave one
  gain and one loss. Treat placements as repeated measures.
- [F23, F24 and F29](persistence.md) count positive-only matches per
  eight-block injection. `frozen` fixes the cuts using five other streams.
  `equal` uses the evaluation controls to match review load, before
  duplicate removal. `reference` uses the reserved benchmark separately.
  These are alternative views of overlapping data.
- [F25](drift.md) scores a target once after a published drift rule.
  Losing 12,690 reports did not cost a final target match in 27 completed
  searches. Earlier report limits had already removed some targets.
- [F26 and F30](returns.md) measure profile matches in real Vela channels.
  The union of visits can only increase coverage. Each separate date
  can gain and lose channels. Edge comparisons change frequency. Neither
  study counts distinct sources or estimates the Arecibo population.
- [F27 and F28](drift.md) measure peak agreement and then localisation.
  All three implementations agreed on the 420 trial bins. The paired
  F28 comparison counts correct strongest peaks on 32 new placements
  across four recordings, plus the original 16 cases separately.
  The algorithm always produces a peak. There is no alarm threshold.
- [F31](parkes-check.md) pairs channels on the ten dates named in the
  protocol. The earlier eligible scan on 3 December is a sensitivity
  check. It cannot add an independent date.
- [F32, F33 and F36](refined-search.md) separate timing, false alarms
  on synthetic noise and paired recovery of thresholded tracks. The 120
  placements per F33 case share 15 recordings. The 60 new placements at
  each F36 gap reuse the same backgrounds and brighter-only controls.
- [F34 and F35](changes.md) compare both endpoints within an eight-block
  injection. The paired table scores complete tracks. The separate
  change-time counts in the underlying results require the right block
  as well. Frozen and equal-control comparisons reuse the same groups.
- [F37, F38, F41 and F42](tracking.md) score a known weak target
  (`positive`) and, on straight pairs in F37–38, two distinct correct
  localisations (`both`). Shared-midpoint tracking gained both members
  in 49/120 cases where fixed never found the pair. F42 repeats the
  four PG recordings from F41 and adds 60 new placements on the 15 FG
  backgrounds. Control report counts are separate from target gains.
- [F39 and F40](parkes-check.md) use the same ten files as F31.
  F39 compares a channel with a different frequency at equal distance
  from a reference. F40 scores the same channels at two dispersion
  values. Neither measures how many distinct sources a survey would miss.
- [F43–45, F47 and F49](interruptions.md) compare the same weak target
  on the same background with the same neighbour, except where F45
  deliberately moves the gap. Each shape reuses the placements. The
  FG results in F49 use four new placements on each of ten previously
  used recordings. PG repeats F47. A row marked `active` refers to
  frequency at the initial burst centre. Other rows use the observation
  midpoint. Frozen thresholds use separate calibration controls. Pooled
  and within-shape cuts use evaluation controls and are descriptive.
- [F46 and F48](pulse-blocks.md) count correctly localised carriers in
  1,280 blocks from ten recordings. An alert at a clock harmonic is
  still a missed carrier. F48 changes the random draws. Compare grids
  within F48. Adding counts across grids, scenarios or cuts would
  double count many of the same blocks.
- [F50](transfer.md) uses six older workunits on four dates. Each
  shape, energy and duration reuses the same 48 placements. The
  [F54 GPU replay](transfer.md) verifies identical decisions for all
  3,222 inputs including controls. It adds no separate target sample.
- [F51–53](clock-visits.md) use 384 simulated pairs of blocks on
  the same six workunits. F51 and F52 share injections. F53 draws
  new injections after F51. Rows marked `exact` use a half-bin
  tolerance and `coarse` a much wider window of about 37.5 bins.
  Both exclude control matches at the stated tolerance. For example,
  the F53 delayed case gained 154 exact matches and lost 39 at equal
  control workload. Its 251 baseline misses fell to 136.
- [F55–57 and F59](clock-motion.md) use 384 synthetic pairs on
  six recorded backgrounds. Rows marked `first` require a match
  on visit one. The `joint` endpoint requires the correct frequency
  on each visit. A joint miss can result from a displacement outside
  the model's allowed range. F59 uses fresh placements. Each row
  compares the same blocks under two methods.
- [F58 and F60](mixture.md) use 40 placements on ten recordings
  per strength and shape. F58 compares thresholds at the midpoint
  and, for early bursts, also at their active centre. F60 reuses
  the same continuous targets across seven shapes. Its zero losses
  when setting aside matches to original peaks depend on where the
  targets were placed. Review costs appear in the separate control
  counts, outside the target-miss columns.
- [F61–63](peak-neighbours.md) distinguish numerical agreement
  at an existing winner (F61 threshold misses have no injected
  truth) from new detections near that winner. F62 uses the same
  16 draws across positions and shares controls. F63 compares the
  measured duplicate penalty on crossing and parallel tracks.
- [F64–65](third-visit.md) use 256 triples per case on six
  backgrounds. The pair endpoint requires two correct frequencies.
  A supported triple also requires the third position and power.
  An absent third carrier has no triple endpoint.
- [F66–68](gap-bursts.md) compare injections across separations
  on FG and TW backgrounds. A matching control disqualifies a hit
  for both policies. F68's early active-centre comparison rescores
  the very same reports. Subgroups and pooled rows overlap.
- [F69–72](switch.md) reuse placements. The burst rows above use
  the true centre to score frequency and drift. F70 additionally
  requires a time estimate within one segment of that centre.
  [F74](switch.md) transfers that joint criterion to shorter PG
  bursts. Extra control reports rose from 65 to 69 across 224
  controls. Each control serves both burst lengths.
- [F73](parkes-average.md) counts visits to a subband that fail a
  pulse-profile comparison. Six gains across both pulsars share
  the same frequency range. These are repeated measurements of
  known sources. Archive source counts cannot be inferred.

## A first archive sample for workunit comparisons

[SETI@home Table 5](https://arxiv.org/html/2506.14737v1) lists **7,691,384**
workunit groups, each covering about 107 seconds from a tape. Their 256
frequency subbands yield **1,968,994,304** workunits. Adjacent groups overlap
and multiple beams can observe at once. Group counts cannot be read as
independent sky visits. The [front-end paper](https://arxiv.org/html/2506.14718v1)
reports a median overload fraction of 3%, reaching 30% during heavy
interference. A median cannot give the total number of overloaded units.
An overload alone says nothing about whether a second target was present.

1. Obtain a complete manifest for this population, including quiet and
   overloaded units, original headers, software and processing records.
   Freeze its digest. Sort groups by unique database ID and bands by
   subband number. Confirm the published totals, uniqueness and completeness.
   We have benchmark files only. The draw below contains **ordinal ranks**,
   with no mapping to actual observations yet.
2. Before looking at outcomes, specify one contrast, target distribution,
   matching tolerance, thresholds, controls and false-alarm budget. Draw
   20,000 groups without replacement, then one uniformly random band per
   group. Both ranks start at one. This gives each workunit equal selection
   probability and avoids treating all 256 subbands as separate visits.
   Reuse the draw for compatible methods. Use separate frames for adjacent
   pairs, repeat visits and other instruments.
3. Run both methods on identical data with the same injected signal, then
   repeat without the injection. Record where the target was lost, costs,
   all-candidate rates and coincident control matches. Check distribution
   across receiver, epoch, interference, frequency and sky position.
   Keep missing inputs visible. Never silently replace them or label them
   as misses. If the manifest is incomplete, define a narrower population
   and draw again before inspecting outcomes.
4. Report paired totals and intervals per finding. Also report the fraction
   of baseline misses rescued, gains divided by baseline misses when nonzero.
   To estimate historical **exposure** to a mechanism, independently count
   groups reaching that condition from the logs. A separate signal population
   and occurrence model would be needed for a source count.

```sh
mkdir -p out
python3 -m experiments.archive_sample > out/group-draw.csv
# Fill one copy per comparison, after resolving and checking the ranks.
python3 -m experiments.archive_sample --outcomes out/completed.csv
```

The [sampler](../experiments/archive_sample.py) uses seed 20261229. The
empty draw under Python 3.10 has SHA-256
`392402cdc57b442c2b61e084a12e3bbd46c51702cdc5bf51976e5a34f4824cc1`.
Set `baseline` and `alternative` to 1 for recovery or 0 for a miss.
Set `absent_base` and `absent_alt` to 1 for a coincident match without the
target, otherwise 0. These controls measure chance matches at the chosen
track. A blind search also needs false alarms per observing hour.
Missing, repeated, substituted and incomplete rows fail validation.

The CSV scales each rate to **one specified challenge per group at a random
subband**. For example, a one percentage point gain corresponds to about
76,914 more recovered challenges in that scenario. The low and high columns
are counts in the same scenario. They use conservative pointwise 95%
[Hoeffding bounds](https://arxiv.org/abs/1309.4029) for binary outcomes
(±0.96 percentage points) and signed paired changes (±1.92 points), clipped
to possible ranges. Random band selection is equivalent to assigning one
independent band per group before sampling. The bounds address sampling
variation, conditional on the fixed test design. They offer no simultaneous
coverage across findings and cannot fix archive gaps, model error or
unrecognised selection bias. Use a larger draw for rare losses.
