# Signal persistence, interference and drift · design before scoring

Starting point is Radio Sky `17ba01a`. These are new challenges on
previously studied data. Keep all misses, control coincidences and failed
checks. Each comparison has its own denominator.

## F23 · Broader modulation search

Use the five earliest FG recordings only for calibration. Evaluate the
other ten FG and four PG streams. Use the upstream reference workunit
as a separate check, new to this modulation experiment. Verify decoded
sample hashes against F18. Use groups of eight successive, non-overlapping
256-sample blocks within each stream. This gives 512 groups per stream.

Reuse the F19 sign restoration and requantisation model. Use RNG seed
[260230, stream index] in chronological FG order, then PG order then
reference. Use 23000 plus index for magnitudes. Draw one centre uniformly
in bins 80–175 and four independent phases per group. Generate each signal
continuously across the group. Normalise each injected group to energy 64
before quantisation, including off-grid cases. Pair all methods with
exactly the same injections and original controls.

Test a tone, one FM carrier and three carriers with common sinusoidal
phase modulation of index 2. For triplets cross rates of 3 and 3.5 cycles
per block with spacings 13 and 16 bins. Also test random continuous rates
2.4–4.1, gaps 10.5–19.5 and centre offsets ±0.5 bin together, a triangular
phase waveform at 3 cycles and gap 16, and the matched triplet in only
one block (all 64 energy units there). The last case checks the cost
for transients.

Compare a plain FFT, F19's fixed models and a wider bank with rates
2.5, 3, 3.5 and 4, four phases each, unmodified data and all integer
gaps 11–19. Evaluate every eligible bin, taking the best single or
triplet score per bin as in F19. Use one winning bin per group for
comparing detector families. Never give the detector the true bin or
injected parameters.

## F24 · Does requiring repeat evidence help?

Compare three scores for each centre using those same eight blocks.

1. The largest score in any block.
2. The largest minimum of two adjacent block scores at the same bin.
3. The sum of all eight block scores at the same bin.

Select the best centre after combining. Template identity may vary by
block. Count a correct centre within half a bin, including and excluding
matches on the paired control. Report gains and losses against plain
and against the same bank's single best block. Also test two simultaneous
reports using the plain and wide sums at half the candidate budget each,
collapsing duplicate centres.

Set each single-method threshold for 40 reports per 2,560 unmodified
calibration groups. Freeze before evaluating other streams. Report actual
control load by stream. For a descriptive equal-load comparison also
set thresholds on the pooled 7,168 evaluation controls for 112 reports
each, excluding the reference. Do not use this second set for claims of
independent validation. Split before deduplication for the two reports.
Use strict thresholds and record shortfalls from ties or duplicates.
Compare adjacent-block control triggers against one within-stream random
block permutation per evaluation recording (seed 24000 plus index).
These rates concern short groups in selected recordings, separate from
persistence across sky visits.

## F25 · One published interference filter

Apply the [SETI@home back-end paper, §VI.4.1](https://arxiv.org/html/2506.14737v1)
to F20's new 15 FG and F22's 12 PG pairs at primary origin zero.
Flag spikes and Gaussians with FFT length strictly above 32,768 and
absolute reported drift strictly below 0.086 Hz/s. Check the completed
stream and spread, overlap and merged after type limits. Record losses
of individual matching reports and of the last match to a target.
Require the earlier disjoint match test and absence of a control match.
These deliberately short drift runs cannot measure survey prevalence.

## F26 · A real return to a known source

Check the five P595 Vela observations in chronological order. Keep the
F05 rules of at least 10 seconds per row and positive channel weights.
Test a wider common band 1,200.5–1,711.5 MHz at 1 MHz spacing. Require
profile correlation of at least 0.8 with 1,404.5 MHz and lag within
four bins of the expected dispersion curve at DM 67.7, allowing phase
wrap. The curve comes from earlier analysis of the central channels.
Use a quarter-turn displacement of the predicted lag as a negative
control. Require a strict majority of the eligible time rows in a visit,
counting missing channels as unavailable. Report the availability, new
recoveries, losses and repeated recoveries by channel relative to July.
Keep all five dates, including the short September subset.

## F27 · Drift search on the desktop

Compare the same search in NumPy double precision, six-thread FFTW and
CUDA single precision. Use four PG streams with unmodified controls and
continuous, centred-bin tones at 0, +0.06, −0.16 and +0.07 Hz/s. The
last is between trials. Use energy 512, centres drawn from bins 8000–25000
and phase from a uniform turn with seed [260270, PG index]. Restore
magnitudes with seed 27000 plus index. Reference frequency is at the
workunit midpoint. Try 21 drift rates from −0.20 through +0.20 in
0.02 Hz/s steps. Sum power across sixteen consecutive 65,536-point
transforms for each trial. Return peak power and bin per rate. Compare
winners, per-rate bins, scores and recovery within half a bin and
half a rate step. Time warm batches including GPU transfers, excluding
shared reusable plan and coefficient setup. Keep all numerical mismatches.

## F28 · Follow-up after inspecting the F27 comparison

All four halfway injections chose an adjacent drift trial but missed
the correct midpoint bin. Test a two-stage NumPy search. Keep the same
21 coarse trials and scan ±0.02 Hz/s around the strongest trial in
0.00125 Hz/s steps, including that trial, clipped to the original range.
Return the largest score seen across both stages. The spacing is close
to one Fourier bin of residual displacement over a workunit.

Revisit the F27 inputs as exploratory checks. Before running the new
search, specify eight new placements per PG recording. Draw a uniform
continuous midpoint bin from 8000 to 25000, rate from −0.18 to +0.18 Hz/s
and phase from a full turn, in that order using RNG seed [260280, PG
index, placement]. Keep the original energy 512. Restore magnitudes
once per recording with seed 28000 plus PG index. Count gains and losses
using identical acceptance tolerances before and after refinement,
within half a bin and 0.01 Hz/s. Check the same track against each
unmodified control. Report the largest control score and changes in the
winning position. These are localisation tests with no alarm threshold.

## F29 · Follow-up after F23–F24

The expanded bank lost matched signals, and the adjacent test lost
transients. Test one exploratory combination. Allocate one quarter of
the control candidate budget to each of the ordinary FFT sum, fixed bank
sum, wide bank sum and fixed bank peak. Retain each passing centre once.
Leave unused slots empty after deduplication. Compare with each component
at its full budget and with F24's two-branch split. Report all paired
gains and losses. Use frozen calibration (10 per component) and the
descriptive pooled-control cut (28 each). Keep the reference separate.

Revisit the F23–F24 groups. For a separate check on the same backgrounds,
draw fresh phases and centre bins 80–175 plus uniform offsets ±0.5.
Generate three-carrier signals with modulation rates uniform in 2.4–4.1,
gaps in 10.5–19.5, total energy 64 and duration 1, 2, 4 or 8 blocks with
a uniform valid start. Use seed [260290, stream index] for the centre
bin, offset, phases, rate, gap and starts in duration order, and 29000
plus index for magnitudes. Keep the continuous parameters identical
across the four durations. This is a conditional sensitivity comparison.
It cannot independently verify the threshold calibration or establish
a population mixture of sky sources.

## F30 · Follow-up on Parkes subband edges

In F26, four of the five never-matching channels were the final 1 MHz
channel of successive 128 MHz receiver subbands. This observation motivated
the test. Exclude all five subbands touched by F26. Use the other 21
(zero-based indices 0–2 and 8–25 starting at 704 MHz), on the same five
dates. Compare the last channel to the preceding channel and to a nearby
interior channel 8 MHz inward. Repeat at the lower edge. Use a local
reference channel at offset 63.5 MHz from each subband's lower boundary.
Keep the F26 correlation, wrapped dispersion and row criteria. Require a
valid reference. Track unusable data and report per-band variation,
including subbands where neither member passes. A subband and date is a
pair. Multiple dates and bands are correlated. This checks a recurring
pattern and cannot by itself identify an instrumental cause.
