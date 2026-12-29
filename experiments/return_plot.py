"""Draw the measured Vela channel pattern from F26 without telescope data."""

import csv
from itertools import groupby
from pathlib import Path


def render(rows):
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 460" role="img">',
             '<title>Vela pulse profile matches across five observations at Parkes</title>',
             '<desc>Eight of the thirteen channels missed in July matched on a later date. '
             'The September subset had the fewest matches.</desc>',
             '<rect width="1140" height="460" rx="14" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, s, size=16, anchor="start", colour="#edf7ff"):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
                     f'text-anchor="{anchor}">{s}</text>')

    def box(x, y, w, h, colour):
        items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>')

    ok, missed, ref = "#58d9ca", "#fcad67", "#e2f2ff"
    label(32, 45, "When did Vela’s pulse profile match?", 27)
    label(32, 77, "Parkes   /   2026      •      511 channels tested per visit      •      1 MHz per channel",
          17, colour="#b2cbdc")
    x0, dx = 145, 1.65
    label(1098, 116, "Matched", 15, "end")
    for i, (day, data) in enumerate(groupby(rows, lambda r: r["date"])):
        data = list(data)
        if [float(r["mhz"]) for r in data] != [1200.5+j for j in range(512)]:
            raise ValueError("Invalid frequency order")
        y = 130 + i*44
        colours = [ref if int(r["reference"]) else ok if int(r["detected"]) else missed for r in data]
        label(32, y+22, day[8:]+" "+("Jul", "Aug", "Sep", "Oct", "Nov", "Dec")[int(day[5:7])-7])
        label(1098, y+22, str(colours.count(ok)), 18, "end")
        start = 0
        for colour, run in groupby(colours):
            length = len(list(run))
            box(round(x0+start*dx, 2), y, round(length*dx, 2), 32, colour)
            start += length
    for freq in (1200, 1328, 1456, 1584, 1712):
        x = round(x0+(freq-1200)*dx, 2)
        box(x, 347, 1, 7, ref)
        label(x, 375, str(freq), 16, "middle")
    label(1098, 375, "MHz", 16, "end")
    for x, colour, desc in ((145, ok, "Matched"), (344, missed, "Below the test criterion"),
                            (655, ref, "Reference at 1,404.5 MHz")):
        box(x, 407, 16, 16, colour)
        label(x+26, 421, desc)
    return "\n".join(items+["</g></svg>", ""])


if __name__ == "__main__":
    with Path("results/vela-returns.csv").open() as f:
        print(render(csv.DictReader(f)), end="")
