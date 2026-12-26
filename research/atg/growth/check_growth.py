"""Independent finite checks for the arithmetic and growth estimates in note 14."""

from math import cos, exp, isclose, log, log2, prod, sin, sqrt

from growth import (
    GAP,
    LAWS,
    STEP,
    capacity,
    copy_cost,
    excitation,
    flip_data,
    level,
    primes_to,
    rate_limits,
    rates,
    shannon,
    shape,
)


def product_tree(values):
    if len(values) <= 32:
        return prod(values)
    n = len(values) // 2
    return product_tree(values[:n]) * product_tree(values[n:])


def check_primorials():
    # An independent prime counting sieve tracks how many distinct factors
    # each integer <= 2^16 has, including prime powers and band endpoints.
    target = [2, 6, 15, 43, 131, 418, 1386, 4733, 16518, 58616]
    n = 2**16
    counts = [0] * (n + 1)
    for q in range(2, n + 1):
        if counts[q] == 0:
            for a in range(q, n + 1, q):
                counts[a] += 1
    best = [0, 0, 0]
    max_entropy = [0.0, 0.0, 0.0]
    for a in range(2, n + 1):
        k = level(a)
        w = flip_data(a)
        assert len(w) == counts[a]
        assert isclose(sum(w.values()), log(a), rel_tol=1e-14)
        assert k == (1 if a <= 16 else 2)
        best[k] = max(best[k], len(w))
        max_entropy[k] = max(max_entropy[k], shannon(list(w.values())))
    assert best[1:] == target[:2]
    for k in (1, 2):
        h = shannon(list(map(log, capacity(k))))
        assert h <= max_entropy[k] + 1e-14 <= log2(best[k]) + 1e-12

    primes = primes_to(730000)
    last = 0
    for k, r in enumerate(target, start=1):
        ps = capacity(k)
        assert ps == primes[:r]
        p = product_tree(ps)
        assert p <= 2 ** (4**k) < p * primes[r]
        assert level(p) == k
        assert level(2 ** (4**k)) == k and level(2 ** (4**k) + 1) == k + 1
        assert r > last
        if last:
            assert r <= 4 * last + 3
        last = r
        w = list(map(log, ps))
        deficit = log2(r) - shannon(w)
        assert -1e-12 <= deficit <= log2(r * max(w) / sum(w)) + 1e-11
        assert 0 < excitation(k, "entropy", r) <= k
    print(
        "65,535 numerators and 10 exact primorial thresholds passed, including rank 58,616."
    )


def check_comparisons():
    for s in range(1, 98):
        for d in range(1, 97):
            c = copy_cost(d, s)
            assert (c - 1) * s < d <= c * s
            assert abs(log2(c) - max(0.0, log2(d) - log2(s))) <= 1.0000001
    for price in (0.5, 1, 2, 3, 4):
        for law in LAWS:
            d, e = rates(law, price)
            # Evaluate the limiting tradeoff directly on both endpoints.
            a, b = rate_limits(law)
            net = [2 * (1 - price * x * x) for x in [a, b]]
            assert d == max(0, *net) and e == max(0, *[-v for v in net])
    assert rates("oscillating", 1) == (1.5, 0)
    assert rates("oscillating", 4) == (0, 6)
    assert rates("half", 4) == rates("affine", 1) == (0, 0)
    assert rates("slow", 1) == rates("fourth", 1) == (2, 0)
    for k in range(1, 9):
        r = len(capacity(k))
        assert isclose(2 * excitation(k, "entropy", r), log2(r))
        assert excitation(k, "graded") == k
        expected = 2 * k + 4 * (GAP / STEP - 1) * (sqrt(k + 1) - 1)
        assert isclose(2 * excitation(k, "affine"), expected, rel_tol=1e-14)
        # At the graded critical price the kth term is r / 4^k.
        assert isclose(r * 2 ** (-2 * excitation(k, "graded")), r / (4**k))
        assert isclose(r * 2 ** (-2 * excitation(k, "entropy", r)), 1)
        # Check the affine formula in log coordinates,
        # since its boundary summand underflows for t=STEP.
        assert isclose(
            log2(r) - 2 * excitation(k, "affine"),
            log2(r / (4**k)) - 4 * (GAP / STEP - 1) * (sqrt(k + 1) - 1),
        )
    print(
        "9,312 exact copy minima, both conversion rates and three boundary formulas passed."
    )


def check_shapes():
    upper = (1 - 1 / sqrt(2)) / (278920 - sqrt(2))
    assert STEP < upper < 2 * STEP
    assert 278920 * STEP + sqrt(2) * GAP < 0.974
    for law in ("affine", "half", "slow", "oscillating", "fourth"):
        assert shape(1, law) == 1
        for m in range(1, 8193):
            left = shape(m, law)
            assert left <= sqrt(m) + 1e-12
            assert 0 < shape(m + 1, law) - left <= 1
            value = GAP + STEP * (left - 1)
            q = STEP**2 * excitation(m - 1, law)
            assert abs(q - (value - GAP) * (value + GAP)) < 2e-16
    # Check the pointwise derivative bounds, using v as the variable so
    # that many oscillations can be sampled without huge m.
    for i in range(8001):
        v = i / 100
        derivative = (3 + cos(v)) / 8 - sin(v) * exp(-v) / 4
        assert 0 < (3 - sqrt(5)) / 8 <= derivative <= (3 + sqrt(5)) / 8 < 1
        h = exp(-v / 2)
        for a, b in ((0, 0), (0, 1), (0.3, 0.7), (1, 1)):
            z = a + (b - a) * (1 + cos(v)) / 2
            w = h + (1 - h) * z
            dw = -h * (1 - z) / 2 - (1 - h) * (b - a) * sin(v) / 2
            assert 0 < h <= w <= 1 + 1e-15 and abs(dw) <= 1
    print(
        "40,960 shape steps, 32,004 interval samples and the safe slope bound passed."
    )


if __name__ == "__main__":
    check_primorials()
    check_comparisons()
    check_shapes()
