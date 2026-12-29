# What if the signal changes frequency or uses several carriers?

**A single FFT can reveal energy without telling us the correct centre.**
In 20,000 simulated FM trials it raised 5,517 alarms but located the
centre just 21 times. Searching for the frequency variation raised 10,807
alarms and located 7,647 centres. The advantage came with a real cost
for ordinary, unmodulated tones.

These are two Python experiments with injected signals. The [v8 reporting
test](fg.md) asks a different question about retaining detections.
Neither modulation experiment attempts to recover message content.

The [follow-up with separate candidates](dual-search.md) tests whether
retaining the ordinary peak alongside a second report avoids this trade-off.

## F15 · Equal energy in Gaussian noise

The [design](modulation-protocol.md) fixes the total signal energy at
16 in 256 unit-power complex noise samples. An ordinary tone stays in
one frequency bin when aligned to the grid. Periodic FM distributes
power among sidebands. Three distinct carriers split the same available
energy again. To test a simple common pattern, we apply one sinusoidal
frequency variation to all three carriers, with independent carrier phases.

The [expanded search](../experiments/modulation.py) tries removing four
possible modulation phases and also checks the uncorrected data.
Each spectrum competes both as individual bins and as sums of three
equally spaced bins. We try two spacings. Within one corrected spectrum,
the sum of three independent unit exponential noise powers has upper
tail exp(−s) × (1 + s + s²/2). We compare negative log tails. Overlapping
triples and different phase trials are correlated, so we calibrate the
**maximum of the complete search** on separate noise.

| Signal, 20,000 trials each | FFT alarm anywhere | Expanded alarm anywhere | FFT correct centre | Expanded correct centre |
| --- | ---: | ---: | ---: | ---: |
| Ordinary tone | 89.86% | 79.65% | 89.71% | 70.99% |
| Single FM carrier | 27.59% | 54.04% | 0.11% | 38.24% |
| Three plain carriers | 36.61% | 58.47% | 11.76% | 52.89% |
| Three with common FM | 5.71% | 34.71% | 0.03% | 25.78% |
| Same, 0.4 bin off grid | 3.42% | 10.54% | 0.05% | 5.00% |
| Unmodelled rate and spacing | 3.01% | 5.12% | 0.02% | 0.16% |

An alarm anywhere can come from noise, the signal or a sideband. A
correct centre requires the winning estimate within half a bin and above
threshold. A sideband can still be a scientifically useful detection.
Each method used 50,000 calibration trials. In 30,000 fresh noise trials
the FFT had 326 false alarms (1.09%) and the expanded search 301 (1.00%).
See [paired counts](../results/modulation.csv). The expanded method uses
five FFTs and 3,520 scored locations per block compared with one FFT
and 256 locations. The higher threshold and competition between templates
can cost detections even though the expanded method includes the plain FFT.

## F16 · What survives two-bit recording?

We repeated the comparison on [15 Arecibo benchmark streams](../results/fg-sources.csv).
Each complex sample retains the sign of each coordinate. We generated
magnitudes conditional on those signs, injected before requantisation
and checked that every unmodified input gave back its original symbols.
The magnitudes are a model. Positive scaling alone leaves a sign unchanged.

The [follow-up design](fg-modulation-protocol.md) uses the five earliest
streams for calibration and ten later streams for evaluation. The latter
cover nine dates. Each contributes 4,096 adjacent 26.2144 ms blocks.
A frequency bin now spans 38.147 Hz. This tests the same patterns in
cycles per block at a different physical time scale. We used the same
40,960 evaluation blocks for every signal class and method.

The additional **weighted** search tries both the original grid and a
half-bin shift. It gives extra weight to a plain peak by subtracting
ln(14) from the expanded score before taking the maximum. We calibrated
this complete maximum separately. The experiment changes grid and
weight together, so it cannot attribute a gain to either change alone.

| Signal | FFT correct centre | Expanded | Weighted | Expanded gained / lost vs FFT |
| --- | ---: | ---: | ---: | ---: |
| Ordinary tone | 53.02% | 31.15% | 43.86% | 30 / 8,985 |
| Single FM carrier | 0.04% | 14.51% | 9.41% | 5,940 / 11 |
| Three plain carriers | 3.23% | 13.38% | 8.38% | 4,648 / 492 |
| Three with common FM | 0.005% | 5.32% | 3.21% | 2,180 / 1 |
| Same, 0.4 bin off grid | 0.012% | 0.71% | 2.76% | 291 / 5 |
| Unmodelled rate and spacing | 0.022% | 0.061% | 0.061% | 23 / 7 |

The direction of the FM gain and the ordinary-tone loss held in all ten
evaluation streams. Omitting each observing date in turn left the single
FM gain between 14.36 and 14.61 percentage points. This describes
sensitivity to individual dates. It gives no population confidence
interval. The large drop off grid and near failure for a different
modulation rate and spacing argue against generalising beyond this family.

On the unmodified evaluation streams (1,073.74 seconds total) the FFT,
expanded and weighted methods triggered on 435, 368 and 444 blocks.
That is 1.06%, 0.90% and 1.08%, or about 1,458, 1,234 and 1,489 raw
triggers per hour at this deliberately permissive operating point.
These are background triggers in a very short-window experiment, with
no independent sky labels. Thresholds were calibrated to the same target
rate but realised rates differ. At most two correct-centre hits per row
also matched the same location without the injection.

[Per-stream results](../results/fg-modulation.csv) ·
[Paired totals and date checks](../results/fg-modulation-summary.csv) ·
[Implementation](../experiments/fg_modulation.py)

## Reproduce

F15 needs only NumPy. For F16 first follow the [FG data instructions](fg.md#reproduce).
The summary command reads the committed tables offline.

```sh
mkdir -p out
python3 -m experiments.modulation > out/modulation.csv
python3 -m experiments.fg_modulation > out/fg-modulation.csv
python3 -m experiments.fg_summary modulation
python3 -m unittest tests.findings.test_f15_modulation tests.findings.test_f16_signs
```

The next comparison should reserve a separate budget for plain peaks,
vary frequency spacing and modulation independently, and test persistence
across blocks at a much lower trigger rate. Before claiming a better survey
search, calibrate all branches together on more independent observing time.
