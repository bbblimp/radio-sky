# F15 · Can common modulation help find a signal?

Freeze this comparison before simulation. Use one second of 256 Hz complex
baseband per trial, independent circular Gaussian noise of mean power 1,
and exactly 16 units of summed signal energy. No dispersion, clipping,
terrestrial interference or residual linear drift. The carrier centre is
uniform on DFT indices 80 through 175. The detector searches the entire
sampled band. Carrier phases and the FM starting phase are uniform.

Compare the strongest single FFT bin with an expanded search that also
tries sinusoidal FM at 3 Hz, modulation index 2, and four equally spaced
modulation phases. For both raw and FM-corrected spectra try single bins
and three equally spaced bins with a spacing of 13 or 19 Hz. Add powers
in triples to allow independent carrier phases. Use negative log null
tail probability to compare one bin with three. Require all three bins
inside the band. Decide by the largest score across all templates. No
parameters are fitted on the test trials.

Calibrate each complete search separately at the 99th percentile on
50,000 noise trials. Check false alarms on 30,000 new noise trials.
Use 20,000 trials per signal class with paired noise, phase and centre
(seed 160153, independent streams for the three splits).

| Signal class | Test |
| --- | --- |
| tone | Unmodulated single carrier |
| fm | Single FM carrier |
| triple | Three unmodulated carriers, 13 Hz apart |
| common | Three carriers with common FM, 13 Hz apart |
| offgrid | Same as common, shifted together by 0.4 bin |
| mismatch | Same as common, 3.5 Hz modulation and 16 Hz spacing, both absent from the bank |

Record threshold crossings anywhere, correct winning centre within half
a bin, and paired gains and losses. A strong sideband can trigger an alarm
even if the centre is wrong. The centre is an evaluation label, not an
input to either method. Compare the search cost in templates. A false
alarm fraction per simulated observation cannot be extrapolated to a
telescope survey without calibrating the full search on real data.
