"""Finite checks for the circular sensor model. Python 3.10+, no dependencies."""

from itertools import combinations, product
from math import comb, gcd


def require(value, message):
    if not value:
        raise AssertionError(message)


def bound(n, width, d):
    cycles = gcd(n, width)
    length = n // cycles
    return cycles * ((length * d + 1) // 2)


def layout(n, width, d):
    """List (start, width) for each readout, including independent copies."""
    heads = []
    cycles = gcd(n, width)
    for first in range(cycles):
        for j in range(n // cycles):
            count = (d + 1 - j % 2) // 2
            heads.extend([((first + j * width) % n, width)] * count)
    return heads


def responses(n, heads):
    """Construct physical footprints directly, without modular distances."""
    footprints = [{(i + step) % n for step in range(w)} for i, w in heads]
    return ["".join("1" if x in f else "0" for f in footprints) for x in range(n)]


def raw_test(n, heads, task, flips, erasures):
    """Enumerate actual readings including all error and erasure locations."""
    answers = {}
    cases = 0
    indices = range(len(heads))
    for x, word in enumerate(responses(n, heads)):
        for e in range(erasures + 1):
            for missing in combinations(indices, e):
                visible = [j for j in indices if j not in missing]
                for t in range(flips + 1):
                    for bad in combinations(visible, t):
                        reading = list(word)
                        for j in missing:
                            reading[j] = "?"
                        for j in bad:
                            reading[j] = "1" if reading[j] == "0" else "0"
                        y = "".join(reading)
                        if answers.setdefault(y, task(x)) != task(x):
                            return False, cases
                        cases += 1
    return True, cases


def exhaustive_minimum(n, width, d, task):
    """Independent finite search. No cycle, adjacent-pair or bound shortcuts."""
    # More than d copies of one sensor can be capped at d without affecting
    # whether a pair is separated at least d times.
    pairs = []
    for x, y in combinations(range(n), 2):
        if task(x) == task(y):
            continue
        positions = [j for j in range(n)
                     if ((x - j) % n < width) != ((y - j) % n < width)]
        pairs.append(positions)
    best = n * d + 1
    for counts in product(range(d + 1), repeat=n):
        cost = sum(counts)
        if cost < best and all(sum(counts[j] for j in p) >= d for p in pairs):
            best = cost
    return best


def small_tests():
    tested = 0
    for n in range(4, 8):
        tasks = [int, parity] if n % 2 == 0 else [int]
        for width in range(2, n // 2 + 1):
            for d, (t, e) in [(2, (0, 1)), (3, (1, 0)), (4, (1, 1))]:
                heads = layout(n, width, d)
                for task in tasks:
                    key = n, width, d, task.__name__
                    optimum = exhaustive_minimum(n, width, d, task)
                    require(optimum == bound(n, width, d) == len(heads), key)
                    require(raw_test(n, heads, task, t, e)[0], key)
                    tested += 1
    print("Small exhaustive optima checked:", tested)
    require(bound(8, 2, 1) == 4 and exhaustive_minimum(8, 2, 1, int) == 5,
            "out-of-range counterexample")
    require(raw_test(8, [(i, 2) for i in (0, 1, 2, 4, 5)], int, 0, 0)[0],
            "five-channel witness")
    print("Outside assumptions: d=1, n=8, width=2 needs 5, not 4.")


def parity(x):
    return x % 2


def holdout():
    n = 30
    for width, prediction in ((5, 45), (6, 48), (15, 45)):
        heads = layout(n, width, 3)
        require(len(heads) == bound(n, width, 3) == prediction, width)
        for task in (int, parity):
            valid, cases = raw_test(n, heads, task, 1, 0)
            require(valid and cases == n * (prediction + 1), width)
            # Every single removal must fail. The proof also excludes all
            # other cheaper layouts, which this local test alone cannot do.
            for i in range(len(heads)):
                require(not raw_test(n, heads[:i] + heads[i + 1:], task, 1, 0)[0],
                        (width, i))
            print(f"n={n} width={width} {task.__name__}: {prediction} heads, {cases} cases")

    # Half-ring task and a mixed-width design with no repeated interval.
    for m in (2, 3):
        valid, _ = raw_test(n, [(0, 15)] * m, lambda x: x < 15, 1, 0)
        require(valid == (m == 3), "half-ring")
    mixed = [(i, 6) for i in range(n)] + layout(n, 5, 1)
    require(len(mixed) == len(set(mixed)) == 45, "mixed layout")
    valid, cases = raw_test(n, mixed, int, 1, 0)
    require(valid, "mixed decoding")
    print(f"Half-ring: 3 heads. Mixed 5/6: 45 distinct heads, {cases} cases.")


def audit_counts():
    # Exactly 46 vs 47 positives among 60 labels. With n < 60, both can
    # produce a common sample count. With all 60 the counts are disjoint.
    support = lambda x, n: {s for s in range(n + 1) if comb(x, s) * comb(60 - x, n - s)}
    for n in range(61):
        require(bool(support(46, n) & support(47, n)) == (n < 60), n)
    # Two relaxed-model worlds with the same labels but opposite decisions.
    for hidden, expected in [(191, 342), (212, 363)]:
        require(10 * abs(hidden - 4 * 53) <= 4 * 53, hidden)
        require(144 + 7 + hidden == expected, hidden)
    print("Inventory: exact cutoff needs 60 in worst case. Relaxed witness: 342 vs 363.")


if __name__ == "__main__":
    audit_counts()
    small_tests()
    holdout()
    print("All checks passed.")
