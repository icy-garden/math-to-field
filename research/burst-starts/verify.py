"""Offline verification. Python 3.10+, standard library only."""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import sys

from layout import build, local_trap, upgrade

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from distinct import design as bit_design


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def subsets(items):
    for k in range(len(items)+1):
        yield from combinations(items, k)


def full(n, widths):
    return set(product(widths, range(n)))


def words(n, tests):
    """Generate each binary readout by walking every physical interval."""
    result = [0]*n
    for bit, (k, s) in enumerate(tests):
        for i in range(s, s+k):
            result[i % n] |= 1 << bit
    return result


def brute_errors(n, tests, length):
    """One hidden burst. Enumerate every received word, including zero flips."""
    tests = sorted(tests)
    readings = words(n, tests)
    seen = {}
    bad = set()
    total = 0
    for start in range(n):
        damaged = [j for j, (_, s) in enumerate(tests) if (s-start) % n < length]
        for subset in subsets(damaged):
            flips = sum(1 << j for j in subset)
            for x, clean in enumerate(readings):
                total += 1
                sources = seen.setdefault(clean ^ flips, set())
                for y in sources:
                    if y != x:
                        bad.add((min(x, y), max(x, y)))
                sources.add(x)
    return total, bad


def differing(n, tests, x, y):
    """Return a bit mask of start sites with at least one differing test."""
    mask = 0
    for k, s in tests:
        if ((x-s) % n < k) != ((y-s) % n < k):
            mask |= 1 << s
    return mask


@lru_cache(maxsize=64)
def covers(n, length, budget):
    # All possible unions. Every shorter arc can be extended to length L.
    arcs = [sum(1 << ((s+i) % n) for i in range(length)) for s in range(n)]
    out = set()
    for windows in combinations_with_replacement(arcs, budget):
        union = 0
        for arc in windows:
            union |= arc
        out.add(union)
    return out


@lru_cache(maxsize=50000)
def safe(n, length, budget, mask):
    return all(mask & ~union for union in covers(n, length, budget))


def reliable(n, tests, length, budget, *, symmetric=False):
    pairs = ((0, x) for x in range(1, n//2+1)) if symmetric else combinations(range(n), 2)
    return all(safe(n, length, budget, differing(n, tests, x, y)) for x, y in pairs)


def grid():
    cases = feasible = 0
    for n in range(4, 17):
        for widths in subsets(range(2, n//2+1)):
            if not widths:
                continue
            maximal = full(n, widths)
            for length in range(1, n//2+2):
                for budget in range(1, 4):
                    cases += 1
                    plan = build(n, widths, length, budget)
                    test = maximal if plan is None else plan
                    # Both the maximal design and the construction are shift invariant.
                    actual = reliable(n, test, length, budget, symmetric=True)
                    check(actual == (plan is not None), (n, widths, length, budget))
                    if actual:
                        feasible += 1
                        check(len(plan) == n*budget, "wrong cost")
    print(f"Translation-invariant grid: {cases} cases, {feasible} feasible.")


def small():
    for n in (4, 5, 6):
        pool = sorted(full(n, range(2, n//2+1)))
        result = [[], [], []]
        for tests in subsets(pool):
            dist = min((a ^ b).bit_count() for a, b in combinations(words(n, tests), 2))
            if dist >= 3:
                result[0].append(len(tests))
            for length in (1, 2):
                if reliable(n, tests, length, 2):
                    result[length].append(len(tests))
        mins = [min(row, default=None) for row in result]
        check(mins == ([9, 12, None] if n == 6 else [None]*3), (n, mins))
        print(f"N={n}: one bad bit, one bad start, two adjacent bad starts: {mins}")
    old = bit_design(6, [2, 3], 3)
    strings = [''.join(str((word >> j) & 1) for j in range(len(old)))
               for word in words(6, old)[:2]]
    check(strings == ["100000011", "110010001"], strings)
    for clean, start in zip(strings, (1, 4)):
        check(all(a == b or s == start for a, b, (_, s) in zip(clean, "110010011", old)),
              "collision at N=6")
    old8 = bit_design(8, [2, 3, 4], 5)
    check(len(old8) == 20 and min((a ^ b).bit_count() for a, b in
          combinations(words(8, old8), 2)) == 5, "two-bit baseline")
    check(len(brute_errors(8, old8, 2)[1]) == 4, "N=8 baseline")
    check(not brute_errors(8, full(8, [2, 4]), 2)[1], "N=8 replacement")


def retrofit():
    n = 30
    old = set(bit_design(n, [5, 6], 3))
    pool = full(n, [4, 5, 6])
    new = build(n, [4, 5, 6], 2, 2)
    check(new == full(n, [4, 6]), "fresh prediction")
    check(upgrade(n, old, {t: 1 for t in pool-old}, 2, 2) == (30, full(n, [4])),
          "upgrade prediction")
    check(upgrade(n, old, {t: 1 for t in full(n, [5, 6])-old}, 2, 2) is None,
          "no repair with old widths")
    for name, tests, expected in [
            ("original", old, (8640, 45)),
            ("saturate old widths", full(n, [5, 6]), (14400, 30)),
            ("rebuild", new, (14400, 0)),
            ("keep all", old | full(n, [4]), (34560, 0))]:
        total, bad = brute_errors(n, tests, 2)
        check((total, len(bad)) == expected, name)
        print(f"{name}: {len(tests)} tests, {total} scenarios, {len(bad)} ambiguous pairs")
    # Directly check indispensability against the largest possible layout.
    for t in sorted(pool):
        total, bad = brute_errors(n, pool-{t}, 2)
        check(total == 55680 and len(bad) == int(t[0] != 5), ("omission", t))


def variable_cost():
    n = 12
    old = full(n, [4]) | {(2, (i-2) % n) for i in range(2, n)}
    prices = {(k, (i-k) % n): 5 if k in (2, 6) else 1+2*i
              for k in (2, 3, 5, 6) for i in (0, 1)}
    result = upgrade(n, old, prices, 2, 2)
    costs = [(sum(prices[t] for t in added), len(added)) for added in subsets(prices)
             if reliable(n, old | set(added), 2, 2)]
    check(min(costs) == (7, 3) and min(cost for cost, size in costs if size == 2) == 10,
          "weighted direct optimum")
    check(result and (result[0], len(result[1])) == min(costs) and
          not brute_errors(n, old | result[1], 2)[1], "weighted upgrade")
    print("Nonuniform prices: all 256 subsets, 3 additions cost 7 vs. 2 cost 10.")


def first_false_positive():
    """Largest possible design per chosen bad pair and two windows, L=B=2."""
    for n in range(4, 17):
        pool = full(n, range(2, n//2+1))
        for r in range(2, n//2+1):
            # Rotate/refocus the pair to (n-1,r-1). Sufficient to retain all
            # tests except the ones still distinguishing it outside the windows.
            for mask in covers(n, 2, 2):
                tests = {(k, s) for k, s in pool if mask & (1 << s)
                         or ((n-1-s) % n < k) == ((r-1-s) % n < k)}
                if all(safe(n, 2, 2, differing(n, tests, i-1, i)) for i in range(n)):
                    return n
    return None


def boundaries():
    check(first_false_positive() == 16, "first locally safe but ambiguous design")
    # One hidden burst plus one flagged burst: three arcs in the ambiguity test.
    for widths, possible in [([3, 5, 6, 8, 9], True), ([3, 4, 5, 8, 9], False)]:
        plan = build(23, widths, 3, 3)
        check((plan is not None) == possible, widths)
        check(not possible or len(plan) == 69, "mixed budget")
        check(reliable(23, plan or full(23, widths), 3, 3) == possible, "mixed cover")

    for length, budget in product(range(2, 6), range(2, 7)):
        n = 2*(budget+2)*length
        tests = local_trap(length, budget)
        check(len(tests) == budget*n+length, "trap size")
        for i in range(n):
            # Adjacent supports have B+1 starts with cyclic gaps >= L.
            mask = differing(n, tests, i-1, i)
            pts = [j for j in range(n) if mask & (1 << j)]
            gaps = [y-x for x, y in zip(pts, pts[1:] + [pts[0]+n])]
            check(len(pts) == budget+1 and min(gaps) >= length, "local failure")
        mask = differing(n, tests, n-1, 2*length-1)
        check(mask == ((1 << (budget*length))-1) << (n-budget*length), "bad pair")
    tests = local_trap(2, 2)
    total, bad = brute_errors(16, tests, 2)
    check((3, 15) in bad and all((x-y) % 16 not in (1, 15) for x, y in bad),
          "direct trap check")
    print(f"N=16 trap: {total} scenarios, ambiguous pairs {sorted(bad)}")


if __name__ == "__main__":
    small()
    retrofit()
    variable_cost()
    boundaries()
    grid()
