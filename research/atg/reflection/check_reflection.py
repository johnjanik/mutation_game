"""Finite identities for the real reflection and self-duality research note.

Requires Python 3.10 or later and NumPy. No Fredholm index or UCT statement
can be certified by replacing its Hilbert space with a finite square matrix.
"""

from itertools import product
from math import log, pi

import numpy as np


def same(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=2e-10, atol=2e-10)


def angular_basis():
    """Two shell levels at 3 and 5, followed by a central ball.

    Columns are positive rational translates. A zero label for a shell
    function means the whole radial ball. A nonzero label picks one unit
    residue on that shell, omitting the residue -1 used to split constants.
    """

    def points(p):
        return [(level, u) for level in range(2) for u in range(1, p)] + [(2, 0)]

    def columns(p):
        return [(level, u) for level in range(2) for u in range(p - 1)] + [(2, 0)]

    def value(point, label, p, twist):
        level, u = point
        n, a = label
        if a == 0:
            return int(level >= n)
        return int(level == n and u == a * twist % p)

    rows = list(product(points(3), points(5)))
    cols = list(product(columns(3), columns(5)))
    mat = np.array(
        [
            [value(x, a, 3, 5 ** b[0]) * value(y, b, 5, 3 ** a[0]) for a, b in cols]
            for x, y in rows
        ],
        dtype=np.int64,
    )
    # The inverse is checked by exactly multiplying small integer matrices.
    inv = np.rint(np.linalg.inv(mat)).astype(np.int64)
    np.testing.assert_array_equal(mat @ inv, np.eye(len(rows), dtype=np.int64))
    h = np.array([int(a[1] == 1 and b[1] == 0) for a, b in cols])
    tests = [np.array([int(x == (0, u)) for x, _ in rows]) for u in (1, 2)]
    assert [int(h @ inv @ f) for f in tests] == [1, -1]
    assert np.array_equal(
        tests[0] + tests[1],
        mat[:, cols.index(((0, 0), (0, 0)))] - mat[:, cols.index(((1, 0), (0, 0)))],
    )
    print(
        f"Two-prime basis {mat.shape} has an integer inverse. Winding coefficients are +1, -1."
    )


def winding_tests():
    t = np.linspace(-2.0, 2.0, 513)
    loop = np.exp(2j * pi * np.clip((t + 1) / 2, 0, 1))
    same(loop[::-1], loop.conjugate())
    same(loop[[0, -1]], 1)

    def winding(u):
        return round(np.angle(u[1:] * u[:-1].conjugate()).sum() / (2 * pi))

    assert winding(loop) == 1 and winding(loop[::-1]) == -1

    # For the input phase choose the nonpositive modes. Multiplication
    # by z then loses the last input, whereas z^-1 misses the top output.
    # Test only the defect at the zero boundary, with no cyclic wrap.
    def boundary_defect(step):
        n = 24
        domain = set(range(-n, 1))
        codomain = set(range(-n + step, 1))
        image = {k + step for k in domain if k + step <= 0}
        return (len(domain) - len(image)) - (len(codomain) - len(image))

    assert [boundary_defect(i) for i in (1, -1)] == [1, -1]
    terms = []
    for a, b in product(range(4), range(2)):
        if a % 2:
            terms.append(0)  # Momentum pairing is zero by the analytic construction.
            continue
        finite_sign = (-1) ** (a // 2)
        real_sign = finite_sign * (-1) ** b
        w = winding(loop[::real_sign])
        terms.append((-1) ** b * finite_sign * boundary_defect(w))
    assert terms == [1, 1, 0, 0, 1, 1, 0, 0]
    print(
        f"Four sign contributions and four vanishing momentum terms give {terms}, sum {sum(terms)}."
    )


def dispersion():
    """Bound every translated window in an exact finite Fourier model."""
    N = 1009
    modes = np.arange(-2, 3)
    window = 7
    x = np.arange(N)
    for copies in (4, 9, 16, 25):
        observed = 0.0
        for r in (1, 2, 3):
            # r divides 36. The translates at 36*k/r are all separated.
            centers = 36 * np.arange(copies) // r
            frequencies = (centers[:, None] + modes[None, :]) % N
            mask = np.zeros((copies, N))
            np.put_along_axis(mask, frequencies, 1.0, axis=1)
            counts = sum(np.roll(mask, -shift, axis=1) for shift in range(window))
            assert np.max(np.count_nonzero(counts, axis=0)) == 1
            # Verify the modulations by a discrete Fourier calculation.
            initial = np.zeros(N, complex)
            initial[modes] = 1 / np.sqrt(len(modes))
            v = np.fft.ifft(initial, norm="ortho")
            packets = (
                np.exp(2j * pi * centers[:, None] * x[None, :] / N)
                * v
                / np.sqrt(copies)
            )
            energy = abs(np.fft.fft(packets, axis=1, norm="ortho")) ** 2
            same(energy, mask / (copies * len(modes)))
            observed = max(
                observed, np.sqrt(counts.sum(axis=0).max() / (copies * len(modes)))
            )
        same(observed, copies ** (-0.5))
        print(
            f"{copies:2d} copies, maximum window norm {observed:.6f}, bound {copies ** (-0.5):.6f}."
        )


def reflection_and_fourier():
    """Use two cyclic factors as separate real and finite sign coordinates."""
    rng = np.random.default_rng(249)
    n, m = 5, 7
    t = np.arange(n)
    y = np.arange(m)
    r = np.arange(12)
    shape = (4, 2, 12, n, m)
    v = rng.normal(size=shape) + 1j * rng.normal(size=shape)

    def F(w):
        return np.fft.fftn(w, axes=(-2, -1), norm="ortho")[..., (-r) % 12, :, :]

    def reflect(w):
        return w[..., (-t) % n, :]

    def J(w):
        return np.roll(F(w), 1, axis=0)

    def R(w):
        return np.roll(reflect(w), 1, axis=1)

    def group(w, exponent):
        a = pow(2, -exponent, n)
        b = pow(2, -exponent, m)
        return np.roll(w, exponent, axis=2)[..., (a * t) % n, :][..., (b * y) % m]

    def conjugator(w, a, b):
        if b:
            w = reflect(w)
        for _ in range(a % 4):
            w = F(w)
        return w

    seed = rng.normal(size=shape[2:])

    def D(w):
        out = np.empty_like(w)
        for a, b in product(range(4), range(2)):
            term = seed * conjugator(w[a, b], -a, b)
            out[a, b] = (-1) ** b * conjugator(term, a, b)
        return out

    same(J(J(v)), np.roll(v, 2, axis=0)[..., (-t) % n, :][..., (-y) % m])
    same(R(R(v)), v)
    same(J(R(v)), R(J(v)))
    same(D(R(v)), -R(D(v)))
    same(D(J(v)), J(D(v)))
    same(np.vdot(D(v), J(v)), np.vdot(v, D(J(v))))
    for exponent in range(12):
        same(J(group(v, exponent)), group(J(v), -exponent))
        same(R(group(v, exponent)), group(R(v), exponent))
    print(
        "Eight copies: real sign, Fourier square, self-duality and dilation inversion passed."
    )


def shear_and_cones():
    n = 9

    # A single finite direction approximated by Z/9Z.
    def d(k):
        if k % n == 0:
            return 0.0
        return 1 / (1 + (2 if k % 3 == 0 else 1) * log(3))

    distances = np.array([[d(i - j) for j in range(n)] for i in range(n)])
    gaps = np.array([0.0] + [1 / d(i) for i in range(1, n)])
    I = np.eye(n * n)
    S = np.zeros_like(I)
    for x, z in product(range(n), repeat=2):
        S[n * x + z, n * ((x - z) % n) + z] = 1.0
    B = np.tile(gaps, 2 * n)[:, None] * np.block([[I, S], [S.T, I]])
    F = np.fft.fft(np.eye(n), norm="ortho", axis=0)
    J = np.kron(np.eye(2), np.kron(F, F))
    dual = J @ B @ J.conj().T
    Sdual = np.kron(F, F) @ S @ np.kron(F, F).conj().T
    expected = np.zeros_like(S)
    for x, z in product(range(n), repeat=2):
        expected[n * x + z, n * x + (x + z) % n] = 1.0
    same(Sdual, expected)
    tests = np.maximum(0.9 - distances, 0)
    for f in tests:
        vals = np.tile(np.repeat(f, n), 2)
        diff = vals[None, :] - vals[:, None]
        same(np.linalg.norm(B * diff, 2), 1)
        same(dual * diff, 0)
    same(np.max(abs(tests[:, :, None] - tests[:, None, :]), axis=0), distances)
    print("Both-variable Fourier shear and all 81 finite point distances passed.")


if __name__ == "__main__":
    angular_basis()
    winding_tests()
    dispersion()
    reflection_and_fourier()
    shear_and_cones()
