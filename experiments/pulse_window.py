"""Exploratory header-only replays after two periodic misses in F14."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import sys

from experiments.fg_scores import pulse_match, read, selected
from experiments.fg_trials import OUTPUT, PERIOD, payloads, sources
from experiments.inject import N
from experiments.recordings import change, execute, tag
from experiments.replay import fields

KEYS = ("FG24857", "FG53024", "FG76516")
LOW, HIGH = "2.4857031774266", "7.6516280807473"
ROOT = Path("out/pulse-window")
PLANNER = Path("out/pulse-plan/radio-sky").resolve()


def edits(key):
    yield "original", None, None
    yield "swap", b"true_angle_range", HIGH if key == KEYS[0] else LOW
    if key != KEYS[0]:
        yield "longer", b"pulse_beams", 4


def window_seconds(head, rate):
    angle = float(tag(head, b"true_angle_range"))
    width = float(tag(head, b"beam_width"))
    width *= 1e6 * float(tag(head, b"center_freq")) / float(tag(head, b"center"))
    beams = int(tag(head, b"pulse_beams"))
    return N/rate * min(1., width*beams/angle)


def replay(source, case, data, run, planner):
    original = source.unit(data, peaks=8)
    first = OUTPUT/source.key/case/"full"
    for name, field, value in edits(source.key):
        unit = original if field is None else change(original, field, value)
        folder = first if field is None else ROOT/source.key/case/name
        if run and not planner and field is not None:
            execute(folder, unit)
        if (folder/"work_unit.sah").read_bytes() != unit:
            raise ValueError(f"Input mismatch in {folder}")
        reports, _ = read(folder)
        head = unit.split(b"<data length=")[0]
        angle = float(tag(head, b"true_angle_range"))
        beams = int(tag(head, b"pulse_beams"))
        seconds = window_seconds(head, source.rate)
        if planner and name != "swap":
            trial = ROOT/source.key/case/("plan-"+name)
            if run:
                execute(trial, unit, client=PLANNER)
            alternate, _ = read(trial)
            if ((trial/"work_unit.sah").read_bytes() != unit or
                    "Radio Sky pulse window plan:" not in (trial/"stderr.txt").read_text()):
                raise ValueError("Unexpected planner build or input")
            if beams == 1 and alternate != reports:
                raise ValueError(f"One-beam regression in {trial}")
            for method, records in (("stock", reports), ("plan", alternate)):
                events = {i: fields(r) for i, r in enumerate(records) if r.startswith(b"<pulse>")}
                hits = {i: r for i, r in events.items() if pulse_match(source, r)}
                choices = selected(source.base, [r[1:r.index(b">")] for r in records],
                                   [fields(r)[b"detection_freq"] for r in records])
                yield dict(source=source.key, case=case, beams=beams, method=method,
                           reports=len(records), pulses=len(events), matches=len(hits),
                           first30=len(hits.keys() & set(choices["first"])),
                           spread=len(hits.keys() & set(choices["spread"])),
                           fft_lengths=" ".join(map(str, sorted({int(r[b"fft_len"]) for r in hits.values()}))))
        if planner:
            continue
        pulses = [fields(r) for r in reports if r.startswith(b"<pulse>")]
        yield dict(source=source.key, case=case, edit=name, angle_deg=angle, beams=beams,
                   nominal_s=round(seconds, 6), nominal_cycles=round(seconds/PERIOD, 5),
                   pulses=len(pulses), matches=sum(pulse_match(source, r) for r in pulses))


def comparison(source, run, planner):
    return [row for case, data in payloads(source) if case in ("pulse", "crowd")
            for row in replay(source, case, data, run, planner)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--planner", action="store_true")
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        streams = [s for s in sources() if s.key in KEYS]
        for i, group in enumerate(pool.map(lambda s: comparison(s, args.run, args.planner), streams)):
            if i == 0:
                writer = csv.DictWriter(sys.stdout, group[0].keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerows(group)
