"""Estimate apparent DM from the calibrated axes in PULSE@Parkes classroom plots."""

import argparse
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np

from experiments.vela import BINS, CHANNELS, FILES, delays, observation, rms

CHART = "https://pulseatparkes.atnf.csiro.au/pulsardistance/measureTimes.php?psr=J0835-4510."
K_DM = 4148.808  # seconds MHz^2 per pc cm^-3


def axes(html, profiles):
    """Match each plotted series to the numeric input before trusting its axes."""
    parts = re.split(r'title:\s*\{text:\s*"([\d.]+)MHz"', html)
    if len(parts) != 1 + 2 * CHANNELS:
        raise ValueError("Expected eight labelled plots")
    frequency = np.array(parts[1::2], dtype=float)
    if not np.array_equal(frequency, np.arange(1348, 1461, 16)):
        raise ValueError("Unexpected channel grid")
    for i, page in enumerate(parts[2::2]):
        points = np.array(re.findall(r"\{x:([^,]+),y:([^}]+)\}", page), dtype=float)
        if points.shape != (2 * BINS, 2):
            raise ValueError("Expected two plotted cycles per channel")
        if not np.array_equal(points[:BINS, 1], profiles[i]):
            raise ValueError(f"Trace mismatch in channel {i}")
        if i == 0:
            dt = points[1, 0]
        if not dt > 0 or not np.allclose(points[:, 0], np.arange(2*BINS)*dt,
                                         rtol=0, atol=1e-12):
            raise ValueError("Time grid mismatch")
    return frequency, dt


def fit(lags, mhz, dt):
    """Fit a free intercept to absorb a common reference phase shift."""
    x = K_DM * (1 / mhz**2 - 1 / mhz[-1]**2)
    dm, intercept = np.polyfit(x, lags * dt, 1)
    return dm, rms(lags - (dm * x + intercept) / dt)


def classroom(name, download):
    profiles = observation(name, download)
    path = Path("data") / (name + ".html")
    if not path.exists() and download:
        with urlopen(CHART + name, timeout=45) as response:
            html = response.read(2_000_000).decode("utf-8")
        axes(html, profiles)
        with path.open("x", encoding="utf-8") as output:
            output.write(html)
    frequency, dt = axes(path.read_text(encoding="utf-8"), profiles)
    return profiles, frequency, dt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Download missing files and plots")
    args = parser.parse_args()
    for name in FILES:
        profiles, frequency, dt = classroom(name, args.download)
        lag, _ = delays(profiles)
        dm, residual = fit(lag, frequency, dt)
        subset = [fit(np.delete(lag, i), np.delete(frequency, i), dt)[0]
                  for i in range(CHANNELS)]
        print(f"{name}: {dt * BINS * 1000:.4f} ms per cycle, lag {lag[0]*dt*1000:.4f} ms")
        print(f"  apparent DM {dm:.4f} pc cm^-3, residual RMS {residual:.4f} bins")
        print(f"  leave-one-out range {min(subset):.4f} to {max(subset):.4f}")


if __name__ == "__main__":
    main()
