# Radio Sky · First decision point

**2 January 2027 · Recommendation for review after F74**

We can stop the exploratory phase here. We set out to learn whether
a second look at archived radio data could reveal signals lost in
processing. We can demonstrate such losses on known inputs and show
where several proposed remedies fail. We cannot yet say how often
those conditions occurred in the survey.

## What would we keep if we stopped today?

| Question | Evidence | Decision |
| --- | --- | --- |
| Can we trace a loss through the historical client? | [Recorded-background replays](fields.md) separate peak selection, early stopping and reporting. The [pulse planning discrepancy](review-brief.md) requires a setting absent from all 22 distinct benchmark payloads checked. | Keep the reproducible cases. Set the planning issue aside unless deployment records show the relevant setting. |
| Can our own detector do better on known targets? | [F74](switch.md) located 122 of 448 injected bursts versus 64, with 58 gains and no lost matches. Additional reports on 224 controls rose from 65 to 69. The trials share four recordings. | Promising enough for one comparison at equal workload. Insufficient grounds to replace a client or reprocess a survey. |
| Can we ask a useful question about real astronomical data? | [F73](parkes-average.md) changed six of 210 profile decisions, all in one subband. The measured pulsars are known. | Keep the [one-page Parkes question](parkes-edge-question.pdf) ready for review. Wait for processing guidance or independent observations before generalising. |
| How many astronomical signals were missed? | [Paired comparisons](impact.md) measure selected tests. The archive sampling frame, historical settings and source population are unresolved. | Leave this unanswered. More injections into the same files cannot supply the missing denominator. |

**The number of findings is a reference system.** The useful outcome
is a decision about what deserves further work. A failed method with
a reproducible counterexample can be a finished result.

## Decision before validation

The [selective rerun proposal](pilot.md) uses the existing comparisons
to nominate the conditional third search first. It asks how often the
method would run on fresh, unmodified observations. The adaptive mask
can wait. This narrower proposal follows the F74 results and requires
independent evaluation. No validation sample has been opened.

## Optional phase 2 · One validation decision

**Does the selected F74 improvement locate more bursts than the original
two-report experimental search when both get the same review budget?**
This comparison concerns our prototype. The historical v8 client
would need a separate comparison.

These proposed limits are open for review before any new trial.

1. Use the two existing methods. Fix the mix of signals, timing,
   foreground controls, exclusions and the original joint success
   rule in advance. Count a match only when the same peak passes
   time, frequency and drift. Make the short-burst breakdown a
   diagnostic. Do not tune the rule on the evaluation sample.
2. Require fresh observing sessions and keep whole dates separate
   for calibration and evaluation. Set both thresholds on calibration
   data to the same budget of additional reports per observing hour.
   Check actual load on independent controls and measure compute time.
   A genuine second line still costs review. Keep noise false alarms
   separate from foreground reports.
3. Before opening the evaluation data, specify the sample size,
   uncertainty calculation by independent observing session and
   affordable runtime. For discussion, five extra joint matches
   per 100 challenges would be a worthwhile effect. This proposed
   threshold is a project choice made after F74.

| Outcome of one frozen evaluation | Action |
| --- | --- |
| Gain meets the agreed practical threshold, its paired 95% interval excludes zero, and review and compute budgets hold | Consider a limited independent replication or an expert methods review. |
| Gain is convincingly too small, reverses, or requires excess review or compute | Shelve this combination and publish the comparison with its failure cases. |
| Suitable recordings are unavailable or too few to decide | Record the uncertainty and pause. Reopen only with materially better evidence. |

There is no automatic second round of tuning. The Parkes question
can proceed independently. A full archive run, a rewrite, new
hardware and a moving-source search remain future choices. The
[motion estimates](motion.md) explain why sky tracking would need
different data from the four files used in F74.

[Research ideas](research.md) · [Evidence register](findings.md) ·
[Project log](log.md)
