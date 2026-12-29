"""Reproduce the PULSE@Parkes Vela phase comparison. Run from the repo root."""

import argparse
import hashlib
from itertools import permutations
from pathlib import Path
from urllib.request import urlopen

import numpy as np

BASE = "https://pulseatparkes.atnf.csiro.au/data_display/"
# Digest of the four numeric fields per sample in channel/bin order.
FILES = {
    "uwl_261210_221035_b2.rf": "24101a52d89b4dbf5732feec01249072e0f86263b75cd3c6d9a9919945cceaee",
    "uwl_260918_022658_b2.rf": "ccaa39938683ec7b516b0409a8f87597fd33623405b14540f5a036fcbabc218d",
}
CHECKS = {
    "uwl_260827_024155_b2.rf": "5ae6eeb7e3a6755b12d566e12267a6853d5b5cbc245132346681ce2ebd8b3186",
    "uwl_260806_043116_b2.rf": "14fc903054f6337164b77138f23d68903ebd012a28468f3fc87a1adcdfbec860",
    "uwl_260729_054842_b2.rf": "bdb7f207985f3e49bc6859194f20437e6651e4bf49a3e0e49208261e7be1dd61",
}
CHANNELS, BINS = 8, 1024


def parse(text, name):
    header, *lines = text.strip().splitlines()
    for field in [name, "J0835-4510", "Nsub: 1", "Nch: 8", "Npol: 1", "Nbin: 1024"]:
        if field not in " ".join(header.split()):
            raise ValueError(f"Missing header field {field}")
    rows = [line.split() for line in lines if line.strip()]
    if len(rows) != CHANNELS * BINS:
        raise ValueError("Incomplete or extra data")
    samples = np.empty((CHANNELS, BINS))
    for index, row in enumerate(rows):
        channel, phase = divmod(index, BINS)
        if len(row) != 4 or list(map(int, row[:3])) != [0, channel, phase]:
            raise ValueError(f"Wrong index or row width at sample {index}")
        samples[channel, phase] = float(row[3])
    if not np.isfinite(samples).all():
        raise ValueError("Non-finite sample")
    canonical = "".join(" ".join(row) + "\n" for row in rows).encode("ascii")
    if hashlib.sha256(canonical).hexdigest() != {**FILES, **CHECKS}[name]:
        raise ValueError(f"Unexpected sample digest for {name}. Check the source version.")
    return samples


def observation(name, download):
    path = Path("data") / (name + ".8channels.txt")
    if path.exists():
        return parse(path.read_text(encoding="ascii"), name)
    if not download:
        raise FileNotFoundError(f"Missing {path}. Use --download to retrieve both observations.")
    with urlopen(BASE + path.name, timeout=45) as response:
        contents = response.read(1_000_000).decode("ascii")
    profiles = parse(contents, name)
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="ascii") as output:
        output.write(contents)
    return profiles


def delays(profiles, ref=-1):
    """Signed lag relative to ref, in bins modulo a single rotation."""
    n = profiles.shape[1]
    centred = profiles - profiles.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(centred, axis=1)
    if np.any(norms == 0) or not np.isfinite(norms).all():
        raise ValueError("Every channel needs a finite varying profile")
    spectra = np.fft.rfft(centred / norms[:, None])
    correlation = np.fft.irfft(spectra * spectra[ref].conj(), n=n)
    k = correlation.argmax(axis=1)
    row = np.arange(len(k))
    left, top, right = (correlation[row, (k + j) % n] for j in (-1, 0, 1))
    if np.any(top <= np.maximum(left, right)):
        raise ValueError("Ambiguous local correlation peak")
    # Vertex of the parabola through the peak and both neighbouring bins.
    offset = 0.5 * (left - right) / (left + right - 2 * top)
    return (k + offset + n/2) % n - n/2, top


def rms(delta):
    return np.sqrt(np.mean(delta ** 2, axis=-1))


def compare(a, b):
    """Compare repeat with first observation and an evenly spaced lag baseline."""
    order = np.arange(len(a))
    linear = np.polyval(np.polyfit(order, a, 1), order)
    # Fix the reference channel. Permute all remaining channel assignments.
    shuffled = np.array(list(permutations(b[:-1])))
    errors = rms(np.column_stack((shuffled, np.full(len(shuffled), b[-1]))) - a)
    return rms(b - a), rms(b - linear), np.count_nonzero(errors <= rms(b - a) + 1e-10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing data from CSIRO")
    parser.add_argument("--plot", type=Path, help="Write the comparison as SVG")
    args = parser.parse_args()
    measurements = []
    for name in FILES:
        profiles = observation(name, args.download)
        lag, peak = delays(profiles)
        alt, _ = delays(profiles, ref=6)
        print(name, "lags (bins)", np.round(lag, 3))
        print(f"  0 vs 7: {lag[0]/BINS:.6f} cycles, min correlation {peak.min():.5f}")
        print(f"  max change via channel 6: {abs(alt - alt[-1] - lag).max():.4f} bins")
        measurements.append(lag)
    error, baseline, count = compare(*measurements)
    print(f"Repeat RMS {error:.4f} bins, linear baseline RMS {baseline:.4f} bins")
    print(f"Assignments at least as close (fixed channel 7): {count} / 5040")
    if args.plot:
        from experiments.vela_plot import plot
        plot(*measurements, args.plot)


if __name__ == "__main__":
    main()
