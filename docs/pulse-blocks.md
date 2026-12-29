# Could a predictable pulse help us find a carrier?

**Yes, if the carrier repeats coherently. Even then, the search often
reports the wrong frequency.** We added a synthetic pulse train and a
weak carrier to archived Arecibo samples. The search knew the pulse
period and had to find the carrier frequency and the starting phase.

![Pulse clock search with correct, displaced and other alerts](../results/pulse-clock-grid.svg)

The figure shows the second experiment. All methods in the figure have
20 alerts on the same 1,280 pulse-only controls. That comparison uses
the evaluation controls themselves to set a common workload. The
tables below also show what happened with independently calibrated cuts.

## F46 · Unknown pulse phase and a mistimed clock

We split the [15 recorded FG backgrounds](fg.md) by date, using the
earliest five for calibration and the remaining ten for evaluation.
Each contributed 128 nonoverlapping blocks of 8,192 complex sign pairs,
about 0.839 s per block. After restoring magnitudes, we injected a
noise-like pulse for one eighth of every 89.43 ms period and quantised
again. The pulse has 1.2 times the background voltage scale. This is
the [earlier idealised clock](clock.md) on recorded backgrounds. There
is no real pulsar timing solution in this experiment.

The whole-block search takes the largest Fourier power divided by block
length. The clock search tries eight phase windows and all frequencies,
normalising each power by the number of contributing samples. The wrong
clock gains one full rotation over the block. The combined search uses
the larger of whole-block power and clock power minus ln(8). We drew
continuous carrier frequencies between bins 900 and 3200. A hit needs
the winning frequency within half an original bin (about 0.596 Hz),
above threshold and absent at that frequency in the pulse-only control.

Each method got ten alerts on the 640 calibration pulse-only blocks.
Here are the results at those **frozen thresholds**. The first two
rows count alerts of any kind. The others count correct carriers.

| Evaluation case, 1,280 blocks apiece | Whole | Clock | Mistimed | Combined |
| --- | ---: | ---: | ---: | ---: |
| Unmodified signs | 10 | 32 | 25 | 19 |
| Synthetic pulses without carrier | 5 | 24 | 24 | 15 |
| Continuous carrier | 1,080 | 12 | 13 | 1,052 |
| Carrier during pulse | 0 | 49 | 0 | 35 |
| Carrier half a cycle later | 5 | 227 | 0 | 212 |
| During pulse, random rotations omitted | 0 | 9 | 0 | 4 |
| During pulse, independent phase per rotation | 0 | 0 | 0 | 0 |

At 20 control alerts each, the clock recovered 45 during the pulse
and 224 half a cycle later, versus one and eight using whole blocks.
The wrong clock recovered zero in both cases. With phase resets, there
were still 32 clock alerts at equal load and zero correct carriers.
A coherent search can miss a recurring transmission that does not
preserve the carrier phase. All injected carriers received the same
total energy, 48 before sign quantisation. Omitting rotations therefore
increases the power on the remaining active ones.

## F48 · Many apparent detections are at a different frequency

A periodically gated carrier has structure at spacings of the clock
frequency. Here that spacing is about 11.18 Hz, or 9.38 original bins.
We counted above-threshold winners within half a bin of ±1 through ±4
such spacings from the true carrier. We kept them separate from correct
recoveries. The search gate itself can introduce periodic structure, so
the offsets alone do not demonstrate how the signal was generated.

After seeing F46 we drew fresh placements on the same backgrounds.
Fourfold zero padding samples the Fourier spectrum at quarter-bin
intervals while keeping the same observation duration and acceptance
tolerance. Every search and grid got its own threshold.

| Half-cycle delay, clock search | Control alerts | All target-arm alerts | Correct | At clock offsets | Other |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original grid, frozen | 29 | 827 | 217 | 579 | 31 |
| Finer grid, frozen | 24 | 818 | 290 | 506 | 22 |
| Original grid, equal load | 20 | 784 | 211 | 546 | 27 |
| Finer grid, equal load | 20 | 786 | 283 | 484 | 19 |

At equal load we gained 190 correct matches and lost 118. Nine of ten
recordings improved, one declined. The finer grid helped, yet more
alerts landed at clock offsets than on the carrier. During the pulse
the same comparison went from 29 to 38 correct. For a continuous tone
the finer whole-block search improved from 1,076 to 1,264. The finer
combined search recovered 1,258 continuous, 28 aligned and 271 delayed
carriers. No method recovered a carrier with random phase resets.

The short-block model omits drift, dispersion across subbands, changes
of period, clock discovery and a sky search. The pulse is synthetic and
the selected blocks share recordings. Control alerts measure workload
on this sample. These tests cannot establish the prevalence or purpose
of a timed signal. The
[follow-up](clock-visits.md) tests timing and offset refinement with
a single report across two simulated visits. It also tries a sum of
powers when the carrier phase restarts on each pulse.

## Reproduce

Use the [FG inputs](fg.md#reproduce), Python 3.10 and NumPy. The
[design](interruptions-protocol.md) preceded each run at `b2e1ad5`
and `861b2b4`. In the [original table](../results/pulse-blocks.csv)
and [fresh comparison](../results/pulse-grid.csv), suffix 4 identifies
the finer grid. Gains and losses compare the named method against
the method in the column name on the same blocks.

```sh
mkdir -p out
python3 -m experiments.pulse_blocks > out/pulse-blocks.csv
python3 -m experiments.pulse_blocks --fine > out/pulse-grid.csv
cmp out/pulse-blocks.csv results/pulse-blocks.csv
cmp out/pulse-grid.csv results/pulse-grid.csv
python3 -m experiments.pulse_plot > out/pulse-clock-grid.svg
cmp out/pulse-clock-grid.svg results/pulse-clock-grid.svg
python3 -m unittest tests.findings.test_f46_pulse_clock tests.findings.test_f48_pulse_grid
```
