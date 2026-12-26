"""Optional finite matrix tests of the two support reconstructions. Requires NumPy.

These tests start with columns and slices, not with a simulated infinite phase.
Random unitary changes of the multiplicity basis hide all coordinate labels.
"""

import numpy as np

rng = np.random.default_rng(20261225)


def unitary(m):
    return np.linalg.qr(rng.normal(size=(m, m)) + 1j * rng.normal(size=(m, m)))[0]


def adj(x):
    return x.conj().T


def projection(x):
    return x @ adj(x)


def above(x, tol=1e-9):
    vals, vecs = np.linalg.eigh((x + adj(x)) / 2)
    return vecs[:, vals > tol]


def partial_trace(x, m):
    n = len(x) // m
    return np.einsum("iaib->ab", x.reshape(n, m, n, m))


def input_support(x, m):
    return projection(above(partial_trace(adj(x) @ x, m)))


def check_column(n0, offset):
    # The self-annihilating subgroup is n0 Z in Z/(n0^2).
    n = n0**2
    a = np.arange(n)
    fourier = np.exp(2j * np.pi * np.outer(a, a) / n) / np.sqrt(n)
    m = 9
    U = unitary(m)
    # Two inside the measured cosets, two elsewhere, one extra inactive slot.
    centers = [offset, -offset, 0, 1]
    gs = [(a - z) % (n // 2) == 0 for z in centers]
    gs = [v / np.linalg.norm(v) for v in gs]
    # A rank-deficient residual couples the four position labels.
    core = -2 * projection(unitary(4)[:, :3])
    V = np.column_stack([np.kron(g, U[:, k]) for k, g in enumerate(gs)])
    Vodd = np.column_stack(
        [np.kron(fourier @ g, U[:, 4 + k]) for k, g in enumerate(gs)]
    )
    even = V @ core @ adj(V)
    Z = even + Vodd @ core @ adj(Vodd)
    probes = []
    for direction in (1, -1):
        select = (a - direction * offset) % n0 == 0
        pi = np.kron(projection(adj(fourier)[:, select]), np.eye(m))
        probes.append((pi, Z @ pi))
    plus, minus = [input_support(A, m) for _, A in probes]
    # The support intersection has no reference to U.
    common = projection(above(plus + minus, 2 - 1e-9))
    assert np.linalg.norm(common - projection(U[:, :4])) < 1e-9
    assert abs(np.trace(plus) - 5) < 1e-9 and abs(np.trace(minus) - 5) < 1e-9
    Pi, A = probes[0]
    B = A @ np.kron(np.eye(n), common)
    # Use the exact inverse on the nonzero range in finite dimensions.
    basis = above(B @ adj(B))
    assert basis.shape[1] == 3
    H = adj(basis) @ Pi @ basis
    recovered = basis @ np.linalg.solve(H, adj(basis) @ adj(B))
    gap = np.linalg.norm(recovered - even)
    assert gap < 1e-9
    print(f"Z/{n} input intersection and inverse, Frobenius error {gap:.2e}.")


def check_auxiliary():
    # Three labels per sign, entry levels 1, 2, 3. The levels have nested
    # finite balls with linearly independent normalized indicators.
    m = 6 * 5
    U = unitary(m)
    n = 5
    gs = [(np.arange(n) < n - k) / np.sqrt(n - k) for k in range(n)]
    entries = [1, 2, 3, 1, 2, 3]

    def inserted(j, label):
        l = max(j, entries[label])
        return sum(
            np.kron(gs[k], U[:, label * 5 + k]) for k in range(l - 1, 2 * l - 1)
        ) / np.sqrt(l)

    slices = []
    for j in (1, 2, 3):
        V = np.column_stack([inserted(j, a) for a in range(6)])
        # Nonzero off-diagonal mixing, preserving the actual auxiliary signs.
        core = np.diag([-1.0] * 3 + [1.0] * 3)
        core[1, 2] = core[2, 1] = 0.8
        core[4, 5] = core[5, 4] = -0.4
        slices.append(V @ core @ adj(V))
    for sign, first in [(1, 0), (-1, 3)]:
        B1, B2, B3 = [projection(above(-sign * K)) for K in slices]
        D1, D2 = B1 - B1 @ B2, B2 - B1 @ B2
        assert (
            np.linalg.norm(D1 - np.outer(inserted(1, first), inserted(1, first).conj()))
            < 1e-9
        )
        support = input_support(D1 + D2, m)
        high = input_support(B3, m)
        # The two support projections commute in this model.
        retained = support - support @ high
        expected = projection(U[:, 5 * first : 5 * first + 2])
        assert np.linalg.norm(retained - expected) < 1e-9
        complement = np.kron(np.eye(n), retained) - D1
        assert np.linalg.norm(complement @ complement - complement) < 1e-9
        assert abs(np.trace(complement) - (2 * n - 1)) < 1e-9
    print("Both auxiliary signs, late entries and complement projections passed.")


if __name__ == "__main__":
    check_column(6, 2)
    check_column(10, 4)
    check_auxiliary()
