"""Run offline, optionally pass the original HSL monthly CSV and/or season ZIP."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
import json
from pathlib import Path
from random import Random
import sys

from menus import (best_two, cap, certificate, envelope, fits, layer_optimum,
                   layouts, pair_cost, ratio_bound, ratio_plans)
from prepare import DIGEST, extract, peak


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def compact_hash(days):
    return sha256(json.dumps(days, separators=(",", ":")).encode()).hexdigest()


def projections():
    """All nonempty histories and prospective demands in the binary 3-cube."""
    cube = list(product(range(2), repeat=3))
    for k in range(1, 4):
        service_sets = {sum(1 << i for i, d in enumerate(cube)
                            if any(fits(d, plan) for plan in plans))
                        for plans in combinations_with_replacement(cube, k)}
        for hist in range(1, 256):
            rows = [d for i, d in enumerate(cube) if hist >> i & 1]
            forced = 255
            for mask in service_sets:
                if hist & mask == hist:
                    forced &= mask
            projected = sum(1 << i for i, d in enumerate(cube)
                            if certificate(rows, d, k) is None)
            check(projected == forced, ("projection", k, hist))
    print("Projection equivalence: 6,120 binary history / menu size / test day cases.")


def trades():
    """Every group of k-1 sites has the same full frequency table, yet costs differ."""
    for k in (2, 3, 4):
        m = 2*k
        original = [sum(1 << i for i in s) for s in combinations(range(m), k)]
        changed = []
        for mask in original:
            pairs = [(mask >> (2*i)) & 3 for i in range(k)]
            copies = 2*(pairs.count(2) % 2) if all(pairs) else 1
            changed.extend([mask]*copies)
        for group in combinations(range(m), k-1):
            sub = sum(1 << i for i in group)
            check(Counter(x & sub for x in original) == Counter(x & sub for x in changed),
                  ("unequal marginals", k, sub))

        def possible(days, size):
            # Any smaller binary plan can be enlarged to exactly size.
            full = (1 << len(days))-1
            masks = []
            for indices in combinations(range(m), size):
                stocked = sum(1 << i for i in indices)
                masks.append(sum(1 << j for j, d in enumerate(days) if d & stocked == d))
            for group in combinations_with_replacement(masks, k):
                union = 0
                for mask in group:
                    union |= mask
                if union == full:
                    return True
            return False

        check(not possible(original, m-1) and possible(changed, m-1)
              and not possible(changed, m-2), ("trade", k))
        print(f"{k} layouts, {m} stations, {len(original)} days: {m} vs {m-1}.")


def verify_bound():
    def verify_one(panel):
        plans = ratio_plans(panel)
        check(all(any(fits(d, plan) for plan in plans) for d in panel), ("cover", panel))
        check(cap(plans) <= ratio_bound(len(panel[0])) * pair_cost(panel), ("bound", panel))

    for panel in combinations_with_replacement(list(product(range(3), repeat=3)), 3):
        verify_one(panel)
    rng = Random(20261219)
    for m in range(1, 15):
        for _ in range(30):
            panel = [[rng.randrange(40) for _ in range(m)] for _ in range(rng.randrange(1, 11))]
            verify_one(panel)
    # Exact optima on two-site splits of q, using direct partition enumeration.
    for q in range(1, 6):
        panel = set()
        for i, j in combinations(range(3), 2):
            for h in range(q+1):
                d = [0]*3
                d[i], d[j] = h, q-h
                panel.add(tuple(d))
        opt, _ = best_two(sorted(panel))
        check(pair_cost(sorted(panel)) == 2*q and 3*opt >= 7*q-2, ("lower", q))
    print("Ratio construction: 3,654 small multisets, 420 seeded panels and 5 lower examples.")


def replay(rows):
    weeks = [rows[i:i+7] for i in (7, 14, 21)]
    train = weeks[0]
    _, masks = best_two(train)
    check(masks == [19, 51], masks)
    h = masks[0]
    template = layouts(train, h)
    check([sum(p) for p in template] == [126, 140] and layouts(train, 51) == template,
          "two tied partitions must give the same pair of minimal layouts")
    scores = []
    for w in weeks:
        opt, _ = best_two(w)
        check(layer_optimum(w) == opt, "inventory-level cross-check")
        scores.append((max(map(sum, w)), pair_cost(w), sum(envelope(w)), opt,
                       cap(layouts(w, 0b0110000)), cap(layouts(w, h))))
    check(scores == [(117, 149, 166, 140, 166, 140),
                     (128, 147, 161, 140, 159, 143),
                     (127, 133, 137, 127, 137, 132)], scores)
    print("Day, pair of days, common, best two, weekend split, transferred split:", scores)
    check([10*r[3] <= 9*r[2] for r in scores[1:]] == [True, False], "forecast 1")
    check(all(r[5] <= r[4] for r in scores[1:]), "forecast 2")

    test = list(enumerate(rows[14:], 15))
    frozen = [i for i, d in test if fits(d, template[0 if h >> ((i-15) % 7) & 1 else 1])]
    oracle = [i for i, d in test if any(fits(d, p) for p in template)]
    check(frozen == oracle == [25, 27, 28], "fixed layouts")
    # Every 140-bike menu covering training dominates one of the two optimal
    # pairs of group envelopes. The second envelope has no reserve. Test every
    # subset of otherwise uncovered days for a common top-up to the first.
    uncovered = [d for i, d in test if i not in oracle]
    add = max(size for size in range(len(uncovered)+1)
              for group in combinations(uncovered, size)
              if sum(envelope([template[0], *group])) <= 140)
    check(len(oracle)+add == 7, "optimistic top-up")
    print("Frozen layouts:", frozen, "best possible hindsight top-up and routing:", len(oracle)+add)

    passes = [[i for i, d in test if certificate(train, d, k) is None] for k in (1, 2, 10)]
    check(passes == [[24, 25, 27, 28], [25, 27], [25, 27]], "forecast 3")
    check(fits(rows[27], template[1]) and certificate(train, rows[27], 2) == (5, 6),
          "failed certificate does not imply failure of every menu")
    history = rows[:14]
    check(certificate(history, rows[27], 2) is None and
          certificate(history, rows[27], 10) is not None, "extra projection example")
    print("Days passing 1-, 2-, 10-site checks:", passes)


def main():
    obj = json.loads(Path(__file__).with_name("june.json").read_text(encoding="utf-8"))
    rows = obj["needs"]
    check(compact_hash(rows) == "b5f678f7e8cbbbd28b7d7f67a0a275dbd3c429340c8d15cc30dbe1cd7df62aae",
          "independent station table")
    check(peak([(1, 1), (1, -1)]) == 0 and peak([(1, 1), (1, -1)], depart_first=True) == 1,
          "same timestamp")
    for path in map(Path, sys.argv[1:]):
        check(extract(path) == obj, "public file does not reproduce table")
        if sha256(path.read_bytes()).hexdigest() == DIGEST:
            raw = extract(path, raw=True)
            check(raw["stations"] == obj["stations"] and
                  raw["needs"] == [[2*x for x in row] for row in rows] and
                  raw["counts"] == {k: 2*v for k, v in obj["counts"].items()}, "raw doubling")
        print("Raw input reproduced the table:", path.name)
    replay(rows)
    alternate = [row[:] for row in rows]
    for i, j, value in obj["depart_first_changes_day_column_value"]:
        alternate[i-1][j-1] = value
    check(compact_hash(alternate) == "535e4e010acb94eb442e146b4424b013abacc5fd684088adf2ad50d9b2861ad8",
          "tie order")
    check([best_two(alternate[i:i+7])[0] for i in (7, 14, 21)] == [140, 140, 127],
          "alternative order optima")
    check([sum(certificate(alternate[7:14], d, k) is None for d in alternate[14:])
           for k in (1, 2)] == [6, 3], "alternative order certificate")
    projections()
    trades()
    verify_bound()


if __name__ == "__main__":
    main()
