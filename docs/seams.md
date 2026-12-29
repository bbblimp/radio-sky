# Does a split change recovery?

**In this model, yes.** We put the same weak 60-second tone at different
positions relative to the boundary between two workunits. At the most even
split, the separate windows recovered 45.1% of injections. Keeping the
samples in time order and using the overlap once recovered 72.5%.

| Duration | Start before window end | Longest part together | Separate recovery | Joined recovery | Separate false alarms | Joined false alarms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 13 s | 40 s | 13 s | 81.99% | 81.99% | 0.862% | 0.862% |
| 60 s | 70 s | 60 s | 69.30% | 72.50% | 0.984% | 0.954% |
| 60 s | 50 s | 50 s | 52.39% | 72.50% | 0.996% | 0.954% |
| 60 s | 40 s | 40 s | 45.07% | 72.50% | 0.988% | 0.954% |

In the last row the first window contains seconds 0–40 and the next contains
seconds 20–60. Neither sees the whole tone. There are 60 distinct seconds
of data between them. In the second row one window already contains the
entire event, but the separate search must also account for looking in the
other window. This incurs a small trials penalty.

## Reproduce

```sh
python3 -m experiments.seams
```

[Code](../experiments/seams.py) · [Unrounded fractions](../results/seams.csv)
· [Published workunit geometry](time-overlap.md)

The experiment isolates the geometry. It uses a simple Fourier detector,
a known event start and duration, an unknown on-grid frequency and complex
white Gaussian noise. We scale the bandwidth down to 16 samples/s. The
workunit is 1,718 samples (107.375 s) with 320 samples of overlap. Each
complex sample has unit expected noise power. Total injected energy is 14
in these units, independent of duration.

The separate search tests all window fragments intersecting the event. We
zero-pad each to the full event length, normalise power by the number of
actual samples and retain the largest score across windows and frequencies.
The joined search uses a single transform of the distinct samples. A recovery
requires a score above threshold and the correct winning frequency bin.

For each placement we use three independent sets of 50,000 trials to
calibrate a 1% false-alarm target, measure false alarms on held-out noise
and measure recovery. Seed 190740 fixes the simulation. Both methods see
the same samples. We reuse draws across placements of equal duration.
This is why the joined results repeat. Individual recovery percentages
have at most about 0.45 percentage points of 95% Monte Carlo sampling
uncertainty conditional on a fixed threshold. Calibration adds uncertainty.

These are **per-event** false alarms. This does not estimate a blind
survey's false alarms per hour, or losses in the historical SETI@home
software. Below we add start-time and duration trials. Further work needs off-grid
frequencies, drifting carriers, real interference and a way to preserve
phase across the boundary.

## Searching unknown start times and durations

We repeated the experiment with a detector that must choose among eight
start times and two durations as well as all Fourier bins. **The advantage
persisted.** At the even split, the frequency recovery gap was 23.3
percentage points. The price of searching more possibilities was lower
recovery for both methods.

| Injection | Separate frequency recovery | Joined frequency recovery | Separate with timing | Joined with timing |
| --- | ---: | ---: | ---: | ---: |
| 60 s, even split | 34.24% | 57.54% | 30.20% | 55.88% |
| 60 s, all eight starts | 48.85% | 56.94% | 46.65% | 55.67% |
| 30 s, all eight starts | 53.84% | 55.57% | 51.87% | 54.77% |

Each search sees a continuous record spanning two windows, with **one**
decision across the entire search grid. Candidate starts are 10, 20, …, 80
seconds before the end of the first window. Each candidate lasts either
30 or 60 seconds. Separate processing tests every intersection of that
interval with a window. Joined processing uses every distinct sample in
the interval once. Each FFT uses the candidate duration as its grid.
The same noise, energy, sample rate and overlap model apply as above.

For each method we calibrated the maximum power across all trials on 50,000
independent noise records. A further 50,000 records produced 492 and 491
false alarms respectively (0.984% and 0.982% per search). We generated
5,000 paired injections per start and duration, 80,000 in total. A frequency
recovery requires the winning bin to be 2 Hz and the score to exceed the
method's threshold. The last two columns additionally require a start
estimate within 10 seconds. No duration match is required. Ties favour
the first template in search order. A clipped fragment can leave the
original start ambiguous.

For the even split there were 1,329 timing-qualified recoveries with
joining alone and 45 with separate processing alone. This is a paired
comparison. At 5,000 injections per cell, a single percentage has at most
about ±1.4 percentage points of conditional 95% sampling uncertainty.
The injections lie on the search grid. The calibration covers a single
two-window search in white noise. Real data are needed to estimate
false alarms over many correlated windows, phase discontinuities and
interference.

Run `python3 -m experiments.search_windows` with NumPy.
[Search code](../experiments/search_windows.py) · [All placements, thresholds and paired counts](../results/search-windows.csv).
