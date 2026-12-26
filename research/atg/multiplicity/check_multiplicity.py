"""Checks for the ground-window identities. Requires Python 3.10+."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import gcd, pi, sin
from pathlib import Path
from runpy import run_path

from multiplicity import (
    MODELS,
    Sector,
    blocks,
    counts,
    cumulative,
    ground_labels,
    invert,
    ranks,
    sectors,
    separation,
    total,
    units,
)

ROOT = Path(__file__).resolve().parent.parent


def direct(B, sector):
    """Enumerate b and bits independently, testing integrality and exact denominator."""
    local = {p: (u, v) for p, u, v in sector.changes}
    factors = dict(blocks(B))
    primes = sorted(set(local) | set(factors))
    # A prime outside this union would put a new denominator in y.
    for b in range(1, B + 1):
        if B % b or Fraction(sector.conductor, b).numerator != 1:
            continue
        for k in range(len(primes) + 1):
            for E in combinations(primes, k):
                y = {}
                for p in primes:
                    if p in local:
                        y[p] = Fraction(local[p][p in E], b)
                    else:
                        y[p] = Fraction(1, b * (p if p in E else 1))
                z = {p: B * y[p] for p in primes}
                if any(
                    z[p].denominator % p == 0 or z[p].numerator % p == 0
                    for p in factors
                ):
                    continue
                if any(z[p].denominator % p == 0 for p in z):
                    continue
                target = [
                    r
                    for r in range(B)
                    if all(
                        (r * z[p].denominator - z[p].numerator) % P == 0
                        for p, P in factors.items()
                    )
                ]
                assert len(target) == 1
                yield b, E, target[0], sector.orientation * (-1) ** k


def check_labels():
    candidates = [
        Sector(()),
        Sector(((2, 1, -1),)),
        Sector(((2, 1, 5),), -1),
        Sector(((3, 1, -1),)),
        Sector(((3, 1, -2),)),
        Sector(((5, 2, 1),)),
        Sector(((5, -2, -1),), -1),
        Sector(((5, 2, 7),)),
        Sector(((2, -3, 1), (3, -1, 2))),
        Sector(((3, 1, -1), (5, 2, -1)), -1),
        Sector(((3, 1, -1), (5, 1, -1), (7, 1, -1))),
    ]
    n = matched = 0
    for c in candidates:
        for B in [*range(1, 121), 144, 150, 210, 225, 315, 420, 630]:
            actual = sorted(ground_labels(B, c))
            assert actual == sorted(direct(B, c)), (B, c, actual)
            assert len(actual) == (2 ** len(blocks(B)) if B % c.conductor == 0 else 0)
            n += 1
            matched += len(actual)
    print(f"Direct rational labels: {n} denominator/sector tests, {matched} labels.")


def signed(B, mode):
    pos, neg = ranks(B, mode)
    return Counter(
        {r: pos[r] - neg[r] for r in pos.keys() | neg.keys() if pos[r] != neg[r]}
    )


def check_inversion():
    moduli = [*range(1, 361), 420, 525, 630, 663, 1024, 1155, 2310, 30030]
    for mode in MODELS:

        @cache
        def read(B, model=mode):
            return total(B, model)

        for B in moduli:
            pos, neg = ranks(B, mode)
            assert all(
                gcd(r, B) == 1 and pos[r] == neg[-r % B]
                for r in pos.keys() | neg.keys()
            )
            assert all(v % 2 == 0 for v in [*pos.values(), *neg.values()])
            assert pos.total() == neg.total()
            c = cumulative(B, read)
            assert c >= len(blocks(B)) - (B % 4 == 2)
            assert c == len(sectors(B, mode))
            assert invert(B, read) == sum(s.conductor == B for s in sectors(B, mode))
            if mode == "diagonal":
                assert c == len(blocks(B)) - (B % 4 == 2)
                assert invert(B, read) == int(
                    B == 4 or (B > 2 and blocks(B) == ((B, B),))
                )
            if mode in ("cancel", "balanced") or (
                mode == "aligned" and len(blocks(B)) == 1
            ):
                assert signed(B, mode) == signed(B, "diagonal")
            if mode in ("balanced", "aligned"):
                a, b = ranks(B, "balanced")
                assert pos + neg == a + b
    print(
        f"Inversion and symmetry: {len(MODELS) * len(moduli)} model/denominator tests."
    )


def check_winding():
    cor_path = ROOT / "correlations/correlations.py"
    leib_path = ROOT / "leibniz/leibniz.py"
    cor = run_path(str(cor_path)) if cor_path.exists() else None
    leib = run_path(str(leib_path)) if leib_path.exists() else None
    n = m = 0
    for B in [*range(1, 221), 315, 385, 525, 630, 663, 1155]:
        if cor:
            ref = cor["base_index"](B)
            for mode in MODELS:
                terms = [(1, ref)]
                if mode == "neutral":
                    terms.append((1, cor["contrast_index"](B, ())))
                if mode == "triple":
                    terms.append(
                        (1, cor["contrast_index"](B, [(p, 1, -1) for p in (3, 5, 7)]))
                    )
                if mode == "aligned":
                    terms.extend(
                        (2, cor["contrast_index"](B, [(5, 2 * t, t)])) for t in (1, -1)
                    )
                assert signed(B, mode) == cor["combine"](*terms), (B, mode)
                n += 1
            for changes in [((2, 1, 5),), ((3, 1, -2), (5, 1, -1)), ((5, 2, 7),)]:
                pos, neg = counts(B, [Sector(changes, -1)])
                assert cor["combine"]((1, neg), (-1, pos)) == cor["contrast_index"](
                    B, changes
                )
                n += 1
        if leib:
            assert signed(B, "diagonal") == leib["index"](B)
            assert signed(B, "aligned") == leib["index"](B, "five", 2)
            m += 2
    if leib:
        assert leib["pair_cost"](15, signed(15, "aligned")) == {2: 32}
    print(f"Earlier formulas: {n} contrast comparisons, {m} Leibniz comparisons.")


def check_examples():
    assert separation(2, 1, -1) == 4 and separation(5, 2, 7) == 25
    assert [
        total(k) for k in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 25, 30, 60, 105]
    ] == [0, 0, 8, 8, 8, 16, 8, 8, 8, 16, 32, 32, 8, 64, 96, 96]
    assert ranks(5)[0][1] == 4 and ranks(5)[1][1] == 0
    assert total(5, "cancel") == 24 and total(15, "cancel") == 64
    assert tuple(c[1] for c in ranks(5, "cancel")) == (8, 4)
    pos, neg = ranks(15)
    assert [pos[r] for r in units(15)] == [6, 2, 4, 2, 0, 2, 0, 0]
    assert [neg[r] for r in units(15)] == [0, 0, 2, 0, 2, 4, 2, 6]
    for mode, expected in (("balanced", (10, 4)), ("aligned", (6, 8))):
        assert tuple(c[1] for c in ranks(15, mode)) == expected
        assert total(5, mode) == 40 and total(15, mode) == 96
    assert total(105, "triple") == 128
    assert signed(105, "diagonal")[1] == 6 and signed(105, "triple")[1] == 10
    assert signed(15, "neutral")[1] == 8
    for changes in [((2, 2, 1),), ((3, 1, 1),), ((4, 1, 3),), ((5, 2, 3), (5, 1, -1))]:
        try:
            Sector(changes)
        except ValueError:
            continue
        raise AssertionError("invalid contrasts accepted")
    try:
        invert(5, lambda B: 1)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid count accepted")
    print("Tables, examples and input checks passed.")


def check_bands():
    assert 1 / (16 * pi**2) + 1 / 65535 < 1 / 128
    for trace, x, low, high in [
        (1 / 4, pi / 8, 1 / 32, 7 / 32),
        (1 / (4 * pi), pi / 16, 1 / 128, 1 / 16),
    ]:
        assert trace * (1 - x**2 / 6) ** 2 > high
        assert trace * (1 - (1 - x**2 / 6) ** 2) < low
    for j in (0, 1):
        for c in (0, 1):
            for s in (1, -1):
                for x in (0.01, 4, 8, 12, 15.99):
                    xi = -((-1) ** c) * s * x
                    assert -sin(2 * pi * (-1) ** (j + c) * xi / 32) * (-1) ** j * s > 0
    for T in [32, 65535, 65536, 65537]:
        for L in [16, 65536, 65536**4]:
            assert (T < L) == (T + Fraction(5, 128) <= L)
            if T < L:
                assert L % 128 == 0
    print("Band bounds, position signs and cutoff edges passed.")


if __name__ == "__main__":
    check_bands()
    check_examples()
    check_labels()
    check_inversion()
    check_winding()
