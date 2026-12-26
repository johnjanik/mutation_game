"""Finite arithmetic tests for the diagonal note. NumPy and Python 3.10+."""

from fractions import Fraction as Q
from itertools import product
from math import gcd, log, sqrt
from pathlib import Path
from runpy import run_path

import numpy as np

from diagonal import (
    BOUND,
    DELTA,
    GAP,
    certified,
    coefficients,
    conductor,
    energy,
    least_sign_prime,
    level,
    matching_level,
    pairing,
    seed,
    seed_sums,
)


def small_primes(n):
    return [p for p in range(2, n + 1) if all(p % j for j in range(2, p))]


def valuation(n, p):
    count = 0
    while n % p == 0:
        n //= p
        count += 1
    return count


def local_order(n, p):
    assert n
    return valuation(n.numerator, p) - valuation(n.denominator, p)


def finite_phase(n):
    """Sum the local fractional parts modulo 1 by modular inversion."""
    a, b = n.numerator, n.denominator
    total = Q(0)
    for p in small_primes(b):
        if b % p == 0:
            pk = p ** valuation(b, p)
            total += Q((a * pow(b // pk, -1, pk)) % pk, pk)
    return total % 1


def check_diagonal():
    for b in range(1, 48):
        for a in range(-30, 31):
            r = Q(a, b)
            assert (finite_phase(r) - r).denominator == 1
            assert (finite_phase(r + 1) - finite_phase(r)).denominator == 1
    primes = small_primes(97)
    assert least_sign_prime() == min(primes, key=conductor) == 3
    for p in primes:
        s = conductor(p)
        assert s % p == 0 and 1 % s != (-1) % s
        assert 1 % (s // p) == (-1) % (s // p)
        assert finite_phase(Q(1, s)) == Q(1, s)
        assert seed(p, Q(1, s), Q(1, 2)) == (1, {}, 1)
    print("Diagonal triviality, primitive conductors and sign separation passed.")


def check_local_prices():
    primes = small_primes(23)
    count = 0
    for p, a, b in product(primes, range(1, 24), range(1, 17)):
        n = Q(a, b)
        A, exponents, _ = seed(p, n, 0)
        # Compute prices independently by subtracting the two local coordinates.
        expected = {}
        for ell in primes:
            difference = n - (-n if p == ell else n / ell)
            k = 1 + local_order(difference, ell)
            if k > 0:
                expected[ell] = k
        assert expected == exponents
        assert n.numerator <= A and conductor(p) <= A * n.denominator
        assert A == n.numerator * conductor(p) // gcd(n.denominator, conductor(p))
        for q in (Q(2, 15), Q(21, 4)):
            A2, after, _ = seed(p, n * q, 0)
            assert A <= q.denominator * A2 and A2 <= q.numerator * A
            change = sum(
                log(h) * (sqrt(after.get(h, 0)) - sqrt(exponents.get(h, 0))) ** 2
                for h in after.keys() | exponents.keys()
            )
            assert change <= log(q.numerator * q.denominator) + 1e-12
        count += 1
    assert level(16) == 1 and level(17) == 2 and level(65537) == 3
    print(f"Local differences, numerator and dilation bounds passed on {count} labels.")


def check_matrix():
    primes = [2, 3, 5, 7]
    d = 2 ** len(primes)
    I = np.eye(d)
    flips = {}
    for j, ell in enumerate(primes):
        matrix = np.zeros_like(I)
        for i in range(d):
            matrix[i ^ (1 << j), i] = (-1) ** (i % (1 << j)).bit_count()
        flips[ell] = matrix
    gamma = np.diag([-((-1) ** i.bit_count()) for i in range(d)])
    count = 0
    for p, n, xi in product(
        primes,
        map(Q, ("1", "1/4", "1/5", "12/7", "35/2", "210", "65536", "65536/3")),
        map(Q, ("-19", "-1/2", "0", "1/2", "65537")),
    ):
        A, _, m = seed(p, n, xi)
        D = gamma * sqrt(level(xi)) * (-1 if xi < 0 else 1)
        for ell, weight in coefficients(A).items():
            D += sqrt(weight) * flips[ell]
        assert np.allclose(D @ D, m * I)
        phase = D / sqrt(m)
        calibrated = float(DELTA) * D + float(GAP - DELTA) * phase
        assert np.allclose(calibrated @ calibrated, energy(m) ** 2 * I)
        assert np.allclose(calibrated / energy(m), phase)
        count += 1
    print(f"Clifford square and calibrated phases passed on {count} blocks.")


def polynomial(m):
    """Independent residue-by-residue tensor product, including higher orders."""
    powers = [(p, p ** valuation(m, p)) for p in small_primes(m) if m % p == 0]
    total = np.zeros((len(powers) + 1, m), dtype=np.int64)
    for a in range(1, m + 1):
        if m % a:
            continue
        for r in range(m):
            poly = [1]
            for p, pk in powers:
                b = int((a - r) % pk == 0) - int(a % p == 0 and (a // p - r) % pk == 0)
                s = int((a - r) % pk == 0) - int((a + r) % pk == 0)
                poly = [
                    b * v + s * u for u, v in zip([0] + poly, poly + [0], strict=True)
                ]
            total[:, r] += poly
    return total


def brute_force(m, neutral, minimum=False):
    """Do not restrict a to divisors or sign primes to factors of m."""
    ans = np.zeros(m, dtype=np.int64)
    primes = small_primes(max(2 * m, 7))
    for a in range(1, 2 * m + 1):
        for p in (
            [None]
            if neutral
            else [3]
            if minimum
            else [l for l in primes if l <= m or l <= 7]
        ):
            bits = [l for l in primes if a % l == 0 or l == p]
            for flags in product((False, True), repeat=len(bits)):
                active = {ell for ell, x in zip(bits, flags, strict=True) if x}
                for r in range(m):
                    for q in primes:
                        if m % q == 0:
                            y = a if q not in active else -a if q == p else a // q
                            if (y - r) % (q ** valuation(m, q)):
                                break
                    else:
                        ans[r] += (-1) ** len(active)
    return ans


def check_residues():
    data = {m: polynomial(m) for m in range(1, 151)}
    for m, table in data.items():
        for marked in [True, False]:
            values = seed_sums(m, marked)
            row = [values[r] for r in range(m)]
            reference = table[int(marked)] if m > 1 or not marked else [0]
            assert np.array_equal(row, reference)
            if m <= 22:
                assert np.array_equal(row, brute_force(m, not marked))
        if m <= 22:
            old = seed_sums(m, minimum=True)
            assert np.array_equal(
                [old[r] for r in range(m)], brute_force(m, False, True)
            )
        for d in range(1, m):
            if m % d == 0:
                projection = table.reshape(len(table), -1, d).sum(axis=1)
                assert np.array_equal(projection[: len(data[d])], data[d])
                assert not projection[len(data[d]) :].any()
    for p in small_primes(41):
        m = p
        while m <= 1024:
            values = seed_sums(m)
            neutral = seed_sums(m, False)
            assert neutral == {0: 1}
            for r in range(m):
                if r % p:
                    assert values[r] == int(r == 1) - int(r == m - 1)
            m *= p
    assert pairing(5, [1], minimum=True) == (0, 0, 0)
    assert pairing(3, [1], minimum=True) == (1, -1, 4)
    assert pairing(4, [-1]) == (-1, 1, -4)
    assert pairing(15, [1, 16, 1]) == (3, 0, 6)
    assert pairing(15, [1], False) == (1, 0, 2)
    assert seed_sums(15, False) == {0: 1, 1: 1, 8: 1, 11: -1, 13: -1}
    print(
        "CRT sums and tensor products agree through modulus 150. All divisor refinements passed."
    )
    print("Direct scans through modulus 22 agree. Mixed-prime indices are 6 and 8.")


def check_earlier_seed():
    path = Path(__file__).resolve().parents[1] / "spectrum" / "spectrum.py"
    if not path.is_file():
        print("Earlier calculator unavailable. Skipping the cross-version comparison.")
        return
    previous = run_path(str(path))["seed_index"]
    count = 0
    for m in range(1, 91):
        values = seed_sums(m, minimum=True)
        for r in range(m):
            assert values[r] == previous(m, [r])
            count += 1
    print(f"Minimum-cost and earlier seeds agree for {count} residue tests.")


def check_crossing():
    # Period 8 supports seven strictly interior positive frequencies below 1.
    N = 128
    t = 8 * np.arange(N) / N
    frequencies = np.fft.fftfreq(N, 8 / N)
    source = np.flatnonzero((frequencies > 0) & (frequencies < 1))
    target = np.flatnonzero((frequencies < 0) & (frequencies > -1))
    coords = np.eye(N)[:, source]
    for p in [2, 3, 5, 7, 11]:
        n = Q(1, conductor(p))
        phase = np.exp(2j * np.pi * float(finite_phase(n)))
        v = np.fft.ifft(coords, axis=0)
        shifted = np.fft.fft((phase * np.exp(-2j * np.pi * t))[:, None] * v, axis=0)
        assert np.allclose(shifted, phase * np.roll(coords, -8, axis=0))
        W = shifted[target]
        assert np.allclose(W.conj().T @ W, np.eye(len(source)))
        assert np.allclose(energy(1) * W - W * (-energy(1)), W)
    assert BOUND == 278920 and certified(DELTA) and not certified(2 * DELTA)
    assert energy(1) == 0.5 and energy(2) > energy(1)
    assert matching_level(Q(1, 2)) == 1
    assert matching_level(Q(4097, 4096)) == 275147457025
    assert matching_level(Q(2, 3)) is None
    print(
        "Primitive Fourier crossing, exact commutator budget and level coincidences passed."
    )


if __name__ == "__main__":
    check_diagonal()
    check_local_prices()
    check_matrix()
    check_residues()
    check_earlier_seed()
    check_crossing()
