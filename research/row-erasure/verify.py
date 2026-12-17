"""Verify two cyclic arrays by direct enumeration and by phase differences.

Run from the repository root with Python >= 3.10. No external packages.
Coordinates and erased-row indices start at zero.
"""

from collections import Counter, defaultdict
from itertools import accumulate, product


SEED = "001?110?"
# Carey et al. (2025), Example 6.2, https://doi.org/10.1007/s10623-025-01609-9
PAPER = "0017020304050607112722313733414247445152535755616263646776654321"
ALTERNATE = "0074066225636703773347232753176126413044355215710146511602450542"
H, W, SIDE = 64, 8, 4


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def fills(pattern):
    """Choose each visible wildcard independently, in row-major order."""
    for bits in product("01", repeat=pattern.count("?")):
        values = iter(bits)
        yield "".join(next(values) if bit == "?" else bit for bit in pattern)


def flip(word, index):
    bit = "1" if word[index] == "0" else "0"
    return word[:index] + bit + word[index + 1:]


def seed_decoder():
    phases = {}
    for phase in range(W):
        pattern = (SEED * 2)[phase:phase + SIDE]
        check(pattern.count("?") == 1, "invalid seed wildcard count")
        for word in fills(pattern):
            check(word not in phases, f"ambiguous seed word {word}")
            phases[word] = phase
    check(len(phases) == 2**SIDE, "incomplete seed decoder")
    return phases


def make_array(sequence):
    """Rotate the previous row left, starting with the unshifted seed."""
    check(len(sequence) == H and set(sequence) <= set("01234567"), "bad shifts")
    row = SEED
    rows = []
    for shift in map(int, sequence):
        row = row[shift:] + row[:shift]
        rows.append(row)
    check(row == SEED, "shifts do not close")
    return rows


def direct_lookup(rows, offsets):
    """No arithmetic on phases here. Read the literal array at every origin."""
    table = defaultdict(list)
    for r, c in product(range(H), range(W)):
        pattern = "".join(
            rows[(r + dr) % H][(c + dc) % W]
            for dr in offsets for dc in range(SIDE)
        )
        check(pattern.count("?") == len(offsets), "unexpected wildcard count")
        for word in fills(pattern):
            table[word].append((r, c))
    return table


def differences(values):
    return tuple((b - a) % W for a, b in zip(values, values[1:]))


def check_phases(sequence, offsets, table, seed):
    """Independently generate the row lookup by summing the increments."""
    p = [v % W for v in accumulate(map(int, sequence))]
    index = defaultdict(list)
    for r in range(H):
        key = differences([p[(r + dr) % H] for dr in offsets])
        index[key].append(r)
    for word, origins in table.items():
        phases = [seed[word[j:j + SIDE]] for j in range(0, len(word), SIDE)]
        predicted = [
            (r, (phases[0] - p[(r + offsets[0]) % H]) % W)
            for r in index[differences(phases)]
        ]
        check(predicted == origins, f"decoder mismatch for {word}")
    return len(index)


def audit(label, sequence, seed):
    rows = make_array(sequence)
    print(label)
    print("  erased  pairs  distinct_words  unique_origins  max_candidates")
    for erased in range(SIDE):
        offsets = [k for k in range(SIDE) if k != erased]
        table = direct_lookup(rows, offsets)
        pair_count = check_phases(sequence, offsets, table, seed)
        unique = Counter(v[0] for v in table.values() if len(v) == 1)
        check(sum(map(len, table.values())) == H * W * 8, "wrong case count")
        check(all(n == 8 for n in unique.values()), "only some fills unique")
        stats = pair_count, len(table), len(unique), max(map(len, table.values()))
        print(f"  {erased:6}  {stats[0]:5}  {stats[1]:14}  {stats[2]:14}  {stats[3]:14}")
        ambiguous = label == "paper" and erased in (1, 2)
        expected = (43, 2752, 224, 4) if ambiguous else (64, 4096, 512, 1)
        check(stats == expected, f"unexpected stats for {label}, erased={erased}")
        if ambiguous:
            word, origins = next((w, v) for w, v in table.items() if len(v) > 1)
            print(f"          collision {word} -> {origins}")
        else:
            for word, origins in table.items():
                wrong = sum(table[flip(word, j)] != origins for j in range(len(word)))
                check(wrong == 9, "unexpected single-bit mislocation count")
    return rows


def intact_window_test(rows):
    """A fixed-bit error can be detected, but not always corrected."""
    table = direct_lookup(rows, range(SIDE))
    check(len(table) == H * W * 16, "intact window collision")
    neighbor = {}
    witness = None
    for word, [origin] in table.items():
        for j in range(len(word)):
            received = flip(word, j)
            if received in table:
                check(table[received] == [origin], "silent mislocation")
                continue
            prior, prior_word = neighbor.setdefault(received, (origin, word))
            if prior != origin and witness is None:
                witness = f"{prior} {prior_word} -> {received} <- {word} {origin}"
    check(witness is not None, "missing ambiguous one-error example")
    print("Intact, one unknown bit error:", witness)


def main():
    seed = seed_decoder()
    audit("paper", PAPER, seed)
    rows = audit("alternate", ALTERNATE, seed)
    intact_window_test(rows)
    print("OK: 2 arrays x 4 known erasures x 512 origins x 8 fills = 32768 cases")


if __name__ == "__main__":
    main()
