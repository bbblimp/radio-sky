"""Compare the official paired Voyager 1 result files without loading them into RAM."""

from collections import Counter
import hashlib
from pathlib import Path
import re

ROOT = Path("vendor/seti-boinc/client/test_workunits")
DIGESTS = {
    "voyager_data_channel_result.sah":
        "ddf3505ff1a23f62f42279aed602ef351fc3ceb8e0904f3ce118c65a54072f48",
    "voyager_data_channel_unlimited_result.sah":
        "d80d1e7b17fcde52699edb3db4605ae92b795cfd25925a486a3e6a707935bb98",
}
TAGS = {b"<" + name + b">": name.decode()
        for name in (b"spike", b"gaussian", b"pulse", b"triplet", b"autocorr")}


def normalise(header):
    return re.sub(rb"(<max_(?:signals|spikes|autocorr)>)\d+", rb"\1#", header)


def summary(path):
    digest = hashlib.sha256()
    counts = Counter()
    zero_drift = 0
    header = bytearray()
    prefix = bytearray()
    in_header = True
    active = None
    with path.open("rb") as stream:
        for line in stream:
            digest.update(line)
            if in_header:
                header.extend(line)
                if b"</workunit_header>" in line:
                    in_header = False
                continue
            tag = line.strip()
            if tag in TAGS:
                active = tag
                counts[TAGS[tag]] += 1
                retain = sum(counts.values()) <= 30
            if active:
                if retain:
                    prefix.extend(line)
                if tag.startswith(b"<chirp_rate>"):
                    zero_drift += float(tag.split(b">")[1].split(b"<")[0]) == 0
                if tag == b"</" + active[1:]:
                    active = None
    if digest.hexdigest() != DIGESTS[path.name]:
        raise ValueError(f"Unexpected data in {path}")
    if in_header or active or not counts:
        raise ValueError("Incomplete header or detection record")
    return counts, zero_drift, normalise(header), prefix


def main():
    results = []
    for filename in DIGESTS:
        counts, zero, header, prefix = summary(ROOT / filename)
        results.append((header, prefix))
        print(filename, dict(counts), "total", sum(counts.values()), "zero drift", zero)
    print("Headers equal apart from three limits:", results[0][0] == results[1][0])
    print("First 30 detection records identical:", results[0][1] == results[1][1])


if __name__ == "__main__":
    main()
