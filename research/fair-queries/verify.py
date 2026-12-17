"""Exact structural tests for two-site fair allocation. Standard library only."""
from collections import Counter
from functools import cache
from itertools import combinations, product

import oracle
from rounding import supplement


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def graph(n, edges):
    adj = [0] * n
    for i, j in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return adj


def splittable(adj, u):
    """Can every remaining edge cross one balanced cut? DP over component flips."""
    b = len(adj) // 2
    total = u.bit_count()
    sizes = 1  # bit i means i remaining vertices can be placed on the left
    while u:
        front = u & -u
        left = right = 0
        while front:
            left |= front
            u &= ~front
            neighbors = 0
            for v in bits(front):
                neighbors |= adj[v]
            if neighbors & left:
                return False
            front = neighbors & u
            left, right = right, left
        sizes = (sizes << left.bit_count()) | (sizes << right.bit_count())
    # Queried vertices with a negative response may fill either side.
    return bool((sizes & ((1 << (b + 1)) - 1)) >> max(0, total - b))


def fixed_ok(adj, q):
    u = ((1 << len(adj)) - 1) ^ q
    return (all((adj[v] & u).bit_count() <= len(adj)//2 for v in bits(q))
            and splittable(adj, u))


def structural_costs(adj):
    """Exponential reference solver, for small n only. Return (fixed, adaptive)."""
    n = len(adj)
    full, b = (1 << n) - 1, n//2

    @cache
    def adaptive(u):
        if splittable(adj, u):
            return 0
        return 1 + min(max(adaptive(u ^ (1 << v)), (adj[v] & u).bit_count() - b)
                       for v in bits(u) if adj[v] & u)

    a = adaptive(full)
    f = next(k for k in range(a, n+1) for subset in combinations(range(n), k)
             if fixed_ok(adj, sum(1 << i for i in subset)))
    adaptive.cache_clear()
    return f, a


def small():
    oracle.run()
    for n in (2, 4, 6):
        pairs = list(combinations(range(n), 2))
        for mask, expected in enumerate(oracle.costs(n)):
            adj = graph(n, (pairs[i] for i in bits(mask)))
            check(structural_costs(adj) == expected, (n, mask, expected))
    print("Direct and structural optima agree on 32,831 nonempty graphs.")

    # Two hubs and three disjoint pairs. The eighth vertex is used.
    edges = [(0, v) for v in (2, 3, 4, 5, 6)] + [(1, v) for v in (4, 5, 6, 7)]
    edges += [(2, 3), (4, 5), (6, 7)]
    adj = graph(8, edges)
    check(oracle.single_graph(8, edges) == (3, 2, 21), "8 items, direct")
    check(structural_costs(adj) == (3, 2), "8 items")
    check(sum(fixed_ok(adj, mask) for mask in range(256) if mask.bit_count() == 3)
          == 21, "number of optimal fixed lists")
    print("8 items: 21 optimal fixed lists of 3, adaptive depth 2.")


def fourteen():
    """Sharp depth-four graph. Obstructions use only triangles or eight-leaf stars."""
    left, right = range(4, 9), range(9, 14)
    rows = (range(4, 14), (4, 5, 6, 9, 10, 11, 12, 13),
            (4, 5, 6, 10, 11, 12, 13), range(7, 14))
    edges = list(product(left, right)) + [(1, 3), (2, 3)]
    edges.extend((i, v) for i, row in enumerate(rows) for v in row)
    adj = graph(14, edges)
    check(structural_costs(adj) == (7, 4), "14 items")
    check([(adj[i] >> (i+1)).bit_count() for i in range(4)] == [10, 9, 8, 7],
          "first-yes branches")
    check(fixed_ok(adj, (1 << 7)-1), "fixed questions 0 through 6")
    # Check each failing transcript directly, independently of the coloring DP.
    universe = set(range(14))
    neighbors = {i: set() for i in universe}
    for i, j in edges:
        neighbors[i].add(j)
        neighbors[j].add(i)

    def obstruction(q):
        rest = universe.difference(q)
        if any(j in neighbors[i] and rest & neighbors[i] & neighbors[j]
               for i, j in combinations(rest, 2)):
            return "triangle"
        if any(rest <= neighbors[i] for i in q):
            return "star"
        raise AssertionError(("list without a witness", q))

    counts = Counter(obstruction(q) for q in combinations(range(14), 6))
    check(counts == {"triangle": 2931, "star": 72}, counts)
    print("14 items: adaptive 4, fixed 7. Failed lists of 6:", dict(counts))


def low_depth(t):
    """The all-negative residual is a matching; a missed hub costs >= 3t."""
    n, b = 12*t, 6*t
    pairs = [(a, a+1) for a in range(t, n-1, 2)]
    edges = [(i,v) for i in range(t)
             for v in range(t, t + b + (t-1 if i == 0 else 0))]
    adj = graph(n, edges + pairs)
    for i in range(t):
        check(sum(((adj[i] >> a) & 3) == 3 for a, _ in pairs) >= 3*t, "triangle packing")
        check(adj[i].bit_count() == b + (t-1 if i == 0 else 0), "small star")
    more = supplement(t, list(range(t,n)), adj[:t])
    chosen = (1 << t) - 1 | sum(1 << v for v in more)
    check(chosen.bit_count() == 2*t-1 and fixed_ok(adj, chosen), "small-depth split")
    print(f"n={n}, adaptive={t}, fixed={2*t-1}")


def patterns(k):
    """One-based row indices, a list of (incidence set, multiplicity) pairs."""
    f = [0, 1]
    while len(f) <= k:
        f.append(f[-1] + f[-2])
    cap = f[k]
    w = [0, f[k-1], f[k-2]] + f[k-2:0:-1]
    v = {3: {2, 3}, 4: {1, 4}}
    for i in range(5, k+1):
        v[i] = v[i-2] | {i}
    types = [({1, 2}, 1), ({1, 3}, 1)]
    types += [(v[j-1] | {j}, f[j-1]) for j in range(4, k+1)]
    types.append((v[k], f[k-2]))
    check(sum(count for _, count in types) == 2*cap-1, "multiplicities")
    for i in range(1, k+1):
        check(sum(count for row, count in types if i in row) == cap, "row marginal")
    for row, _ in types:
        check(sum(w[i] for i in row) == cap, "weight cap")
    check(sum((k+1-i)*w[i] for i in range(1, k+1)) == (2*k-4)*cap+2,
          "strict weighted lower bound")
    return types, w, cap


def materialize(t):
    """Realize the lower bound graph. Item IDs are zero based, centers first."""
    types, w, cap = patterns(t-1)
    leaves = 6*t*(2*cap-1)
    n = t + leaves + t % 2
    b = n//2
    pairs = range(t, t+leaves, 2)
    adj = graph(n, ((v, v+1) for v in pairs))
    available = [0] * t
    for row, count in types:
        for i in row:
            available[i-1] += 6*t*count
    check(available[:-1] == [6*t*cap]*(t-1), "degree before trimming")
    # Trim each early row by retaining the first b+t-i eligible leaves.
    start = t
    for row, count in types:
        for i in row:
            take = min(6*t*count, b+t-i-adj[i-1].bit_count())
            adj[i-1] |= ((1 << take)-1) << start
        start += 6*t*count
    adj[t-1] = ((1 << (6*t))-1) << t
    for v in range(t):
        for j in bits(adj[v]):
            adj[j] |= 1 << v
    hubs = (1 << t) - 1
    u = ((1 << n) - 1) ^ hubs
    check(splittable(adj, u), "all-negative branch")
    for i in range(1, t+1):
        neighbors = adj[i-1]
        check(not neighbors & hubs, "adjacent hubs")
        degree = neighbors.bit_count()
        check(degree == (b+t-i if i < t else 6*t), "hub degree")
        check(i + max(0, degree-b) <= t, "first-yes branch")
        check(sum(((neighbors >> a) & 3) == 3 for a in pairs) >= 3*t,
              "missing a center leaves triangles")
    for a in bits(u):
        weight = sum(w[i+1] for i in bits(adj[a] & (hubs >> 1)))
        check(weight <= cap, "leaf charges")
    need = sum(w[i+1] * (adj[i].bit_count()-b) for i in range(t-1))
    lower = t+(need+cap-1)//cap
    # Independently build a fixed plan by rational rounding and check every
    # response class via the graph criterion, not by trusting the budget.
    added = supplement(t, list(bits(u)), adj[:t])
    q = hubs | sum(1 << v for v in added)
    check(fixed_ok(adj, q) and q.bit_count() == lower == 3*t-5, "fixed plan")
    print(f"n={n}, adaptive={t}, fixed={lower}, weights cap={cap}")
    return n, lower


if __name__ == "__main__":
    small()
    fourteen()
    for t in range(1, 4):
        low_depth(t)
    for k in range(3, 101):
        patterns(k)
    for t, expected in [(4, (76, 7)), (5, (156, 10)), (6, (330, 13)),
                        (8, (1208, 19)), (10, (4030, 25)), (12, (12756, 31))]:
        check(materialize(t) == expected, (t, expected))
