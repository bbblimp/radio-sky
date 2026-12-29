"""Small, dependency-free SVG renderer for the two fixed Vela observations."""


def plot(a, b, path):
    if len(a) != 8 or len(b) != 8 or max(abs(b-a)) > 0.3 or min(*a, *b) < 0 or max(*a, *b) > 270:
        raise ValueError("Check plot ranges")
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 408" role="img">',
             '<title>Vela pulse lags relative to channel 7 and their repeat differences</title>',
             '<rect width="940" height="408" rx="14" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#f4f6fb">']

    def label(x, y, value, size=14, anchor="start", colour="#f4f6fb"):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                     f'fill="{colour}">{value}</text>')

    def line(x, y, u, v, colour="#33485c", width=1):
        items.append(f'<path d="M{x} {y:.2f} L{u} {v:.2f}" stroke="{colour}" stroke-width="{width}"/>')

    teal, amber = "#55e1cc", "#ffc16e"
    label(32, 40, "Vela   /   PSR J0835−4510", 23)
    label(906, 38, "PULSE@Parkes    •    1,024 bins per rotation", 15, "end", "#b7ccdf")
    for start, title, ticks, zero, scale in [
            (84, "Pulse lag relative to channel 7 (bins)", range(0, 251, 50), 322, 0.78),
            (556, "Difference (Sep − Dec, bins)", (-0.3, 0, 0.3), 222, 330)]:
        label(start, 88, title, 16)
        for tick in ticks:
            y = zero - scale * tick
            label(start-15, y+5, tick, 14, "end", "#b7ccdf")
            line(start-4, y, start+340, y, "#809cb2" if not tick else "#33485c")
        for i in range(8):
            label(start+48*i, 348, i, 14, "middle")
        label(start+168, 379, "Channel index", 14, "middle", "#b7ccdf")
    for i, (first, repeat) in enumerate(zip(a, b)):
        x, y = 84+48*i, 322-0.78*first
        if i:
            line(x-48, 322-0.78*a[i-1], x, y, teal, 2)
        items.append(f'<circle cx="{x}" cy="{y:.2f}" r="5" fill="{teal}"/>')
        u, v = 556+48*i, 222-330*(repeat-first)
        line(u, 222, u, v, amber, 10)
    label(420, 118, "December 2026", 14, "end", teal)
    label(420, 147, "September overlaps at this scale", 13, "end", "#b7ccdf")
    items.append("</g></svg>")
    path.write_text("\n".join(items) + "\n", encoding="utf-8")
