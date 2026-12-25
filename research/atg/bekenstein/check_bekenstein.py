"""Finite unit, entropy and area checks for the ATG comparison."""

from math import isclose, log, log2, pi, sqrt

from bekenstein import (
    BH,
    DELTA,
    EP,
    GROUND,
    LP,
    area_bits,
    area_increase,
    atg_price,
    bekenstein_bits,
    counts,
    match,
    radius,
)


def close(x, y):
    assert isclose(x, y, rel_tol=3e-13, abs_tol=1e-15), (x, y)


def check_physics():
    assert 1.95607e9 < EP < 1.95610e9
    assert 1.61625e-35 < LP < 1.61626e-35
    close(BH, 18.129440567308777)
    close(BH / EP**2, 4.73816795192534e-18)
    close(match(), 348275.3277718482)
    assert atg_price() == 2**41 and atg_price(DELTA / 2) == 2**43
    for e in [0.5, 1, 100, match(), 1e12]:
        energy = e * EP
        rs = radius(energy)
        close(area_bits(energy), BH * e**2)
        close(bekenstein_bits(energy, rs), area_bits(energy))
        for chi in (1, 100, 1e6, 2**41 / BH):
            close(bekenstein_bits(energy, chi * rs), chi * area_bits(energy))
            for t in (DELTA / 2, DELTA, 0.01, 0.5):
                u = match(t, chi)
                close(u * t, sqrt(log(2) / (2 * pi * chi)))
                close(BH * chi * u**2, atg_price(t))
    print("Schwarzschild area, SI units and fixed-radius-ratio comparisons passed.")


def check_levels():
    ranks = [2, 6, 15, 43, 131, 418, 1386, 4733, 16518, 58616]
    for k, r in enumerate(ranks, start=1):
        assert counts(k) == r
        assert log2(r) <= 2 * k
        for t in (DELTA / 2, DELTA, 0.125, 0.5):
            inc = area_increase(k, t)
            q = t**2 * k + 2 * t * (GROUND - t) * (sqrt(k + 1) - 1)
            close(inc, atg_price(t) * q)
            assert inc >= 2 * k
            close(
                area_increase(k + 1, t) - inc,
                2 + 4 * (GROUND / t - 1) / (sqrt(k + 2) + sqrt(k + 1)),
            )
            close(atg_price(t) * t**2 * k, 2 * k)
            close(atg_price(t) * t**2 * log2(r) / 2, log2(r))
            close(4 * log(2) * BH * (match(t) * t) ** 2, 4 * log(4))
    cross = (2 * (GROUND / DELTA - 1) - 1) ** 2 - 1
    close(2 * cross / area_increase(cross), 0.5)
    close(area_increase(10), 4858325.045844246)
    print(
        "Ten integer ranks, affine and graded area steps, exact matches and crossover passed."
    )


if __name__ == "__main__":
    check_physics()
    check_levels()
