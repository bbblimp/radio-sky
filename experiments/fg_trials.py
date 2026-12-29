"""Paired v8 runs on the 15 Arecibo backgrounds in the Lunatics FG set."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess

import numpy as np

from experiments.client_lab import run
from experiments.field_trials import CROWD, signal
from experiments.inject import N, TEMPLATE, tone, unarmour
from experiments.recordings import HASHES, Recording, execute, tag

ARCHIVE = Path("data/lunatics/V8_WU_FGset.7z")
DIGEST = "f591114c96c2caafa2d15cfc47a6d4ba090478807dc38204651360a64e91dc64"
KEYS = tuple("FG"+k for k in (
    "00091", "00134", "01307", "02968", "03853", "04160", "04221", "04317",
    "04465", "09362", "11753", "13462", "24857", "53024", "76516"))
OUTPUT = Path("out/fg")
CASES = ("original", "crowd", "close", "near", "pulse", "mixed")
PULSE_HZ = 4203.33
PERIOD = 0.5


def symbols(data):
    raw = unarmour(data)
    if len(raw) < N//4:
        raise ValueError("Short two-bit workunit")
    return hashlib.sha256(raw[:N//4].tobytes()).hexdigest()


def sources():
    """Check the pinned archive before decoding data in memory. Never extract paths."""
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected FG archive")
    reference = TEMPLATE.read_bytes().split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
    seen = {symbols(reference)}
    seen.update(symbols(Recording.load(k).payload) for k in HASHES if k.startswith("PG"))
    result = []
    for key in KEYS:
        data = subprocess.check_output(["7z", "x", "-so", ARCHIVE, key+"_v8.wu"])
        head, body = data.split(b"<data length=", 1)
        size, payload = body.split(b">", 1)
        payload, end = payload.split(b"</data>")
        if (len(payload) != int(size.split()[0]) or end.strip() != b"</workunit>"
                or int(tag(head, b"nsamples")) != N or tag(head, b"bits_per_sample") != b"2"
                or tag(head, b"max_signals") != b"30" or tag(head, b"max_spikes") != b"8"):
            raise ValueError(f"Unexpected header or length for {key}")
        identity = symbols(payload)
        if identity in seen:
            raise ValueError(f"Repeated background in {key}")
        seen.add(identity)
        source = Recording(key, head, payload, 2, float(tag(head, b"base")),
                           float(tag(head, b"sample_rate")), float(tag(head, b"time_recorded_jd")))
        if source.rate != 9765.625 or any(abs(source.jd-s.jd)*86400 < N/source.rate for s in result):
            raise ValueError(f"Unexpected rate or overlapping time in {key}")
        result.append(source)
    return result


def boundary(key):
    return 1400 + 100*KEYS.index(key)


def crowded(source):
    samples = source.restore(16000 + KEYS.index(source.key))
    t = np.arange(N)/source.rate
    edge = boundary(source.key)
    for hz, drift in (CROWD[0], (edge-1, 0), CROWD[2]):
        samples += 0.16*tone(t, -hz, drift)
    return samples, t


def payloads(source):
    samples, t = crowded(source)
    edge = boundary(source.key)
    yield "original", source.payload
    yield "crowd", source.encode(samples)
    yield "close", source.encode(samples + signal(t, edge+7.25, False))
    target = signal(t, edge+17.25, False)
    yield "near", source.encode(samples + target)
    samples += 0.30*tone(t, -PULSE_HZ)*((t/PERIOD) % 1 < 0.125)
    yield "pulse", source.encode(samples)
    yield "mixed", source.encode(samples + target)


def generate(source, root):
    for case, data in payloads(source):
        folder = root/source.key/case
        execute(folder/"full", source.unit(data, peaks=8))
        run(folder/"spread", source.unit(data, cap=30, peaks=8), "spread")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(lambda source: generate(source, args.output), sources()))
