"""F55–57. Search clock and inter-visit frequency uncertainty without truth inputs."""

from functools import lru_cache

import numpy as np

from experiments.visit_search import GATES, GRID, LENGTH, ROTATIONS, gates

CLOCKS = (0, -1, 1, -2, 2)  # steps of 1/16 rotation gained across a block
MOVES = (0, *(s*d for d in range(2, 17, 2) for s in (-1, 1)))  # quarter bins
ORDERS = np.array([0, -1, 1, -2, 2, -3, 3, -4, 4])
FINE = np.array([0., -.25, .25])
METHODS = ("first", "tied", "move", "bank", "both", "dense", "soft")
FIELDS = ("score", "a", "b", "clock", "margin")


def spectrum(x, rate):
    """Best eight-gate score, retaining every quarter bin for the pairing step."""
    best = np.zeros((len(x), GRID))
    for windows in gates(LENGTH, rate):
        mask = np.zeros(LENGTH, dtype=bool)
        for s in windows:
            mask[s] = True
        power = abs(np.fft.fft(x*mask, n=GRID, axis=1))**2/mask.sum()
        np.maximum(best, power, out=best)
    return best


def match(a, b):
    """Best admissible second-visit bin per first-visit bin, circular at Nyquist."""
    best = b.copy()
    steps = np.zeros_like(b, dtype=np.int8)
    for step in MOVES[1:]:
        other = np.roll(b, -step, axis=1)
        better = other > best
        steps[better] = step
        np.maximum(best, other, out=best)
    i = (a + best).argmax(axis=1)
    return i/4, steps[np.arange(len(a)), i]/4


@lru_cache(maxsize=8)
def layout(clock, starts):
    rate = ROTATIONS + clock/16
    t = np.arange(LENGTH)/LENGTH
    phase = (t*rate % 1 * starts).astype(int)
    order = phase.argsort()
    count = np.bincount(phase, minlength=starts)
    boundaries = np.cumsum(count)-count
    delta = (ORDERS[:, None]*rate+FINE).ravel()
    coeff = np.exp(-2j*np.pi*delta[:, None]*t[order])
    return t[order], order, boundaries, count, coeff


def windows(x, width):
    # Include gates that cross the phase origin.
    partial = np.cumsum(np.concatenate([np.zeros_like(x[..., :1]), x, x[..., :width-1]], axis=-1),
                         axis=-1)
    return partial[..., width:]-partial[..., :-width]


def refined(x, centre, clock, starts=32):
    """Power for each offset, quarter-bin adjustment and phase start."""
    t, order, boundaries, count, coeff = layout(clock, starts)
    base = x[:, order]*np.exp(-2j*np.pi*centre[:, None]*t)
    slices = np.add.reduceat(base[:, None, :]*coeff, boundaries, axis=-1)
    width = starts//GATES
    p = abs(windows(slices, width))**2/windows(count, width)
    return p.reshape(len(x), len(ORDERS), len(FINE), starts)


def soft(z):
    maximum = z.max(axis=-1)
    return maximum + np.log(np.exp(z-maximum[..., None]).mean(axis=-1))


def winner(a, b, centre, step, clock, moving=False):
    """Refine a common clock order. Compare the two best distinct orders."""
    grid = a[..., None] + b[..., None, :]
    offset = FINE[None, :, None] - FINE[None, None, :]
    allowed = abs(step[:, None, None]-offset) <= 4 if moving else offset == 0
    z = np.where(allowed[:, None, :, :], grid, -np.inf).reshape(len(a), len(ORDERS), -1)
    order_scores = z.max(axis=2)
    best = order_scores.argmax(axis=1)
    row = np.arange(len(a))
    i, j = np.divmod(z[row, best].argmax(axis=1), len(FINE))
    peak = order_scores[row, best]
    margin = peak-np.partition(order_scores, -2, axis=1)[:, -2]
    base = centre+ORDERS[best]*(ROTATIONS+clock/16)
    return np.column_stack((peak, (base+FINE[i]) % LENGTH, (base+step+FINE[j]) % LENGTH,
                            np.full(len(a), clock), margin))


def search(x, y, dense=False):
    zero = np.zeros(len(x))
    out = {}
    for clock in CLOCKS:
        rate = ROTATIONS+clock/16
        a, b = spectrum(x, rate), spectrum(y, rate)
        fixed = (a+b).argmax(axis=1)/4
        moving, step = match(a, b)
        if clock == 0:
            centre = a.argmax(axis=1)/4
            z = refined(x, centre, clock).max(axis=-1)
            out["first"] = winner(z, np.zeros_like(z), centre, zero, clock)
            if dense:
                p = refined(x, fixed, clock, 128)
                q = refined(y, fixed, clock, 128)
                out["dense"] = winner(p.max(axis=-1), q.max(axis=-1), fixed, zero, clock)
                out["soft"] = winner(soft(p), soft(q), fixed, zero, clock)
        for name, bank, base, shift in (("tied", "bank", fixed, zero), ("move", "both", moving, step)):
            left = refined(x, base, clock).max(axis=-1)
            right = refined(y, base+shift, clock).max(axis=-1)
            result = winner(left, right, base, shift, clock, name == "move")
            if clock == 0:
                out[name] = result
                out[bank] = result.copy()
            else:
                take = result[:, 0] > out[bank][:, 0]
                out[bank][take] = result[take]
    return out
