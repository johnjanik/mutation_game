"""Finite matrix checks for the calibration note. Requires NumPy.

A half-integer Fourier grid eliminates sign-zero modes. Physical details
are reflected pairs of time samples. The test starts at the residual, as
the separate reconstruction note checks the column inverse.
"""

import numpy as np

from calibration import DELTA, affine_excess, edge_bound

rng = np.random.default_rng(1097)


def adj(a):
    return a.conj().T


def proj(a):
    return a @ adj(a)


def pol(a):
    u, s, v = np.linalg.svd(a, full_matrices=False)
    return (u * (s > 1e-9)) @ v


def cut(a, transform):
    val, vec = np.linalg.eigh((a + adj(a)) / 2)
    return (vec * transform(val)) @ adj(vec)


def close(a, b, tol=1e-9):
    error = np.linalg.norm(a - b)
    assert error < tol, error
    return error


def hidden_basis():
    # Four two-dimensional bit sectors with varying entry and auxiliary signs.
    ell = [1, 1, 1, 1, 2, 3, 3, 4]
    k = np.array([0, 0, 1, 1, 1, 1, 3, 3])
    G = np.diag([1, 1, -1, -1, 1, 1, -1, -1])
    S = np.diag([1, -1, -1, 1, 1, -1, -1, 1])
    C = np.kron(np.diag([0, 1, -1, 1]), np.array([[0, 1], [1, 0]]))
    p = 4
    nt = 2 * p
    d = len(ell)
    ns = d * (2 * p - 1)
    unitary = np.linalg.qr(rng.normal(size=(ns, ns)) + 1j * rng.normal(size=(ns, ns)))[
        0
    ]
    time = np.arange(nt) + 0.5 - p
    freq = time.copy()
    J = np.array([3, 2, 1, 1, 1, 1, 2, 3])
    FT = np.exp(-2j * np.pi * np.outer(freq, time) / nt) / np.sqrt(nt)
    wave = np.kron(FT, np.eye(d))
    blocks = []
    for f, j in zip(freq, J, strict=True):
        b = np.sign(f) * S @ np.diag(np.sqrt(j / (j + k))) + C @ np.diag(
            np.sqrt(k / (j + k))
        )
        close(b @ b, np.eye(d))
        blocks.append(b)
    multiplier = np.zeros((nt * d, nt * d))
    for r, b in enumerate(blocks):
        multiplier[r * d : (r + 1) * d, r * d : (r + 1) * d] = b
    F = adj(wave) @ multiplier @ wave

    def embed(level):
        cols = []
        for i, start in enumerate(ell):
            l = max(level, start)
            cols.append(
                unitary[:, i * (2 * p - 1) + l - 1 : i * (2 * p - 1) + 2 * l - 1].sum(
                    axis=1
                )
                / np.sqrt(l)
            )
        return np.column_stack(cols)

    actual = [embed(j + 1) for j in range(p)]

    def lift(U):
        ans = np.zeros((nt * ns, nt * d), complex)
        for i, t in enumerate(time):
            ans[i * ns : (i + 1) * ns, i * d : (i + 1) * d] = U[int(abs(t))]
        return ans

    V = lift(actual)
    Z = V @ (F - np.kron(np.eye(nt), G)) @ adj(V)

    # From here until comparison, only Z, real variables and Fourier actions are read.
    def block(A, i, l):
        return A[i * ns : (i + 1) * ns, l * ns : (l + 1) * ns]

    signs = [pol(block(Z, p + i, p + i)) for i in range(p)]
    B = [proj(x) for x in signs]
    common = B[0] @ B[1]
    first, second = B[0] - common, B[1] - common

    def odd(i, l):
        return (block(Z, i, l) - block(Z, nt - 1 - i, nt - 1 - l)) / 2

    sign = pol(-1j * first @ odd(p, p - 1) @ first)
    bridge = common + pol(-1j * second @ odd(p + 1, p) @ first) @ sign
    maps = [B[0], bridge]
    for j in range(2, p):
        maps.append(pol(B[j] @ B[j - 1]) @ maps[-1])
    basis = np.linalg.eigh(B[0])[1][:, -d:]
    W = lift([u @ basis for u in maps])
    recovered_G = -adj(basis) @ signs[0] @ basis
    recovered_F = wave @ (adj(W) @ Z @ W + np.kron(np.eye(nt), recovered_G)) @ adj(wave)
    even = []
    for j in range(nt):
        b = recovered_F[j * d : (j + 1) * d, j * d : (j + 1) * d]
        l = nt - 1 - j
        reflected = recovered_F[l * d : (l + 1) * d, l * d : (l + 1) * d]
        even.append(((b + reflected) / 2) @ ((b + reflected) / 2))
    K = cut(even[p], lambda x: x / (1 - x))
    active = cut(K, lambda x: np.abs(x - 1) < 1e-8)
    recovered_J = [
        round(np.trace(active).real / np.trace(b @ active).real - 1) for b in even
    ]
    assert np.array_equal(J, recovered_J)
    # Compare projections on the represented space, independent of the chosen basis.
    err = 0.0
    for j, u in enumerate(maps):
        err = max(err, close(u @ actual[0], actual[j]))
    recovered_M = np.kron(np.diag(recovered_J), np.eye(d)) + np.kron(np.eye(nt), K)
    M = np.diag((J[:, None] + k).reshape(-1))
    for m in range(1, 7):
        for s in (-1, 1):
            P = (
                cut(M, lambda x, m=m: np.abs(x - m) < 0.1)
                @ (np.eye(nt * d) + s * multiplier)
                / 2
            )
            Q = (
                cut(recovered_M, lambda x, m=m: np.abs(x - m) < 0.1)
                @ (np.eye(nt * d) + s * recovered_F)
                / 2
            )
            a = V @ adj(wave)
            b = W @ adj(wave)
            # Compare P A* and Q B* via the isometric coordinate change.
            err = max(err, close(a @ P, b @ Q @ (adj(b) @ a)))
    print(
        f"Hidden-basis transport and 12 signed level projections passed, max residual {err:.2e}."
    )


def energy_readout():
    # Standing in a signed level basis, test the scalar differences independently.
    levels = np.array([0.5 + affine_excess(m) for m in range(1, 21)])
    D = np.diag(np.r_[-0.5, levels])
    f = rng.normal(size=D.shape) + 1j * rng.normal(size=D.shape)
    f = (f + adj(f)) / 2
    T = D @ f - f @ D
    ratios = np.abs(T.diagonal(1) / f.diagonal(1))
    found = np.cumsum(np.r_[ratios[0] / 2, ratios[1:]])
    close(found, levels, 2e-14)
    # Integrate against the tent on a symmetric grid. Modulation by the
    # center frequency cancels exactly between the two packets.
    t = np.linspace(-1, 1, 65537)
    h = np.sqrt(0.125) * np.sinc(t / 8) * np.exp(1j * np.pi * t / 8)
    value = np.sum((h**2 * (1 - np.abs(t))).real) * 2 / (len(t) - 1)
    assert value > edge_bound() > 1 / 32
    print(f"Energy inversion and tent packet check passed, packet overlap {value:.8f}.")


def matrix_seminorm():
    E = np.array([0.5 + float(DELTA) * (np.sqrt(m) - 1) for m in range(1, 9)])
    theta = (E[2] - E[1]) / (E[3] - E[1])

    def X(r):
        return np.kron(np.diag([1, -1]), np.diag(np.r_[E[r - 1], E[4:]]))

    close((1 - theta) * X(2) + theta * X(4), X(3))
    for n in (1, 2, 3, 4):
        ops = [np.kron(np.eye(n), X(r)) for r in (2, 3, 4)]
        for _ in range(8):
            a = rng.normal(size=ops[0].shape) + 1j * rng.normal(size=ops[0].shape)
            left, mid, right = (np.linalg.norm(x @ a - a @ x, ord=2) for x in ops)
            assert mid <= max(left, right) + 1e-11
    print("Convex domination at matrix sizes 1 through 4 passed.")


def two_adic_flip():
    # One empty and one flipped bit at 2. Use a non-diagonal compression
    # in frequency, so it need not commute with the real band multiplier.
    n = 32
    j = np.arange(1, n + 1)
    omega = 1 / (1 + 2 * np.log(2))
    u = np.linalg.qr(rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))[0]
    a = u @ np.diag(np.linspace(0.1, 1, n)) @ adj(u)
    tilt = np.kron(np.diag([1, 1 - omega]), a)
    plain = np.kron(np.eye(2), a)
    for exponent in (0.25, 0.5, 0.75, 1):
        ratio = (j + 1) ** (exponent - 0.5)
        d = np.diag(np.sqrt(j) * ratio)
        flip = np.diag(ratio)
        operator = np.block([[-d, flip], [flip, d]])
        for probe, weight in [(plain, 0), (tilt, omega)]:
            block = (operator @ probe - probe @ operator)[n:, :n]
            close(block.diagonal() / a.diagonal(), weight * ratio, 1e-12)
    print("The modified tent detects the normalized energy in all 128 flip tests.")


if __name__ == "__main__":
    hidden_basis()
    energy_readout()
    matrix_seminorm()
    two_adic_flip()
