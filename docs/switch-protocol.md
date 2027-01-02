# Stress tests after the gap experiment

## F69 · When should a mask follow a moving peak?

We have seen F68. Freeze the F58 pooled cuts and both F67 mask
rules. Try fresh injections on the ten F58 evaluation backgrounds
(four placements each) and six TW backgrounds (eight each). Keep
the samples separate in the summaries. These workunits have
supported earlier experiments. Count each placement once per arm
and each shared control once. Do not infer archive prevalence.

Each placement draws one main track with drift uniform in ±0.06 Hz/s.
Its energy is 16 times the target energy of 128 before sign quantisation.
A four-segment interval starts at a random quarter segment from
0 through 12. Compare a steady track with six changes.

- A gap removes the main signal for this interval and preserves total energy.
- A phase-continuous excursion shifts it by 16 bins and back.
- Two successive hops shift it by 16 and then −16 bins relative to its original path.
- A triangular frequency excursion reaches 16 bins in the middle
  of the interval then returns continuously to the original path.
- A second simultaneous line has four times the target energy,
  parallel and 12 bins from the main line.
- A second simultaneous line crosses the first at the interval
  centre with a relative drift of 0.08 Hz/s, at the same 4× energy.

Alternate directions. Add a weak signal on the opposite side,
eight or sixteen bins from the main line at the interval centre
and 0.035 Hz/s different in drift, with independent phase.
Test continuous emission and two- and four-segment bursts centred
on the interval. Keep a matching foreground-only control per arm.
Compare original and anchored recovery using half a bin at the
workunit midpoint and at the true active centre plus 0.01 Hz/s
in drift. Count matches on either control against neither policy.
For continuous targets use the midpoint. Retain gains and losses.
Count secondary reports on controls. Check how often they agree
with a known shifted line at its active centre or a second bright
line at the midpoint. A match to another injected component can
be a useful report. It still occupies the only secondary slot.

## F70 · Can we find the burst time without its label?

Use anchored secondary reports and the same cuts. Recompute the
16 powers contributing to the reported peak independently and
verify their sum. The time estimator sees only those powers.
Try the strongest adjacent pair and the strongest of all contiguous
two- and four-segment windows scored as (sum − width) / sqrt(width).
Each returns the centre of its selected window. Break ties by
shorter width then earlier time. Do not re-run the frequency search.

On two- and four-segment injections compare a fixed midpoint,
both estimates and the known centre. Report half-bin frequency
and drift matches at the respective times. Separately require
time error ≤ one segment AND a frequency and drift match at the
true centre. Keep missing reports as misses. Exclude placements
with a matching secondary on the paired control at any of the
four evaluation times from all hit counts. Compare estimates on
the main FG placements and report TW separately with the exact
same rules. Count coincident reports, controls and localisation
losses. Do not classify bursts from timing alone. Every steady
line also has a loudest window.

## F71 · Does the displaced power look like the same bright signal?

After F69, the anchored mask issued 48 extra reports in 48 TW
single-jump controls and lost 28/28 previously recovered short
bursts on that arm. Fix two exploratory alternatives on the same
placements. Both start with the F67 ten-segment alignment check.
In the primary frame, examine each of the remaining local maxima
farther than two bins and above power 8. Sum their powers and
divide by the median aligned peak power. Also try summing the
five bins around each displaced peak, normalising by the median
five-bin sum around aligned peaks. With either ratio at least two
use the original mask, otherwise allow anchoring. Apply the choice
separately to each target and control, without truth inputs.
Compare control workload and localisations against both fixed
policies, including at the true burst centre. Keep the original
cuts. This is a replay motivated by failures on these data.

## F72 · A third report for overlapping components

On every F69 input where the anchored primary and reported secondary
both exceed 200, run a third drift search. Mask a corridor of three
bins on either side of each measured straight track including travel
through each segment. Keep the first two reports and offer one more
at the pooled filter 8 cut. Compare to the anchored two reports.
Report the number of extra searches, third reports on foreground-only
controls and paired gains and losses on each arm. Include jumping
controls because one emitter can take both slots. Check both passes
against independent double-precision calculations.

## F73 · Weighting and the Parkes average

F31–40 exposed weaker individual edge profiles. The UWL instrument
paper describes an earlier five-channel exclusion. We have seen the
header metadata. Before scoring averages, compare the recorded weights
with omitting the outer five channels on each side, and with dropping
ten interior channels instead. Use F31's ten named visits, 21 subbands
each, eligible rows of at least ten seconds and file dispersion.
Keep channels 56 through 71 exclusively for a reference profile.
The other 112 channels form the baseline. For the matched-size control
omit indices 24–28 and 99–103. Rotate profiles by the predicted delay
to the subband centre before averaging. Retain the stored weights and
amplitude scales, compare the zero-lag correlation to the disjoint
reference and repeat a quarter rotation away. Count bands exceeding
0.8 in a strict majority of rows and report paired changes in
correlation by date. Also compare uniform weights as a check.
Treat these tests as sensitivity to a processing choice. Audit the
available observation types before claiming a calibration comparison.

## F74 · Transfer to different backgrounds and untrained durations

After F69–73, freeze a final test on PG0009, PG0395, PG0444 and
PG1327, which are separate from FG and TW. Use eight new placements
per workunit with all seven foregrounds, the four-segment interval
and same energies as F69. Draw a new uniform main drift in ±0.06,
random relative drift sign and magnitude 0.02–0.065 Hz/s, and
target separation 6–18 bins. Test one- and three-segment bursts.
The estimator still searches only widths two and four.

Compare original, always anchored and five-bin power choice. For
each mask also try the F72 third slot when both reported scores
exceed 200. The five-bin policy uses the corresponding fixed-mask
run, including the third slot if enabled. No changes to cuts.
Recover per-segment powers for all secondary and third reports.
Require a frequency and drift match at the true centre AND estimated
time within one segment for the primary endpoint. Count frequency
matches at the midpoint and known centre separately. Credit only
secondary and third reports, and exclude coincident control matches
across all methods. Count secondary and third review load on the
224 unique controls. The first two slots must remain unchanged by
adding the third. Report every arm, both durations and workunits.
These PG samples have appeared in earlier work. This is a transfer
check for the present methods, with no claim of survey prevalence.

### F73 follow-up · Which end matters in subband 14?

All six threshold gains occurred in subband 14. On this selected band,
repeat the same calculation omitting only the bottom five channels,
only the top five, and each of those ten channels individually.
Keep the original ten visits and check the alternate 3 December
observation separately. Report all choices. Treat this as diagnosis
of a selected result. It cannot establish the cause or the best mask.
