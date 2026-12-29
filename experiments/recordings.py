"""Load six pinned SETI workunits and run bounded, local v8 comparisons."""

import argparse
import csv
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from experiments.inject import CLIENT, N, armour, pack, unarmour, unpack
from experiments.replay import ROOT, compare, fields, records

DYNAMIC = Path("vendor/seti-boinc/tags/seti_boinc/MultiBeam_v8.19_Windows_GPU/AKv8/client/DynWUs")
HASHES = {
    "PG0009": "c980e90af3d4c18f1f7cc1b3558ea88cdf51253130e4dc52c7415ce3dcf9e31f",
    "PG0395": "15c3d7c0543df3c0ecc5afa7793375fefc4630eb48d55b938d59089c7c1ea4fd",
    "PG0444": "77340cba74b2fe6254dbcbb462b46f5239600cd6e9a9d80e9298dcdd427fb38b",
    "PG1327": "27bddf5e8485b8b7cca6e7b63aba8054fc5a13ff8b59d9189aea4cb2e27e102f",
    "carrier": "dda8af02998f42b5b2c234dbc5b3522aa87fb2389448f2e52037d15fcf578c8f",
    "data_channel": "bcc81bc41ffe8da8e6fd3f0058b85c367a74fbb014ffd4129d721cee956e0423",
}
LIMIT = 300000
CUT = 0.98159883
# Last two consumed bytes of the upstream reader on these two GBT files only.
CLIENT_TAIL = bytes([220, 67])


def tag(header, name):
    return re.findall(rb"<" + name + rb">([^<]+)</" + name + rb">", header)[-1]


def change(header, name, value, expected=1):
    new, n = re.subn(rb"<"+name+rb">[^<]+", b"<"+name+b">"+str(value).encode(), header)
    if n != expected:
        raise ValueError(f"Unexpected count for {name!r}")
    return new


def encode4(samples):
    """Two bits per component, real high, imaginary low, adjacent bytes swapped."""
    if samples.ndim != 1 or samples.size % 4:
        raise ValueError("Need groups of four complex samples")
    cuts = [-CUT, 0, CUT]
    code = 4*np.searchsorted(cuts, samples.real, side="right")
    code += np.searchsorted(cuts, samples.imag, side="right")
    packed = (code[::2] + 16*code[1::2]).astype(np.uint8)
    return armour(packed.reshape(-1, 2)[:, ::-1].ravel())


def restore4(raw, rng):
    """Draw unit-normal amplitudes conditional on each observed quantisation bin."""
    if not len(raw) or len(raw) % 2:
        raise ValueError("Need complete pairs of bytes")
    packed = raw.reshape(-1, 2)[:, ::-1].reshape(-1, 1)
    codes = ((packed >> np.array([0, 4])) & 15).ravel()

    def draw(code):
        outer = (code == 0) | (code == 3)
        amplitude = abs(rng.standard_normal(code.size))
        rejected = np.flatnonzero((amplitude >= CUT) != outer)
        while len(rejected):
            amplitude[rejected] = abs(rng.standard_normal(len(rejected)))
            rejected = rejected[(amplitude[rejected] >= CUT) != outer[rejected]]
        return np.where(code >= 2, amplitude, -amplitude)

    return draw(codes >> 2) + 1j*draw(codes & 3)


@dataclass
class Recording:
    key: str
    header: bytes
    payload: bytes
    bits: int
    base: float
    rate: float
    jd: float

    @classmethod
    def load(cls, key):
        path = (DYNAMIC / f"{key}_v7.wu" if key.startswith("PG") else
                ROOT / f"voyager_{key}_wu.sah")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != HASHES[key]:
            raise ValueError(f"Unexpected source file {path}")
        header, rest = data.split(b"<data length=", 1)
        length, payload = rest.split(b">", 1)
        payload = payload.split(b"</data>")[0]
        bits = int(tag(header, b"bits_per_sample"))
        if int(length.split()[0]) != len(payload) or int(tag(header, b"nsamples")) != N:
            raise ValueError("Unexpected sample or text length")
        return cls(key, header, payload, bits, float(tag(header, b"base")),
                   float(tag(header, b"sample_rate")), float(tag(header, b"time_recorded_jd")))

    def explicit_payload(self, tail=CLIENT_TAIL):
        if self.bits == 2:
            return self.payload
        raw = unarmour(self.payload)
        if self.bits != 4 or len(raw) != N//2-2 or len(tail) != 2:
            raise ValueError("Unexpected Voyager payload length")
        return armour(np.concatenate([raw, np.frombuffer(tail, np.uint8)]))

    def restore(self, seed):
        rng = np.random.default_rng(seed)
        data = self.explicit_payload()
        if self.bits == 2:
            x = unpack(data, N)
            x.real *= abs(rng.standard_normal(N))
            x.imag *= abs(rng.standard_normal(N))
        else:
            x = restore4(unarmour(data)[:N//2], rng)
        if len(x) != N or self.encode(x) != data:
            raise ValueError("The uninjected samples did not round-trip")
        return x

    def encode(self, x):
        return pack(x) if self.bits == 2 else encode4(x)

    def unit(self, data, cap=LIMIT, peaks=1, short=True):
        header = change(self.header, b"max_signals", cap)
        if short:
            header = change(header, b"chirp_limit", 0.08, 2)
            header = change(header, b"spikes_per_spectrum", peaks)
        return (header + f'<data length={len(data)} encoding="x-setiathome">'.encode()
                + data + b"</data>\n</workunit>\n")


def execute(folder, unit, client=CLIENT):
    folder.mkdir(parents=True, exist_ok=False)
    (folder/"work_unit.sah").write_bytes(unit)
    subprocess.run(["/usr/bin/time", "-o", "cost.csv", "-f", "%e,%U,%S,%M",
                    client, "-standalone", "-v", "0"], cwd=folder, timeout=300, check=True)
    if (folder/"boinc_finish_called").read_text().strip() != "0":
        raise ValueError(f"Client failed in {folder}")
    print(folder, file=sys.stderr, flush=True)


def tail_checks(root, run):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "cap", "replacement", "exact", "power_changes", "freq_changes",
                     "time_changes", "drift_changes", "changed_freq_record", "max_freq_difference_hz"))
    for key in ("data_channel", "carrier"):
        source = Recording.load(key)
        for cap in (30, 10000):
            sets = []
            for label, data in [("original", source.payload), ("explicit", source.explicit_payload()),
                                ("alternate", source.explicit_payload(bytes([0x66, 0x99])))]:
                folder = root/key/str(cap)/label
                if run:
                    execute(folder, source.unit(data, cap, short=False))
                if (folder/"boinc_finish_called").read_text().strip() != "0":
                    raise ValueError(f"Run failed in {folder}")
                rows = records((folder/"result.sah").read_bytes())
                if len(rows) != cap:
                    raise ValueError(f"Unexpected count in {folder}")
                sets.append(rows)
            for label, observed in zip(("explicit", "alternate"), sets[1:]):
                exact, changes, maximum = compare(sets[0], observed)
                moved = [i for i, (a, b) in enumerate(zip(sets[0], observed), 1)
                         if a != b and fields(a)[b"detection_freq"] != fields(b)[b"detection_freq"]]
                writer.writerow((key, cap, label, exact, changes.get("peak_power", 0), len(moved),
                                 changes.get("time", 0), changes.get("chirp_rate", 0),
                                 " ".join(map(str, moved)), round(maximum.get("detection_freq", 0), 6)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("out/tails"))
    args = parser.parse_args()
    tail_checks(args.output, args.run)
