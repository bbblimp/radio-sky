"""F73. Dedisperse, then compare weighted channel averages to a disjoint template."""

import argparse
from collections import defaultdict
from itertools import chain
from statistics import median

import numpy as np

from experiments.dispersion import K_DM
from experiments.parkes_check import BANDS, observations, visits as selected_visits
from experiments.parkes_headers import metadata
from experiments.refinement_scores import RESULTS, emit, read

METHODS = ("stored", "uniform", "edges", "interior")
HEADER = ("file", "source", "date", "band", "row", "seconds",
          *(m+s for m in METHODS for s in ("", "_shifted")))
SUMMARY = ("source", "date", "policy", "bands", "before", "after", "gain", "loss",
           "shifted", "higher", "lower", "median_delta")


def masks():
    k = np.arange(128)
    template = (56 <= k) & (k < 72)
    all_data = ~template
    edges = (k < 5) | (k >= 123)
    interior = ((24 <= k) & (k <= 28)) | ((99 <= k) & (k <= 103))
    return template, (all_data, all_data, all_data & ~edges, all_data & ~interior)


def align(profiles, delay):
    """Bring later-arriving channels forward by a fractional number of phase bins."""
    n = profiles.shape[1]
    phase = np.exp(2j*np.pi*delay[:, None]*np.fft.rfftfreq(n))
    centred = profiles-profiles.mean(axis=1, keepdims=True)
    return np.fft.irfft(np.fft.rfft(centred, axis=1)*phase, n=n, axis=1)


CHANNELS = (*range(5), *range(123, 128))
CHECKS = ("stored", "edges", "low", "high", *(f"omit{k}" for k in CHANNELS))
DETAIL = (*HEADER[:6], "alternate", *(m+s for m in CHECKS for s in ("", "_shifted")))


def scores(profiles, weights, detail=False):
    template, selection = masks()
    if (profiles.shape != (128, 1024) or weights.shape != (128,) or
            not np.isfinite(profiles).all() or not np.isfinite(weights).all() or (weights <= 0).any()):
        raise ValueError("Missing channels")

    def unit(take, weighted):
        mean = np.average(profiles[take], axis=0, weights=weights[take] if weighted else None)
        norm = np.linalg.norm(mean)
        if not norm:
            raise ValueError("Flat integrated profile")
        return mean/norm

    ref = unit(template, True)
    methods = METHODS
    if detail:
        k = np.arange(128)
        all_data = selection[0]
        selection = (all_data, selection[2], all_data & (k >= 5), all_data & (k < 123),
                     *(all_data & (k != j) for j in CHANNELS))
        methods = CHECKS
    for method, take in zip(methods, selection):
        profile = unit(take, method != "uniform")
        yield round(float(profile@ref), 10)
        yield round(float(profile@np.roll(ref, 256)), 10)


def measurements(detail=False, alternate=False):
    for info, rows, dt in observations(alternate=alternate):
        dm = metadata(info["file"])[0]
        for band in ((14,) if detail else BANDS):
            use = slice(band*128, (band+1)*128)
            for j, row in enumerate(rows):
                if row["TSUBINT"] < 10:
                    continue
                freq = row["DAT_FREQ"][use].astype(float)
                if not np.array_equal(freq, 704.5+band*128+np.arange(128)):
                    raise ValueError("Channel grid changed")
                def scale(k):
                    return row[k].reshape(4, -1)[:2, use, None].astype(float)
                x = row["DATA"][:2, use].astype(float)
                profiles = (x*scale("DAT_SCL")+scale("DAT_OFFS")).sum(axis=0)
                delay = K_DM*dm*(freq**-2 - freq.mean()**-2)/dt
                w = row["DAT_WTS"][use].astype(float)
                if np.ptp(w) != 0:
                    raise ValueError("F40 weight comparison changed")
                yield (info["file"], info["source"], info["utc"][:10], band, j,
                       round(float(row["TSUBINT"]), 6), *((int(alternate),) if detail else ()),
                       *scores(align(profiles, delay), w, detail))


def study():
    rows = read(RESULTS/"parkes-average.csv")
    visits = {r["file"]: (r["source"], r["utc"][:10]) for r in selected_visits()}
    sizes = {r["file"]: int(r["groups"])//26 for r in read(RESULTS/"parkes-weights.csv")}
    bands = defaultdict(dict)
    for r in rows:
        key = r["file"], int(r["band"])
        idx = int(r["row"])
        if (visits[key[0]] != (r["source"], r["date"]) or idx not in range(4)
                or idx in bands[key] or float(r["seconds"]) < 10
                or any(not -1 <= float(r[m]) <= 1 for m in HEADER[6:])):
            raise ValueError("Invalid observation row")
        bands[key][idx] = r
    if set(bands) != {(f, b) for f in visits for b in BANDS}:
        raise ValueError("Incomplete observation list")
    output = defaultdict(dict)
    for (file_id, band), group in bands.items():
        source, date = visits[file_id]
        if len(group) != sizes[file_id]:
            raise ValueError("Missing subintegrations")

        def match(m):
            return sum(float(r[m]) >= .8 for r in group.values())*2 > len(group)

        for m in METHODS[1:]:
            delta = median(float(r[m])-float(r["stored"]) for r in group.values())
            for epoch in (date, "all"):
                output[source, epoch, m][file_id, band] = (
                    match("stored"), match(m), match(m+"_shifted"), delta)
    return output


def paired(data):
    return [{key for key, v in data.items() if v[i]} for i in range(3)]


def summary(data):
    for key, sample in data.items():
        a, b, shifted = paired(sample)
        delta = [v[3] for v in sample.values()]
        yield (*key, len(sample), len(a), len(b), len(b-a), len(a-b), len(shifted),
               sum(d > 0 for d in delta), sum(d < 0 for d in delta), round(median(delta), 10))


def comparisons(data):
    for (source, date, m), sample in data.items():
        a, b, _ = paired(sample)
        yield f"{source} {date} stored vs {m}", len(sample), a, b
        if m == "edges":
            other = paired(data[source, date, "interior"])[1]
            yield f"{source} {date} interior vs edges", len(sample), other, b


def detail_summary():
    baseline = {(r["file"], r["row"]): r for r in read(RESULTS/"parkes-average.csv") if r["band"] == "14"}
    weights = {r["file"]: r for r in read(RESULTS/"parkes-weights.csv")}
    samples = defaultdict(dict)
    for r in read(RESULTS/"parkes-band14.csv"):
        key = r["file"], r["row"]
        if (r["band"] != "14" or int(r["row"]) not in range(4) or r["row"] in samples[r["file"]]
                or not float(r["seconds"]) >= 10
                or any(not -1 <= float(r[k]) <= 1 for k in DETAIL[7:])):
            raise ValueError("Invalid diagnostic row")
        if r["alternate"] == "0":
            original = baseline.pop(key)
            if any(original[k] != r[k] for k in ("stored", "edges", "stored_shifted", "edges_shifted")):
                raise ValueError("Changed baseline")
        samples[r["file"]][r["row"]] = r
    visits = [*selected_visits(), *selected_visits(True)]
    if baseline or set(samples) != {v["file"] for v in visits}:
        raise ValueError("Incomplete visits")
    for v in visits:
        rows = list(samples[v["file"]].values())
        info = weights[v["file"]]
        if len(rows)*26 != int(info["groups"]):
            raise ValueError("Missing diagnostic subintegrations")
        if any((r["source"], r["date"], r["alternate"]) !=
               (v["source"], v["utc"][:10], info["alternate"]) for r in rows):
            raise ValueError("Wrong observation")

        def passed(m):
            return int(sum(float(r[m]) >= .8 for r in rows)*2 > len(rows))
        yield (v["file"], v["source"], v["utc"][:10], rows[0]["alternate"], len(rows),
               *(passed(m) for m in CHECKS), sum(passed(m+"_shifted") for m in CHECKS))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true")
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    if args.detail and args.measure:
        emit(DETAIL, chain(measurements(True), measurements(True, True)))
    elif args.detail:
        emit(("file", "source", "date", "alternate", "rows", *CHECKS, "shifted"), detail_summary())
    elif args.measure:
        emit(HEADER, measurements())
    else:
        emit(SUMMARY, summary(study()))
