# F14 · New workunits, fixed reporting rules

Plan recorded on 29 December 2026 after inspecting headers and checking
sample hashes, before running the clients. Use every member of Richard
Haselgrove's [v8 FG test set](http://lunatics.kwsn.info/index.php?action=downloads;sa=view;down=466)
from the Lunatics archive. Its 15 Arecibo sample streams differ from the
four PG streams and reference file used earlier. Dates come from adapted
benchmark headers. Treat the set as a convenience sample.

Run the frozen stock and spread binaries from revision `6a65076` on each
case. Use eight peaks per spectrum and the shortened 0.08 Hz/s chirp
limits as in F11. Compare the first 30 and offline grouped selection
from completed stock runs with the native spread list. Apply the same
simulated count filter to each (eight spikes and eight autocorrelations).
Reject incomplete runs or a stock result reaching the 300,000 safety cap.
Verify paired workunits differ only in the total cap. Count gains **and**
losses on matched backgrounds. Record full-search misses separately.

For zero-based index i in ascending FG number, restore magnitudes as for
the PG files with seed 16000+i. Let B = 1400 + 100i Hz. Use offsets from
the header base and complex-sample drift signs as in F11.

| Case | Additions to the same background |
| --- | --- |
| original | None |
| crowd | Three tones with amplitude 0.16. Keep the outer two from F11 and put the middle one at B−1 Hz with zero drift. |
| close | Crowd plus target at B+7.25 Hz, initial gap 8.25 Hz |
| near | Crowd plus target at B+17.25 Hz, initial gap 18.25 Hz |
| pulse | Crowd plus a gated carrier at 4,203.33 Hz |
| mixed | Same as near plus the gated carrier |

The target has amplitude 0.06 and sample drift +0.058 Hz/s. The gated
carrier has amplitude 0.30, zero drift and a 0.5 s period, on for the
first eighth of each cycle. It tests periodic reporting, without modelling
an astrophysical pulsar. Positive rescaling of a whole voltage stream
would leave the recorded sign bits unchanged.

Use the original one-bin track test (spike or Gaussian, FFT ≥2,048).
Score close and near against crowd, mixed against pulse. A pulse match
requires a pulse report within 1% of the period and within one bin of
the gated frequency. Compare pulse against crowd and mixed against near.
Report coincident controls, including cases where a target-absent
background also matches. Separately count the extra pulse reports kept
or displaced. On original workunits report candidate load per hour and
the fraction of 750–4,700 Hz covered by one-bin matches. The 15 originals
supply the only independent exposure in this test. We have no truth labels
for natural signals in these recordings.

For a grid sensitivity check, replay the same full reports through
`client/retention.hpp` with the group origin shifted by +8.5 Hz or +50 Hz.
Verify the zero-shift output against the native spread client before
comparing other origins. The 8.5 Hz shift puts the nominal close pair
in one 10 Hz cell. The 50 Hz shift changes the 100 Hz grouping while
leaving the 10 Hz cells unchanged. Keep all offsets even if performance
worsens. Actual reported frequencies have finite resolution.
