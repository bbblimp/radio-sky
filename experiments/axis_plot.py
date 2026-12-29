"""Render a compact comparison of the P595 measurements in results/vela-axes.csv."""
import csv
from datetime import date
from pathlib import Path


def render(rows):
    teal, amber, white, grey = "#56dfcb", "#ffc372", "#ecf4fb", "#afc6d8"
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 440" role="img">',
             '<title>Dispersion measures from the classroom and native profiles at five epochs</title>',
             '<rect width="960" height="440" rx="12" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, label, size=14, fill=white, anchor="start"):
        items.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
                     f'text-anchor="{anchor}">{label}</text>')

    def circle(x, y, fill, r=5):
        items.append(f'<circle cx="{x:.2f}" cy="{y}" r="{r}" fill="{fill}"/>')

    def position(dm):
        return 148 + (float(dm) - 67) * 760

    text(30, 40, "Vela   /   One pulsar, two frequency scales", 23)
    text(930, 40, "P595    •    2026", 15, grey, "end")
    for x, name, colour in [(37, "Classroom axes", amber), (246, "Trial axes", teal),
                             (419, "Native 1 MHz (±1 row SD)", white)]:
        circle(x, 80, colour)
        text(x+15, 85, name, 15, colour)
    text(932, 85, "Trial − native", 15, grey, "end")
    for tick in range(5):
        x = position(67 + 0.2*tick)
        items.append(f'<path d="M{x:.1f} 107v234" stroke="#38526b"/>')
        text(x, 366, f"{67+0.2*tick:.1f}", 14, grey, "middle")
    for i, d in enumerate(rows):
        y = 128 + i*49
        text(30, y+5, date.fromisoformat(d["date"]).strftime("%d %b"), 15)
        x, z, u = [position(d[k]) for k in ("chart_dm", "candidate_dm", "native_dm")]
        items.append(f'<path d="M{x:.2f} {y}H{z:.2f}" stroke="#4c647b" stroke-width="2"/>')
        circle(x, y, amber)
        circle(z, y-6, teal)
        err = 760 * float(d["native_row_sd"])
        items.append(f'<path d="M{u-err:.2f} {y+6}h{2*err:.2f}m0 -4v8M{u-err:.2f} {y+2}v8" '
                     'stroke="#ecf4fb" stroke-width="2"/>')
        circle(u, y+6, white, 3)
        text(927, y+5, f"{float(d['candidate_minus_native']):+.4f}", 15, teal, "end")
    text(452, 399, "Apparent dispersion measure (pc cm⁻³)", 15, white, "middle")
    text(30, 425, "Data from Hobbs et al. (2026), CSIRO P595 / PULSE@Parkes     •     Trial axes are a hypothesis.", 13, grey)
    return "\n".join(items + ["</g></svg>", ""])


if __name__ == "__main__":
    with Path("results/vela-axes.csv").open() as source:
        svg = render(csv.DictReader(source))
    Path("results/vela-axes.svg").write_text(svg, encoding="utf-8")
