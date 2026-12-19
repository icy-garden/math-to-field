"""One or more preassigned inventory layouts for a finite set of demand rows."""
from itertools import combinations, combinations_with_replacement
from fractions import Fraction


def fits(demand, layout):
    return all(x <= y for x, y in zip(demand, layout, strict=True))


def envelope(days):
    return tuple(map(max, zip(*days, strict=True)))


def pair_cost(days):
    """Worst stock required to cover any two days with one layout."""
    return max(sum(envelope(pair)) for pair in combinations_with_replacement(days, 2))


def layouts(days, mask):
    """Bit i chooses the first layout on day i. A zero-use layout is allowed."""
    blank = (0,)*len(days[0])
    return tuple(envelope([blank] + [d for i, d in enumerate(days) if (mask >> i) & 1 == bit])
                 for bit in (1, 0))


def cap(plans):
    return max(map(sum, plans))


def best_two(days):
    """Exact on short panels. Include day 0 in group A to remove label symmetry."""
    scores = [(cap(layouts(days, mask)), mask) for mask in range(1, 1 << len(days), 2)]
    opt = min(scores)[0]
    return opt, [mask for cost, mask in scores if cost == opt]


def certificate(history, demand, k):
    """Return a failing coordinate set or None if all projections pass."""
    if k < 1 or not history or not demand:
        raise ValueError("positive menu size and nonempty data required")
    for group in combinations(range(len(demand)), min(k, len(demand))):
        if not any(all(demand[i] <= row[i] for i in group) for row in history):
            return group
    return None


def layer_optimum(days):
    """Independent enumeration of disjoint sets of omitted inventory levels.

    A level (site, height) is labelled by the bit mask of days requiring it.
    Two sets assigned to opposite layouts must have disjoint day supports.
    """
    labels = [sum(1 << i for i, row in enumerate(days) if row[j] >= height)
              for j, peak in enumerate(envelope(days)) for height in range(1, peak+1)]
    full = (1 << len(days))-1
    counts = [0]*(full+1)
    for label in labels:
        counts[label] += 1
    # Subset sums count all levels whose support is contained in a day mask.
    for i in range(len(days)):
        for mask in range(full+1):
            if mask & (1 << i):
                counts[mask] += counts[mask ^ (1 << i)]
    savings = max(min(counts[mask], counts[full ^ mask]) for mask in range(full+1))
    return len(labels)-savings


def ratio_bound(m):
    return max(Fraction(1), Fraction(m*m - m*m//4, 2*m))


def ratio_plans(days):
    """Construct two plans within the dimension bound in ratio.md."""
    b = pair_cost(days)
    peaks = envelope(days)
    m = len(peaks)
    if m <= 2 or not b:
        return peaks, peaks
    order = sorted(range(m), key=lambda j: -peaks[j])
    a, c = (m+1)//2, m//2
    x, y = peaks[order[0]], peaks[order[1]]
    u0 = x + (a-1)*y
    v0 = c*y + b-y + (a-1)*(b-x)
    t = max(0, min(b-x, Fraction(v0-u0, m)))
    left, right = [0]*m, [0]*m
    for rank, j in enumerate(order):
        if rank < a:
            left[j] = peaks[j]
            right[j] = int(b - (y if rank == 0 else x) - t)
        else:
            left[j] = int(t)
            right[j] = peaks[j]
    return tuple(left), tuple(right)
