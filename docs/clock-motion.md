# How much uncertainty can a clock search tolerate?

**When the assumed period slipped by one pulse width, trying five
nearby rates recovered 259 of 384 carriers, up from 138.** Allowing
a larger frequency change between visits introduced a different risk.
The search sometimes paired a real carrier in one visit with a peak
one clock frequency away in the other.

![Clock error and inter-visit frequency change at equal control workload](../results/clock-motion.svg)

Each row shows correct frequencies on **both** simulated visits.
The figure uses thresholds chosen on the evaluation controls to
compare methods at the same workload. The tables below use thresholds
fixed on separate calibration recordings unless specified.

## F55 · What if we have the period slightly wrong?

We used the [F51 setup](clock-visits.md) with fresh signals. A
synthetic noise pulse occupies one eighth of an 89.43 ms cycle.
A weak, coherent carrier is active half a cycle later. The period
controls both the pulse and the carrier envelope. Phase and noise are
independent across visits. The search knows the nominal period and
must find the window and frequency.

We changed the actual pulse rate so the timing error accumulated
during a 0.839 s block. A slip of 1/8 cycle is one entire gate width.
The five trials cover zero, ±1/16 and ±1/8 cycle. The sign alternates
by block. This is a stress test of period uncertainty over a short
observation.

| Absolute slip | Fixed rate correct | Five rates correct | Fixed control alerts | Five-rate control alerts |
| --- | ---: | ---: | ---: | ---: |
| None | 249 | 249 | 5 | 6 |
| 1/32 | 242 | 257 | 5 | 4 |
| 3/32 | 159 | 247 | 4 | 7 |
| 1/8 | 138 | 259 | 2 | 3 |
| 1/4 | 52 | 141 | 3 | 4 |

Each column has 384 pairs per condition. At 1/8 cycle, testing five
rates gained 164 and lost 43 matches. All three recording pairs
improved. The correct frequency did not guarantee the correct clock.
Only 240 of the 259 matches used a rate within 1/32 cycle of the
injected rate. At 1/4 cycle no trial came that close. Even with
zero slip, equal totals conceal 11 gains and 11 losses.

## F56 · What if the carrier moves?

We changed the second visit's frequency by a signed offset. This
models a residual frequency difference after an assumed motion
correction. We did not fit an orbit or change the frequency during
a block. One original Fourier bin spans about 1.192 Hz.

The moving search tries displacements up to four bins in half-bin
steps. It refines the two frequencies separately in quarter-bin
steps within that bound. It can also try the five clock rates.
The two visits must share a clock rate and a common offset order
during refinement. Every method can issue at most one report.

| Change between visits | Fixed frequency | Allow motion | Allow motion and clock error | First frequency correct with both freedoms |
| --- | ---: | ---: | ---: | ---: |
| None | 249 | 232 | 245 | 247 |
| 0.375 bins | 237 | 242 | 250 | 251 |
| 2.125 bins | 0 | 245 | 253 | 253 |
| 6.375 bins | 0 | 0 | 0 | 182 |
| 2.125 bins and 3/32 cycle slip | 0 | 175 | 234 | 234 |

The last column relaxes the criterion to the first visit. A pair
whose true displacement exceeds the search bound by more than one
bin cannot pass both half-bin tolerances. Those zeros follow from the
geometry. On the nominal pulse-only controls the three searches raised
5, 9 and 10 alerts. On the combined-error controls they raised 4, 10
and 10. At six alerts each the combined-error counts were 0, 174 and
234. The gain survived workload matching.

When the carrier vanished before the second visit, the first visit
alone recovered 160. The search allowing both freedoms recovered
151 first-visit frequencies, with 53 gains and 62 losses. For
independent carrier phases per rotation it got nine first frequencies
and zero pairs. A second visit can help only under some assumptions
about persistence and signal structure.

## F57 · Do more phase windows resolve the clock offsets?

On fixed-frequency, nominal-clock trials we retained the same
candidate frequencies and increased the possible phase starts.
At each frequency we either kept the highest power across windows
or calculated the log of the mean exponential of their powers in
each visit, then added the two results. The latter gives weight to
nearby good alignments. Neither score is a calibrated probability.

| Nominal clock, 384 pairs | Correct | Off by 1–4 clock frequencies | Control alerts |
| --- | ---: | ---: | ---: |
| 32 starts, maximum | 249 | 131 | 5 |
| 128 starts, maximum | 280 | 100 | 5 |
| 128 starts, exponential average | 283 | 97 | 6 |

Denser timing accounted for most of the gain. Averaging gained
eight and lost five relative to the dense maximum. Relative to the
first row it gained 53 and lost 19. Of the 97 offset alerts, 53 were
one step below the carrier and 41 one step above. We also measured
the lead over the next distinct offset order. Only 19 alerts cleared
the planned three-unit margin for the averaged search, and four of
those were wrong. A large lead is a poor basis for an automatic
decision on this sample.

[Winning peaks](../results/uncertain-scores.csv) · [Control rates, offsets and per-pair totals](../results/uncertain-summary.csv)

## F59 · Can we pair the carrier with the wrong peak?

One clock spacing is about 9.38 bins. With a 2.125-bin change, a
neighbouring clock peak can be about 7.26 bins from the other
visit's carrier. A four-bin search cannot choose that pairing. An
eight-bin search can. This gives a concrete reason to limit the
search if the expected motion is well constrained.

After F56 we drew a new set of injections. We compared the two
bounds at the nominal clock and then allowed each visit to select
its own order from −4 to +4 multiples of the pulse rate. Every
refined pair still has to satisfy the displacement bound. The
last method adds the 128-start exponential average from F57.

| Correct pairs out of 384 | ±4 bins | ±8 bins | ±8, separate orders | ±8, separate orders and averaging |
| --- | ---: | ---: | ---: | ---: |
| No change | 234 | 230 | 230 | 249 |
| 2.125 bins | **246** | 148 | 168 | 199 |
| 6.375 bins | 0 | 121 | 163 | **197** |
| Uniform from −8 to +8 | 121 | 142 | 171 | **203** |
| 10 bins | 0 | 0 | 0 | 0 |
| Independent phase each rotation | 2 | 2 | 2 | 2 |
| Pulse-only alerts | 7 | 8 | 9 | 10 |

All joint counts stayed the same at six control alerts per method.
At 2.125 bins, simply widening the bound lost 98 correct pairs and
gained none. The wider common-order search returned 136 alerts with
one correct frequency and one displaced by a single clock step.
At 6.375 bins, independent orders gained 74 and lost 32 relative to
the wider common-order method. The final method recovered 62, 69
and 66 of 128 pairs on the three background pairs. On uniform
changes it gained 120 and lost 38 relative to the narrow method.

For the 10-bin negative control, 340 of the final method's 376 alerts
had one correct frequency and one displaced by one pulse rate. An
apparently convincing match can survive outside the model's range.
A useful next check is whether a third visit with a separately
specified motion prediction can reject these ambiguous pairings.

[New peaks](../results/order-scores.csv) · [Order selection and counts](../results/order-summary.csv)
· [Paired gains and losses](../results/impact.csv)

The [third-visit experiment](third-visit.md) predicts where each
candidate pair should appear next. It tests continued motion,
reversal and disappearance with independent carrier phases.

## Scope and reproduction

The [protocol](uncertainty-protocol.md) was committed as `1b826b6`
for F55–57 and `87cc2c8` for F59. We used the six earliest FG
backgrounds in chronological pairs to calibrate a strict threshold
per method at six alerts on 384 nominal pulse-only pairs. TW1–TW6
supplied three evaluation pairs of 128 blocks each. Each hit requires
a score above threshold, each required frequency within half an original
bin, and no match at the same endpoint without the carrier. The
`equal` comparison recalibrates on the corresponding TW controls.
Clock offsets in F55–57 refer to the first visit.

The blocks reuse six recordings from four dates, with the same signs
and placements across many conditions. The visits are synthetic.
They do not establish sky coincidence or a real source. The five
rate trials also assume that a nominal period is available. Different
strengths, duty cycles and period uncertainties may change the ranking.

Use the [FG and TW inputs](transfer.md#reproduce) with Python 3.10
and NumPy 1.21.5. No GPU is required. Changing worker counts gave
identical files.

```sh
mkdir -p out
python3 -m experiments.uncertain_inputs --jobs 4 > out/uncertain-scores.csv
python3 -m experiments.orders --jobs 3 > out/order-scores.csv
cmp out/uncertain-scores.csv results/uncertain-scores.csv
cmp out/order-scores.csv results/order-scores.csv
```

Regenerate the summaries and chart offline from the committed scores.

```sh
mkdir -p out
python3 -m experiments.uncertain_scores > out/uncertain-summary.csv
python3 -m experiments.order_scores > out/order-summary.csv
python3 -m experiments.uncertain_plot > out/clock-motion.svg
for file in uncertain-summary.csv order-summary.csv clock-motion.svg
do
    cmp "out/$file" "results/$file" || exit 1
done
```
