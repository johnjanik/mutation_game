"""Finite Clifford and localization checks. Requires NumPy.

The finite tests start with the recovered center projections in a scrambled
basis. They cannot prove compactness or convergence in the infinite model.
"""

import numpy as np

from growth import flip_data, level

rng = np.random.default_rng(2026)


def adj(a):
    return a.conj().T


def near(a, b, tol=3e-12):
    error = np.linalg.norm(a - b)
    assert error < tol, error
    return error


def channels(a):
    w = flip_data(a)
    primes = sorted(w)
    k = level(a)
    probs = np.array([w[p] for p in primes]) / np.log(a)
    r = len(primes)
    n = 2**r
    width = 2 * n
    eye = np.eye(width)
    # Two identical copies create degenerate center fibers.
    u = np.linalg.qr(
        rng.normal(size=(width, width)) + 1j * rng.normal(size=(width, width))
    )[0]
    frames = [u[:, i::n] for i in range(n)]
    z = [f @ adj(f) for f in frames]
    flips = []
    for bit in range(r):
        c = np.zeros((n, n))
        for x in range(n):
            sign = (-1) ** ((x % 2**bit).bit_count())
            c[x ^ (1 << bit), x] = sign
        flips.append(u @ np.kron(np.eye(2), c) @ adj(u))
    parity = np.diag([(-1) ** x.bit_count() for x in range(n)])
    parity = u @ np.kron(np.eye(2), parity) @ adj(u)
    c = sum(t * np.sqrt(q) for t, q in zip(flips, probs))
    phase_pos = (parity + np.sqrt(k) * c) / np.sqrt(k + 1)
    phase_neg = (-parity + np.sqrt(k) * c) / np.sqrt(k + 1)
    near(phase_pos @ phase_pos, eye)
    near(phase_neg @ phase_neg, eye)
    # Recover each prime toggle solely by compressing the even component.
    even = (phase_pos + phase_neg) / 2
    recovered = even * np.sqrt((k + 1) / k)
    cq = [sum(z[x ^ (1 << j)] @ recovered @ z[x] for x in range(n)) for j in range(r)]
    err = 0.0
    for j, t in enumerate(cq):
        err = max(err, near(t @ t, probs[j] * eye))
        for h in cq[:j]:
            near(t @ h + h @ t, 0)
    v = frames[0] @ np.array([1, 1j]) / np.sqrt(2)
    # A sign-changing phase can rotate the selected sector. Use both signs
    # of real frequency with equal weight as in the packet in equation (5).
    waves = []
    for mask in range(n):
        y = v.copy()
        for j, t in enumerate(cq):
            if mask & (1 << j):
                y = t @ y / np.sqrt(probs[j])
        waves.append(y)
    for allowed in (
        [1 << j for j in range(r)],
        [i for i in range(n) if i.bit_count() % 2 == 0],
        [i for i in range(n) if i.bit_count() % 2 == 1],
    ):
        W = np.column_stack([waves[i] for i in allowed])
        for sign in (1, -1):
            gram = adj(W) @ (eye + sign * even) @ W
            err = max(err, near(gram, np.eye(len(allowed))))
    return err


def localized_test():
    # The two labels over n=2/3 have finite distance 1/(1+ln 2).
    # The term diagonal in the bit commutes with the two-point test.
    d = 1 / (1 + np.log(2))
    f = np.diag([d, 0])
    for j in range(1, 501):
        for power in (0.25, 0.5):
            E = (j + 1) ** power
            D = E * np.array([[-np.sqrt(j), 1], [1, np.sqrt(j)]]) / np.sqrt(j + 1)
            T = D @ f - f @ D
            near(T[1, 0], d * E / np.sqrt(j + 1))
            near(np.linalg.norm(T, ord=2), d * E / np.sqrt(j + 1))
    print("1,000 off-diagonal matrix elements of the 2-adic test passed.")


if __name__ == "__main__":
    results = [channels(a) for a in (2, 3, 6, 30, 42, 210, 2310, 30030)]
    print(
        f"Eight hidden-basis models with repeated sectors passed. Maximum residual {max(results):.3g}."
    )
    localized_test()
