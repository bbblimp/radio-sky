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
