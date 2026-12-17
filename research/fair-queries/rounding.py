"""Construct a fixed supplement to an adaptive all-negative path using exact rationals."""
from fractions import Fraction


def direction(rows):
    """A nonzero null vector for a matrix with fewer rows than columns."""
    n = len(rows[0])
    pivots = {}
    for row in rows:
        vector = list(map(Fraction, row))
        for j in sorted(pivots):
            if vector[j]:
                vector = [x - vector[j]*y for x, y in zip(vector, pivots[j])]
        j = next((j for j, x in enumerate(vector) if x), None)
        if j is not None:
            pivots[j] = [x/vector[j] for x in vector]
    result = [Fraction(0)] * n
    result[next(j for j in range(n) if j not in pivots)] = Fraction(1)
    for j in sorted(pivots, reverse=True):
        result[j] = -sum(x*y for x, y in zip(pivots[j], result))
    return result


def supplement(t, unasked, neighbors):
    """neighbors[i] is the adjacency bit mask of question i in all-negative order."""
    b = (len(unasked) + len(neighbors)) // 2
    rows = [{v for v in unasked if (mask >> v) & 1} for mask in neighbors]
    need = [max(0, len(row) - b) for row in rows]
    if len(rows) > t or any(r > t-i for i, r in enumerate(need, 1)):
        raise ValueError("not a depth-t path")
    if not any(need):
        return set()
    if t == 2:
        return {min(rows[0])}
    budget = 2*t-5 if t >= 4 else 2
    if len(unasked) <= budget:
        return set(unasked)
    chosen = set()
    if t >= 4:
        pool = set(unasked)
        for row, r in zip(rows[:2], need[:2]):
            if r:
                pool &= row
        chosen.add(min(pool))
    rest = set(unasked) - chosen
    # Merge identical incidence columns. A block with total mass a+f can fix
    # a ones immediately, keeping at most one fractional variable for the block.
    groups = {}
    for v in sorted(rest):
        signature = tuple(v in row for row in rows)
        groups.setdefault(signature, []).append(v)
    per_vertex = Fraction(budget-len(chosen), len(rest))
    x = {}
    for group in groups.values():
        whole, frac = divmod(per_vertex*len(group), 1)
        chosen.update(group[:whole])
        if frac:
            x[group[whole]] = frac
    while x:
        m = len(x)
        if m < 2:
            raise AssertionError("integer total forbids a single fractional coordinate")
        # When there are many variables, a direction on just these columns suffices.
        cols = list(x)[:len(rows)+2]
        eqs = [[1] * len(cols)]
        eqs.extend([int(j in row) for j in cols] for row in rows[:m-2])
        delta = direction(eqs)
        if m-2 < len(rows) and sum(d for j,d in zip(cols, delta) if j in rows[m-2]) < 0:
            delta = [-d for d in delta]
        step = min((1-x[j])/d if d > 0 else -x[j]/d
                   for j,d in zip(cols, delta) if d)
        for j, d in zip(cols, delta):
            x[j] += step*d
            if x[j] == 1:
                chosen.add(j)
            if x[j] in (0, 1):
                del x[j]
        if len(x) >= m:
            raise AssertionError("a variable should have become integral")
    if len(chosen) != budget or any(len(row & chosen) < r for row,r in zip(rows, need)):
        raise AssertionError("insufficient supplement")
    return chosen
