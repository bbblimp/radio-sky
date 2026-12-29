# Can a wider search recognise an unfamiliar signal?

**Widening the search helped most when the modulation rate changed.**
Requiring consecutive strong blocks cost us almost every short burst.
Keeping a separate burst search alongside the longer searches recovered
much of that loss.

These tests measure how often an algorithm can locate the centre of a
known injection. They do not identify the source or interpret a message.

## F23 · Change the rate and the spacing separately

In each of 7,168 groups we injected a signal into the recorded background
and tested the same group without it. Each group spans eight 256-sample
blocks, about 0.210 s. We scored a success only if an alert was within
half a Fourier bin of the injected centre and the control did not match.

The first comparison sets thresholds using the controls from the five
earliest FG recordings and freezes them before evaluation. For the second
we used the evaluation controls themselves to equalise the number of
reported candidates. This second comparison is descriptive. Each column
sums eight scores at the same frequency before picking a winner.

| Injection | Frozen fixed | Frozen wide | Equal load fixed | Equal load wide |
| --- | ---: | ---: | ---: | ---: |
| Ordinary tone | 5,936 | 2,516 | 5,970 | 2,591 |
| Single FM carrier | 3,271 | 1,176 | 3,322 | 1,238 |
| Three carriers, common FM | 1,143 | 186 | 1,184 | 202 |
| Change rate only | 23 | 204 | 24 | 225 |
| Change spacing only | 282 | 154 | 306 | 177 |
| Change both | 13 | 186 | 14 | 201 |
| Random rates, spacings and centre offsets | 27 | 62 | 28 | 65 |
| Triangular phase, changed spacing | 355 | 126 | 388 | 147 |
| **Candidates on unmodified groups** | **96** | **85** | **112** | **112** |

The fixed bank tries the original samples and four phase corrections at
three cycles per block, scoring single peaks and triplets with 13 or 19
bins between carriers. The wider bank tries four phases at each of 2.5,
3, 3.5 and 4 cycles and all integer spacings from 11 to 19. Each includes
an ordinary FFT. The matched triplet uses rate 3, spacing 13 and modulation
index 2. The alternate values are 3.5 and 16. We used a triangular phase
waveform as a separate mismatch.

Changing both parameters moves the injection **onto another template in
the wide bank**. At equal load the wider search gained 198 and lost 11,
improving the count on all 14 streams. The more difficult test drew
continuous rates from 2.4 to 4.1, spacings from 10.5 to 19.5 and centre
offsets up to half a bin. The wider method gained 58 and lost 21 on this
test, with a net gain on 12 streams. Even 65/7,168 is below 1% recovery.
The new templates cannot cover arbitrary modulation.

The fixed bank can still locate the centre of a triplet with a different
spacing via its individual carrier. Searching more models introduces
additional competing peaks and changes the threshold needed to control
load. For the original triplet the wider bank gained 27 and lost 1,009.

## F24 · Require a repeat or sum the evidence?

We scored each centre in three ways. Peak takes the best block.
Adjacent takes the weaker of each consecutive pair and then the strongest
such pair. Sum adds the scores from all eight blocks. A different
template can win at the same centre in each block. We select the best
centre **after** combining. All columns below use the fixed bank.

| Injection at equal control load | Peak | Adjacent | Sum |
| --- | ---: | ---: | ---: |
| Tone | 1,044 | 1,923 | 5,970 |
| Single FM | 406 | 808 | 3,322 |
| Matched triplet across all eight blocks | 96 | 158 | 1,184 |
| Same triplet restricted to one block | 4,863 | 28 | 3,111 |
| Control candidates | 112 | 112 | 112 |

Every injection has energy 64 before requantisation. Concentrating that
energy in one block raises instantaneous power. The adjacent test lost
4,843 earlier burst successes and gained eight. Adding the block scores
retained more bursts while improving persistent triplet recovery. Timing
still matters even with the same total signal energy.

With frozen thresholds the control counts for peak, adjacent and sum were
130, 110 and 96. A single within-stream permutation of the control blocks
gave 130, 109 and 81. For the wide adjacent search the corresponding
counts were 105 in order and 117 shuffled. These small changes do not
establish a reliable terrestrial interference veto. Consecutive blocks
within one workunit are different from [another sky visit](returns.md).

## F29 · Keep separate places for bursts and familiar patterns

After seeing the losses we [specified](persistence-protocol.md) a second
comparison in `fa99582`. Split gives half the control budget to the
ordinary FFT sum and half to the wide sum. Four divides it equally among
those two, the fixed sum and the fixed peak. Each reports distinct
centres, without refilling duplicate slots. The nominal pooled budget was
112 candidates, with 108 actually returned for four. The four branches
can be computed from the same set of transforms.

| Injection | Frozen split | Frozen four | Pooled split | Pooled four |
| --- | ---: | ---: | ---: | ---: |
| Tone | 7,155 | 7,148 | 7,154 | 7,149 |
| Single FM | 1,041 | 3,048 | 1,085 | 2,897 |
| Matched triplet | 145 | 943 | 154 | 828 |
| Change rate and spacing | 142 | 111 | 152 | 119 |
| Matched one-block triplet | 2,228 | 4,645 | 2,279 | 4,656 |
| **Control candidates** | **124** | **98** | **112** | **108** |

For matched bursts under the pooled budget, four gained 2,385 and lost
eight compared with split. For changed rate and spacing it gained two and
lost 35. This comparison is exploratory because those outcomes motivated
our choice of branches.

For a further check we drew fresh continuous rates, spacings, fractional
centres, phases and start times. Each duration uses the same parameters
and the same total energy. Shorter durations therefore have higher
instantaneous power. The number of successes out of 7,168 was as follows.

| Active blocks | Frozen split | Frozen four | Pooled split | Pooled four |
| --- | ---: | ---: | ---: | ---: |
| 1 | 557 | 649 | 579 | 687 |
| 2 | 300 | 313 | 320 | 335 |
| 4 | 95 | 93 | 104 | 93 |
| 8 | 48 | 45 | 58 | 47 |

Four helped short signals and lost some longer ones. We would keep
both methods in the next comparison. A single overall recovery rate
would require assumptions about how often each family occurs in the sky.

## Controls, uncertainty and reproduction

The [original design](persistence-protocol.md) at `1a1e3d3` fixes the
methods, controls, seeds and comparisons. Inputs are the [FG archive](fg.md)
and [PG examples](fields.md), checked against the [F18 hashes](../results/beam-history.csv).
Each stream contributes 512 groups. The remaining ten FG and four PG
streams provide the 7,168 evaluation groups. Previous experiments used
these data. The injections are new. Groups share observing conditions
and recur across signal families. The effective number of independent
observing sessions is much smaller than 7,168.

We also kept the upstream reference file separate. With frozen cuts
the fixed and wide sums recovered 1 and 15 of its 512 changed-rate and
changed-spacing injections. For the matched triplet the counts were 84
and 12. The reference is a benchmark, with no independent guarantee of
sky provenance.

We drew unobserved amplitudes conditional on the recorded signs as in
[F19](dual-search.md), generated signals continuously across blocks,
normalised energy before quantisation and searched the new signs.
A larger score always wins, with the lowest bin winning exact ties.
Calibration uses strict thresholds with a budget of 40 reports in 2,560
groups. Control candidates measure review load. An unmodified recording
may contain real emission. These experiments give no archive false-alarm
rate or estimate of the number of missed sources.

- [F23–F24 results by stream](../results/persistence.csv) include the
  thresholds, candidate counts, shuffled controls, centre matches and
  coincidences. Gains and losses use positive-only matches against the
  named bank at the same time rule, or against peak within the bank.
  For split the sum baselines are plain and fixed, and peak is wide.
- [F29 counts](../results/combined-budget.csv) give gains and losses
  when replacing each method with four. [Paired impact](../results/impact.csv)
  lists both miss counts.

Use the [pinned source and FG archive](fg.md#reproduce). No v8 runs
or GPU are needed. The first command saves calibration and score arrays
under `out/persistence`. Omit `--generate` to rescore F29 after the
initial generation.

```sh
python3 -m experiments.persistence --jobs 4
python3 -m experiments.persistence_scores > out/persistence.csv
cmp out/persistence.csv results/persistence.csv
python3 -m experiments.combined_budget --generate > out/combined-budget.csv
cmp out/combined-budget.csv results/combined-budget.csv
python3 -m unittest tests.findings.test_f23_models tests.findings.test_f24_persistence tests.findings.test_f29_budget
```
