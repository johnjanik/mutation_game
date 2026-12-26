"""Finite illustrations of Fourier duality and the index calculation.

Requires Python 3.10+ and NumPy. Run from this directory with
python3 check_fourier.py. No external data or network use.
"""

from fractions import Fraction as Q
from itertools import pairwise
from math import log, pi

import numpy as np

TOL = 2e-10


def same(a, b):
    np.testing.assert_allclose(a, b, atol=TOL, rtol=TOL)


def polar(a):
    u, s, vh = np.linalg.svd(a, full_matrices=False)
    assert min(s) > TOL
    return u @ vh


def radial(p, m):
    """Use p^(-m) Z_p / p^m Z_p. Fourier on balls is an exact finite test."""
    N, a = p ** (2 * m), p ** (-0.5)
    labels = np.arange(N)
    balls = {
        k: (labels % (p ** (m + k)) == 0).astype(float) * p ** ((k - m) / 2)
        for k in range(-m, m + 1)
    }
    # Use levels strictly inside the cutoff for the shift tests.
    signs = [k for k in range(-m, m + 1) if k]
    vecs = {
        k: (balls[k] - a * balls[k - int(np.sign(k))]) / np.sqrt(1 - a * a)
        for k in signs
    }
    basis = np.stack([vecs[k] for k in signs], axis=1)
    same(basis.T @ basis, np.eye(2 * m))
    same(basis.T @ balls[0], 0)
    same(np.fft.fft(basis, axis=0, norm="ortho"), basis[:, ::-1])
    # Dilation takes normalized ball k to k+1 before vacuum compression.
    shifted = np.stack(
        [
            (balls[k + 1] - a * balls[k + 1 - int(np.sign(k))]) / np.sqrt(1 - a * a)
            for k in signs[:-1]
        ],
        axis=1,
    )
    compression = basis.T @ shifted
    coefficients = np.ones(2 * m - 1)
    coefficients[m - 1] = -a
    expected = np.vstack((np.zeros(2 * m - 1), np.diag(coefficients)))
    same(compression, expected)
    S = polar(compression)
    same(S, np.vstack((np.zeros(2 * m - 1), np.diag(np.sign(coefficients)))))
    levels = np.array(signs) - 0.5 * np.sign(signs)
    D = np.diag(log(p) * levels)
    J = np.eye(2 * m)[::-1]
    same(J @ D @ J, -D)
    same(D @ S - S @ D[:-1, :-1], log(p) * S)
    # No cyclic wraparound. The square matrix omits the outgoing top edge.
    truncated = np.column_stack((S, np.zeros(2 * m)))
    same(J @ truncated @ J, truncated.T)
    # Compare m-1 positive inputs with their m possible target levels.
    # This rectangular defect illustrates the infinite unilateral shift.
    corner = S[m:, m:]
    same(corner.T @ corner, np.eye(m - 1))
    same(np.eye(m) - corner @ corner.T, np.diag([1] + [0] * (m - 1)))
    print(
        f"p={p:2d}   residues={N:7d}   crossing={compression[m, m - 1]: .8f}   missing positive level=1"
    )


def height(x):
    return log(max(abs(x.numerator), x.denominator))


def val(x, p):
    n, d = abs(x.numerator), x.denominator
    assert n
    z = 0
    while n % p == 0:
        n //= p
        z += 1
    while d % p == 0:
        d //= p
        z -= 1
    return z


def slopes():
    primes = [2, 3, 5, 7, 11]
    actions = list(map(Q, ["-1", "4/3", "10/7", "11/9", "-55/16", "49/22", "121"]))
    tests = list(map(Q, ["1/7", "3/4", "-35/11", "9", "22/25", "-11/13"]))
    for q in actions:
        same(sum(log(p) * val(q, p) for p in primes), log(abs(float(q))))
        for p in primes:
            # The denominator at p dominates, all other tested primes are integral.
            t = Q(1, p ** (32**2))
            for r in primes:
                if r != p:
                    t *= r**32
            for s in tests:
                same(height(t * q * s) - height(t * s), -log(p) * val(q, p))
    print("Product formula and 210 height differences passed.")


def rotation_projection(c, s, h, G):
    """G implements the reflection, and h is the odd phase."""
    I = np.eye(len(G))
    plus, minus = (I + G) / 2, (I - G) / 2
    V = h @ minus
    P = np.block(
        [[plus + c * c * minus, c * s * V.conj().T], [c * s * V, s * s * plus]]
    )
    same(P.conj().T, P)
    same(P @ P, P)
    return P


def projections_and_winding():
    G = np.array([[0, 1], [1, 0]])
    Z = np.diag([1.0, -1.0])
    E = np.diag([1.0, 1.0, 0.0, 0.0])

    def P(t, b, phase):
        angle = b * max(0.0, 1 - abs(t)) * pi / 2
        return rotation_projection(np.cos(angle), np.sin(angle), phase, G)

    for sign in [-1, 1]:
        for t in [-1.3, -0.6, -0.01, 0.0, 0.3, 0.8, 1.0, 2.0]:
            h = (1 if t >= 0 else -1) * Z
            odd = 1j * sign * Z
            for p in [2, 3, 5]:
                paths = [
                    [P(t / (p ** (1 - u)), 1, h) for u in np.linspace(0, 1, 50)],
                    [P(t, b, odd) for b in np.linspace(0, 1, 24)]
                    + [
                        P(t, 1, np.cos(u) * h + np.sin(u) * odd)
                        for u in np.linspace(pi / 2, 0, 25)
                    ],
                ]
                same(paths[1][0], E)
                for path in paths:
                    R = np.eye(4)
                    for x, y in pairwise(path):
                        R = polar(y @ x + (np.eye(4) - y) @ (np.eye(4) - x)) @ R
                    same(R @ path[0] @ R.conj().T, P(t, 1, h))
                    if t == 0 and path is paths[0]:
                        same(R, np.eye(4))
    I = np.eye(2)
    E = np.diag([1.0, 0.0])
    for sign in [1, -1]:
        P0 = rotation_projection(0, 1, np.zeros((1, 1)), np.array([[sign]]))
        values = []
        for z in np.exp(1j * np.linspace(0, 2 * pi, 201)):
            W = (z * P0 + I - P0) @ (z.conjugate() * E + I - E)
            same(W.conj().T @ W, I)
            values.append(np.linalg.det(W))
        angle = np.unwrap(np.angle(values))
        same((angle[-1] - angle[0]) / (2 * pi), sign)
    print("Reflection projection paths and the two determinant windings +1, -1 passed.")


def translation_block():
    # A cyclic toy domain for the operator identities, not a discrete adele ring.
    n = 9
    x = np.arange(n)
    F = np.fft.fft(np.eye(n), axis=0, norm="ortho")
    I = np.eye(n)
    f = np.cos(2 * pi * x / n) + 0.3 * np.sin(4 * pi * x / n)

    def gap(k):
        return 0 if k == 0 else 1 + (val(Q(k), 3) + 1) * log(3)

    expected = max(gap(z) * max(abs(f - np.roll(f, z))) for z in range(1, n))
    mult = np.diag(np.tile(f, 2))
    FF = np.kron(np.eye(2), F)
    observed = 0.0
    for z in range(1, n):
        T = np.roll(I, z, axis=0)
        B = gap(z) * np.block([[I, T], [T.T, I]])
        observed = max(observed, np.linalg.norm(B @ mult - mult @ B, 2))
        dual = FF @ B @ FF.conj().T
        same(dual @ mult, mult @ dual)
    same(observed, expected)
    print("Translation commutators and dual multiplication passed.")


def finite_action(n=11):
    """Two copies of the shear construction over an odd finite field.

    Axes within a copy are (component, nonzero r, x, z). This test
    uses the additive Fourier transform on x with simultaneous dilation
    of x, z and the separate group coordinate r.
    """
    rng = np.random.default_rng(632)
    x = np.arange(n)
    r = x[1:]
    shape = (2, n - 1, n, n)

    def sample():
        return rng.normal(size=shape) + 1j * rng.normal(size=shape)

    def F(v):
        return np.fft.fft(v, axis=2, norm="ortho")

    def adj(v):
        return np.fft.ifft(v, axis=2, norm="ortho")

    def U(q, v, negative=False):
        qi = pow(int(q), -1, n)
        ri, zi = (q, q) if negative else (qi, qi)
        return v[np.ix_([0, 1], (ri * r) % n - 1, (qi * x) % n, (zi * x) % n)]

    def J(pair):
        a, b = pair
        return np.stack([U(-1, adj(b)), F(a)])

    def shear(a, sign):
        # a has axes r, x, z.
        return a[:, (x[:, None] - sign * x[None, :]) % n, x[None, :]]

    real_weight = np.minimum(x, (-x) % n).astype(float)
    b = real_weight[None, None, :]

    def K(v):
        # A positive, reflection-invariant model of the form on page 7.
        cross = np.stack([shear(v[1], 1), shear(v[0], -1)])
        potential = 1 + real_weight[r, None, None] + real_weight[None, :, None] + b
        penalties = adj(real_weight[None, :, None] * F(v))
        return potential * v + penalties + b * (v + cross)

    def D(pair):
        a, b = pair
        return np.stack([K(a), -F(K(adj(b)))])

    def both(q, pair):
        return np.stack([U(q, pair[0]), U(q, pair[1], True)])

    pair = np.stack([sample(), sample()])
    same(J(J(pair)), both(-1, pair))
    same(D(J(pair)), -J(D(pair)))
    f = rng.normal(size=n)
    for q in range(1, n):
        qi = pow(q, -1, n)
        same(F(U(qi, adj(pair[1]))), U(q, pair[1], True))
        same(J(both(q, pair)), both(qi, J(pair)))
        same(both(q, f[:, None] * pair), f[(qi * x) % n, None] * both(q, pair))
    # The coupling needs a reflection-even isometry into the first copy.
    dim = 4
    cols = []
    for _ in range(dim):
        w = sample()
        cols.append((w + U(-1, w)).ravel())
    V, _ = np.linalg.qr(np.stack(cols, axis=1))

    def couple(v):
        return np.stack(
            [(V @ v).reshape(shape), -F((V @ v[::-1]).reshape(shape))]
        ) / np.sqrt(2.0)

    u = rng.normal(size=dim) + 1j * rng.normal(size=dim)
    same(np.linalg.norm(couple(u)), np.linalg.norm(u))
    same(J(couple(u)), -couple(u[::-1]))
    print(f"Fourier reversal, inversion, covariance and coupling passed modulo {n}.")


def prime_windings():
    """Check the degree-one examples of page 15."""
    z = np.exp(2j * pi * np.arange(401) / 400)
    for q in map(Q, ("12/5", "-1", "121/14", "3/16")):
        total = 0
        for p in (2, 3, 5, 7, 11):
            # Determinant after restriction to the p-coordinate.
            value = z ** val(q, p)
            winding = np.angle(value[1:] / value[:-1]).sum() / (2 * pi)
            same(winding, val(q, p))
            total += winding
        if q == Q(12, 5):
            same(-total, -2)
    print("Coordinate windings passed, including the index -2 for 12/5.")


if __name__ == "__main__":
    for prime, depth in ((2, 5), (3, 4), (5, 3), (7, 3), (11, 2)):
        radial(prime, depth)
    slopes()
    projections_and_winding()
    translation_block()
    finite_action()
    prime_windings()
    print("All finite checks passed.")
