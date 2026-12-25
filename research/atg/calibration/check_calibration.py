"""Independent arithmetic and analytical checks. Python 3.10+, stdlib."""

from fractions import Fraction
from math import gcd, isclose, log, pi, sqrt

from calibration import (
    COST,
    DELTA,
    GAP,
    affine_excess,
    ambiguous_ratios,
    determinant,
    edge_bound,
    from_phase,
    graded_excess,
    level_count,
    loss,
    primitive_pair,
    real_level,
    recover,
    safe_bound,
    spacing,
)


def prime_exponents(n):
    p = 2
    while p * p <= n:
        w = 0
        while n % p == 0:
            n //= p
            w += 1
        if w:
            yield p, w
        p = 3 if p == 2 else p + 2
    if n != 1:
        yield n, 1


def check_prices():
    cases = 0
    for a in range(1, 151):
        for b in range(1, 201):
            if gcd(a, b) > 1:
                continue
            ratio = Fraction(a, b)
            d1 = b * (b + a)
            d2 = b * (b + 2 * a) // gcd(b, 2) ** 2
            assert recover(d1, d2) == ratio
            assert primitive_pair(ratio, 1) == (b, b + a)
            for k, d in ((1, d1), (2, d2)):
                assert d == determinant(ratio, k)
                factors = list(prime_exponents(d))
                assert isclose(
                    sum(w * log(p) for p, w in factors), log(d), abs_tol=1e-12
                )
                if a <= 15 and b <= 25:
                    x, y = primitive_pair(ratio, k)
                    for scale in (0.1, 1, 2, 8):
                        total = sum(loss(d, p, scale) for p, w in factors)
                        assert 0 <= total <= scale * log(x * x + y * y) / 2 + 1e-13
            cases += 1
    for pair in [(1, 1), (0, 4), (40, 20), (80, 51), (4, 11), (14, 14)]:
        try:
            recover(*pair)
        except ValueError:
            continue
        raise AssertionError(pair)
    assert recover(274878431232, 68719738880) == DELTA / GAP
    for N in range(2**21, 2**21 + 150):
        if N % 3 == 0:
            continue
        u, v = ambiguous_ratios(N)
        assert 0 < v < u <= DELTA / GAP and u / v > 8_000_000
        assert (
            determinant(u, 1)
            == determinant(v, 1)
            == N * (N + 1) * (2 * N + 1) * (2 * N + 3)
        )
        assert determinant(u, 2) != determinant(v, 2)
    print(
        f"{cases:,} reduced ratios, 100 distinct first-table ambiguities and matrix loss tests passed."
    )


def check_laws():
    assert abs(safe_bound() - 0.9731042728194265) < 1e-14
    assert DELTA < (1 - 1 / sqrt(2)) / (COST - sqrt(2)) < 2 * DELTA
    assert safe_bound(2 * DELTA) > 1
    for t in [DELTA, DELTA / 2, Fraction(1, 1_000_000), Fraction(1, 10**14)]:
        assert safe_bound(t) + float(t) / 5 < 1
        for m in [1, 2, 3, 4, 10, 11, 99, 500, 123456]:
            assert spacing(m, t) > float(t) / (10 * sqrt(m))
            assert isclose(
                affine_excess(m, t) + spacing(m, t),
                affine_excess(m + 1, t),
                rel_tol=1e-13,
            )
            z = graded_excess(m, t)
            assert isclose(z * (1 + z), float(t) ** 2 * (m - 1), rel_tol=1e-14)
            assert (
                0
                <= sqrt(float(GAP) ** 2 + float(t) ** 2 * (m - 1)) - float(t) * sqrt(m)
                <= float(GAP - t) + 1e-15
            )
        a, b = affine_excess(2, t), affine_excess(3, t)
        assert 2 * a * (1 + a) > b * (1 + b)
    assert [real_level(2**i) for i in (1, 2, 4, 5, 16, 17, 64, 65)] == [
        1,
        1,
        1,
        2,
        2,
        3,
        3,
        4,
    ]
    # The proof uses pi^2 < 10 and sin(x)/x >= 1-x^2/6.
    width = Fraction(1, 8)
    conservative = (
        width / 2 * (1 - 10 * width**2 / 24) ** 2 - Fraction(40, 3) * width**3
    )
    assert 1 / 32 < conservative < edge_bound()
    assert 8 / (40 * pi * sqrt(2)) > 1 / (64 * pi * pi)
    print(
        "Cost bounds, level products, radial laws and uniform edge inequality passed."
    )


def check_phase():
    for j in range(1, 97):
        for k in range(80):
            assert from_phase(Fraction(k, 1 + k), Fraction(1, 1 + j)) == (k, j, k + j)
    for v in [(1, Fraction(1, 2)), (0, 1), (Fraction(1, 3), Fraction(1, 2)), (0, 0)]:
        try:
            from_phase(*v)
        except ValueError:
            continue
        raise AssertionError(v)
    for j in range(1, 50):
        intersection = set(range(j, 2 * j)) & set(range(j + 1, 2 * j + 2))
        assert len(intersection) == j - 1
    print("7,680 phase inversions and adjacent slot overlaps passed.")


def check_growth():
    # Independently enumerate levels after raising the two branches to
    # integer powers, so no rounding at a boundary is involved.
    for prefix in (1, 2, 4, 7, 25):
        for steps in (0, Fraction(1, 2), 1, Fraction(5, 3), 2, 3):
            for q in (1, 2, 3):
                m = 1
                while True:
                    power = m**q if m <= prefix else m * prefix ** (q - 1)
                    if power > (1 + steps) ** (2 * q):
                        break
                    m += 1
                assert level_count(prefix, steps, q) == m - 1
    assert [level_count(4, 7, q) for q in (1, 2, 3)] == [64, 1024, 16384]
    # Both labels enter at detail 1. The residues are computed in Z_2.
    inv3 = pow(3, -1, 4)
    assert ((-inv3) - inv3) % 4 == 2
    assert (4 * Fraction(1, 3)).numerator == 4
    assert (3 * Fraction(1, 3)).numerator == 1
    assert 20 + 2 + 6 * (2 + 30 / (3 * log(2))) < 128
    assert 7 * 3 + 400 * 6 < 4096
    assert 4096 + 128 + 4096 + 2 * 4100 * 33 == COST
    for q in (1, 2, 3):
        for prefix in (1, 4, 7):

            def shape(m, prefix=prefix, q=q):
                if m <= prefix:
                    return sqrt(m)
                return sqrt(prefix) * (m / prefix) ** (1 / (2 * q))

            for k in (0, 1, 3, 10, 1000, 10**6):
                for j in range(1, 129):
                    m = j + k
                    assert shape(m) <= sqrt(m) + 1e-11
                    assert 0 < shape(m + 1) - shape(m) <= 1
                    left, right = shape(m) / sqrt(m), shape(m + 1) / sqrt(m + 1)
                    assert abs(left * sqrt(j) - right * sqrt(j + 1)) <= 3
                    assert abs(left - right) * sqrt(k) <= 3
    print(
        "Growth bounds, residue classes, lift constants and exact prefix counts passed."
    )


if __name__ == "__main__":
    check_prices()
    check_laws()
    check_phase()
    check_growth()
