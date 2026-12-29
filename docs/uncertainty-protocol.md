# What if the clock or carrier changes?

Starting revision `e6d40d9`. Fix the following comparisons before
scoring. These are fresh injections on previously used recordings.
Use the prior [data preparation](transfer.md#reproduce). Keep individual
reports, paired gains and losses and per-recording checks. Do not
extrapolate from benchmark spectra to an archive incidence.

## F55 · Period uncertainty

Use the F51 pairing, sample rate, block length, complex noise pulses,
random start phase, sign quantisation, 1/8 duty cycle, delayed carrier
and energy 48 per active visit. Pair numbers 0–2 use the six earliest
FG streams for calibration. Pairs 3–5 use TW1 through TW6 in consecutive
pairs, 128 blocks each. Use F51's generator with seed 550 (260550 for
frequency, 260551 for signals, 55000 for magnitude restoration, with
the same pair and visit indices). Preserve the phase draws across
conditions. Set both the pulse and carrier envelope to the actual clock.

Count clock error in cycles accumulated during a block, relative to the
nominal 89.43 ms clock. Alternate the sign by block, starting positive,
identically in both visits. Test zero, 1/32, 3/32, 1/8 and 1/4 cycle.
These include deliberate stress cases. Compare a single nominal clock
against a search over the nominal rate plus 0, ±1/16 and ±1/8 cycles.
Each trial uses F53's coarse eight gates, followed by 32 phase starts
and nine clock offsets with quarter-bin adjustments. Return the best
refined winner across the clock trials. Measure frequency recovery,
clock offsets relative to the actual pulse rate and errors in the
selected clock. A signal match need not imply a correct clock.

## F56 · Relative motion between two simulated visits

Keep the initial frequency. Change only the second visit's carrier by
0, 3/8, 17/8 or 51/8 original bins, with sign alternating every two
blocks, starting positive. This represents a residual frequency change
after any sky correction. Do not simulate drift within the short block.
Also combine 17/8 bins with 3/32 of a clock cycle. Include a delayed
first-visit-only carrier and a delayed phase-reset carrier at nominal
settings. Use pulse-only controls paired at the same true clock.

Compare a refined first-visit search, F53 at fixed frequency, and the
same two-visit search allowing −4 through +4 bins of displacement at
half-bin steps. For each clock, maximise the joint quarter-bin score
over displacement, then refine around the winning pair. Use the same
harmonic order for both visits with independent quarter-bin adjustments
for the moving model. Compare fixed and searched periods with both
two-visit models. Never use the actual change to select a trial. Count
matches on the first visit separately. A joint hit requires both winning
frequencies to be within half an original bin of their respective
carriers. Only score the first visit for disappearing targets.

## F57 · Resolve the remaining neighbouring clock offsets

On the nominal zero-change inputs above, compare F53 refinement against
128 possible phase starts at the same duty cycle. Compare maximising
over phase with log(mean(exp(power))) over the 128 starts per visit.
Sum across visits before taking the best frequency. Keep the same
nine offsets and three quarter-bin adjustments. Track the score gap
between the best and next distinct harmonic orders after optimising
the local frequency. Separately label gaps of at least 3 as high margin.
Report the correct and incorrect alerts in each group. This diagnostic
does not itself change the one-report rule. Include disappeared signals
and independent carrier phase per rotation as counterexamples.

### Calibration for F55–57

Set each method's strict cut for six alerts on 384 nominal pulse-only
FG calibration pairs. Freeze across the entire TW experiment. Also show
a descriptive six alerts on the 384 TW pulse-only pairs at the relevant
clock error, recalibrating each method. Each search gets one report.
Exclude matches present in the corresponding paired control using the
same endpoint. Count signed offsets at ±1 through ±4 clock frequencies.
Use the unshifted, nominal case in all applicable comparisons. Do not
pool repeated injections. Report the number of matches on each of the
three TW pairs.

## F58 · Calibrate at more than one neighbour strength

Use F50 signal synthesis and all seven shapes with new placements on
the FG recordings. Use FG key order, index from zero, restore with
58000 + index and draw placements with [260580, index, placement].
The earliest five by Julian date supply eight placements each at
ratios 4, 16 and 64, bright-only. On the remaining ten use four
placements per recording at 4, 8, 16, 32 and 64 with controls, full
weak carriers, and central and initial bursts spanning two and four
segments in the same four-segment gaps. Include weak-only and
unmodified evaluation controls. Score with F50's midpoint and rate
tolerances and remove control coincidences.

Compare the original frozen F49 shared rule with a pooled cut and
a cut conditional on the measured primary score. Use 21 extras from
filter 8 and 21 more from filter 12 on the remaining calibration
controls (42 of 840). For the conditional rule use three equal groups
ordered by measured primary score and allow seven plus seven extras
per group. Fix group boundaries between distinct scores. Apply these
cuts to each input independently without using the injected strength.
Preserve the primary and the two-report limit. Report actual workload
for each ratio, paired losses and gains, and sensitivity on bursts
shorter than the gap. Treat cuts that reduce workload by losing targets
as a tradeoff. The held-out strengths 8 and 32 are interpolations.
