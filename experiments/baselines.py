"""Reduce the original code, Vela and client baselines to small test fixtures."""

import argparse
import hashlib
import json
from pathlib import Path

from experiments import replay, report_limits, vela, voyager


def collect(replays, reference):
    old = Path("vendor/analyzeReport.cpp").read_bytes()
    if hashlib.sha256(old).hexdigest() != report_limits.DIGEST:
        raise ValueError("Historical source changed")
    guards = report_limits.guards(old.decode())
    lags = {}
    for name in vela.FILES:
        delay, _ = vela.delays(vela.observation(name, False))
        lags[name] = delay.round(6).tolist()
    files = {}
    prefix = None
    for name in voyager.DIGESTS:
        counts, zero, header, first = voyager.summary(voyager.ROOT/name)
        if prefix is None:
            prefix = (header, first)
        files[name] = dict(counts=counts, zero=zero, same_header_and_prefix=prefix == (header, first))
    runs = {}
    for key, folder, filename, limit in [
            ("standard", replays/"30", "voyager_data_channel_result.sah", 30),
            ("raised", replays/"10000", "voyager_data_channel_unlimited_result.sah", 10000),
            ("reference", reference, "reference_result_unit.sah", 22)]:
        if (folder/"boinc_finish_called").read_text().strip() != "0":
            raise ValueError("Incomplete client run")
        rows = replay.records((folder/"result.sah").read_bytes())
        with (voyager.ROOT/filename).open("rb") as src:
            expected = replay.records(src.read(8*1024**2))[:limit]
        exact, changes, highest = replay.compare(expected, rows)
        runs[key] = dict(count=len(rows), exact=exact, changes=changes, max_abs=highest)
    return dict(guards=guards, lags=lags, supplied=files, replays=runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replays", type=Path, default=Path("out/replay"))
    parser.add_argument("--reference", type=Path, default=Path("out/replay/reference"))
    args = parser.parse_args()
    print(json.dumps(collect(args.replays, args.reference), indent=2, sort_keys=True))
