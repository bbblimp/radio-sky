# Findings and individually runnable checks

Use the F-number when referring to a finding. Each test module runs
independently from the repository root with Python and NumPy. For example,

```sh
python3 -m unittest -v tests.findings.test_f08_pulsar
python3 -m unittest discover -s tests -q
python3 -m experiments.impact
```

Mechanism tests build small inputs in memory. Regression tests use small
checked-in tables from larger experiments. The latter can catch a changed
result or calculation. Verifying the original data requires the linked
replay. Neither the test suite nor the impact summary downloads data.

| ID and check | Result and evidence | What to count for a larger study |
| --- | --- | --- |
| [F01 · guards](../tests/findings/test_f01_guards.py) | [One historical copy](report-limits.md) treats equality differently across four reporters. The pinned v8 source is consistent. | Verify deployed versions first. Count results reaching equality and compare downstream decisions by version. |
| [F02 · replay](../tests/findings/test_f02_voyager.py) | [Voyager](voyager.md) and [client replay](client.md) match 30/30 and 9,977/10,000 records exactly. | A compatibility check. Count changed scientific decisions per workunit separately from numerical differences. |
| [F03 · crowding](../tests/findings/test_f03_crowding.py) | [Initial pairs](injection.md) and [16 new targets](offsets.md) disappear in the first 30. The 10 Hz selector recovers all 16. | Sample groups across the full range of interference, including quiet ones. Compare identical injected tracks. |
| [F04 · windows](../tests/findings/test_f04_seams.py) | [Window overlap](time-overlap.md) and [burst simulations](seams.md) show losses and gains at boundaries. | Draw consecutive same-stream pairs, weight by real exposure, sample start times including interiors, count each event once. |
| [F05 · Vela](../tests/findings/test_f05_vela.py) | [Pulse delays](vela.md) and [five dates](p595.md) support a possible axis correction. Processing remains unconfirmed. | Separate Parkes population. Count profiles outside a prespecified timing or dispersion tolerance by processing version. |
| [F06 · end samples](../tests/findings/test_f06_tail.py) | [Both Voyager files](voyager-tail.md) lack four encoded samples. One alternate ending changes a reported frequency. | Audit lengths by format and provenance. Replay paired original and independently verified endings before scoring losses. |
| [F07 · peak and count limits](../tests/findings/test_f07_selection.py) | [Eight peaks](fields.md) recover six crowded targets before the count check and four after grouping and counts. | Score each stage under deployed headers. Count unique injected targets and overlaps between causes. |
| [F08 · pulsar](../tests/findings/test_f08_pulsar.py) | [Pulse reports](clock.md) fill all 30 slots in nine superpositions. | Compare on-pulse, off-pulse and control exposures with known timing. Weight by actual beam overlap for a survey estimate. |
| [F09 · phase search](../tests/findings/test_f09_phase.py) | [Combining phase and whole-record power](clock.md) helps gated signals and hurts continuous tones. | Test an independent timing catalogue and control sky. Match false alarms per observing hour across all trials. |
| [F10 · revisits](../tests/findings/test_f10_revisits.py) | [Removing an added interferer](clock.md) restores four of six targets. A model explores lasting interference. | Draw sky and frequency cells, trace all eligible visits together, count never recovered and recovered twice. |
| [F11 · v8 experiment](../tests/findings/test_f11_client.py) | [Native selector](lab.md) matches 40 offline lists. Spread retains 35/36 new placements after counts. | Compare the two binaries with identical search settings on fresh groups. Include losses of other report types. |
| [F12 · impact](../tests/findings/test_f12_impact.py) | [Paired scoring and sampling](impact.md) reject incomplete draws and track gains and losses. | Method check. No physical loss count applies. |
| [F13 · FFT benchmark](../tests/findings/test_f13_fft.py) | [Five RTX 4060 runs](compute.md) agree on peak locations. Transfers reverse the speed advantage for the shortest transforms. | Timing and numerical check. Evaluate changed rankings and recoveries on matched workunits before estimating any effect on detections. |
| [F14 · FG workunits](../tests/findings/test_f14_fg.py) | [Fifteen new backgrounds](fg.md) reveal false matches near a strong tone and sensitivity to the grouping origin. | Sample adjacent sources across measured interference levels. Count positive-only pairs and test disjoint frequency windows independently. |
| [F15 · common FM](../tests/findings/test_f15_modulation.py) | [Equal-energy simulations](modulation.md) separate alarms anywhere from correct centre recovery. | Class-conditional recovery only. Estimate the prevalence of each signal family before projecting losses. |
| [F16 · sign blocks](../tests/findings/test_f16_signs.py) | [Recorded sign samples](modulation.md) confirm the FM gain and plain-tone loss on ten evaluation streams. | Group by observing session, calibrate on separate data, and measure false alarms after persistence checks. |
| [F17 · pulse planning](../tests/findings/test_f17_windows.py) | [Pulse FFT eligibility](pulse-window.md) changes under a multi-beam setting. The revised planner recovers two periods and misses a third. | Establish deployed beam settings first. Compare moving-beam injections by angle, period, drift and interference. |
| [F18 · beam settings](../tests/findings/test_f18_history.py) | [All 22 distinct example inputs](pulse-window.md) specify one crossing. | Obtain production counts by configuration, version and epoch. Copies and embedded headers cannot establish exposure. |
| [F19 · two candidates](../tests/findings/test_f19_dual.py) | [Second candidate](dual-search.md) adds 1,477 FM centre recoveries and 24 candidates on controls. | Measure persistence at equal review load on separate sessions and count paired coincidences. |
| [F20 · overlapping groups](../tests/findings/test_f20_overlap.py) | [Alternating grids](overlap.md) rescue eight of nine close misses and displace detections on new placements. | Stratify by interference, gap and drift. Include each observation once per comparison. |
| [F21 · CUDA detector](../tests/findings/test_f21_compute.py) | [Both native implementations](dual-search.md) agree with NumPy on all tested winning bins and threshold flags. | Numerical and timing check. Measure changes in candidate decisions on other hardware and near ties. |
| [F22 · reranking](../tests/findings/test_f22_merged.py) | [Merging two lists](overlap.md) gains three and loses one in 12 new placements at the original origin. | Compare both selection stages on fresh sky visits. Repeated placements share backgrounds. |
| [F23 · wider bank](../tests/findings/test_f23_models.py) | [Varying modulation](persistence.md) reveals gains for changed rates and losses on matched templates. | Measure each signal family at fixed control load on new sessions. |
| [F24 · short repeats](../tests/findings/test_f24_persistence.py) | [Adjacent blocks](persistence.md) lose 4,843 earlier burst successes while gaining eight. | Record energy, active duration, coincident matches and block order. |
| [F25 · slow drift filter](../tests/findings/test_f25_filter.py) | [One published rule](drift.md) removes 12,690 matching reports while all 27 targets remain in completed runs. | Count final surviving tracks across the full drift distribution and all filter stages. |
| [F26 · Vela returns](../tests/findings/test_f26_returns.py) | [Five dates](returns.md) recover eight channels missed in July. | Pair available channels within each source and visit. Account for the common reference and duration. |
| [F27 · drift timing](../tests/findings/test_f27_drift.py) | [GPU and native CPU](drift.md) agree with NumPy on 420 peaks. Four halfway injections miss their centre. | Implementation comparison. Measure localisations separately from alarm rates. |
| [F28 · finer drift](../tests/findings/test_f28_refine.py) | [Two-stage search](drift.md) recovers 14 of 15 missed random placements. | Calibrate the increased number of trials on independent controls. Measure wrong-neighbourhood failures. |
| [F29 · shared budget](../tests/findings/test_f29_budget.py) | [Four separate branches](persistence.md) improve burst recovery at a cost for some persistent signals. | Measure total load after deduplication and report paired results separately by duration. |
| [F30 · receiver edges](../tests/findings/test_f30_edges.py) | [Other Parkes subbands](returns.md) show fewer profile matches at upper edges than 1 or 8 MHz inward. | Pair within a subband and epoch. Check processing history and replicate across sources. |
| [F31 · two pulsars](../tests/findings/test_f31_replication.py) | [Ten additional dates](parkes-check.md) show more matches 8 MHz inside both edges. | Pair within each date and subband. Keep pulsars, receiver configurations and alternate visits separate. |
| [F32 · GPU refinement](../tests/findings/test_f32_gpu.py) | [Both drift stages](refined-search.md) agree with NumPy on 52 inputs. | Numerical and timing comparison. No population rate applies. |
| [F33 · noise calibration](../tests/findings/test_f33_thresholds.py) | [Separate cuts](refined-search.md) reduce refined false alarms on independent synthetic noise. | Use independent control visits across receivers and epochs. Score the target separately from any alert. |
| [F34 · changing carrier](../tests/findings/test_f34_changes.py) | [Bounding a frequency step](changes.md) helps recover endpoints within range. | Sample step size, timing and direction. Report initial and joint recovery separately. |
| [F35 · change penalty](../tests/findings/test_f35_penalty.py) | [Requiring extra evidence](changes.md) reduces false jumps and loses some real ones. | Test both localisation and change time against stationary controls. |
| [F36 · second candidate](../tests/findings/test_f36_neighbours.py) | [A separated backup](refined-search.md) gains 62 of 120 crowded targets, with no gain inside the exclusion. | Stratify by gap and relative drift, measure extra reports and retained targets against matched controls. |
| [F37 · following a peak](../tests/findings/test_f37_tracks.py) | [Segment masking](tracking.md) localised both members of 49/120 pairs sharing a midpoint frequency. | Count joint and weak-only recovery across gap, drift, strength and independent observations. |
| [F38 · bright neighbours](../tests/findings/test_f38_brightness.py) | [Narrow fixed exclusions](tracking.md) gave extra reports on all 120 bright-only controls at each higher energy. | Measure extra reports on single sources and weak recovery on matched pairs, by strength. |
| [F39 · reference distance](../tests/findings/test_f39_distances.py) | [Equidistant channels](parkes-check.md) still differed at both edges on every date. | Pair channels within subbands and repeat on new receivers or processing versions. |
| [F40 · channel weights](../tests/findings/test_f40_weights.py) | [Weights](parkes-check.md) were uniform within each of 1,014 subband rows. Using header dispersion changed no selected decisions. | Check processing metadata and compare calibrated and uncalibrated versions of the same observations. |
| [F41 · curved neighbour](../tests/findings/test_f41_curves.py) | [Straight tracking](tracking.md) produced extra reports in all 64 controls at four bins of bend. | Use representative motion, signal strengths and control time to estimate review load. |
| [F42 · fitted curve](../tests/findings/test_f42_fitted.py) | [Quadratic tracking](tracking.md) gained 25 of 60 targets in one curved test and lost one in a straight test. | Include nonquadratic neighbours and incomplete tracks at equal control load on independent sessions. |
| [F43 · interrupted tracks](../tests/findings/test_f43_interruptions.py) | With an initial gap, the [quadratic fit](interruptions.md) fell back to straight tracking on all 80 bright-only controls. | Measure how often the fit lacks coverage at either end. |
| [F44 · segment masks](../tests/findings/test_f44_segments.py) | The five-bin mask recovered [123 of 560](interruptions.md) continuous injections at the original cut and zero with the mixed calibration budget. | Measure the distribution of residual peaks across independent recordings. |
| [F45 · burst timing](../tests/findings/test_f45_gaps.py) | At the original cut a [central gap](interruptions.md) raised central burst recovery from 16 to 77 of 80. | Measure activity windows and keep the reference time fixed for paired comparisons. |
| [F46 · pulse phase](../tests/findings/test_f46_pulse_clock.py) | With a supplied period and [unknown phase](pulse-blocks.md), a clock search recovered 227 of 1,280 delayed carriers at its frozen cut. The mistimed clock recovered zero. | Use measured timing uncertainties and a range of periods and duty cycles. |
| [F47 · measurement radius](../tests/findings/test_f47_reach.py) | A [96-bin radius](interruptions.md) recovered 198 of 448 continuous signals under the frozen budget. It also exposed a loss of short bursts. | Check threshold transfer and burst suppression on new sessions. |
| [F48 · clock offsets](../tests/findings/test_f48_pulse_grid.py) | The [finer grid](pulse-blocks.md) recovered 283 delayed carriers at equal workload, with 484 other alerts near clock offsets. | Test whether repeated observations resolve the carrier ambiguity. |
| [F49 · shared report](../tests/findings/test_f49_shared.py) | [Sharing one extra report](interruptions.md) gained eight central bursts out of 40 over filter 8, losing none. Filter 12 alone recovered two more on balance. | Test on new backgrounds at multiple strengths and measure extra reports per observing hour. |
| [F50 · older recordings](../tests/findings/test_f50_transfer.py) | On [six new backgrounds](transfer.md) the shared rule gave 84, 3 and 49 extra reports on 336 controls at three neighbour strengths. | Estimate the distribution of bright neighbours and their motion before projecting workload. |
| [F51 · two visits](../tests/findings/test_f51_visits.py) | [Combining visits](clock-visits.md) gained 101 delayed carriers and lost 23. When the carrier disappeared the balance reversed. | Include changing frequencies and the probability a source remains active. |
| [F52 · phase resets](../tests/findings/test_f52_rotations.py) | [Adding powers across rotations](clock-visits.md) located 281 of 384 weak delayed carriers coarsely and 15 precisely. | Measure the follow-up cost of each broad frequency candidate. |
| [F53 · clock offsets](../tests/findings/test_f53_phase.py) | [Timing and frequency refinement](clock-visits.md) gained 154 precise identifications and lost 39 at equal workload. | Test unknown periods, drift and different pulse widths. |
| [F54 · redundant searches](../tests/findings/test_f54_shortcut.py) | [Skipping 921 redundant GPU searches](transfer.md) preserved all reports across 3,222 inputs. | Measure the skip rate on a representative mix of primary triggers. |
| [F55 · period uncertainty](../tests/findings/test_f55_uncertainty.py) | Trying [five clock rates](clock-motion.md) raised correct pairs from 138 to 259 of 384 after a one-eighth cycle slip. | Measure the period uncertainty and duty cycle distribution of the sources under study. |
| [F56 · moving carrier](../tests/findings/test_f56_motion.py) | With a [6.375-bin change](clock-motion.md) the four-bin search got 182 first frequencies right and zero complete pairs. | Define a motion range and score every visit separately. |
| [F57 · phase windows](../tests/findings/test_f57_orders.py) | [Denser timing](clock-motion.md) and averaging recovered 283 of 384 pairs versus 249 with the original windows. | Check clock ambiguity across wider ranges of strength and pulse width. |
| [F58 · mixed calibration](../tests/findings/test_f58_mixture.py) | [Pooled thresholds](mixture.md) reduced extras by 268 but lost 210 continuous targets across 1,400 trials. | Estimate the frequency of each type of bright neighbour and retain burst checks. |
| [F59 · independent clock offsets](../tests/findings/test_f59_separate.py) | The [wide search with separate offsets and averaging](clock-motion.md) gained 120 and lost 38 of 384 pairs with uniformly varying motion. | Test a third visit with independent motion constraints. |
| [F60 · pre-existing peaks](../tests/findings/test_f60_background.py) | Of 35 extra reports at 16×, [20 matched an original peak](mixture.md) and zero matched the next recording. | Place targets near the original peaks and quantify losses before considering a veto. |
| [F61 · peak shapes](../tests/findings/test_f61_shapes.py) | [Direct sums](peak-neighbours.md) reproduced both peaks. Of 4,096 noise maxima, 109 reached the stronger score. | Compare search winners on matched recording conditions and independent sky visits. |
| [F62 · exclusions](../tests/findings/test_f62_exclusion.py) | [Excluding prior peaks](peak-neighbours.md) removed 164 recoveries in 2,592 nearby placements and zero in a translated comparison. | Count new target matches separately from paired control coincidences. |
| [F63 · duplicates](../tests/findings/test_f63_duplicates.py) | A [12-bin penalty](peak-neighbours.md) saved four reports on crossings and lost every one of 1,299 parallel recoveries. | Include parallel and crossing trajectories in every filter test. |
| [F64 · third visit](../tests/findings/test_f64_third.py) | [Continued motion](third-visit.md) gave 58 gains and 20 losses in 256 pairs. Reversal gave 10 gains and 65 losses. | Track wrong pairings, missing carriers and actual third support separately. |
| [F65 · revision guard](../tests/findings/test_f65_guard.py) | [Requiring improvement](third-visit.md) recovered 160 of 256 moving pairs versus 128 at identical alert load. | Measure harm under independent or reversed motion. |
| [F66 · parallel spacing](../tests/findings/test_f66_spacing.py) | [Varying separation](gap-bursts.md) showed the filter lost all 448 bursts inside gaps even without the duplicate penalty. | Sweep gap timing, drift mismatch and neighbour strength. |
| [F67 · masking a gap](../tests/findings/test_f67_anchor.py) | [Restricting the mask](gap-bursts.md) to a persistent track restored 297 of those 448 bursts. | Count extra reports when bright tracks jump or fade. |
| [F68 · other recordings](../tests/findings/test_f68_gap.py) | On [six TW backgrounds](gap-bursts.md), the fixed change recovered 452 of 864 gap bursts, up from zero. | Repeat across independent observations and measure losses at both reference times. |
| [F69 · moving peak](../tests/findings/test_f69_switch.py) | [Anchoring](switch.md) recovered 59/96 TW gap bursts but lost all 63 original matches beside a jump. | Count bright-track changes on an independent sample. |
| [F70 · burst timing](../tests/findings/test_f70_time.py) | [Window timing](switch.md) raised joint matches from 18 to 116 in 192 TW steady and gap trials. | Vary duration and test timing errors against shorter tolerances. |
| [F71 · choosing a mask](../tests/findings/test_f71_displaced.py) | [Five-bin power](switch.md) retained the 63 jump matches. Seven of 48 slope controls still generated second reports. | Compare policies at equal review load. |
| [F72 · third track](../tests/findings/test_f72_third.py) | [A third search](switch.md) raised known-centre matches from 16 to 86 of 192 TW bursts among two bright lines. | Vary both line strengths and crossing times. |
| [F73 · profile averages](../tests/findings/test_f73_average.py) | [Omitting both edges](parkes-average.md) added six threshold matches in 210 Parkes subband visits, all in one band. | Check independent dates, processing guidance and calibrated products. |
| [F74 · timing transfer](../tests/findings/test_f74_blind.py) | The [combined search](switch.md) located 122 of 448 PG bursts, up from 64. Only 14 of 224 short bursts matched. | Measure drift uncertainty and keep the same joint criterion. |

The [standalone C++ selector test](../tests/test_retention.cpp) also checks
the cap, spike reservation, ordering and malformed input. See [build commands](lab.md#reproduce).
The [two-grid C++ test](../tests/test_overlap.cpp) checks deduplication,
ordering, ties and fixed non-spike slots [separately](overlap.md#reproduce).
To rebuild [the small baseline fixture](../results/baselines.json), fetch
the historical source and Vela inputs as in the [README](../README.md#run-it-yourself),
run both [client replays](client.md) including `--reference`, then run
`python3 -m experiments.baselines > out/baselines.json`. Use `--replays`
and `--reference` for alternate replay directories.

## Adding a finding

Reserve a stable ID. Keep the smallest reproducer, an expected outcome,
a negative control or counterexample and one independently runnable test.
Link the raw-input provenance and regeneration command. Record units,
software revision, the denominator, paired gains and losses, false alarms,
uncertainty and any selection bias. Add a row to the [impact table](../results/impact.csv)
when paired outcomes exist. State which population and data would allow
extrapolation, or why a miss rate does not apply. Preserve failed cases
when introducing a replacement method.
