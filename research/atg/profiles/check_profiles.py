"""Independent finite checks for the ground-profile note, Python 3.10+."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, isclose, lcm, log, sqrt
from pathlib import Path
from runpy import run_path

from profiles import (
    MODELS,
    aggregates,
    conductor,
    copies,
    count,
    factors,
    lines,
    lower_fraction,
    reference,
    rho,
    split_lines,
    table,
)

ROOT = Path(__file__).resolve().parent.parent


def indices(rows):
    return Counter({r: w for r, (_, _, w) in rows.items() if w})


def check_windows():
    mul = ROOT / "multiplicity/multiplicity.py"
    leb = ROOT / "leibniz/leibniz.py"
    earlier = run_path(str(mul)) if mul.exists() else None
    rule = run_path(str(leb)) if leb.exists() else None
    moduli = [*range(1, 401), 420, 525, 630, 663, 1024, 1155, 2310, 30030]
    matched = removed = 0
    for B in moduli:
        rows = {model: table(B, model) for model in MODELS}
        base = rows["diagonal"]
        w = 2 ** len(factors(B))
        r = 4 * w * (len(factors(B)) - (B % 4 == 2))
        assert reference(B) == r == count(B, "diagonal")
        assert count(B, "opposite") == r + 8 * w * (B % 5 == 0)
        assert count(B, "split") == r + 4 * w * (B % 5 == 0)
        assert count(B, "trimmed") == sum(abs(v) for v in indices(base).values())
        assert count(B, "narrow") == 0
        for mode, values in rows.items():
            for u, (a, b, z) in values.items():
                assert gcd(B, u) == 1 and min(a, b) >= 0
                assert values[-u % B] == (b, a, -z)
                if mode != "narrow":
                    assert a - b == z
                if mode == "trimmed":
                    assert a + b == abs(z)
            if mode != "split" or len(factors(B)) <= 1 or B == 55:
                assert indices(values) == indices(base)
        survivors, pairs = split_lines(B)
        assert Counter(survivors) + Counter(
            t for pair in pairs for t in pair
        ) == Counter(lines(B))
        assert len(survivors) * 4 + len(pairs) * 8 == r
        for first, second in pairs:
            assert first.sign * second.residue % B == (-second.sign * first.residue) % B
            assert len(factors(B)) >= 2
            for x in (first, second):
                assert x.bits or x.base_denominator != (4 if x.mark == 2 else x.mark)
        removed += len(pairs)
        if earlier:
            for mode, classic in (("diagonal", "diagonal"), ("opposite", "cancel")):
                pos, neg = earlier["ranks"](B, classic)
                assert {i: (a, b) for i, (a, b, _) in rows[mode].items()} == {
                    u: (pos[u], neg[u]) for u in pos.keys() | neg.keys()
                }
                matched += 1
        if rule:
            assert rule["index"](B) == indices(base)
            assert rule["index"](B, "five", -1) == indices(rows["split"])
            matched += 2
    print(
        f"Five models at {len(moduli)} denominators. Matched {matched} earlier tables and checked {removed} removed pairs."
    )


def check_reference():
    # General single, deeper, mixed and empty marks in equation (4).
    mul = ROOT / "multiplicity/multiplicity.py"
    if not mul.exists():
        return
    earlier = run_path(str(mul))
    sector = earlier["Sector"]
    all_sectors = [
        sector(()),
        sector(((5, 2, 7),), -1),
        sector(((2, 1, -1), (3, 1, -1))),
        sector(((3, 1, -1), (5, 1, -1), (7, 1, -1))),
        sector(((2, 1, 5),)),
        sector(((3, 1, -1),), -1),
        sector(((5, 1, 2),)),
        sector(((5, 1, -2),)),
    ]
    for B in range(1, 301):
        active = [c for c in all_sectors if B % c.conductor == 0]
        pos, neg = earlier["counts"](B, active)
        tot = pos.total() + neg.total()
        left = right = 0
        for _, P in factors(B):
            a, b = earlier["counts"](P, active)
            winding = sum(abs(a[u] - b[u]) for u in a.keys() | b.keys())
            left += winding
            excess = (
                8 * sum(c.conductor > 1 and P % c.conductor == 0 for c in active)
                - winding
            )
            assert excess >= 0
            right += excess
        outside = sum(len(c.changes) != 1 for c in active)
        assert 2 * tot - 2 ** len(factors(B)) * left == 2 ** len(factors(B)) * (
            right + 8 * outside
        )
    print("Reference decomposition at 300 moduli with empty, higher and mixed marks.")


def check_averages():
    expected = {
        10: (80, 128),
        100: (2352, 3088),
        1000: (43232, 54336),
        10000: (659048, 807576),
        1000000: (117877512, 140197992),
    }
    assert {x: (a, b) for x, a, b in aggregates(expected)} == expected
    for x, a, b in aggregates([10, 100, 1000, 10000, 1000000]):
        assert log(b / a) > 0
    a = b = 0
    for k, x, y in aggregates(range(1, 301)):
        a += count(k, "diagonal")
        b += count(k, "opposite")
        assert (a, b) == (x, y)
    extra = {1: 1, 4: 1, 5: 2, 12: 2, 25: 1, 105: 3}
    for x, a, b in aggregates([5, 12, 16, 28, 60, 105, 125, 210, 289, 510], extra):

        def weight(k):
            return sum(
                all(d % (p * p) for p, _ in factors(d))
                for d in range(1, k + 1)
                if k % d == 0
            )

        S = {d: sum(weight(k) for k in range(d, x + 1, d)) for d in extra}
        assert b - a == 4 * sum(extra[d] * S[d] for d in extra)
        assert a == 4 * sum(
            weight(k) * sum(k % (4 if p == 2 else p) == 0 for p, _ in factors(k))
            for k in range(1, x + 1)
        )
    # One nested common denominator, including all f_p as soon as X >= 4.
    M = 1
    for x in range(1, 14):
        M = lcm(M, x)
        if x >= 4:
            k = len(factors(M))
            assert count(M, "diagonal") == 4 * 2**k * k
            assert count(M, "opposite") == 4 * 2**k * (k + 2 * (x >= 5))
    for d in range(1, 251):
        # Check the density by summing over fractions of units (Dedekind psi).
        psi = sum(
            d // t
            for t in range(1, d + 1)
            if d % t == 0 and all(t % (p * p) for p, _ in factors(t))
        )
        assert rho(d) == Fraction(2 ** len(factors(d)), psi)
    assert (
        rho(5) == Fraction(1, 3)
        and rho(4) == Fraction(1, 3)
        and rho(15) == Fraction(1, 6)
    )
    print(
        "Pooled ranks through 1,000,000, weighted divisor sums and nested denominators passed."
    )


def check_examples():
    assert [count(15, k) for k in MODELS] == [32, 64, 24, 0, 48]
    assert [conductor(15, k) for k in MODELS] == [0, 0, Fraction(-1, 2), 0, 0]
    assert conductor(5, "opposite") == 3 and conductor(5, "split") == 2
    assert [table(15, k)[1][2] for k in MODELS] == [6, 6, 6, 6, 10]
    assert table(55, "split")[34] == (2, 0, 2)
    assert table(55, "diagonal")[34] == (4, 2, 2)
    assert table(15, "trimmed")[4] == (2, 0, 2)
    assert table(15, "trimmed")[11] == (0, 2, -2)
    assert [
        (x.mark, x.bits, x.base_denominator, x.residue, x.sign)
        for x in split_lines(15)[1][0]
    ] == [(3, (5,), 3, 11, -1), (5, (5,), 15, 4, -1)]
    for t, s, n in product(range(8), range(8), range(1, 8)):
        k = copies(t, s, n)
        if t == 0:
            assert k == 0
        elif s == 0:
            assert k is None
        else:
            assert (k - 1) * s**n < t**n <= k * s**n
    assert copies(24, 8, 100) == 3**100
    assert lower_fraction(0, 0, 1) == 1 and lower_fraction(0, 1, 1) == 0.5
    assert isclose(lower_fraction(0.6, 2, 2), 0.16)
    delta = 2**-20
    shift = delta * (sqrt(2) - 1)
    assert 278920 * delta + (0.5 - delta) * sqrt(2) + 2 * shift < 0.974
    assert 2 / 128 < 1 / 8 and 1 / 128 < 1 / 32
    print(
        "Examples, explicit labels, two-error arithmetic, copy counts and metric budget passed."
    )


if __name__ == "__main__":
    check_windows()
    check_reference()
    check_averages()
    check_examples()
