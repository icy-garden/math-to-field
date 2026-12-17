"""Exact finite-table and fixed-size audit checks. No network or third-party packages."""
from fractions import Fraction
from math import comb


VISIBLE, UNLABELED, TARGET = 144, 60, 345
BENCHMARKS = (32, 56)


def require(test, message):
    if not test:
        raise ValueError(message)


def admissible(epsilon, minimum_x=30):
    """Exhaust all integer missing counts, conditional on x >= minimum_x."""
    totals = {}
    for x in range(minimum_x, UNLABELED + 1):
        cells = [(12, 12, 60 - x), (12, 48, x)]  # both, A only, B only
        options = []
        for a, b, c in cells:
            # a*d <= (1+epsilon)*b*c; epsilon is a Fraction throughout.
            cap = (1 + epsilon) * b * c // a
            options.append([d for d in range(cap + 1)
                            if abs(a*d - b*c) <= epsilon*b*c])
        totals[x] = {VISIBLE + d + e for d in options[0] for e in options[1]}
        require(totals[x], "no admissible completion")
    return totals


def check_partial_labels(totals):
    """Cross-check every deterministic audit bound against attainable draws."""
    cases = 0
    for n in range(UNLABELED+1):
        for s in range(n+1):
            feasible = [x for x in totals if comb(x, s)*comb(60-x, n-s)]
            require(feasible == list(range(max(30, s), s+60-n+1)), "label bounds")
            cases += 1
    print("partial label combinations checked =", cases)


def cdf(x, n):
    """Cumulative counts for S = 0,...,n. Index k means S < k."""
    out = [0]
    for s in range(n + 1):
        out.append(out[-1] + comb(x, s) * comb(UNLABELED - x, n - s))
    require(out[-1] == comb(UNLABELED, n), "sample weights do not sum")
    return out


def rule(totals, n):
    """Largest safe tails among nonrandomized monotone decisions at sample size n."""
    den = comb(UNLABELED, n)
    F = {x: cdf(x, n) for x in totals}
    big = [x for x, values in totals.items() if max(values) >= TARGET]
    small = [x for x, values in totals.items() if min(values) < TARGET]
    # For ambiguous x both possible truths must be covered.
    lo = max(s for s in range(-1, n+1)
             if all(20*F[x][s+1] <= den for x in big))
    hi = min(s for s in range(n+2)
             if all(20*(den-F[x][s]) <= den for x in small))
    require(lo < hi, "overlapping decisions")
    left = {x: Fraction(row[lo+1], den) for x, row in F.items()}
    right = {x: Fraction(den-row[hi], den) for x, row in F.items()}
    worst = max([left[x] for x in big] + [right[x] for x in small])
    require(worst <= Fraction(1,20), "wrong decision risk exceeds 5%")
    p, q = BENCHMARKS
    require(p not in big and q not in small, "benchmark totals straddle threshold")
    return lo, hi, worst, left[p], right[q], 1-left[47]-right[47]


def report(totals, n):
    lo, hi, worst, p, q, wait = rule(totals, n)
    print(f"n={n}, low <= {lo}, high >= {hi}, max wrong={float(worst):.4%}, "
          f"correct(32,56)=({float(p):.4%},{float(q):.4%}), "
          f"defer(47)={float(wait):.4%}")


def minimum(totals):
    for n in range(UNLABELED+1):
        _, _, _, p, q, _ = rule(totals, n)
        if min(p, q) >= Fraction(4,5):
            return n
    raise ValueError("no feasible fixed-size audit")


def main():
    for x in BENCHMARKS:
        rows = [(12, 12, 60-x, 60-x), (12, 48, x, 4*x)]
        require(all(a*d == b*c for a,b,c,d in rows), "cross product mismatch")
        require(tuple(sum(col) for col in zip(*rows))[:3] == (24,60,60),
                "different visible cells")
        print("x =", x, "rows =", rows, "N =", sum(map(sum, rows)))

    unrestricted = admissible(Fraction(0), minimum_x=0)
    require(all(vals == {204+3*x} for x, vals in unrestricted.items()), "linear rule")
    exact = {x: v for x, v in unrestricted.items() if x >= 30}
    check_partial_labels(exact)
    print("pooled =", 84*84//24, "exact possibilities =", sorted(set.union(*exact.values())))
    require(minimum(exact) == 22, "unexpected audit minimum")
    report(exact, 22)
    n = 22
    # Forced decision using N_hat = 204 + 180 S/n.
    cutoff = next(s for s in range(n+1) if 204*n + 180*s >= TARGET*n)
    wrong = {}
    for x in exact:
        low = Fraction(cdf(x,n)[cutoff], comb(60,n))
        wrong[x] = low if 204+3*x >= TARGET else 1-low
    print(f"plug-in cutoff={cutoff}, worst x={max(wrong,key=wrong.get)}, "
          f"wrong={float(max(wrong.values())):.4%}")

    relaxed = admissible(Fraction(1,10))
    ambiguous = [x for x,v in relaxed.items() if min(v) < TARGET <= max(v)]
    all_values = set.union(*relaxed.values())
    require((min(all_values), max(all_values)) == (279,408), "sensitivity bounds")
    require(ambiguous == list(range(42,54)), "ambiguous cases")
    print("10% bounds =", min(all_values), max(all_values), "ambiguous x =", ambiguous)
    lo, hi, *_ = rule(exact, n)
    risk = {}
    for x, values in relaxed.items():
        row = cdf(x, n)
        risk[x] = max(Fraction(row[lo+1], row[-1]) if max(values) >= TARGET else 0,
                      1-Fraction(row[hi], row[-1]) if min(values) < TARGET else 0)
    require(342 in relaxed[53] and risk[53] == max(risk.values()), "stress check")
    print(f"old rule under 10% tolerance, worst x=53, wrong={float(risk[53]):.4%}")
    require(minimum(relaxed) == 52, "unexpected robust audit minimum")
    report(relaxed, 22)
    report(relaxed, 52)


if __name__ == "__main__":
    main()
