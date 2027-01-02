"""F69. Separate active-time recoveries from reports of the bright foreground."""

from collections import defaultdict

from experiments.anchor import pooled, validate
from experiments.interruption_analysis import matches
from experiments.nearby import Comparison, evaluate
from experiments.refinement_scores import RESULTS, emit, read
from experiments.switch_inputs import SECONDS, TW, draw, expected
from experiments.transfer import index

HEADER = ("sample", "arm", "span", "when", "n", "controls", "before_extras", "after_extras",
          "before_raw", "after_raw", "before_coincident", "after_coincident", "excluded",
          "before", "after", "gain", "loss", "before_associated", "after_associated")


def rules():
    return pooled(read(RESULTS/"mixture-scores.csv"))


def component(p, arm, row, branch):
    """Match a secondary to the other line or a flat part of the excursion."""
    if arm == "cross":
        candidates = [(p.second, p.rate+.08*p.side, 0.)]
    elif arm == "parallel":
        candidates = [(p.frequency+12*p.side, p.rate, 0.)]
    elif arm == "jump":
        candidates = [(p.frequency+16*p.side, p.rate, p.time)]
    elif arm == "hops":
        candidates = [(p.frequency+16*p.side*s, p.rate, p.time-s*SECONDS) for s in (1, -1)]
    else:
        return None
    return any(matches(row, {"centre": f, "rate": rate}, branch, 0, t) for f, rate, t in candidates)


def study():
    before, after = (read(RESULTS/(s+"switch-scores.csv")) for s in ("", "anchor-"))
    cases = expected()
    groups = [index(rows, cases) for rows in (before, after)]
    validate(before, after)
    report = rules()
    counts = defaultdict(Comparison)
    association = defaultdict(lambda: [0, 0])
    for (ratio, arm, target, span), group in groups[0].items():
        if target == "none":
            continue
        for who, r in group.items():
            p = draw(*who)
            sample = "TW" if p.key in TW else "FG"
            controls = [g[ratio, arm, "none", 0][who] for g in groups]
            times = {"mid": 0.}
            if span != 16:
                times["active"] = p.time
            for when, time in times.items():
                key = sample, arm, span, when
                entries = [evaluate(g[ratio, arm, target, span][who], ctrl, report, time)
                           for g, ctrl in zip(groups, controls)]
                counts[key].add(r["id"], controls[0]["id"], entries)
                for j, ctrl in enumerate(controls):
                    peaks = report.reports(ctrl)
                    if len(peaks) == 2 and component(p, arm, ctrl, peaks[1]):
                        association[key][j] += 1
    return {k: (v, association[k] if k[1] in ("jump", "hops", "parallel", "cross") else ("", ""))
            for k, v in counts.items()}


def summary(data):
    for k, (counts, companions) in data.items():
        yield *k, *counts.counts(), *companions


def comparisons(data):
    for (sample, arm, span, when), (trial, _) in data.items():
        yield (f"{sample} {arm} {span} segments {when} original vs anchor",
               len(trial.ids), *trial.paired())


if __name__ == "__main__":
    emit(HEADER, summary(study()))
