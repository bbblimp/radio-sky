"""Create local, synthetic 2-bit SETI workunits for a paired interference experiment."""

import argparse
import re
import subprocess
from pathlib import Path

import numpy as np

TEMPLATE = Path("vendor/seti-boinc/client/test_workunits/reference_work_unit.sah")
CLIENT = Path("out/build/seti_boinc").resolve()
RATE = 9765.62
N = 2**20
DRIFT = 0.058


def tone(t, hz, drift=0):
    """Complex carrier with instantaneous frequency hz + drift*t, in Hz."""
    return np.exp(2j * np.pi * (hz*t + 0.5*drift*t*t))


def pack(samples):
    """Client 2-bit convention, adjacent byte swap, then x-setiathome armour."""
    if samples.ndim != 1 or samples.size % 8:
        raise ValueError("Expected whole groups of eight samples")
    symbols = (samples.real >= 0).astype(np.uint8)*2 + (samples.imag >= 0)
    packed = symbols.reshape(-1, 4) @ np.array([1, 4, 16, 64], dtype=np.uint8)
    raw = packed.reshape(-1, 2)[:, ::-1].ravel()
    return armour(raw)


def armour(raw):
    """Wrap a byte vector as newline-delimited SETI text."""
    padded = np.pad(raw, (0, -len(raw) % 3))
    words = padded.reshape(-1, 3).astype(np.uint32) @ np.array([1, 256, 65536], np.uint32)
    codes = ((words[:, None] >> np.arange(0, 24, 6)) & 63) + 32
    text = codes.astype(np.uint8).tobytes()
    return b"\n" + b"\n".join(text[i:i+64] for i in range(0, len(text), 64)) + b"\n"


def unpack(data, n):
    """Recover pairs of signs from a two-bit SETI payload, ignoring tail padding."""
    if n % 8:
        raise ValueError("Expected whole groups of eight samples")
    raw = unarmour(data)[:n//4]
    if len(raw) != n//4:
        raise ValueError("Missing encoded samples")
    packed = raw.reshape(-1, 2)[:, ::-1].ravel().astype(np.int64)
    symbols = ((packed[:, None] >> np.arange(0, 8, 2)) & 3).ravel()
    return (2*(symbols >> 1)-1) + 1j*(2*(symbols & 1)-1)


def unarmour(data):
    """Read all whole sextet groups, including any encoder padding."""
    chars = np.frombuffer(data.replace(b"\n", b""), np.uint8)
    if (chars.size % 4) or np.any((chars < 32) | (chars > 95)):
        raise ValueError("Invalid SETI encoding")
    word = (chars - 32).reshape(-1, 4).astype(np.uint32) @ np.array([1, 64, 4096, 262144], np.uint32)
    return ((word[:, None] >> np.arange(0, 24, 8)) & 255).ravel().astype(np.uint8)


def payload(seed, signal, interference, reference_signs=False, nearby=False):
    rng = np.random.default_rng(seed)
    t = np.arange(N) / RATE
    samples = rng.standard_normal(N) + 1j*rng.standard_normal(N)
    if reference_signs:
        encoded = TEMPLATE.read_bytes().split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
        signs = unpack(encoded, N)
        # Unknown pre-quantisation magnitudes. Preserve the recorded sign sequence.
        samples.real = signs.real * abs(samples.real)
        samples.imag = signs.imag * abs(samples.imag)
    if signal:
        samples += 0.06 * tone(t, RATE/4, DRIFT)
    if interference:
        samples += 0.25 * tone(t, RATE/4 - 40 if nearby else RATE/8)
    return pack(samples)


def workunit(data, cap):
    template = TEMPLATE.read_bytes().split(b"<data length=")[0]
    if template.count(b"<max_signals>30</max_signals>") != 1 or template.count(b"<chirp_limit>") != 2:
        raise ValueError("Unexpected reference workunit limits")
    header = template.replace(b"reference.wu", b"synthetic.wu")
    header = re.sub(rb"<chirp_limit>[^<]+", b"<chirp_limit>0.08", header)
    header = header.replace(b"<max_signals>30", f"<max_signals>{cap}".encode())
    return (header + f'<data length={len(data)} encoding="x-setiathome">'.encode()
            + data + b"</data>\n</workunit>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2401)
    parser.add_argument("--output", type=Path, default=Path("out/inject"))
    parser.add_argument("--reference-signs", action="store_true",
                        help="Use the reference workunit signs with sampled half-normal magnitudes")
    parser.add_argument("--nearby", action="store_true", help="Place the interferer 40 Hz from the target")
    args = parser.parse_args()
    for case, signal, interference in [
        ("both", True, True), ("target", True, False),
        ("interference", False, True), ("noise", False, False)
    ]:
        data = payload(args.seed, signal, interference, args.reference_signs, args.nearby)
        for cap in (30, 300000):
            directory = args.output / str(args.seed) / f"{case}-{cap}"
            directory.mkdir(parents=True, exist_ok=False)
            (directory / "work_unit.sah").write_bytes(workunit(data, cap))
            subprocess.run([CLIENT, "-standalone", "-v", "0"], cwd=directory, check=True, timeout=180)
            print(directory, (directory / "result.sah").stat().st_size, flush=True)


if __name__ == "__main__":
    main()
