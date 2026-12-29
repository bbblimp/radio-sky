# Close neighbours and a control for the Parkes edge test

Starting point `7da6387`. Freeze this design before inspecting new
recoveries or the intermediate Parkes channels. All observations here
have appeared in earlier experiments. Keep new placements separate from
replays and report both gains and losses. No archive extrapolation.

## F37 · Follow the first peak through each drift trial

Keep F36's primary, two-stage search, one optional second report, strict
F33 fine threshold, and half-bin and 0.01 Hz/s matching rule. Compare
four second searches with the same budget. Use the measured first peak
alone to predict where it falls after each trial drift correction.

1. **Fixed** excludes ±160 bins around its midpoint in every trial (F36).
2. **Narrow** excludes just ±3 bins at the midpoint in every trial.
3. **Sweep** excludes every bin within three bins of any part of its
   predicted path over the full workunit.
4. **Track** skips a bin's power only in the FFT segments where the path
   comes within three bins. Sum the remaining powers with no rescaling.
   Give bins with no usable segments no chance to win.

For the last two use a straight line with slope equal to the first
measured drift minus the trial drift, converted to bins per second.
Include segment boundaries, use circular bin distance and apply the
rule at coarse and fine stages. The three-bin allowance is a heuristic.
The narrow comparison checks whether shrinking the guard suffices.

Replay F36's 60 placements at 80, 160 and 800 bins, all 60 brighter-only
controls, the 15 unmodified FG streams and 4,096 independent F33 noise
checks. Compare the primary and fixed peaks to the saved F36 results.
Check a subset of new GPU peaks with a separate NumPy implementation.

For each of the 15 FG backgrounds in key order restore magnitudes using
37000 + index. For each of eight placements draw from NumPy default_rng
seed [260370, index, placement], in order, a continuous midpoint bin in
[8000, 24000), a common drift in [−0.04, 0.04), drift difference in
[0.16, 0.24) Hz/s, sign ±1, two phases in a full turn and gap sign ±1.
Add and subtract half the signed difference from the common drift to
get the bright and weak drifts. Put the weak target at signed midpoint
offsets of 0, 8, 32 and 80 bins. Also test a parallel pair at 8 bins
using the bright drift for both. The first three gaps guarantee a
crossing, the 80-bin case sometimes crosses. Record actual crossings.

Use energies 256 and 128 before sign quantisation. Score weak alone,
bright alone and paired injections. Count weak matches absent from the
corresponding target-free control and count how often both distinct
signals are localised. Record extra reports, including on controls.
Keep the unmodified and bright-only controls distinct. Repeated trials
share backgrounds and controls. No retuning to equalise secondary load.

## F38 · Test leakage from a much stronger neighbour

Repeat the bright-only, crossing at 8 bins and parallel at 8 bins
cases with bright energy 1024 and 4096, keeping phases, frequencies,
rates and weak energy the same. Compare extra reports on bright-only
controls, coincidences with the absent target and recovery at each
energy. The frozen threshold can admit multiple reports from one
source. Report this cost even if the weak recovery improves.

## F39 · Equal reference distances near Parkes subband boundaries

Re-use the ten named F31 visits and check the alternate scan separately.
Keep the 21 subbands, data cuts, dispersion, lag, quarter-turn control
and strict majority. Measure all steps 0 through 16 MHz inward from
both edges. Reproduce F31's original reference results at 0, 1 and 8.

Changing the test channel also changes its distance to the reference.
To control for the latter, use a second reference at index 31 for the
lower edge and 96 for the upper (zero based). Compare each test channel
with its reflection about that reference within the same subband, row
and date. Both channels are equally far from this reference in MHz.
Report match counts, gains, losses, shape alone and shifted controls.
Compare the outermost channel and the channels 4, 5, 8 and 16 MHz in
with their reflections on each date. No inference of the physical cause
or recommended instrument mask from this diagnostic.

## F40 · Check the file headers after inspecting F39

In an exploratory look at the 11 files we saw constant weights across
each subband of each usable row. The Vela SUBINT DM is also slightly
different from the earlier measured value used in F31. Record the
weight ranges and number of nonuniform 128-channel groups per file,
including all 26 subbands. Check the recorded calibration and RFI
methods. A metadata field alone cannot establish the processing chain.

Before rerunning the profile test, fix a sensitivity comparison. Keep
the 21 F31 subbands and original central reference. Compare F31 with
the exact SUBINT DM at steps 0, 1 and 8. Compare the two F39 channels
using their shared local reference at steps 0, 4, 5, 8 and 16 under
both DM choices. Keep paired changes and the alternate date separate.

## F41 · Does tracking survive a curved neighbour?

After F37–38 we saw the largest advantage of tracking at a shared
midpoint and with the brightest straight neighbour. A narrow guard
sometimes did better at smaller brightness contrasts. Freeze the four
methods, primary gate and cut, and use the four PG recordings in F27
order. They are new to the comparison of guards, previously used for
other experiments. No new noise checks or changes to the detector.

Draw 16 new placements per recording with the F37 parameter distributions,
seed [260410, PG index, placement], restoration 41000 + index. Draw a
final independent ±1 sign. Keep a straight weak target of energy 128
with midpoint gap 0 or 8 bins. Include unmodified and weak-only arms.
Use energy 4096 for the bright neighbour. Add a signed quadratic term
to its instantaneous frequency equal to 0, 1, 4 or 16 bins at the ends,
zero at the midpoint, and integrate to keep continuous phase. Reuse
the same sign for all three bends. Keep a bright-only control for each.

Measure extra reports, coincidences in controls and correct weak
localisations. The bright signal no longer has constant drift. Avoid
using a linear match to classify its physical recovery. A straight
model fitting one part of a curved signal can report it more than once.
Keep zero and eight bins, and all curvature settings, separate.

## F42 · Fit a curve after the F41 failure

F41's 4- and 16-bin bends filled the second slot even on every
bright-only input. Compare the linear track, a linear track with
20 bins of padding instead of three, and an estimated quadratic
track with three bins of padding. Keep the primary, trigger, remaining
power sum, second report gate and scoring unchanged.

In each of 16 segments dechirped at the winning drift, take the
strongest bin within ±32 bins of the winner, wrapping as needed.
Use only segment powers above 12 in noise units. Fit a quadratic
by least squares to the offsets at segment midpoints in normalised
time −1 to 1. Require eight usable segments with at least one in
each outer quarter. Fall back to linear if coverage fails or any
coefficient exceeds 64 bins in absolute value. For each trial mask
the interval between the predicted segment endpoints, adding the
maximum possible deviation from the chord (absolute quadratic
coefficient divided by 256). These are exploratory parameter choices.

Replay F41 separately. Add four new placements per FG recording
with seed [260420, index, placement] and restoration 42000 + index.
Use F41's draws and phases, bends 0, 4 and 16 bins and bright
energies 1024 and 4096, with unmodified, bright-only, and weak-only
controls. Record the number of usable segments and fitted coefficients,
extra reports on the controls and paired weak recoveries. Reuse the
4,096 F33 noise checks to count extra reports. The fit receives only
the samples and measured primary. Do not use true curvature or which
member of a pair won to set the mask.
