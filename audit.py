"""Check whether the single task label recovers the shared tools in this sample."""
from collections import Counter
from itertools import combinations
import build
from network import load_graph, OBSERVED


def compare(catalog, graph):
    tools = {n["id"]: n["name"] for n in graph["nodes"] if n["kind"] == "工具"}
    cases = {w["id"]: w for w in catalog["world"]}
    usage = {k: set() for k in cases}
    for row in graph["edges"]:
        if row["kind"] in OBSERVED and row["to"] in cases:
            usage[row["to"]].update(set(row["from"]) & tools.keys())
    shared, matched = {}, set()
    for a, b in combinations(sorted(cases), 2):
        if cases[a]["task"] == cases[b]["task"]:
            matched.add((a, b))
        common = usage[a] & usage[b]
        if common:
            shared[a, b] = sorted(tools[i] for i in common)
    return shared, matched


def randomization(catalog, shared):
    """Exact descriptive control for task multiplicities 3, 2, 2 and five singletons."""
    counts = sorted(Counter(w["task"] for w in catalog["world"]).values())
    if counts != [1] * 5 + [2, 2, 3]:
        raise ValueError("Control is specific to the 2026-12-18 sample")
    cases = sorted(w["id"] for w in catalog["world"])
    hist = Counter()
    for tri in combinations(cases, 3):
        hits = sum(pair in shared for pair in combinations(tri, 2))
        pairs = list(combinations([v for v in cases if v not in tri], 2))
        for left, right in combinations(pairs, 2):
            if left[0] not in right and left[1] not in right:
                hist[hits + (left in shared) + (right in shared)] += 1
    return hist


if __name__ == "__main__":
    catalog = build.load()
    shared, matched = compare(catalog, load_graph(catalog))
    for pair, names in shared.items():
        print(*pair, *names)
    print("Shared tools / shared task / both", len(shared), len(matched), len(shared.keys() & matched))
    hist = randomization(catalog, shared)
    print("Assignments by overlap", sorted(hist.items()))
    print("Zero overlap", hist[0], "of", sum(hist.values()), hist[0] / sum(hist.values()))
