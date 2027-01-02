"""Summarise paired gains and losses. Counts apply only to each listed test set."""

import csv
from pathlib import Path
import sys

from experiments.field_trials import TARGETS

RESULTS = Path("results")


def load(name):
    with (RESULTS/(name+".csv")).open() as source:
        return list(csv.DictReader(source))


def row(finding, comparison, kind, n, earlier, later, gain, loss):
    if (later-earlier != gain-loss or not 0 <= earlier-loss <= n or
            min(n-earlier-gain, gain, loss, earlier, later) < 0):
        raise ValueError("Inconsistent paired counts")
    # Archive estimates require a representative sample for this finding.
    return (finding, comparison, kind, n, n-earlier, n-later, gain, loss, gain-loss,
            round((gain-loss)*100/n, 3), "unestimated")


def paired(finding, name, pairs, population="selected injections"):
    changes = [(int(a) > 0, int(b) > 0) for a, b in pairs]
    return row(finding, name, population, len(changes),
               sum(a for a,b in changes), sum(b for a,b in changes),
               sum(b and not a for a,b in changes), sum(a and not b for a,b in changes))


def comparisons():
    yield paired("F03", "first30 vs 10 Hz", [(r["first30"], r["diverse10"])
                 for r in load("offsets") if r["case"] == "both"])
    for length in [30, 60]:
        group = [r for r in load("search-windows") if int(r["duration_s"]) == length]
        def total(k):
            return sum(round(float(r[k])*int(r["injections"])) for r in group)
        yield row("F04", f"localised {length}s separate vs joined", "simulated injections",
                  sum(int(r["injections"]) for r in group), total("separate_localised"),
                  total("joined_localised"), sum(int(r["localised_joined_only"]) for r in group),
                  sum(int(r["localised_separate_only"]) for r in group))
    matrix = {(r["source"], r["case"], r["mode"]): r for r in load("fields")}
    keys = [(s,c) for s,c,m in matrix if c in TARGETS and m == "one"]
    yield paired("F07", "one vs four peaks", [(matrix[s,c,"one"]["matches"],
                 matrix[s,c,"four"]["matches"]) for s,c in keys])
    yield paired("F07", "chronological vs grouped", [(matrix[s,c,"four"]["filtered_chrono"],
                 matrix[s,c,"four"]["filtered_grouped"]) for s,c in keys])
    clock = {(r["case"], r["seed"], r["cap"]): r["track_matches"] for r in load("pulse-clock")}
    for case in ["aligned", "opposite", "continuous"]:
        yield paired("F08", f"{case} first30 vs full", [(clock[c,s,"30"], clock[c,s,"300000"])
                     for c,s,k in clock if c == case and k == "30"])
    bank = {(r["case"], r["method"]): r for r in load("combined-clock")}
    for case in ["aligned", "opposite", "continuous"]:
        r = bank[case, "combined"]
        yield row("F09", f"{case} whole vs combined", "simulated injections", int(r["trials"]),
                  int(bank[case,"whole"]["accepted"]), int(r["accepted"]),
                  int(r["only_method"]), int(r["only_whole"]))
    yield paired("F10", "with vs without steady tone", [(matrix[s,c,"one"]["first30"],
                 matrix[s,"target","one"]["first30"]) for s,c in keys if c == "pair"])
    offsets = load("new-offsets")
    yield paired("F11", "first30 vs spread", [(r["first30"], r["spread"]) for r in offsets])
    for band in ("near","wide"):
        yield paired("F11", f"{band} grouped vs spread", [(r["grouped"], r["spread"])
                     for r in offsets if r["band"] == band])

    client = load("fg-comparisons")
    indexed = {(r["case"], r["metric"], r["mode"]): r for r in client}
    for r in client:
        if r["mode"] not in ("grouped", "spread", "shift8.5", "shift50"):
            continue
        case, metric = r["case"], r["metric"]
        baseline = indexed[case, metric, "first"]
        yield row("F14", f"{case} {metric} first vs {r['mode']}", "FG injections with paired control",
                  int(r["n"]), int(baseline["positive_only"]), int(r["positive_only"]),
                  int(r["gain_vs_first"]), int(r["loss_vs_first"]))
    for finding, file, population in (("F15", "modulation", "Gaussian injections"),
                                      ("F16", "fg-modulation-summary", "FG sign blocks")):
        outcomes = load(file)
        fft = {r["case"]: r for r in outcomes if r["method"] == "fft"}
        for r in outcomes:
            if r["method"] == "fft" or r["case"] in ("noise", "original"):
                continue
            case = r["case"]
            yield row(finding, f"{case} centre fft vs {r['method']}", population,
                      int(r.get("trials") or r["n"]), int(fft[case]["centres"]), int(r["centres"]),
                      int(r["gained_centres"]), int(r["lost_centres"]))

    plan = {(r["source"], r["method"]): r for r in load("pulse-plan")
            if r["case"] == "pulse" and r["beams"] == "4"}
    yield paired("F17", "four beams 0.5 s stock vs plan",
                 [(plan[k, "stock"]["first30"], plan[k, "plan"]["first30"])
                  for k, method in plan if method == "stock"])
    trials = {(r["source"], r["period_s"], r["method"]): r for r in load("pulse-challenge")}
    for period in ("0.425", "0.8"):
        yield paired("F17", f"four beams {period} s stock vs plan",
                     [(trials[k, p, "stock"]["first30"], trials[k, p, "plan"]["first30"])
                      for k, p, method in trials if p == period and method == "stock"])

    dual = load("dual-search")
    for case in dict.fromkeys(r["case"] for r in dual if r["case"] != "original"):
        def total(policy, key):
            return sum(int(r[key]) for r in dual if r["case"] == case and r["policy"] == policy)
        for mode in ("preserve", "split"):
            yield row("F19", f"{case} centre plain vs {mode}", "PG sign blocks",
                      total(mode, "blocks"), total("plain", "centres"), total(mode, "centres"),
                      total(mode, "gained"), total(mode, "lost"))

            yield row("F19", f"{case} positive-only plain vs {mode}", "PG sign blocks",
                      total(mode, "blocks"), total("plain", "centres") - total("plain", "both"),
                      total(mode, "centres") - total(mode, "both"),
                      total(mode, "positive_gain"), total(mode, "positive_loss"))

    for file, sample in (("overlap-scores", "FG"), ("grid-check", "PG")):
        grid = load(file)
        for origin in ("0", "8.5"):
            for case in (("close", "near", "mixed", "present") if sample == "FG" else ("placements",)):
                hits = {(r["source"], r["case"], r["method"]): r["positive_only"]
                        for r in grid if r["origin"] == origin and
                        (sample == "PG" or r["case"] == case)}
                for mode in ("overlap", "detail", "merged"):
                    finding = "F22" if mode == "merged" or sample == "PG" else "F20"
                    yield paired(finding, f"{sample} {case} origin {origin} spread vs {mode}",
                                 [(hits[s,c,k], hits[s,c,mode]) for s,c,k in hits if k == "spread"])

    yield from follow_up()


def follow_up():
    # F23 and F24 use the same eight-block groups for all methods.
    table = {}
    for r in load("persistence"):
        if r["case"] != "original":
            table.setdefault((r["set"], r["case"], r["method"]), []).append(r)
    for (sample, case, mode), group in table.items():
        bank, rule = mode.split("_")
        refs = []
        if bank == "wide":
            refs.append(("F23", "fixed_"+rule, "fixed"))
        if rule != "peak" and bank != "split":
            refs.append(("F24", bank+"_peak", "peak"))
        if mode == "split_sum":
            refs.append(("F24", "plain_sum", "plain"))
        for finding, base, field in refs:
            before = table[sample, case, base]
            if [r["source"] for r in before] != [r["source"] for r in group]:
                raise ValueError("Unpaired recording")
            yield row(finding, f"{sample} {case} {base} vs {mode}", "eight-block injections",
                      sum(int(r["n"]) for r in group), sum(int(r["positive_only"]) for r in before),
                      sum(int(r["positive_only"]) for r in group),
                      sum(int(r["gain_"+field]) for r in group),
                      sum(int(r["loss_"+field]) for r in group))

    drift = load("drift-filter")
    for sample in ("FG", "PG"):
        for mode in ("full", "spread", "overlap", "merged"):
            yield paired("F25", f"{sample} {mode} before vs after drift filter",
                         [(r["before_positive"], r["after_positive"]) for r in drift
                          if r["source"].startswith(sample) and r["method"] == mode])

    visits = {}
    for r in load("vela-returns"):
        if r["reference"] == "0":
            visits.setdefault(r["date"], {})[r["mhz"]] = int(r["detected"])
    dates = sorted(visits)
    july = visits[dates[0]]
    for date in dates[1:]:
        yield paired("F26", f"July vs {date}", [(july[k], visits[date][k]) for k in july],
                     "Vela channels")
    yield paired("F26", "July vs any of five dates",
                 [(july[k], max(v[k] for v in visits.values())) for k in july], "Vela channels")

    for case in ("zero", "slow", "fast", "offgrid", "new"):
        def success(r, method):
            return int(r[method+"_hit"]) and not int(r[method+"_absent"])
        yield paired("F28", f"{case} coarse vs refined",
                     [(success(r, "coarse"), success(r, "fine")) for r in load("refine-drift")
                      if r["case"].startswith(case)], "drift localisations")

    budget = load("combined-budget")
    combined = {(r["set"], r["case"]): int(r["positive_only"]) for r in budget if r["method"] == "four"}
    for r in budget:
        if r["method"] == "four":
            continue
        label, case = r["set"], r["case"]
        yield row("F29", f"{label} {case} {r['method']} vs four", "eight-block injections",
                  int(r["n"]), int(r["positive_only"]), combined[label, case],
                  int(r["gain_to_four"]), int(r["loss_to_four"]))

    edges = {(r["date"], r["band"], r["edge"], r["steps_in"]): r["detected"]
             for r in load("subband-edges")}
    for side in ("low", "high"):
        for steps in ("1", "8"):
            yield paired("F30", f"{side} edge vs {steps} MHz in",
                         [(v, edges[d,b,e,steps]) for (d,b,e,s), v in edges.items()
                          if e == side and s == "0"], "Vela subband visits")

    yield from validation()


def validation():
    visits = load("parkes-check")
    for source in sorted({r["source"] for r in visits}):
        table = {(r["date"], r["band"], r["edge"], r["steps_in"]): r["detected"]
                 for r in visits if r["source"] == source}
        for side in ("low", "high"):
            for steps in ("1", "8"):
                pairs = [(v, table[d,b,e,steps]) for (d,b,e,k), v in table.items()
                         if e == side and k == "0"]
                yield paired("F31", f"{source} {side} edge vs {steps} MHz in", pairs, "subband visits")

    trials = load("drift-fg")
    for case in ("64", "128", "512", "crowded"):
        yield paired("F33", f"{case} thresholded coarse vs fine",
                     [(r["coarse_positive"], r["fine_positive"]) for r in trials if r["case"] == case],
                     "FG drift placements")

    for name, file, methods, refs in (
            ("F34", "changes", ("fixed", "bounded", "free"), ("fixed", "free")),
            ("F35", "change-penalty", ("fixed", "bounded", "penalty", "variable"),
             ("bounded", "penalty"))):
        groups = {}
        for r in load(file):
            if r["case"] != "original":
                key = r["sample"], r["case"], r.get("bank", "wide")
                groups.setdefault(key, {}).setdefault(r["method"], []).append(r)
        for (sample, case, bank), data in groups.items():
            for method in methods:
                trial = data[method]
                for ref in refs:
                    if ref == method or (ref == refs[1] and method == refs[0]):
                        continue
                    if [r["source"] for r in trial] != [r["source"] for r in data[ref]]:
                        raise ValueError("Missing comparison stream")
                    gain, loss = ("gained_", "lost_") if name == "F34" else ("gain_", "loss_")
                    yield row(name, f"{sample} {case} {bank} {ref} vs {method}", "eight-block injections",
                              sum(int(r["n"]) for r in trial),
                              sum(int(r["positive_only"]) for r in data[ref]),
                              sum(int(r["positive_only"]) for r in trial),
                              sum(int(r[gain+ref]) for r in trial), sum(int(r[loss+ref]) for r in trial))

    extra = load("neighbour-scores")
    for sample, case in dict.fromkeys((r["sample"], r["case"]) for r in extra if r["primary_positive"]):
        yield paired("F36", f"{sample} {case} single vs second allowed",
                     [(r["primary_positive"], r["both_positive"]) for r in extra
                      if (r["sample"], r["case"]) == (sample, case)], "FG drift placements")

    for file, population in (("track-scores", "FG"), ("curve-scores", "PG")):
        data = {}
        for r in load(file):
            if r["energy"] != "0" and r["weak_bin"]:
                key = r["case"], int(r["energy"]), abs(int(r["bend"]))
                data.setdefault(key, []).append(r)
        for (case, energy, bend), sub in data.items():
            finding = "F37" if energy == 256 else "F38"
            description = f"{case} energy {energy}"
            outcomes = ("positive", "both")
            if population == "PG":
                finding, outcomes = "F41", ("positive",)
                description += f" bend {bend}"
            for outcome in outcomes:
                for ref in ("fixed", "narrow", "sweep"):
                    yield paired(finding, f"{description} {outcome} {ref} vs track",
                                 [(r[ref+"_"+outcome], r["track_"+outcome]) for r in sub],
                                 population+" drift placements")

    fitted = {}
    for r in load("fit-scores"):
        if r["energy"] != "0" and r["weak_bin"]:
            key = r["source"][:2], r["case"], r["energy"], abs(int(r["bend"]))
            fitted.setdefault(key, []).append(r)
    for (population, case, energy, bend), sub in fitted.items():
        for ref in ("track", "wide"):
            yield paired("F42", f"{population} {case} energy {energy} bend {bend} {ref} vs fit",
                         [(r[ref+"_positive"], r["fit_positive"]) for r in sub],
                         population+" drift placements")

    positions = {}
    for r in load("edge-distance"):
        if r["alternate"] == "0":
            key = r["source"], r["side"], r["steps_in"]
            positions.setdefault(key, []).append((r["edge_detected"], r["interior_detected"]))
    for (source, side, distance), pairs in positions.items():
        yield paired("F39", f"{source} {side} {distance} MHz in vs reflected", pairs, "subband visits")

    tests = {}
    for r in load("parkes-dm"):
        if r["alternate"] == "0":
            key = r["source"], r["side"], r["steps_in"], r["method"]
            tests.setdefault(key, []).append(r)
    for (source, side, distance, method), group in tests.items():
        totals = [sum(int(r[k]) for r in group) for k in ("n", "original", "header", "gained", "lost")]
        yield row("F40", f"{source} {side} {distance} MHz {method} original vs header DM",
                  "subband visits", *totals)

    from experiments.interruption_analysis import REACH, analyse, comparisons as interruption_pairs, reach_pairs

    for finding, description, before, after in interruption_pairs(analyse()):
        yield row(finding, description, "FG evaluation placements", 80, len(before), len(after),
                  len(after-before), len(before-after))

    yield from clock_comparisons("F46", "pulse-blocks")
    for description, before, after in reach_pairs(analyse(REACH)):
        yield row("F47", description, "PG evaluation placements", 64, len(before), len(after),
                  len(after-before), len(before-after))
    yield from clock_comparisons("F48", "pulse-grid")
    from experiments.shared_slot import comparisons as slot_pairs, study
    for description, n, before, after in slot_pairs(study()[1]):
        yield row("F49", description, "shared-slot placements", n, len(before), len(after),
                  len(after-before), len(before-after))

    from experiments.transfer import comparisons as transfer_pairs, study as transfer_study
    from experiments.visit_scores import comparisons as visit_pairs

    for description, n, before, after in transfer_pairs(transfer_study()):
        yield row("F50", description, "TW placements", n, len(before), len(after),
                  len(after-before), len(before-after))
    for phase in (False, True):
        for finding, description, n, before, after in visit_pairs(phase):
            yield row(finding, description, "paired TW blocks", n, len(before), len(after),
                      len(after-before), len(before-after))

    from experiments import anchor, background_audit, gap, mixture, nearby, order_scores, peak_shapes
    from experiments import spacing, third_scores, uncertain_scores, visit_guard
    from experiments import blind, burst_time, displaced, parkes_average, switch, third_slot

    for finding, name, n, a, b in uncertain_scores.comparisons(uncertain_scores.results()):
        yield row(finding, name, "paired TW blocks", n, len(a), len(b), len(b-a), len(a-b))
    for finding, population, pairs in (
            ("F58", "FG placements", mixture.comparisons(mixture.study()[2])),
            ("F59", "paired TW blocks", order_scores.comparisons(order_scores.results())),
            ("F60", "FG placements across shapes", background_audit.comparisons(background_audit.study())),
            ("F61", "peak threshold checks", peak_shapes.comparisons()),
    ):
        for name, n, a, b in pairs:
            yield row(finding, name, population, n, len(a), len(b), len(b-a), len(a-b))

    for local in (True, False):
        for finding, name, n, a, b in nearby.comparisons(nearby.study(local)):
            yield row(finding, name, "FG injections", n, len(a), len(b), len(b-a), len(a-b))
    for finding, population, pairs in (
            ("F64", "TW triples", third_scores.comparisons(third_scores.results())),
            ("F65", "TW triples", visit_guard.comparisons(visit_guard.results())),
            ("F66", "FG injections", spacing.comparisons(spacing.study())),
            ("F67", "FG injections", anchor.comparisons(anchor.study())),
            ("F68", "TW injections", gap.comparisons(gap.study())),
            ("F69", "FG or TW injections", switch.comparisons(switch.study())),
            ("F70", "FG or TW bursts", burst_time.comparisons(burst_time.study())),
            ("F71", "FG or TW injections", displaced.comparisons(displaced.study())),
            ("F72", "FG or TW injections", third_slot.comparisons(third_slot.study())),
            ("F73", "P595 visit subbands", parkes_average.comparisons(parkes_average.study())),
            ("F74", "PG bursts", blind.comparisons(blind.study())),
    ):
        for name, n, a, b in pairs:
            yield row(finding, name, population, n, len(a), len(b), len(b-a), len(a-b))


def clock_comparisons(finding, file):
    clock = {}
    for r in load(file):
        if r["positive"]:
            clock.setdefault((r["mode"], r["case"], r["method"]), {})[r["source"]] = r
    for (mode, case, method), data in clock.items():
        refs = (method[:-1],) if method.endswith("4") else ("whole", "wrong")
        for ref in refs:
            if method == ref or (ref == "wrong" and method == "whole"):
                continue
            earlier = clock[mode, case, ref]
            if len(data) != 10 or data.keys() != earlier.keys():
                raise ValueError("Incomplete clock test")
            yield row(finding, f"{mode} {case} {ref} vs {method}", "FG pulse blocks",
                      sum(int(r["n"]) for r in data.values()),
                      sum(int(r["positive"]) for r in earlier.values()),
                      sum(int(r["positive"]) for r in data.values()),
                      sum(int(r["gain_"+ref]) for r in data.values()),
                      sum(int(r["loss_"+ref]) for r in data.values()))


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("finding","comparison","population","n","baseline_misses","alternative_misses",
                     "gained","lost","net_gain","net_percentage_points","archive_misses"))
    writer.writerows(comparisons())
