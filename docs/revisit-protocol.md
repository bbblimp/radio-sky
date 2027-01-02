# Before scoring the next visits and peak neighbourhoods

This extends [F59](clock-motion.md) and [F60](mixture.md). We have
seen the old outcomes. The new placements, forecasts and policy below
are fixed before measuring them. These are sensitivity tests on reused
backgrounds. No classification of a recorded source or estimate of
archive losses is possible from this design.

## F61 · What did the original peaks look like?

Use all ten F60 evaluation workunits before injection. Independently
measure the complex amplitude in each of 16 segments at the winning
bin and drift by direct summation. Cross-check against the FFT and GPU
score. Record the largest segment's power fraction and the maximum
coherent fraction across 17 equally spaced offsets covering ±0.5 bin
using the segment amplitudes. This is a phase diagnostic at fixed
drift. Compare scores to **all 4,096 F33 check maxima**, and shapes
to those check winners with total power from 46 through 52, inclusive.
Regenerate their input signs and verify the winning powers. These are
descriptive comparisons after a search, with no source identification
or discovery threshold attached. Compare original and directly
recomputed threshold crossings in the impact table.

## F62 · How costly would a local exclusion be?

Use FG03853 and FG04221. Take the original peak as a reference and
inject at 0, ±0.5, ±1, ±2 and ±8 FFT bins, with drift changes of
0 or ±0.02 Hz/s. At each position use eight phase and amplitude
draws and pre-quantisation energy 128 for a steady tone and a
central two-segment burst. Also inject at a reference shifted by
+512 bins on the same signs. Pair the phase, restored background
and drift between locations. Repeat with a steady 16× energy
neighbour 1,024 bins above the original peak, at +0.06 Hz/s.
Keep a matching target-free control for each condition.

Compare F49 shared reporting to excluding any report within half a
bin and 0.01 Hz/s of the **actual original** peak, including primary
reports. This is an oracle stress test. Count target matches under
the same tolerances, with and without a matching control, and track
which new recoveries the exclusion removes. Do not count a control
match as a recovery under any rule. Show both sources, displacement,
drift, duration and neighbour effects. The offsets are correlated.

## F63 · Penalise duplicates without consulting the original?

On F58, downweight a secondary peak by a factor of four only when
the two measured tracks stay within 12 bins throughout the central
half of the observation. Use circular bin distance and linear drift.
Keep measured coordinates, primary and one extra slot. Recalibrate
both branches on the same 840 training controls as the pooled rule,
21 reports each in sequence. Compare held-out extra reports,
steady and burst recoveries, with a common exclusion for control
coincidences. Check that this does not silently sacrifice nearby
parallel signals. Add an F62 arm with a steady 16× neighbour eight
bins above each injection at exactly its drift, with its own matched
control. Compare both pooled rules on this arm and the distant one.
This check matters because F58 targets cross the neighbour steeply.

## F64 · Can a third visit resolve the ambiguity?

Use the first six FG recordings by time for calibration and TW1–6
for evaluation, in consecutive triples of 128 disjoint blocks each.
Use fresh seeds, the F59 delayed carrier at energy 48 and independent
phases. The second frequency differs from the first by a uniform
draw in ±8 bins. Visit times are 0, 1 and 1.5 in arbitrary units.
Predict the third frequency by continuing that motion. Include
stationary, reversed last displacement, absent third carrier, and
±1/8 cycle accumulated clock error in the third block. Preserve a
pulse-only control throughout.

Use the F59 phase-averaged pair search. Compare the best pair alone,
adding the third eight-gate spectrum at the second frequency, and
adding it at the predicted frequency. Re-rank the same allowed
pairs, sampling the third spectrum at the nearest quarter bin.
Allow no independent third displacement. Measure correct pairs,
wrong above-cut pairs, misses and accurate third positions to
half a bin. A forecast alone is never a third detection. Record
third support separately using a fixed score cut from pulse-only
controls. Calibrate each score to four alerts per 256 FG controls.
Show TW counts under those cuts and a descriptive comparison at
four TW control alerts. Track control coincidences, and count
spurious third support even when the first pair is correct.

## F65 · Can we keep a good pair when the third carrier is gone?

Follow-up after F64. With continued motion we recovered 168 pairs
versus 130. With reversal or disappearance the same rule recovered
75 or 112. Freeze this comparison before running fresh seeds.

Use the same backgrounds, first two searches and extrapolation.
Calibrate the **pair** alert once on 256 FG pulse-only controls at
four reports. Keep this exact alert set for every method on TW.
Only the choice of frequencies within a report can change. Compare
the original pair, always taking the F64 prediction, and two guards.

1. Change a pair only if the re-ranked prediction's third-visit power
   exceeds the fifth-highest such value in 256 FG trials with a carrier
   on visits one and two and **no carrier** on visit three.
2. Instead require an improvement in total score over the original
   pair plus its blind third power. Calibrate the improvement cut on
   the same FG missing trials for at most four changes.

Keep strict comparisons. Do not use TW cases to choose cuts. Report
pair gains, losses, wrong alerts, changed pairs and supported triples.
For all methods, flag third support using the first guard's power cut.
Test continued motion, stationary, reversal, disappearance, a third
clock slip and an independent third displacement uniform in ±8 bins.
The latter can put power at a misleading location even though the
third signal is present. Retain both pulse controls. The backgrounds
are reused, so this challenges the rule with new injections only.

## F66 · How wide is the parallel-track loss?

After F63 lost every pooled parallel recovery at a separation of
eight bins, freeze a new test. Use the eight F58 evaluation recordings
outside F62. Draw eight fresh placements per recording, including
fractional bins and random drift in ±0.16 Hz/s. Place the weak track
3, 5, 6, 8, 12, 13 or 16 bins to one side of a steady 16× neighbour.
Alternate sides. Repeat with a neighbour silent for the central
four segments. Keep its total energy fixed. Use matched bright-only
controls, a steady weak signal and a two-segment central burst, each
weak injection at energy 128. Share the background and phases across
distances and arms.

Compare pooled reporting with the F63 12-bin penalty and with the
same penalty restricted to five bins, the nominal reach mask margin.
Calibrate on the same F58 training controls. Count a target-free
match under any of the three as ambiguous for all. Measure additional
reports on unique controls separately. Also report the five-bin
rule on F58. This is a follow-up on new placements with reused
recordings and a deliberately favourable drift model. It tests
whether narrowing the penalty preserves resolved signals and
whether any review savings survive.

## F67 · Does the mask follow a second signal into a gap?

Follow-up on the F66 result of 219/448 burst recoveries with a
steady neighbour and 0/448 during its central gap at the pooled cuts.
Reprocess exactly the F66 and F58 signs. For each workunit triggered
by the primary, count the segments whose ±96-bin local maximum is
within one bin of the primary after its drift correction and above
power 12. With at least ten such segments, retain only local maxima
within two bins of that primary when building both secondary masks.
Leave all other searches unchanged. This decision has no access to
the injected truth, burst timing or neighbour label.

Compare masks on segments 7 and 8 (zero based), report changes in
paired weak recoveries, missed targets and extra control reports.
Keep F58 pooled cuts fixed for the direct comparison. Recalibrate on
F58 training controls at the same 21 + 21 extra reports as a second
check. Require unchanged primaries and identical secondary peaks
where masks agree. Preserve disjoint controls for each placement.
Check independent NumPy searches including a gap burst. These are
exploratory replays on the cases that motivated the change.

## F68 · Does anchoring transfer to other backgrounds?

F67 recovered 297 of 448 central bursts on the FG spacing replay.
Freeze the mask, the original F58 pooled cuts and this last transfer
test before measuring on TW1–6. These six backgrounds have been used
for other studies, including F50 and the visit simulations. They
played no part in F66 or the choice of the F67 mask.

Use eight fresh placements per TW workunit, fractional bins and
matched uniform drift in ±0.16 Hz/s as in F66. Repeat at bright
energy ratios 4, 16 and 64. Keep a steady neighbour or give it a
four-segment gap centred on segments 7–8 or 3–4 (zero based).
Use two-segment bursts at 3, 8 and 16 bins from the neighbour.
Put the burst in the gap, or at 7–8 with a steady neighbour.
Include a matching bright-only control for each arm. The gap
position is never supplied to the detector. Report paired changes
at workunit midpoint, additional reports per distinct control,
and sensitivity to removing TW4. Also check location at the
active centre for the earlier burst. No tuning on these outputs.
