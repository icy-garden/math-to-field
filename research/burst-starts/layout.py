"""Optimal circular tests under failures grouped by start. Each test is (width, start)."""
from bisect import bisect_right
from math import inf


def validate(n, length, budget, tests):
    if (n < 4 or not 1 <= length <= n or budget < 1 or
            any(not 2 <= k <= n//2 or not 0 <= s < n for k, s in tests)):
        raise ValueError("invalid ring, burst length, positive segment budget or test")


def build(n, widths, length, budget):
    """All starts available. budget = twice unflagged plus flagged bursts."""
    widths = sorted(set(widths))
    validate(n, length, budget, [(k, 0) for k in widths])
    chosen = []
    prev = 0
    for k in widths:
        if k - prev >= length:
            chosen.append(k)
            prev = k
            if len(chosen) == budget:
                return {(width, s) for width in chosen for s in range(n)}
    return None


def cheapest(row, length, budget):
    """Minimum price of a spaced set at a single exclusive endpoint."""
    widths = sorted(k for k in row if k >= length)
    if len(widths) < budget:
        return None
    dp = [[0] + [inf]*budget]
    pred = []
    for j, k in enumerate(widths):
        h = bisect_right(widths, k-length, 0, j)
        pred.append(h)
        dp.append([0] + [min(dp[j][u], row[k] + dp[h][u-1])
                         for u in range(1, budget+1)])
    if dp[-1][-1] == inf:
        return None
    j, u = len(widths), budget
    chosen = []
    while u:
        if dp[j][u] == dp[j-1][u]:
            j -= 1
        else:
            chosen.append(widths[j-1])
            j, u = pred[j-1], u-1
    return chosen


def upgrade(n, old, prices, length, budget):
    """Return (minimum added cost, new tests), or None if impossible.

    Prices on tests absent from old are nonnegative integers. Missing = unavailable.
    The backbone hypothesis (a long old test at each start) is essential.
    """
    old = set(old)
    validate(n, length, budget, old | set(prices))
    if any(type(c) is not int or c < 0 for c in prices.values()):
        raise ValueError("prices must be nonnegative integers")
    if len({s for k, s in old if k >= length}) < n:
        raise ValueError("a retained test of width >= burst length is needed at each start")
    rows = [{} for _ in range(n)]
    for k, s in old | set(prices):
        rows[(s+k) % n][k] = 0 if (k, s) in old else prices[k, s]
    extra = set()
    for i, row in enumerate(rows):
        chosen = cheapest(row, length, budget)
        if chosen is None:
            return None
        extra.update((k, (i-k) % n) for k in chosen)
    extra -= old
    return sum(prices[t] for t in extra), extra


def local_trap(length, budget):
    """A locally safe but ambiguous design with N=2(B+2)L, size BN+L."""
    if length < 2 or budget < 2:
        raise ValueError("requires length and budget >= 2")
    blocks = 2*budget + 4
    starts = [list(range(-budget, 0)), list(range(-budget, 1)), list(range(-budget, 0))]
    for end in range(3, blocks):
        earlier = [a for a in range(end-1, end-budget-3, -1) if a not in (0, 1)]
        starts.append(earlier[:budget])
    n = blocks*length
    tests = {((end-a)*length, (a*length+j) % n)
             for end, row in enumerate(starts) for a in row for j in range(length)}
    validate(n, length, budget, tests)
    return tests
