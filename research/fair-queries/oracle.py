"""小图直接穷举基准，Python 3.10+，仅用标准库。

顶点为 0,...,n-1。边位 i 对应 list(combinations(range(n), 2))[i]，
最低位是 (0, 1)。costs(n)[mask] 给出 (固定提问数, 自适应最坏提问数)。
掩码 0 作为不可能出现的回答分支，成本为 (0, 0)，不列入图的统计。
"""

from collections import Counter
from functools import cache
from itertools import combinations, permutations


EXAMPLE = ((0, 1), (0, 2), (0, 3), (0, 4), (0, 5),
           (1, 3), (1, 4), (1, 5), (2, 3), (2, 4))


def edge_mask(n, edges):
    """把无向边的可迭代对象编为整数，允许两个端点顺序颠倒。"""
    bits = {edge: 1 << i for i, edge in enumerate(combinations(range(n), 2))}
    mask = 0
    for u, v in edges:
        mask |= bits[min(u, v), max(u, v)]
    return mask


@cache
def costs(n):
    """直接比较所有平分、所有固定问集和所有可能的下一问。"""
    if n not in (2, 4, 6):
        raise ValueError("完整成本表只用于 2、4、6 个顶点")
    vertices = range(n)
    edges = tuple(combinations(vertices, 2))
    size = 1 << len(edges)
    incident = [edge_mask(n, (e for e in edges if v in e)) for v in vertices]

    # 两组互换不影响成败。枚举含顶点 0 的一半，记录它能同时切开的边。
    cuts = []
    for left in combinations(vertices, n // 2):
        if 0 in left:
            cuts.append(edge_mask(n, ((u, v) for u, v in edges
                                      if (u in left) != (v in left))))
    done = [any((mask & cut) == mask for cut in cuts) for mask in range(size)]

    # 按问集大小枚举。每个回答模式对应一个边集，和待测图取交即可。
    partitions = []
    for k in range(n + 1):
        for questions in combinations(vertices, k):
            cells = [size - 1]
            for v in questions:
                cells = [part for cell in cells
                         for part in (cell & incident[v], cell & ~incident[v]) if part]
            partitions.append((k, cells))

    table = [(0, 0)] * size
    for mask in range(1, size):
        if done[mask]:
            continue
        fixed = next(k for k, cells in partitions if all(done[mask & c] for c in cells))
        # 有效下一问的两个非空子集都是更小的整数掩码，故已经算完。
        adaptive = 1 + min(max(table[yes][1], table[mask ^ yes][1])
                           for bits in incident if 0 < (yes := mask & bits) < mask)
        table[mask] = fixed, adaptive
    return tuple(table)


def single_graph(n, edges):
    """按实际边集直接枚举，返回固定最少问数、追问深度及最优清单数。"""
    cuts = []
    for group in combinations(range(1, n), n//2):
        cuts.append(frozenset(e for e in edges if (e[0] in group) != (e[1] in group)))
    states = frozenset(edges)

    @cache
    def done(cell):
        return any(cell <= cut for cut in cuts)

    @cache
    def adaptive(cell):
        if done(cell):
            return 0
        options = []
        for v in range(n):
            yes = frozenset(e for e in cell if v in e)
            if yes and yes != cell:
                options.append(max(adaptive(yes), adaptive(cell - yes)))
        return 1 + min(options)

    def works(q):
        groups = {}
        for edge in states:
            ans = tuple(v in edge for v in q)
            groups.setdefault(ans, set()).add(edge)
        return all(done(frozenset(cell)) for cell in groups.values())

    for k in range(n+1):
        count = sum(works(q) for q in combinations(range(n), k))
        if count:
            return k, adaptive(states), count
    raise AssertionError("问完所有物品仍无法分配")


def census(n):
    """返回非空带标号图的联合分布和严格有自适应优势的图掩码集合。"""
    table = costs(n)
    better = frozenset(mask for mask, (f, a) in enumerate(table) if a < f)
    return Counter(table[1:]), better


def check_example(better):
    """逐边核验示例的四个叶子，并遍历所有顶点置换。"""
    mask = edge_mask(6, EXAMPLE)
    if costs(6)[mask] != (3, 2):
        raise AssertionError("示例成本有误")
    left = {(True, True): (0, 2, 3), (True, False): (0, 1, 2),
            (False, True): (0, 3, 4), (False, False): (0, 1, 2)}
    for edge in EXAMPLE:
        first = 1 in edge
        second = (0 if first else 2) in edge
        group = set(left[first, second])
        if len(group) != 3 or len(group.intersection(edge)) != 1:
            raise AssertionError(("示例分配失败", edge))
    orbit = {edge_mask(6, ((p[u], p[v]) for u, v in EXAMPLE))
             for p in permutations(range(6))}
    if orbit != better:
        raise AssertionError("示例的重标号未恰好覆盖全部优势图")


def run():
    expected = {
        2: {(0, 0): 1},
        4: {(0, 0): 36, (1, 1): 20, (2, 2): 7},
        6: {(0, 0): 4105, (1, 1): 13547, (2, 2): 12541,
            (3, 2): 360, (3, 3): 2213, (4, 4): 1},
    }
    for n, reference in expected.items():
        counts, better = census(n)
        if counts != Counter(reference) or sum(counts.values()) != 2 ** (n * (n - 1) // 2) - 1:
            raise AssertionError((n, counts))
        if n == 6:
            check_example(better)
        print(f"n={n}: {dict(sorted(counts.items()))}, adaptive advantage={len(better)}")


if __name__ == "__main__":
    run()
