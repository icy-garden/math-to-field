"""Construct mixed-width cyclic tests. Check by decoding the actual interval responses."""
from itertools import combinations
from math import gcd


def check(ok, context):
    if not ok:
        raise ValueError(context)


def design(n, widths, d):
    """Return a list of (start, width) tests. Copies count as separate channels."""
    widths = sorted(set(widths))
    if d < 2 or not widths or min(widths) < 2 or 2*max(widths) > n:
        raise ValueError("Require d >= 2 and nonempty widths in [2, N/2]")
    result = [(i, widths[0]) for i in range(n)] * (d // 2)
    if d % 2 == 0:
        return result

    # path visits the subgroup of boundary indices divisible by step.
    path, step = [0], n
    for k in widths:
        new = gcd(step, k)
        path = [(a + j*k) % n for j in range(step//new)
                for a in (path if j % 2 == 0 else reversed(path))]
        step = new
    check(sorted(path) == list(range(0, n, step)), "subgroup traversal")
    # An odd final vertex uses the edge to its predecessor.
    pairs = list(zip(path[::2], path[1::2]))
    if len(path) % 2:
        pairs.append((path[-2], path[-1]))
    for a, b in pairs:
        if (b-a) % n not in widths:
            a, b = b, a
        check((b-a) % n in widths, "non-edge")
        result.extend(((a+j) % n, (b-a) % n) for j in range(step))
    return result


def words(n, tests):
    return [sum(1 << j for j, (a,k) in enumerate(tests) if (x-a) % n < k)
            for x in range(n)]


def minimum_distance(readings):
    return min((u ^ v).bit_count() for u, v in combinations(readings, 2))


def exercise():
    cases = 0
    for n in range(4, 25):
        allowed = range(2, n//2 + 1)
        for count in range(1, min(len(allowed), 3)+1):
            for widths in combinations(allowed, count):
                h = gcd(n, *widths)
                for d in range(2, 6):
                    tests = design(n, widths, d)
                    check(len(tests) == h * ((d*(n//h) + 1)//2), (n, widths, d))
                    check(all(k in widths and 0 <= a < n for a, k in tests), "invalid test")
                    check(minimum_distance(words(n, tests)) >= d, (n, widths, d))
                    cases += 1
    print(f"{cases} constructive checks of size and distance passed.")

    for widths, expected in [((3,), 24), ((5,), 25), ((3, 5), 23)]:
        tests = design(15, widths, 3)
        readings = words(15, tests)
        received = {word ^ mask for word in readings
                    for mask in [0] + [1 << i for i in range(len(tests))]}
        check(len(tests) == expected and len(received) == 15*(expected+1), widths)
        print(f"N=15, K={widths}: {len(tests)} channels, {len(received)} unique readings.")
        if len(widths) > 1:
            print("Extra intervals after one full set of width 3:", tests[15:])

    # A second 15-slot certificate uses no identical intervals.
    flags = [(3, "111000111101010"), (5, "111111111110111")]
    tests = [(a, k) for k, mask in flags for a, bit in enumerate(mask) if bit == "1"]
    check(len(set(tests)) == len(tests) == 23, "distinct intervals")
    check(minimum_distance(words(15, tests)) == 3, "distinct-interval distance")
    print("15 slots: 23 distinct intervals suffice too.")

    # Adjacent pairs alone would predict 12. With singleton tests every
    # pair, including non-neighbors, requires a_i + a_j >= 3.
    singleton = [(0, 1)] + [(i, 1) for i in range(1, 8)] * 2
    check(len(singleton) == 15 and minimum_distance(words(8, singleton)) == 3, "width 1")
    print("Width 1 violates the formula: N=8 and d=3 need 15, not 12.")


if __name__ == "__main__":
    exercise()
