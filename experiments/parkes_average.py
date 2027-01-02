"""F73. Dedisperse, then compare weighted channel averages to a disjoint template."""

import argparse
from collections import defaultdict
from statistics import median

import numpy as np

from experiments.dispersion import K_DM
from experiments.parkes_check import BANDS, observations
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


def scores(profiles, weights):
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
    for method, take in zip(METHODS, selection):
        profile = unit(take, method != "uniform")
        yield round(float(profile@ref), 10)
        yield round(float(profile@np.roll(ref, 256)), 10)


def measurements():
    for info, rows, dt in observations():
        dm = metadata(info["file"])[0]
        for band in BANDS:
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
                       round(float(row["TSUBINT"]), 6), *scores(align(profiles, delay), w))


def study():
    rows = read(RESULTS/"parkes-average.csv")
    visits = {r["file"]: (r["source"], r["utc"][:10]) for r in read(RESULTS/"parkes-visits.csv")[:10]}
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true")
    if parser.parse_args().measure:
        emit(HEADER, measurements())
    else:
        emit(SUMMARY, summary(study()))
