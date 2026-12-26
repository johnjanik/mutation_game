"""Independent finite tests for ATG note 22. Python 3.10+, standard library."""
import sys
from fractions import Fraction as Q
from functools import reduce
from itertools import product
from math import inf
from pathlib import Path
from random import Random

import inclusions as m

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "entropy"))
import entropy


def mv(a, x):
    return [sum(z*t for z, t in zip(row, x, strict=True)) for row in a]


def matmul(a, b):
    return [mv(list(zip(*b)), row) for row in a]


def test_probes():
    for r in range(1, 9):
        bands = [(Q(2**a, 2**r+1), Q(2**a, 2**r)) for a in range(r+1)]
        assert all(x[1] <= y[0] for x, y in zip(bands, bands[1:]))
        masses = [Q(1, 2**i) for i in range(r+1)]
        ratios = {x/y for x in masses for y in masses}
        labels = {Q(1)}
        for n in range(1, 9):
            labels = {x*y for x in labels for y in ratios}
            assert labels == {Q(2)**j for j in range(-n*r, n*r+1)}
    print("64 modular spectra from matrix block masses agree with the full windows")


def inside(x, s):
    return all(m.phase(t*Q(2)**j) <= Q(1, 4) for t in x for j in range(-s, s+1))


def test_losses(rng):
    choices = [Q(a, b) for a in range(-7, 8) for b in (1, 2, 3, 4, 5, 8)]
    n = high = low = success = 0
    for _ in range(400):
        d, e = rng.randrange(1, 6), rng.randrange(1, 5)
        a = [[rng.choice(choices) for _ in range(d)] for _ in range(e)]
        if rng.randrange(2):
            a = [[Q(round(x*4), 4) for x in row] for row in a]
        den, height, loss, norm = m.cost(a)
        assert height <= loss <= height + (d-1).bit_length()
        for L in range(6):
            # Compare to entrywise ATG definition, independently of bit counting.
            integral = all((q*(1 << L)).denominator == 1 for row in a for q in row)
            bounded = all(abs(q) <= 2**L for row in a for q in row)
            assert (height <= L) == (integral and bounded)
            assert (den <= L) == integral
            for s in [0, rng.randrange(1, 6)]:
                bad = m.witness(a, L, s)
                assert (bad is None) == (loss <= L)
                if bad:
                    kind, x, i, j, dist = bad
                    high += int(kind == "high")
                    low += int(kind == "low")
                    assert inside(x, s+L) and not inside(mv(a, x), s)
                    z = mv(a, x)[i]
                    exact = abs(z*Q(2)**j-round(z*Q(2)**j))
                    assert exact == dist and exact > Q(1, 4)
                    ej = {k: f for k, _, f in entropy.phases(z, max(1, s))}
                    assert abs(ej[j]-m.response(dist)) < 1e-14
                else:
                    success += 1
                    # Random high and low components, including endpoints.
                    x = [rng.randint(-32, 32)*(1 << (s+L)) +
                         Q(rng.randint(-4, 4), 16 << (s+L)) for _ in range(d)]
                    assert inside(x, s+L) and inside(mv(a, x), s)
                n += 1
    assert min(high, low, success) > 0
    assert m.cost([[1]*4]) == (0, 0, 2, 4)
    assert m.cost([[Q(1, 3)]])[:3] == (inf,)*3
    assert m.cost([[0]]) == (0, 0, 0, 0)
    print(n, "containments checked,", high, "high witnesses,", low,
          "low witnesses and", success, "positive cases")


def swapped(a, b, site):
    u, v = list(a), list(b)
    u[site], v[site] = v[site], u[site]
    return tuple(u), tuple(v)


def test_swaps(a, inputs, outputs):
    # Directly test S_out(T x T) = (T x T)S_in on all basis pairs.
    ins, outs = list(m.labels(inputs)), list(m.labels(outputs))
    src = {v: i for i, v in enumerate(ins)}
    dst = {v: i for i, v in enumerate(outs)}
    for s in range(len(inputs)):
        for u, v in product(ins, repeat=2):
            uu, vv = swapped(u, v, s)
            for x, y in product(outs, repeat=2):
                xx, yy = swapped(x, y, s)
                if (a[dst[xx]][src[u]]*a[dst[yy]][src[v]]
                        != a[dst[x]][src[uu]]*a[dst[y]][src[vv]]):
                    return False
    return True


def test_factors(rng):
    passed = failed = 0
    for inputs, outputs in [((2, 2), (1, 2)), ((2, 2), (2, 2)),
                            ((2, 1, 2), (1, 2, 2)), ((3, 2), (2, 1))]:
        for _ in range(45):
            local = [[[Q(rng.randrange(-12, 13), 1 << rng.randrange(6))
                       for _ in range(i)] for _ in range(j)] for i, j in zip(inputs, outputs)]
            a = reduce(m.kron, local)
            for perturb in [False, True]:
                if perturb:
                    a[rng.randrange(len(a))][rng.randrange(len(a[0]))] += Q(1, 8)
                expected = test_swaps(a, inputs, outputs)
                try:
                    parts = m.factors(a, inputs, outputs)
                except m.NonlocalMap:
                    assert not expected
                    failed += 1
                else:
                    assert expected and reduce(m.kron, parts) == a
                    assert all(m.cost(b)[1] <= m.cost(a)[1] for b in parts)
                    passed += 1
    zero = [[0]*4 for _ in range(4)]
    assert reduce(m.kron, m.factors(zero, (2, 2), (2, 2))) == zero
    assert min(passed, failed) > 0
    print(passed, "local maps reconstructed and", failed,
          "nonlocal maps rejected by both swaps and minors")


def test_channel():
    q = Q(1, 4)
    a = [[(1-q)*int(x == y)+q*int(x == (3-y)) for y in range(4)] for x in range(4)]
    for h in (1, 2):
        avg = [[Q(int((x & h) == (y & h)), 2) for y in range(4)] for x in range(4)]
        assert matmul(a, avg) == matmul(avg, a)
    assert not test_swaps(a, (2, 2), (2, 2))
    before = mv(m.kron(a, a), [1]+[0]*15)
    after = [(before[4*x+y]+before[4*((x & 1)+(y & 2))+(y & 1)+(x & 2)])/2
             for x, y in product(range(4), repeat=2)]
    assert after[3]-before[3] == -Q(3, 32)
    assert after[9]-before[9] == Q(3, 32)
    for n in range(1, 36):
        v, j = m.exchange(q, n)
        assert j == 4*n and v == -Q(3**n, 2**(4*n+1))
        assert m.response(v*(1 << j)) == 1
        assert m.exchange(Q(0), n) == (0, None)
        assert m.exchange(Q(1), n) == (0, None)
    print("One-copy averages commute, two-copy defect and 35 half-turns verified")


def test_frames():
    def reflection(block):
        return [[int(i == j)-Q(int(i in block and j in block), 4)
                 for j in range(9)] for i in range(9)]
    a = reflection(range(8))
    b = reflection(range(1, 9))
    identity = [[int(i == j) for j in range(9)] for i in range(9)]
    assert matmul(a, a) == matmul(b, b) == identity
    u, step = identity, matmul(a, b)
    for n in range(1, 21):
        u = matmul(u, step)
        assert matmul(u, list(zip(*u))) == identity
        col = [row[1] for row in u]
        proj = [[x*y for y in col] for x in col]
        assert m.cost(proj)[1] == 8*n and proj[1][1].denominator == 1 << (8*n)
    print("All 20 rotated projections attain the predicted height 8m")


def test_approximation():
    for n, c in product(range(1, 36), range(1, 10)):
        L, a, d = m.rounding(n, c)
        assert a*3**n + d == 1 and d != 0
        assert abs(d) <= Q(3, 8)**n / (2 << (c*n))
        assert m.cost([[a]])[1] <= L
        assert entropy.decode(d, c*n) == (0, d)
    print("315 dyadic roundings meet the requested accuracies without exact equality")


if __name__ == "__main__":
    rng = Random(101302)
    test_probes()
    test_losses(rng)
    test_factors(rng)
    test_channel()
    test_frames()
    test_approximation()
