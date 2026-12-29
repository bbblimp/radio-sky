# Follow-up design for independent visits and changing signals

This design starts at Radio Sky `ae60d23`. We used collection indexes
and headers to choose files. Commit the comparisons before reading new
pulse profiles or measuring the algorithms below. Retain failed matches
and both directions of every paired change.

## F31 · Receiver boundaries on two pulsars

Repeat F30 on two separate sets of public Parkes P595 visits. Use the
last five distinct dates found for each source among screened, unused
five-row files with 3,328 channels, 1,024 phase bins, four polarisation
products and no prior dedispersion. In a tie take the earlier file.
This is a convenience sample. These public collection and file IDs
fix the inputs unambiguously.

| Source | Collection / file |
| --- | --- |
| J0835−4510 | 75201/100800036, 75318/101086034, 75749/102059559, 76044/102230083, 76308/102300232 |
| J1644−4559 | 78497/103828649, 79139/104360184, 79282/104660526, 79312/105062124, 79727/105088222 |

Keep the 21 F30 subbands, local reference 63.5 MHz above the lower edge,
strict majority of the first four rows lasting at least 10 s, positive
weights and finite varying samples. Use correlation ≥0.8 and wrapped lag
within four bins. Keep DM 67.7 for Vela. Use 478.8 from the second
source's SUBINT header. Report a quarter-turn control, correlation alone,
eligible exposure, missing data and joined timing/correlation outcomes.
Compare the upper and lower outermost channels with channels 1 and 8 MHz
inward on the same subband and date. Count gains, losses and the number
of dates showing the same direction. Do not pool pulsars.

## F32 · Accelerate both drift stages

Replay all 52 F28 inputs using single precision FFTW on six threads and
CUDA on the RTX 4060. Use F28's rate limits, steps, midpoint frequency and
ties. Compare both winning bins and rates, powers and decisions against
the NumPy F28 outputs. Include input and output transfer, coarse selection
and refinement. Exclude file access, coefficient setup and FFT planning.
Time one warm-up then five runs per input per implementation.

## F33 · Equal calibration load, independent checks

Generate separate sets of 4,096 synthetic workunits of independent
equiprobable complex signs with MT19937 seeds 260330 and 260331.
Set each method's strict threshold on the first set to allow 41 peaks
(about 1%). Freeze both cuts for the second set. Also score refinement at
the old coarse cut. Report alarm counts and binomial Wilson intervals on
synthetic controls, then frozen thresholds on all 15 FG recordings.
These recordings have been used for other tests but are new to this
long drift search. Real recording triggers measure candidate load.

On each FG stream in archive key order restore magnitudes with seed
33000 plus index. Draw eight new placements per recording using
[260332, index, placement], uniform continuous midpoint bin 8000–25000,
rate −0.18 to +0.18 Hz/s and phase in a full turn. Reuse each placement
at energies 64, 128 and 512 before sign quantisation. Add a fourth
challenge at energy 128 with a stationary tone of energy 256 at bin
30000 in both arms. Use F28's half-bin and 0.01 Hz/s tolerances.
Score the same target with and without a threshold and remove matching
control coincidences. Keep the number of candidate slots at one.

## F34 · Changes inside a transmission

Use the same groups, controls, five training and fourteen evaluation
streams and separate reference as F23. Use fresh phases and integer
initial centres 80–175 with seed [260340, index], restoration seed
34000 plus index, and total energy 64 before sign quantisation.
Generate a phase-continuous carrier. Test a tone, steady FM, a modulation
rate switch from 3 to 3.5 cycles per block halfway through, and a
continuous rate ramp from 2.5 to 4. Also test a frequency step of ±4
bins halfway with and without the modulation rate switch, plus steps
at block 2 or 6 and a step of ±7 outside the search. Randomise direction.
Use 256 samples per block, eight blocks and modulation index 2.

Compare a fixed centre sum over the group with a sum allowing an
unknown centre change of up to four bins between the two halves.
Use both plain FFT power and the F23 wide score, optimising over
centres before thresholding. Require both initial and final bins
correct for a track and report initial-only matches separately.
Use the same control pairing and 40 candidates per 2,560 calibration
groups as F24. Also compare equal load using 112 per 7,168 pooled
evaluation controls. This second comparison is descriptive. Include
false steps on steady signals. Treat repeated groups as dependent.

### F34 extra control before scoring

A fixed-centre model cannot represent a true change, and a four-bin
bound cannot represent seven bins. Add an unrestricted pair of winners
(one per half, any separation) at the same control load to distinguish
the effect of limiting the search from this structural difference.
Keep the original two methods and report both endpoints for all three.

## F35 · Limit false steps after seeing F34

The bounded detector often reported a change on a steady FM signal.
Compare fixed, bounded at midpoint, bounded with penalty ln(8), and
bounded with candidate changes after blocks 2, 3, 4, 5 or 6 with penalty
ln(40). Penalise only nonzero changes and prefer the fixed model on ties.
Use the F34 wide bank. Penalties reflect the number of nonzero alternatives
per initial bin and are heuristic. Recalibrate all four methods on
the original training controls to 40 alerts. Keep frozen and pooled-load
comparisons separate. Count wrong steps on steady centres, correct tracks
and the fraction of correct tracks that also localise a real change in time.

Use fresh random draws from seed [260350, index] and restore with 35000
plus index. Draw initial centres 80–175, two phases, two independent
modulation rates 2.4–4.1, transition after block 2–6, direction and integer
jump magnitude 1–4. Generate continuous phase with total energy 64 on
the same backgrounds. Compare steady FM, rate switch alone, switch and
jump halfway, and switch and jump at the random position. Do not provide
the detector with the true change time, rate or frequency.

## F36 · Preserve another candidate in a crowded recording

All 120 F33 crowded runs chose the added interferer. For a follow-up,
keep the original two-stage winner. Only if it clears the frozen fine
threshold, repeat both stages with a circular exclusion of ±160 bins
(about ±24 Hz) around its midpoint frequency in all trial spectra.
This margin covers about half a workunit of residual drift at 0.40 Hz/s.
Keep the second winner if it clears the same threshold. Report separate
candidate load on unmodified, interference-only and synthetic controls.
Test F33's paired inputs and all 4,096 independent synthetic checks.
Replicate the first winner exactly. These are exploratory comparisons.

Before running, add four new placements per FG recording. Draw a stronger
tone with midpoint bin 8000–24000, two independent drifts within ±0.16
Hz/s, two phases in a full turn and a direction using [260360, FG index,
placement]. Use continuous bins. Keep strong and weak energies 256 and
128, restoration seed 36000 plus FG index. Place the weak target at 80,
160 and 800 bins separation, using the same brighter-only control in
each triple. Require F33 tolerances with no control coincidence under
the corresponding method. Include all primary detections and losses.
Do not extrapolate to the archive or rate these follow-ups as independently
confirmed on new sky data.
