"""Show where broadening a search gains or loses correctly paired frequencies."""

from experiments.refinement_scores import RESULTS, read


def counts(clock, motion):
    a = {(r["case"], r["method"]): r for r in clock if r["mode"] == "equal"
         and r["pair"] == "all" and r["endpoint"] in ("joint", "control")}
    b = {(r["case"], r["method"]): r for r in motion if r["mode"] == "equal"
         and r["pair"] == "all"}

    def values(table, case, control, methods, metric):
        for m in methods:
            r = table[case, m]
            ctrl = table[control, m]
            if (int(r["n"]), int(ctrl["n"]), int(ctrl["alerts"])) != (384,384,6):
                raise ValueError("Different review budget or denominator")
            yield int(r[metric])

    left = [tuple(values(a, f"clock{k}", f"pulse{k}", ("tied", "bank"), "positive"))
            for k in (0, 1, 3, 4, 8)]
    right = [tuple(values(b, name, "pulse", ("four", "average"), "joint"))
             for name in ("same", "small", "large", "uniform", "outside")]
    return left, right


def render(clock, motion):
    paper, muted, blue = "#f5f9ff", "#bed2e2", "#213e54"
    colours = ("#ffbc78", "#60ddc3")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 1140 540">',
           '<title>When does a wider search help?</title>',
           '<desc>Correct frequency matches in both visits at equal control workload. '
           'Trying nearby pulse rates helped with clock errors. Widening the allowed '
           'frequency change helped with large changes but hurt on a small one.</desc>',
           '<rect width="1140" height="540" rx="14" fill="#102438"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, label, size=16, fill=paper, bold=False, anchor="start"):
        weight = "bold" if bold else "normal"
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
                   f'font-size="{size}" fill="{fill}">{label}</text>')

    def bar(x, y, w, h, colour):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>')

    text(32, 44, "When does a wider search help?", 28, bold=True)
    text(32, 76, "Correct frequency in both visits   /   384 injected pairs per row   /   Six alerts per 384 control pairs", 17, muted)
    bar(570, 105, 1, 349, "#426078")
    left, right = counts(clock, motion)
    panels = [(32, "Pulse timing error", "Cycles gained or lost during one block",
               ("Fixed rate", "Five rates"), ("None", "1/32 cycle", "3/32 cycle", "1/8 cycle", "1/4 cycle"), left),
              (602, "Carrier frequency change", "Shift between visits in original Fourier bins",
               ("±4 bins", "±8 bins, separate offsets¹"), ("None", "2.125 bins", "6.375 bins", "Uniform ±8", "10 bins"), right)]
    for x, title, sub, methods, labels, data in panels:
        text(x, 126, title, 20, bold=True)
        text(x, 151, sub, 15, muted)
        for k, name in enumerate(methods):
            bar(x+147*k, 171, 13, 13, colours[k])
            text(x+147*k+20, 184, name, 16, colours[k], True)
        for j, (label, values) in enumerate(zip(labels, data)):
            y = 220+49*j
            text(x, y+6, label)
            for k, n in enumerate(values):
                yy = y-15+19*k
                bar(x+119, yy, 375, 13, blue)
                if n > 300:
                    raise ValueError("Extend bar scale")
                bar(x+119, yy, n*1.25, 13, colours[k])
                text(x+127+n*1.25, yy+12, n, 15, colours[k], True)
        for tick in (0, 100, 200, 300):
            text(x+119+1.25*tick, 463, tick, 14, muted, anchor="middle")
    text(32, 496, "¹ The wider method also averages over possible pulse timings. Both methods miss shifts beyond their reach.", 15, muted)
    text(32, 520, "The panels use separate simulated signals on the same six recorded backgrounds. Counts overlap across rows.", 15, muted)
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(read(RESULTS/"uncertain-summary.csv"), read(RESULTS/"order-summary.csv")), end="")
