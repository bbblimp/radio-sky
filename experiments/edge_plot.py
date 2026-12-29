"""Plot upper and lower edge results on the ten named visits using the F31 CSV."""

import csv
from itertools import groupby
from pathlib import Path


def render(data):
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 700" role="img">',
             '<title>Matching pulsar profiles at the edges of 21 Parkes subbands</title>',
             '<desc>For both pulsars and on all ten dates, eight channels inward matched '
             'more often than the outermost channel at both ends.</desc>',
             '<rect width="1100" height="700" rx="14" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif">']
    paper, quiet = "#f6fbff", "#c3d9e7"
    colours = ("#ffb868", "#70adec", "#5adbbe")

    def label(x, y, value, size=16, colour=paper, anchor="start", weight="normal"):
        items.append(f'<text x="{x}" y="{y}" fill="{colour}" font-size="{size}" '
                     f'text-anchor="{anchor}" font-weight="{weight}">{value}</text>')

    def bar(x, y, w, h, fill):
        items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}"/>')

    label(32, 43, "Do pulse profiles match near a subband edge?", 27, weight="bold")
    label(32, 75, "Parkes P595, 2026    /    Number of matching channels out of 21 on each visit", 17, quiet)
    for i, desc in enumerate(("Outermost channel", "1 MHz inward", "8 MHz inward")):
        x = 33+224*i
        bar(x, 97, 15, 15, colours[i])
        label(x+24, 111, desc)
    columns = (("low", 196, "Lower edge"), ("high", 650, "Upper edge"))
    for edge, x, title in columns:
        label(x, 151, title, 18, weight="bold")
        label(x+338, 151, "Counts", 14, quiet)
        for mark in (0, 5, 10, 15, 21):
            label(x+14*mark, 175, mark, 13, quiet, "middle")
    visits = groupby(data, lambda r: (r["source"], r["date"]))
    for i, ((source, date), rows) in enumerate(visits):
        rows = list(rows)
        y = 208 + 42*i + 28*(i//5)
        if i in (0, 5):
            label(32, y-16, source.replace("-", "−"), 17, weight="bold")
        month = ("Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")[int(date[5:7])-6]
        label(44, y+12, f"{date[8:]} {month}", 15, quiet)
        for edge, x, _ in columns:
            for k in (0, 5, 10, 15, 21):
                bar(x+14*k, y-15, 1, 30, "#465e73")
            for j, step in enumerate(("0", "1", "8")):
                group = [r for r in rows if r["edge"] == edge and r["steps_in"] == step]
                if len(group) != 21:
                    raise ValueError("Incomplete subband comparison")
                n = sum(int(r["detected"]) for r in group)
                if n:
                    bar(x, y-13+9*j, 14*n, 7, colours[j])
                label(x+330+j*34, y+5, n, 16, colours[j], "middle", "bold")
    label(32, 676, "Each channel is 1 MHz wide. Counts use the same local reference within each subband.", 15, quiet)
    return "\n".join(items+["</g></svg>", ""])


if __name__ == "__main__":
    with Path("results/parkes-check.csv").open() as f:
        print(render(csv.DictReader(f)), end="")
