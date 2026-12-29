# Interruptions, changing drift and a fixed review budget

Start at `e42d715`. Commit F43–45 before measuring the outcomes.
Use the [15 FG recordings](fg.md) in key order with the five earliest by
Julian date reserved for calibration and ten later recordings for
evaluation. They have appeared in earlier work. Do not infer archive
prevalence or treat reuses as independent visits.

## F43 · When does a quadratic stop helping?

Use the F37 parameter draws with default_rng([260430, index, placement]),
eight placements per FG recording, and restore with 43000 + index.
Use the sign of the last draw to orient the additional motion. Both
tones share their frequency at the midpoint of the 107.37 s observation.
Add a straight weak tone (energy 128) and vary the neighbour (energy
2048). Normalise each envelope to the same total energy before sign
quantisation. A gap therefore increases power while active. In normalised
time u from −1 to 1, add the following frequency offsets in FFT bins
to the neighbour's linear drift, integrating for continuous phase.

- Straight has no additional motion.
- Curve adds ±12 u². Use it also for the next three cases.
- Centre gap is silent in segments 6–9 of 16, indexed from zero.
- Start gap is silent in segments 0–3.
- Fade uses amplitude 0.1 + 0.9 u².
- Corner adds ±20 |u| to the original straight path.
- Ripple adds ±8 sin(2πu) to the original straight path.

Keep original, weak-only, each bright-only and each paired input.
Start with F42's straight and quadratic masks. Retain F33's primary
gate and F37's strict secondary cut, midpoint and rate tolerance and
paired target-free coincidence check. Score only weak recovery. Record
extra reports and fit availability, including on the controls.

## F44 · Estimate positions separately in time

Compare F43 with two segment methods. Use the F42 peak within ±32 bins
of the first report in each of its 16 drift-corrected spectra. Above 12
units of power, exclude its offset shifted by the residual drift for
that segment with a three- or five-bin margin. Ignore the segment's
mask when the local peak is below or at 12. Fall back to the original
straight three-bin mask if fewer than four segments qualify. Keep
the same primary, drift grid and sum of retained powers. Verify selected
coarse and fine winners separately with double-precision NumPy.

For every method also set one strict secondary cut giving 14 extra
reports on the 280 calibration bright-only inputs. Freeze it across
all seven cases on the remaining 560 controls and corresponding
injections. Use the next ranked score as the cut and check the achieved
load. If scores tie, report any shortfall. Never change the primary
gate. As descriptive checks, compare at 28 extra reports on the 560
evaluation controls pooled, and four per 80 within each case separately.
These last two comparisons use evaluation controls to set cuts. Neither
is a prospective performance estimate. Keep all four views separately.
Check all methods on the unmodified recordings and synthetic F33 noise
checks, including whether any noise primary qualifies for local masking.

## F45 · Does a burst benefit from a gap?

Use the same weak carrier and energy 128, active only in segments 6–9
or 0–3. Pair each burst with both gap schedules and also run it alone.
Score the full-workunit search without giving it the active interval.
Compare gap aligned with the burst versus gap elsewhere at each fixed
burst time. Include gains and losses and any change in the original
primary recovery. Use only cuts common to both gap cases for this
comparison. The half-bin midpoint rule extrapolates a short early burst
to the middle of the recording. Also report a diagnostic requiring the
estimated frequency within half a bin at the burst centre and the same
rate tolerance. Keep it separate from the primary endpoint.

## F46 · A pulse clock with unknown starting phase

The F09 simulation assumed a perfectly matched carrier. Use the same
FG split as F43 with 128 nonoverlapping blocks of 8192 complex samples
per recording. Restore with 46000 + index, divide by √2, add a
noise-like pulse with 1.2 times the background voltage scale during
one eighth of F08's 89.43 ms cycle, then requantise to signs. The
clock is external and synthetic. Its period is supplied to one search.
Never provide the start phase, carrier frequency or active pulses.

Use default_rng([260460, index]) to draw in order one clock phase per
block in [0,1), fractional carrier bin in [900,3200), and carrier phase
in a full turn. Draw a complex unit-variance Gaussian pulse field, then
independent Bernoulli(0.5) pulse activity and random phases per rotation.
Keep at least one active pulse. Test continuous, on-pulse and half a
cycle later, on-pulse with missing rotations, and on-pulse with phase
reset independently every rotation. Set each injected energy to 48
before quantisation. Omit carrier drift in these short blocks.

Use either full-record FFT power or the largest FFT power in any of
eight equal phase windows, divided by the actual number of contributing
samples. Include a deliberately mistimed clock gaining one rotation
across the block. Also try the maximum of the full score and the
correct-period score minus ln(8). Search all FFT bins. At each
method's own cut count matches within half a bin, removing control
coincidences. Report any alerts separately, including cases where the
winner is displaced by multiples of the pulse frequency, within half
a bin at harmonic orders ±1 through ±4.

Set each strict cut to permit 10 alerts on 640 pulse-only training
blocks. Report transfer to 1,280 pulse-only evaluation blocks and
separately show a descriptive equal-load check of 20 alerts on those
same evaluation controls. Also show load on original sign blocks.
Retain the continuous carrier as a counterexample.

## F47 · Follow the source outside the measurement window

In F43–45 the secondary cut trained on the mixed controls suppressed
every weak target. Several strong peaks reached ±32 bins or disappeared
from that window. Before trying a fix, retain those failures. Add
fresh placements on the same five FG calibration backgrounds, and
evaluate on all four PG recordings (used previously for F41–42).
Use eight placements per FG and 16 per PG. Index FG by original key
and PG by 15 plus position in PG order. Use [260470, index, placement]
and restoration 47000 + index. Keep the F43 cases, bursts, energy,
signs, grid, primary gate, and target and control matching rules.

Compare fit and local5 to the same five-bin segment mask with a
measurement radius of 96 instead of 32 bins. Keep the segment
threshold at 12 (reach12) or reduce it to 8 (reach8). Keep the
four-segment minimum, falling back to straight tracking. Score at
the original cut, the frozen 14/280 calibration budget and a separate
descriptive equal-load comparison at 22/448 evaluation controls.
Check for loss of real burst matches when a wide measurement window
picks up the weak signal as the neighbour fades. Count coincidences
and paired gains and losses. Replay the F33 noise checks.

## F48 · Are the pulse-period offsets a frequency grid effect?

In F46, many reported frequencies fell near integer multiples of
the supplied clock rate away from the injected carrier. Repeat the
experiment with fresh placements using seed [260480, index] and
restoration 48000 + index. Keep the F46 split, clock, controls, energy,
phase gates and matching tolerance in original bins. Compare ordinary
and fourfold zero-padded FFT grids for both whole and gated searches
and the combined rule. Keep the one-rotation error as a negative
control. Recalibrate the maximum for each method and grid. Report
paired changes in correct carriers and counts of harmonic offsets.
Keep phase resets and missed rotations separate. This comparison
changes frequency sampling while fixing the available data duration.

## F49 · Can the two segment thresholds share one slot?

The F47 results suggested threshold 8 helps with continuous carriers
but can lose a burst during a gap. Compare its frozen cut, threshold
12's frozen cut, and a cascade with exactly the same two report slots.
The primary always comes first. Set the threshold-8 branch for seven
extras on the original 280 F47 training controls. Only when that branch
does not pass, allow the threshold-12 branch, setting its cut for seven
more extras among the remaining training controls. Never report both
secondary winners. No tuning on the evaluation scores.

Replay PG separately as an exploratory comparison. For a fresh check
use the ten later FG recordings from F43 with four new placements per
recording, seed [260490, FG index, placement] and restoration seed
49000 + index. Reuse all F43 input types, including burst-only and
target-free controls. Keep the same calibration recordings as F47.
Compare at the original F47 training budget, with unchanged decisions
on the F33 primary. Also count extra reports in the existing F47 noise
replay. Report actual control loads on each evaluation sample, repeated
use of placements, paired losses and gains, and separate burst outcomes.
These are new placements, not unseen sky observations.
