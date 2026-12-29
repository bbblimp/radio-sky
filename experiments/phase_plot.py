"""F53. Plot signed clock offsets for the same 384 delayed-carrier injections."""

from experiments.phase_search import METHODS, RESULTS, ROTATIONS, checked, read


def counts(raw, summary):
    truth, score, bins = checked(raw)["test", "delayed"]
    table = {(r["method"], r["case"]): r for r in summary
             if r["mode"] == "equal" and r["pair"] == "all"}
    for method in ("joint", "both"):
        j = METHODS.index(method)
        r = table[method, "delayed"]
        live = score[:, j] > float(r["cut"])
        error = bins[live, j] - truth[live, 0]
        values = [int((abs(error-k*ROTATIONS) <= .5).sum()) for k in range(-4, 5)]
        if (len(truth) != 384 or int(table[method, "pulse"]["alerts"]) != 6
                or int(r["exact"]) != values[4] or int(r["harmonic"]) != sum(values)-values[4]):
            raise ValueError("Changed clock comparison")
        yield values


def render(raw, summary):
    series = list(counts(raw, summary))
    paper, muted, grid = "#f4faff", "#bdd2e6", "#345268"
    colours = ("#fbb77b", "#65ddc0")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 1100 510">',
           '<title>Where did the clock search place the carrier?</title>',
           '<desc>Before and after refining pulse timing and frequency. Zero is the correct '
           'carrier. Most remaining errors are one pulse frequency away '
           'from the true carrier.</desc>',
           '<rect width="1100" height="510" rx="14" fill="#102438"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, fill=paper, anchor="start", bold=False):
        weight = "bold" if bold else "normal"
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" text-anchor="{anchor}">{value}</text>')

    def rect(x, y, w, h, fill):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    text(35, 43, "Where did the clock search place the carrier?", 26, bold=True)
    text(35, 75, "384 simulated pairs of visits   /   Carrier halfway between pulses   /   Six alerts on 384 controls", 16, muted)
    for x, label, colour in zip((35, 293), ("Two visits combined", "Timing and offset refined"), colours):
        rect(x, 101, 16, 16, colour)
        text(x+25, 115, label)
    rect(503, 141, 94, 255, "#1c3a50")
    for v in (0, 50, 100, 150, 200, 250):
        y = 395-round(.90*v)
        rect(72, y, 960, 1, grid)
        text(62, y+5, v, 14, muted, "end")
    for i in range(9):
        x = 550+(i-4)*106
        for j, data in enumerate(series):
            mid = x-19+38*j
            h = round(.90*data[i])
            rect(mid-16, 395-h, 32, h, colours[j])
            text(mid, 386-h, data[i], 16, colours[j], "middle", True)
        label = "Carrier" if i == 4 else f"{i-4:+d}".replace("-", "−")
        text(x, 422, label, 17, paper, "middle", i == 4)
    text(550, 456, "Frequency error in multiples of the pulse rate (one step ≈ 11.18 Hz)", 17, paper, "middle")
    text(550, 486, "Each bar counts reports within 0.596 Hz of that position. Unmatched trials are omitted.", 15, muted, "middle")
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(read(RESULTS/"phase-scores.csv"), read(RESULTS/"phase-summary.csv")), end="")
