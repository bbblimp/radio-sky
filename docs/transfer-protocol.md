# Transfer and clock experiments

Plan from `955633e`, after checking file headers, lengths and sample
identities, before measuring any new searches.

## Evaluation sample

Use [testWUs.zip](http://lunatics.kwsn.info/index.php?action=downloads;sa=view;down=18)
from Lunatics. Pin the SHA-256 of the download to
`18f958e9dda937dcac306bb7fb7ca6b3344f5fbb106b2426087348164a887679`.
Check the first 262,144 decoded bytes of each workunit against the
existing reference, PG and FG files. Exclude testWU-7, identical to the
reference. Use testWU-1 through testWU-6 (TW1–TW6), preserving their
declared 1,048,576 complex sign pairs at 9765.625 samples/s. Ignore
surplus bytes. Show sensitivity to omitting TW4, which has 7,682 extra
decoded bytes. Three streams share one date. Distinct benchmark
backgrounds do not provide a random sample of the archive.

## F50 · Do the F49 thresholds transfer?

Use the frozen first and second cuts, priorities and two-report limit
of [F49](interruptions-protocol.md). Use eight placements per new
stream, restoration seed 50000 + workunit number and F37 draws with
default_rng([260500, number, placement]) from placement zero. Keep
weak energy 128 and all seven neighbour shapes. Vary bright energy
over 512, 2048 and 8192 (ratios 4, 16, 64). Preserve original,
weak-only, bright-only and paired controls. At each ratio test a
continuous weak signal and bursts centred on the four-segment central
gap or starting at the beginning of the initial gap. Test two, four
and eight active segments with fixed total energy, leaving the gap
unchanged. The longest burst extends beyond the gap.

Report midpoint localisation within half a bin and 0.01 Hz/s, excluding
paired control coincidences. Score initial bursts separately at their
centres. Record per-shape counts, paired gains and losses, and actual
extra reports. Measure GPU search time, separating primary, measurement
and secondary passes. Assess shared cost counting the second branch
only where the first declines. Keep these timings separate from scores.

## F51 · Can a second view resolve the carrier?

Pair TW1 with TW2, TW3 with TW4, TW5 with TW6. Simulate the same
baseband frequency on two independent backgrounds. These are synthetic
repeat visits, without a claim of matching sky coordinates. Use F48
blocks of 8192 samples, 128 pairs per file pair, the 89.43 ms pulse
noise, one-eighth duty cycle, 1.2 voltage scale, unknown starting
phase, random continuous frequency in bins [900,3200), and a
quarter-bin FFT grid. Draw frequency with default_rng([260510, pair])
using pair numbers 0–2 for calibration and 3–5 for evaluation.
Use the six earliest FG recordings in chronological pairs for
calibration. Restore stream j (zero or one) with 51000 + 2*pair + j.
Use independent random phases and pulse noise per visit with seed
[260511, pair, j]. Requantise to signs. Keep whole, pulse-only and
unmodified controls. Use energy 48 per visit for coherent carriers
on the pulse and half a cycle later, with a continuous counterexample.

For each frequency take the best power over eight phase gates in
each visit. Compare the first visit, the stronger of two visits,
and a sum of their powers at the same frequency. Also compare
whole-block power sums and a deliberately wrong clock gaining one
cycle per block. Each method may issue one report only. Separately
test a delayed coherent signal present only on visit one.

## F52 · What if the phase restarts each rotation?

Keep F51 inputs and add carriers whose phases are independent each
rotation at energies 48 and 192, both on pulse and half a cycle later.
For each trial gate compute the Fourier power within each rotation
separately, sum powers and divide by the total number of contributing
samples. Include partial rotations. Maximise over the eight gates per
frequency, then sum across visits. Include the wrong clock. Compare
to the coherent clock search on the same blocks. Verify the calculation
against direct transforms of individual pulses.

For F51 and F52 calibrate strict thresholds independently for six
alerts per 384 pulse-only calibration pairs. Freeze on TW. As a
descriptive comparison also equalise at six alerts per 384 TW controls.
Use half an original bin for correct carriers. Count harmonic offsets
as in F48. Report a separate coarse frequency measure within half the
inverse nominal gate duration (about 37.5 original bins). Exclude
paired control matches with the corresponding tolerance. Keep per-pair
counts, alert rates, gains and losses. Never count a coarse match as a
precise one. No inference of intentional transmission or archive rates.

## F53 · Refine the clock phase around the winning peak

In F51, 207 of the 369 alerts for persistent delayed carriers landed
at clock offsets at frozen cuts. Test whether a better alignment of
the phase window improves the frequency decision. Use the same pairs
and blocks with new seeds 260530, 260531 and 53000 in place of 260510,
260511 and 51000. Keep the F51 controls, coherent signals and one-visit
case, plus the two lower-energy phase-reset cases. Do not increase
the number of reports.

Start at F51's joint quarter-bin winner. Compare it with local searches
at offsets of −4 through +4 times the clock frequency, each with a
further adjustment of −0.25, 0 or +0.25 original bins. Use the best
of eight phase starts per visit as in F51, or 32 evenly spaced starts,
always keeping the window one eighth of a cycle wide. Add the two
visits' maximised powers at each common frequency. Include both a
fine-phase search restricted to the original frequency neighbourhood
and a fine-phase search including the clock offsets. Search without
using the injected frequency or phase. Score with the same frozen and
descriptive calibration budgets as F51, separately for every method.

## F54 · Skip redundant GPU work

F50 timed both secondary searches on every primary trigger. Both
methods use the same measured peak in each qualifying segment and
differ only in the power required to use it. When the active masks
are identical or both fall back to the straight path, a second pass
is redundant after the first declines. Its report threshold is higher.
Run the same inputs through the actual shared decision with this
shortcut, also omitting the second pass after acceptance by filter 8.
Compare the selected reports against F50 for every trial. Count each
branch, elapsed GPU search time and the corresponding time per hour
of simulated workunits. This is a replay of the same data.
