"""Finite checks for the comparison note. Run with Python 3.10+."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import gcd, prod
from pathlib import Path
from runpy import run_path

from comparison import (
    border,
    height_base,
    matmul,
    pair,
    projector_map,
    rank,
    reference,
    smith_two,
    table,
    table_vector,
    transfer_rows,
    units,
)


def shear(v):
    return [[1] + [0] * len(v)] + [
        [x] + [int(i == j) for j in range(len(v))] for i, x in enumerate(v)
    ]


def test_examples():
    eye = projector_map(0)
    fixed = [[1, 1, 1, 1], [1, 0, 0, -1], [0, 1, -1, 0]]
    for a in range(-32, 33):
        X = table(a)
        assert pair(a)[:5] == (6 + a, 2, 2 + (a != 0), 2 + (a != -2), 4 * abs(a))
        assert [sum(row) for row in X] == [8, -8]
        assert [sum(col) for col in zip(*X)] == [4, 4, -4, -4]
        assert X[1] == [-x for x in reversed(X[0])]
        assert sum(x * x for row in X for x in row) == 64 + 8 * (a + 2) ** 2
        assert [[row[i] for i in [1, 0, 3, 2]] for row in X] == table(-4 - a)
        A = projector_map(a)
        assert matmul(table(0), A) == X
        assert matmul(fixed, A) == fixed
        for u in units(5):
            multiply = [[int(r == s * u % 5) for s in units(5)] for r in units(5)]
            assert matmul(multiply, A) == matmul(A, multiply)
        if a != -2:
            inverse = projector_map(Q(-2 * a, 2 + a))
            assert matmul(A, inverse) == eye
            assert matmul(X, inverse) == table(0)
        else:
            assert rank(A) == 3
    assert matmul(projector_map(-4), projector_map(-4)) == eye
    for a, denominator in ((2, 4), (-1, 8)):
        assert {x.denominator for row in projector_map(a) for x in row} == {denominator}
    assert smith_two(table(-4)) == smith_two(table(0)) == (2, 8)
    assert smith_two(table(-2)) == smith_two(table(2)) == (4, 4)
    print("65 tables at 15 passed the rank, permutation and exact local map checks.")


def test_transfer():
    for primes, k in product(((3, 5), (3, 5, 7)), (-4, -1, 0, 1, 2)):
        v = table_vector(primes, k)
        rows = transfer_rows(primes, v)
        if len(primes) == 2:
            assert v[1, 1] == 6 + k
            assert len(rows) == 56 and rank(rows) == 48 + (k != 0)
        else:
            assert v[1, 1, 1] == 6 + 4 * k
            assert len(rows) == 432 and rank(rows) == 384 + 6 * (k != 0)
            original = table_vector(primes, 0)
            for i in range(3):
                sums = Counter()
                for pt, x in v.items():
                    sums[pt[:i] + pt[i + 1 :]] += x - original[pt]
                assert not any(sums.values())
    print(
        "Full transfer ranks agree at 15 and 105. All three pair projections kill the triple correction."
    )


def test_prices():
    for d in range(2, 46):
        for u in units(d):
            minimum = min(
                max(abs(a), b)
                for a in range(-d, d + 1)
                for b in range(1, d + 1)
                if (a - u * b) % d == 0 and gcd(b, d) == gcd(a, b) == 1
            )
            assert minimum == height_base(d, u)
            assert (minimum == 1) == (u in (1, d - 1))
    for n in range(1, 65):
        assert height_base(5, pow(2, n, 5)) == 1 + n % 2
    for m in range(6):
        for factors in product(((1, 1), (-1, 1), (2, 1), (-3, 2), (5, 3)), repeat=m):
            largest = max(abs(prod(xs)) for xs in product(*factors))
            assert largest == prod(max(abs(a), b) for a, b in factors)
            for p in (2, 3, 5, 7):
                affected = sum((a * b) % p == 0 for a, b in factors)
                rank_mod = sum(prod(xs) % p != 0 for xs in product(*factors))
                assert rank_mod == 2 ** (m - affected)
    print(
        "Brute-force reduced rational heights through 45 and integral ranks modulo 2, 3, 5 and 7 passed."
    )


def test_previous(earlier):
    base = earlier["base_index"]
    contrast = earlier["contrast_index"]
    crt = earlier["crt"]
    combine = earlier["combine"]
    cost = earlier["pair_cost"]
    blocks = earlier["blocks"]
    move = earlier["move"]

    for a in range(-32, 33):
        X = table(a)
        mu = Counter({r: X[r % 3 - 1][r % 5 - 1] for r in units(15)})
        assert cost(15, mu) == Counter({2: 4 * abs(a)})
        if a % 2 == 0:
            assert mu == combine((1, base(15)), (a // 2, contrast(15, ())))
    for k in (-1, 0, 1, 2):
        v = table_vector((3, 5, 7), k)
        triple = contrast(105, [(p, 1, -1) for p in (3, 5, 7)])
        mu = combine((1, base(105)), (k, triple))
        assert all(mu[r] == v[r % 3, r % 5, r % 7] for r in units(105))
    assert earlier["new_rank"](105) == (15, 8)

    pairs = perturbed = 0
    for m in range(2, 241):
        if len(blocks(m)) != 2:
            continue
        (p, P), (q, D) = blocks(m)
        pairs += 1
        first, second = reference(P), reference(D)
        alpha = combine((1, base(P)), (-1, move(P, base(P), q)))
        beta = combine((1, base(D)), (-1, move(D, base(D), p)))
        residues = [[crt(m, {p: u, q: v}) for v in units(D)] for u in units(P)]
        I = [
            [alpha[u] * y + x * beta[v] for v, y in zip(units(D), second)]
            for u, x in zip(units(P), first)
        ]
        original = base(m)
        assert I == [[original[r] for r in row] for row in residues]
        assert not cost(m, original)
        full = border(I, first, second)
        assert rank(full) == 2
        if m <= 60 or m in (77, 105, 225):
            start = border([[0] * len(second) for _ in first], first, second)
            left = shear([alpha[u] for u in units(P)])
            right = shear([beta[v] for v in units(D)])
            assert matmul(matmul(left, start), list(zip(*right, strict=True))) == full
        changes = [contrast(m, ())]
        if P > 2 and D > 2:
            changes.append(contrast(m, [(p, 1, units(P)[1]), (q, 1, units(D)[1])]))
        for delta in changes:
            candidate = combine((1, original), (-1, delta))
            X = [[candidate[r] for r in row] for row in residues]
            error = [[delta[r] for r in row] for row in residues]
            assert rank(border(X, first, second)) == 2 + rank(error)
            assert bool(cost(m, candidate)) == bool(delta)
            perturbed += int(bool(delta))
    print(
        f"Earlier calculator agrees on {pairs} two-prime moduli through 240 and {perturbed} nonzero perturbations."
    )

    def change(m, v):
        if m % 5:
            return Counter()
        even = combine((1, v), (1, move(m, v, crt(m, {5: -1}))))
        return combine((1, move(m, even, crt(m, {5: 2}))), (-1, even))

    H, J = {}, {}
    for m in range(1, 241):
        h = combine(*[(1, earlier["atom"](m, [(p, 1, -1)])) for p, _ in blocks(m)])
        H[m] = change(m, h)
        J[m] = combine((1, base(m)), (1, change(m, base(m))))
        assert J[m] == combine((1, base(m)), (1, earlier["symmetrize_index"](m, H[m])))
        if len(blocks(m)) <= 1:
            assert J[m] == base(m) and not H[m]
        for q, _ in blocks(m):
            d = m // q
            for family in (H, J):
                expected = family[d]
                if d % q:
                    expected = combine((1, expected), (-1, move(d, expected, q)))
                assert earlier["reduce_to"](d, family[m]) == expected
    assert [
        [J[15][crt(15, {3: u, 5: v})] for v in units(5)] for u in units(3)
    ] == table(-8)
    assert cost(15, J[15]) == Counter({2: 32})
    for m in (45, 105, 125, 225):
        weights = earlier["analyze"](m, H)
        assert earlier["synthesize"](m, weights) == H[m]
    for m in (5, 25, 125):
        rows = []
        for r in units(m):
            v = Counter({r: 1})
            rows.append(combine((1, v), (1, change(m, v))))
        assert rank(rows) == len(rows)
    print(
        "Coherent changes passed every prime reduction through 240, integer reconstruction and rank tests at 5, 25, 125."
    )


if __name__ == "__main__":
    test_examples()
    test_transfer()
    test_prices()
    source = Path(__file__).resolve().parents[1] / "correlations" / "correlations.py"
    if source.exists():
        test_previous(run_path(str(source)))
    else:
        print(
            "The sibling correlations calculator is absent. Cross-version checks skipped."
        )
