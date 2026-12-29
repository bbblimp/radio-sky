# Project log

## 2026-12-29 · Establish the baseline

**Motivation.** A former SETI@home volunteer asked whether modern methods could
make more of existing recordings. We broadened the project to include natural
radio sources, independent checks of known objects and experiments with our
own instruments. The [research plan](research.md) records the hypotheses.

| Work completed | What it establishes | Open question |
| --- | --- | --- |
| [Time overlap](time-overlap.md) | A 60 s event fits entirely inside one window for 54.2% of start phases under the published geometry. | Does splitting alter sensitivity at a fixed false-alarm rate? |
| [Parkes profiles](vela.md) | Two Vela lag curves agree within 0.148 bins RMS. | How much of the curve was imposed during file preparation? |
| [Reporting limits](report-limits.md) | One 2012 copy uses two different equality checks. | Which deployed versions, if any, behave differently at runtime? |

**Decisions.** Work with small public samples before seeking access to the
Arecibo archive. Use simulations with known truth before ranking anomalies.
Keep external source and telescope data out of Git. SkyView remains a feasibility
study. We have not contacted an observatory.

### Next work, in order

- [ ] Match Vela to P595 metadata and identify the classroom conversion. If
  provenance is incomplete, retain phase units and choose a calibrated product.
- [ ] Pin the official SETI@home and BOINC revisions, build the stock client
  and record a reference run with a known workunit.
- [ ] Inject a tone and a burst across block boundaries in continuous noise.
  Keep the original samples, vary start phase, count duplicate detections once
  and calibrate thresholds on independent noise.
- [ ] Repeat with real background, compare runtime and false alarms per hour,
  and release scripts and small derived tables for independent reproduction.
- [ ] Prepare the first technical question for external review when we have a
  validated measurement and a controlled comparison.
