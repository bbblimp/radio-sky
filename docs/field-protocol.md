# Recorded backgrounds · protocol

We chose these rules before running the new injection matrix. This is an
exploratory replication on a convenience sample. The two Voyager channels
share one observation. All repeated injections into a workunit share the
same measured symbols and the same draw of unknown amplitudes.

Use the four unique Arecibo DynWUs with v7 headers and the two Green Bank
Voyager workunits from the pinned SETI@home tree. Use the original sample
rates, frequency mapping, analysis settings and two- or four-bit encoding
of each. Explicitly complete the four trailing GBT samples with the symbols
read by our upstream build. Draw independent unit-normal coordinates
conditional on each encoded level. Re-encoding the uninjected stream must
return identical symbols. Use seeds 5100–5105 in the manifest order.

As in the earlier simulation, cap both drift searches at 0.08 Hz/s.
The target is a tone of complex amplitude 0.06 with drift +0.058 Hz/s
in complex sample coordinates. Use fixed starting offsets from the header
base, listed in the generator, without looking for favourable results.
The received offset decreases over time. Compare the following cases.

| Case | Contents added to recorded background |
| --- | --- |
| original | Nothing |
| target | Continuous weak tone |
| steady | Stationary amplitude 0.25 at one eighth of sample rate |
| pair | Steady plus continuous target |
| burst | Steady plus target in the middle quarter, doubled amplitude for equal energy |
| crowd | Three amplitude-0.16 drifting tones |
| crowd_target | The same three plus the continuous target |

Run each case at one and four spikes per spectrum, with a total cap of
300,000. Exclude any search that reaches this safety cap from completed
search statistics. Separately run the pair at the actual 30-record cap and
one spike per spectrum for a cost comparison. Use the unmodified v8 binary.

Score the whole search, first 30, and 30 kept with the existing 10 Hz
rule anchored to each subband base. Apply an eight-spike count filter
to the latter in chronological and distinct-frequency-first order.
A target match is a spike or Gaussian with FFT length at least 2,048
within one FFT bin of its track at report time. For the burst require the
reported time within the active quarter. Count cases with one or more
matches and report any matches on the paired target-absent controls.
Use the same scoring on both peak settings. The selector cannot use the
known track. Report client elapsed time, CPU time, memory and output size.

A second diagnostic will measure accidental agreement with unrelated
tracks on target-absent runs. Neither diagnostic supplies enough exposure
to estimate a blind survey false-alarm rate. Keep a record of failures,
including settings where a completed search fails to find the target.
