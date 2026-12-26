"""Independent finite checks for the spectrum note. Requires NumPy."""

from fractions import Fraction as Q
from itertools import product
from math import log, sqrt

import numpy as np

from spectrum import (
    Label,
    ell,
    escape_ratio,
    levels,
    multiplicity,
    pairing,
    primes_in,
    seed,
    seed_index,
)


def same(x, y):
    np.testing.assert_allclose(x, y, atol=2e-10, rtol=2e-10)


def clifford(labels):
    masks = np.arange(1 << len(labels))
    gamma = np.diag([-((-1) ** int(a).bit_count()) for a in masks])
    flips = {}
    for k, p in enumerate(labels):
        bit = 1 << k
        op = np.zeros_like(gamma)
        op[masks ^ bit, masks] = [
            (-1) ** (int(a) & (bit - 1)).bit_count() for a in masks
        ]
        flips[p] = op
    return gamma, flips


def check_clifford():
    labels = [2, 3, 5, 7, 11]
    gamma, flips = clifford(labels)
    I = np.eye(len(gamma))
    for A in [gamma, *flips.values()]:
        same(A.T, A)
        same(A @ A, I)
        for B in [gamma, *flips.values()]:
            if B is not A:
                same(A @ B + B @ A, 0)
    count = 0
    for n in map(
        Q,
        (
            "1",
            "1/5",
            "3",
            "12/5",
            "16",
            "20/3",
            "30",
            "77/12",
            "2310",
            "65536",
            "78125",
            "1048576/9",
        ),
    ):
        for xi in map(Q, ("-65537", "-17", "-1", "0", "1/3", "16", "19", "65536")):
            m, weights = seed(n, xi)
            real = gamma * ((-1 if xi < 0 else 1) * sqrt(levels(xi)))
            D = real + sum(sqrt(coeff) * flips[p] for p, coeff in weights.items())
            same(D @ D, m * I)
            P = 0.5 * (I + D / sqrt(m))
            same(P @ P, P)
            same(np.trace(P), len(gamma) / 2)
            count += 1
    assert levels(65536) == 2 and levels(65537) == 3
    assert levels(16) == 1 and levels(Q(16001, 1000)) == 2
    print(
        f"Clifford signs, squares and both projections passed on {count} signed blocks."
    )


def direct_indices(modulus):
    """Brute force all integral labels through 2M and scan all residue classes."""
    factors = list(primes_in(modulus))
    total = np.zeros(modulus, dtype=np.int64)
    for a in range(1, 2 * modulus + 1):
        # Use counts of prime factors by trial division independent of the label generator.
        primes = [
            p for p in range(2, a + 1) if a % p == 0 and all(p % d for d in range(2, p))
        ]
        flags = [3] + [p for p in primes if p != 3]
        block = np.zeros_like(total)
        for mask in range(1 << len(flags)):
            bits = {p for i, p in enumerate(flags) if mask & (1 << i)}
            entries = {
                p: (a if p not in bits else (-a if p == 3 else a // p))
                for p, _ in factors
            }
            residue = next(
                r
                for r in range(modulus)
                if all((r - entries[p]) % p**k == 0 for p, k in factors)
            )
            block[residue] += (-1) ** len(bits)
        if modulus % a != 0:
            same(block, 0)
        total += block
    return total


def check_cylinders():
    count = 0
    for m in range(1, 37):
        values = direct_indices(m)
        for r, h in enumerate(values):
            assert seed_index(m, [r]) == h
            assert pairing(m, [r])[2] == 2 * (h - values[-r])
            for k in (2, 3, 5):
                assert seed_index(m * k, range(r, m * k, m)) == h
            count += 1
        assert values.sum() == 0
    for s in range(1, 6):
        m = 3**s
        assert pairing(m, [1])[2] == 4 and pairing(m, [-1])[2] == -4
        assert pairing(m, [1, -1])[2] == 0
        if s >= 2:
            assert pairing(m, [1 + m // 3])[2] == 0
    print(
        f"{count} residue cylinders matched direct enumeration and three refinements."
    )


def check_haar():
    # Frequencies of normalized cosets in the finite quotient Z/(m*h).
    # Use normalized counting norm on the source, ordinary l2 on the dual.
    for m in (4, 9, 16, 25, 49):
        h = 12
        n = m * h
        wave = (np.arange(n) % m == 1) * sqrt(m)
        same(np.linalg.norm(wave) / sqrt(n), 1)
        freq = np.fft.fft(wave) / n
        same(abs(freq).max(), 1 / sqrt(m))
        same(np.count_nonzero(abs(freq) > 1e-10), m)
        same(np.linalg.norm(freq), 1)
    J = 64
    H = np.zeros((J, 2 * J))
    for j in range(1, J + 1):
        H[j - 1, j : 2 * j] = 1 / sqrt(j)
    same(np.linalg.norm(H, axis=1), 1)
    for i, j in product(range(1, J + 1), repeat=2):
        assert (
            sqrt(j) * np.linalg.norm(H[i - 1] - H[j - 1])
            <= 2 * sqrt(abs(i - j)) + 1e-12
        )
    # A finite model for the exact level compatibility B V = V T.
    V = np.zeros((2 * J, J, J))
    for j in range(1, J + 1):
        V[:, j - 1, j - 1] = H[j - 1]
    V = V.reshape((-1, J))
    k = np.arange(2 * J)[:, None]
    T = np.sqrt(np.arange(1, J + 1))
    B = np.sqrt(np.maximum((k + 1) // 2, np.arange(1, J + 1))).ravel()
    same(V.T @ V, np.eye(J))
    same(B[:, None] * V, V * T)
    print("Normalized balls, copy overlaps and exact level compatibility passed.")


def check_pair():
    n = 9
    eye = np.eye(n)
    fft = np.fft.fft(eye, norm="ortho")
    FF = np.kron(np.eye(2), fft)

    def distance(z):
        return 0 if z % n == 0 else 1 / (1 + (1 + int(z % 3 == 0)) * log(3))

    f = np.array([max(0, 0.9 - distance(x)) for x in range(n)])
    M = np.diag(np.tile(f, 2))
    Mhat = FF @ M @ FF.conj().T
    T = fft.conj().T @ np.diag(np.sqrt(1 + np.arange(n))) @ fft
    base = np.kron(np.eye(2), T)
    for z in range(1, n):
        S = np.roll(eye, z, axis=0)
        Y = np.block([[eye, 0 * eye], [0 * eye, S.T]])
        b = 1 / distance(z)
        B = np.kron(np.ones((2, 2)), b * eye)
        off = Y @ B @ Y.T
        same(np.linalg.norm(off @ M - M @ off, 2), 1)
        same(off @ Mhat, Mhat @ off)
        for i in [1, 2, 11]:
            K = Y @ (base / (4096 * i) + (1 - 1 / i) * B) @ Y.T
            vals = [
                sqrt(j) / (4096 * i) + 2 * e * (1 - 1 / i) * b
                for j in range(1, n + 1)
                for e in [0, 1]
            ]
            same(np.linalg.eigvalsh(K), np.sort(vals))
    print(
        "All translated pair spectra, point commutators and Fourier commutation passed."
    )


def check_levels():
    m1 = Label(1, Q(1), Q(0), Q(1), 1, 0).energy()
    assert m1.index_level() == 1100048564224 and multiplicity(m1) is None
    m2 = Label(1, Q(1), Q(0), Q(1), 2, 1).energy()
    assert multiplicity(m2) == {2: 64}
    m3 = Label(2, Q(1), Q(0), Q(1), 1, 1).energy()
    assert multiplicity(m3) == {1: 8}
    assert ell(Q(-1, 8)) == 3 and ell(Q(0)) == 0
    for x in range(1, 120):
        val = min(p ** (e + 1) for p, e in primes_in(x)) if x > 1 else 2
        least_missing_prime = next(p for p in (2, 3, 5, 7, 11) if x % p)
        assert escape_ratio(0, x) == min(least_missing_prime, val)
    assert escape_ratio(Q(1, 3), Q(1, 2)) == 1
    assert escape_ratio(Q(2, 7), 0) == Q(7, 2)
    assert escape_ratio(0, 25) == 2
    print("Escape ratios and all three exact multiplicity examples passed.")


if __name__ == "__main__":
    check_clifford()
    check_cylinders()
    check_haar()
    check_pair()
    check_levels()
