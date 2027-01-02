"""F67 and F68. Show the mask on a real trial and counts on other backgrounds."""

from experiments.refinement_scores import RESULTS, read


def render(before, after, summary):
    trial = before[23], after[23]
    if any((r["id"], r["source"], r["neighbour"], r["target"], r["span"]) !=
           ("23", "FG00091", "gap", "centre", "2") for r in trial):
        raise ValueError("Different mask example")
    counts = {r["arm"]: r for r in summary if r["ratio"] == r["slice"] == "all" and r["when"] == "mid"}
    white, pale, teal, amber = "#f5faff", "#bed5e8", "#5de2c7", "#ffb878"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 460" role="img">',
           '<title>When the bright signal pauses</title>',
           '<desc>Measured filter activity on a two-segment injection and burst recoveries '
           'on six separate backgrounds. Each bar has a maximum of 432.</desc>',
           '<rect width="1140" height="460" rx="14" fill="#102438"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, label, size=16, colour=white, weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}">{label}</text>')

    def box(x, y, w, h, colour):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{colour}"/>')

    text(32, 45, "When the bright signal pauses", 29, white, 700)
    text(32, 77, "A filter can switch to the weak burst in the gap and remove the very signal we want to keep.", 18, pale)
    box(565, 108, 1, 307, "#426078")
    text(32, 133, "One injection on FG00091", 21, white, 700)
    text(32, 163, "Each column is 6.71 seconds. Colour marks activity.", 16, pale)
    masks = (0xffff ^ (15 << 6), 3 << 7, *(int(r["active8"]) for r in trial))
    if masks[2] & masks[1] != masks[1] or masks[3] & masks[1]:
        raise ValueError("Illustrated burst segments have changed")
    for j, (label, colour) in enumerate(zip(("Bright signal", "Weak burst", "Original mask", "Revised mask"),
                                            ("#8ebeff", teal, amber, teal))):
        y = 196+38*j
        text(32, y+17, label)
        for i in range(16):
            box(178+22*i, y, 19, 22, colour if masks[j] >> i & 1 else "#25425b")
    text(32, 379, "The original mask switched on in both burst", 16, pale)
    text(32, 404, "segments. The revised mask stayed off.", 16, pale)
    text(598, 133, "Burst recoveries on six other recordings", 21, white, 700)
    text(598, 163, "432 injections per row, scored at the midpoint", 16, pale)
    for j, (label, colour) in enumerate((("Original", amber), ("Revised", teal))):
        box(598+128*j, 184, 14, 14, colour)
        text(620+128*j, 197, label, 16, colour, 700)
    for j, (arm, label) in enumerate((("steady", "No gap"), ("central", "Central gap"), ("early", "Early gap"))):
        r = counts[arm]
        if (r["n"], r["controls"], r["before_extras"], r["after_extras"]) != ("432", "144", "0", "0"):
            raise ValueError("Different denominator or control load")
        y = 220+56*j
        text(598, y+24, label)
        for k, (name, colour) in enumerate((("before", amber), ("after", teal))):
            n = int(r[name])
            box(722, y+k*21, 345.6, 14, "#25425b")
            box(722, y+k*21, .8*n, 14, colour)
            text(730+.8*n, y+13+k*21, n, 16, colour, 700)
    text(598, 404, "Neither rule added a report on 432 bright-only controls.", 15, pale)
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(*(read(RESULTS/(name+".csv")) for name in
                   ("spacing-scores", "anchor-spacing-scores", "gap-summary"))), end="")
