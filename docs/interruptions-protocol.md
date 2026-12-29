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
